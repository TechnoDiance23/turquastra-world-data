# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Build the simplified admin-1 boundary layer and the admin-1 adjacency table from Natural Earth.

Input:  Natural Earth 1:10m Admin 1 – States, Provinces (GeoJSON, public domain), pinned in manifests/sources.json.
Output: boundaries/natural-earth-admin1/admin1-simplified.geojson  (RFC 7946, EPSG:4326)
        adjacency/natural-earth-admin1/admin1-adjacency.csv       (pairs that share a border, geodesic km)
        provenance/natural-earth-admin1.build.json               (what was run, on what, with which result)

Simplification is coverage-aware (shapely.coverage_simplify): neighbouring regions keep identical shared edges, so
the simplified layer has no gaps or overlaps introduced by simplification. Adjacency is measured on the
unsimplified source so that simplification never adds or removes a neighbour.

This replaces the legacy per-ring Douglas–Peucker builder, which simplified each ring independently. No game ids,
names, groupings or policy overrides are applied: every attribute comes from Natural Earth unchanged.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pyproj
import shapely
from shapely.strtree import STRtree

from .checksums import sha256_file
from .paths import config, resolve, sources

GEOD = pyproj.Geod(ellps="WGS84")

# Attributes copied verbatim from Natural Earth (source field -> output field).
FIELDS = {
    "adm1_code": "adm1_code",
    "iso_3166_2": "iso_3166_2",
    "adm0_a3": "adm0_a3",
    "admin": "admin",
    "name": "name",
    "name_en": "name_en",
    "name_local": "name_local",
    "type_en": "type_en",
    "wikidataid": "wikidataid",
    "ne_id": "ne_id",
    "longitude": "label_lon",
    "latitude": "label_lat",
}


def _clean(v):
    if isinstance(v, float) and np.isnan(v):
        return None
    if isinstance(v, str) and v.strip() in ("", "-99"):
        return None
    return v


def polygonal(g):
    """Keep only polygon parts (overlay and make_valid can leave stray lines or points)."""
    parts = [p for p in shapely.get_parts(g) if p.geom_type == "Polygon" and not p.is_empty]
    return shapely.MultiPolygon(parts) if len(parts) != 1 else parts[0]


def load_features(path: Path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    feats = sorted(doc["features"], key=lambda f: f["properties"]["adm1_code"])
    geoms = np.array(shapely.from_geojson([json.dumps(f["geometry"]) for f in feats]))
    return feats, geoms


def geodesic_area_km2(g) -> float:
    area, _ = GEOD.geometry_area_perimeter(shapely.orient_polygons(g, exterior_cw=False))
    return abs(area) / 1e6


def simplify(geoms: np.ndarray, tolerance: float, precision: float) -> tuple[np.ndarray, int]:
    out = shapely.coverage_simplify(geoms, tolerance, simplify_boundary=True)
    out = shapely.set_precision(out, precision, mode="pointwise")
    repaired = 0
    for i, g in enumerate(out):
        if not shapely.is_valid(g) or shapely.is_empty(g):
            repaired += 1
            fixed = polygonal(shapely.make_valid(g))
            # A region never disappears: fall back to the repaired source geometry if simplification emptied it.
            out[i] = fixed if not fixed.is_empty else polygonal(shapely.make_valid(geoms[i]))
    return shapely.orient_polygons(out, exterior_cw=False), repaired


def adjacency(codes: list[str], countries: list[str], geoms: np.ndarray, min_km: float, tol: float) -> list[list]:
    """Pairs of regions whose boundaries run together (not just touch at a point), with the shared length in km.

    Natural Earth is a near-topological coverage: most shared borders have identical vertices, but a few neighbours
    are separated by slivers of up to a few hundred metres (for example Dominican Republic / Haiti). A boundary
    segment counts as shared when it lies within `tol` degrees of the other region's boundary; the shared length is
    the mean of the two directions, so exact shared edges measure the same as before.
    """
    tree = STRtree(geoms)
    left, right = tree.query(geoms, predicate="dwithin", distance=tol)
    boundaries = shapely.boundary(geoms)
    rows = []

    def near_length(a, b) -> float:
        piece = shapely.intersection(boundaries[a], shapely.buffer(boundaries[b], tol, quad_segs=2))
        lines = [p for p in shapely.get_parts(piece) if p.geom_type in ("LineString", "LinearRing")]
        return sum(GEOD.geometry_length(l) for l in lines) / 1000

    def exact_length(a, b) -> float:
        piece = shapely.intersection(boundaries[a], boundaries[b])
        lines = [p for p in shapely.get_parts(piece) if p.geom_type in ("LineString", "LinearRing")]
        return sum(GEOD.geometry_length(l) for l in lines) / 1000

    for i, j in zip(left, right):
        if i >= j:
            continue
        km = (near_length(i, j) + near_length(j, i)) / 2
        if km < min_km:
            continue
        exact = exact_length(i, j)
        rows.append([codes[i], codes[j], round(km, 3), round(exact, 3),
                     "domestic" if countries[i] == countries[j] else "international",
                     "shared_edge" if exact >= min_km else "near_within_tolerance"])
    rows.sort()
    return rows


def feature_collection(feats, geoms, areas, name: str) -> dict:
    out = []
    for f, g, a in zip(feats, geoms, areas):
        p = f["properties"]
        props = {dst: _clean(p.get(src)) for src, dst in FIELDS.items()}
        props["area_km2"] = round(a, 1)
        out.append({"type": "Feature", "id": p["adm1_code"], "properties": props,
                    "geometry": json.loads(shapely.to_geojson(g))})
    return {"type": "FeatureCollection", "name": name, "features": out}


def main(argv: list[str] | None = None) -> int:
    cfg = config()["admin1"]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", help="Natural Earth admin-1 GeoJSON (default: verified download of the pinned source)")
    ap.add_argument("--tolerance", type=float, default=cfg["simplify_tolerance"])
    a = ap.parse_args(argv)
    if a.input:
        src_path = Path(a.input)
    else:
        from .download import ensure
        src_path = ensure(cfg["source"])
    src_meta = sources()[cfg["source"]]
    src_sha = sha256_file(src_path)
    if src_meta.get("sha256") and src_sha != src_meta["sha256"]:
        raise SystemExit(f"input SHA-256 {src_sha} does not match the pinned {src_meta['sha256']}")

    feats, geoms = load_features(src_path)
    codes = [f["properties"]["adm1_code"] for f in feats]
    countries = [f["properties"]["adm0_a3"] for f in feats]
    if len(set(codes)) != len(codes):
        raise SystemExit("duplicate adm1_code in source")
    invalid_in = [c for c, g in zip(codes, geoms) if not shapely.is_valid(g)]
    coverage_ok = bool(shapely.coverage_is_valid(geoms))

    # Area from the full-resolution source; invalid source rings are repaired for measurement only.
    areas = [geodesic_area_km2(polygonal(shapely.make_valid(g))) for g in geoms]
    simple, repaired = simplify(geoms.copy(), a.tolerance, cfg["coordinate_precision"])

    out_path = resolve(cfg["output"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fc = feature_collection(feats, simple, areas, "natural-earth-admin1-simplified")
    out_path.write_text(json.dumps(fc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")

    rows = adjacency(codes, countries, geoms, cfg["min_shared_border_km"], cfg["adjacency_tolerance_deg"])
    adj_path = resolve(cfg["adjacency_output"])
    adj_path.parent.mkdir(parents=True, exist_ok=True)
    with open(adj_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["adm1_code_a", "adm1_code_b", "shared_border_km", "exact_shared_km", "border_type", "contact"])
        w.writerows(rows)

    report = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool": "python -m twd.admin1",
        "environment": {"python": platform.python_version(), "shapely": shapely.__version__,
                        "geos": ".".join(map(str, shapely.geos_version)), "pyproj": pyproj.__version__},
        "input": {"source_id": cfg["source"], "sha256": src_sha, "features": len(feats),
                  "vertices": int(shapely.get_num_coordinates(geoms).sum()),
                  "invalid_geometries": invalid_in, "coverage_valid": coverage_ok},
        "parameters": {"coverage_simplify_tolerance_deg": a.tolerance,
                       "coordinate_precision_deg": cfg["coordinate_precision"],
                       "min_shared_border_km": cfg["min_shared_border_km"],
                       "adjacency_tolerance_deg": cfg["adjacency_tolerance_deg"]},
        "outputs": {
            cfg["output"]: {"sha256": sha256_file(out_path), "bytes": out_path.stat().st_size,
                             "features": len(fc["features"]),
                             "vertices": int(shapely.get_num_coordinates(simple).sum()),
                             "geometries_repaired_after_rounding": repaired,
                             "coverage_valid": bool(shapely.coverage_is_valid(simple))},
            cfg["adjacency_output"]: {"sha256": sha256_file(adj_path), "bytes": adj_path.stat().st_size,
                                       "pairs": len(rows),
                                       "international_pairs": sum(r[4] == "international" for r in rows),
                                       "near_within_tolerance_pairs": sum(r[5] != "shared_edge" for r in rows)},
        },
    }
    rep_path = resolve("provenance/natural-earth-admin1.build.json")
    rep_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report["outputs"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
