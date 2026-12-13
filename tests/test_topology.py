# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
import csv
import json

import numpy as np
import shapely


def test_admin1_feature_count_and_ids(admin1):
    doc, _ = admin1
    ids = [f["id"] for f in doc["features"]]
    assert len(ids) == 4596
    assert len(set(ids)) == len(ids)
    assert ids == sorted(ids)
    assert all(f["properties"]["adm1_code"] == f["id"] for f in doc["features"])


def test_admin1_geometries_valid_nonempty_polygonal(admin1):
    _, geoms = admin1
    assert all(g.is_valid for g in geoms)
    assert not any(g.is_empty for g in geoms)
    assert {g.geom_type for g in geoms} <= {"Polygon", "MultiPolygon"}


def test_admin1_is_a_valid_coverage(admin1):
    """Simplification must not create overlaps or mismatched shared edges between neighbours."""
    _, geoms = admin1
    assert bool(shapely.coverage_is_valid(np.array(geoms)))


def test_admin1_rfc7946_orientation_and_bounds(admin1):
    _, geoms = admin1
    for g in geoms[::50]:
        for p in shapely.get_parts(g):
            assert p.exterior.is_ccw
            assert all(not h.is_ccw for h in p.interiors)
        minx, miny, maxx, maxy = g.bounds
        assert -180 <= minx <= maxx <= 180 and -90 <= miny <= maxy <= 90


def test_admin1_label_points_and_areas(admin1):
    doc, geoms = admin1
    for f, g in zip(doc["features"], geoms):
        p = f["properties"]
        assert p["area_km2"] >= 0
        assert -180 <= p["label_lon"] <= 180 and -90 <= p["label_lat"] <= 90
    total = sum(f["properties"]["area_km2"] for f in doc["features"])
    assert 1.30e8 < total < 1.52e8  # Earth's land area incl. Antarctica is ~1.49e8 km²


def test_adjacency_references_and_symmetry(root, admin1):
    doc, geoms = admin1
    codes = {f["id"] for f in doc["features"]}
    country = {f["id"]: f["properties"]["adm0_a3"] for f in doc["features"]}
    rows = list(csv.DictReader(open(root / "adjacency/natural-earth-admin1/admin1-adjacency.csv", encoding="utf-8")))
    assert len(rows) > 10000
    pairs = set()
    for r in rows:
        a, b = r["adm1_code_a"], r["adm1_code_b"]
        assert a in codes and b in codes and a < b
        assert (a, b) not in pairs
        pairs.add((a, b))
        assert float(r["shared_border_km"]) >= 0.05
        assert r["border_type"] == ("domestic" if country[a] == country[b] else "international")
        assert r["contact"] in ("shared_edge", "near_within_tolerance")
        if r["contact"] == "shared_edge":
            assert float(r["exact_shared_km"]) >= 0.05


def test_adjacency_is_consistent_with_simplified_geometry(root, admin1):
    """Strict shared-edge neighbours must still touch or nearly touch after simplification."""
    doc, geoms = admin1
    by = {f["id"]: g for f, g in zip(doc["features"], geoms)}
    rows = list(csv.DictReader(open(root / "adjacency/natural-earth-admin1/admin1-adjacency.csv", encoding="utf-8")))
    far = [r for r in rows if r["contact"] == "shared_edge" and float(r["shared_border_km"]) > 20
           and by[r["adm1_code_a"]].distance(by[r["adm1_code_b"]]) > 0.01]
    assert far == []


def test_known_neighbours(root):
    rows = {(r["adm1_code_a"], r["adm1_code_b"]) for r in csv.DictReader(
        open(root / "adjacency/natural-earth-admin1/admin1-adjacency.csv", encoding="utf-8"))}
    countries = {(a[:3], b[:3]) for a, b in rows}
    for pair in [("FRA", "ESP"), ("DOM", "HTI"), ("TUR", "GRC"), ("CAN", "USA"), ("ARG", "CHL")]:
        assert tuple(sorted(pair)) in {tuple(sorted(p)) for p in countries}, pair


def test_garabogazkol_extract(root):
    doc = json.loads((root / "coastlines/garabogazkol/garabogazkol-osm.geojson").read_text(encoding="utf-8"))
    feats = {f["id"]: f for f in doc["features"]}
    assert set(feats) == {"lagoon-overview", "lagoon-banks", "caspian-coast"}
    for f in feats.values():
        g = shapely.from_geojson(json.dumps(f["geometry"]))
        assert g.is_valid and not g.is_empty
        assert f["properties"]["license"] == "ODbL-1.0"
        assert "openstreetmap.org" in json.dumps(f["properties"])
