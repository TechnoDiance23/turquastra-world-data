# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Convert a legacy grid-path geometry file ({width, top, height, shapes: [[id, path, ...labels], ...]}) to GeoJSON.

Shape ids are replaced by public identifiers through a two-column CSV mapping (legacy_id,adm1_code); shapes without
a mapping are refused, so no internal identifier can leak into a published file. Only geometry is carried over
(label points and any other per-shape values are dropped). Output is RFC 7946 GeoJSON in EPSG:4326, optionally
gzip-compressed (by file name), with a QA summary written next to it.

Usage: python -m twd.convert_gridpaths <input.json> <mapping.csv> <output.geojson[.gz]> --name <collection name>
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path

import shapely

from .gridpath import decode, to_lonlat, to_multipolygon
from .projection import GridSpec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("mapping", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--name", required=True)
    ap.add_argument("--precision", type=float, default=1e-5, help="output coordinate grid in degrees")
    ap.add_argument("--property", action="append", default=[], metavar="KEY=VALUE",
                    help="constant property added to every feature (e.g. attribution)")
    a = ap.parse_args(argv)
    doc = json.loads(a.input.read_text(encoding="utf-8"))
    grid = GridSpec(doc["width"], doc["top"], doc["height"])
    with open(a.mapping, newline="", encoding="utf-8") as fh:
        mapping = {r["legacy_id"]: r["adm1_code"] for r in csv.DictReader(fh)}
    extra = dict(kv.split("=", 1) for kv in a.property)
    features, invalid, empty = [], [], []
    for shape in doc["shapes"]:
        legacy_id, path = shape[0], shape[1]
        if legacy_id not in mapping:
            raise SystemExit("shape without a public identifier in the mapping; refusing to publish internal ids")
        code = mapping[legacy_id]
        g = to_lonlat(to_multipolygon(decode(path)), grid)
        g = shapely.set_precision(g, a.precision, mode="pointwise")
        if g.is_empty:
            empty.append(code)
        elif not g.is_valid:
            invalid.append(code)
            g = shapely.make_valid(g)
        g = shapely.orient_polygons(g, exterior_cw=False)
        features.append({"type": "Feature", "id": code, "properties": {"adm1_code": code, **extra},
                         "geometry": json.loads(shapely.to_geojson(g))})
    features.sort(key=lambda f: f["id"])
    text = json.dumps({"type": "FeatureCollection", "name": a.name, "features": features},
                      ensure_ascii=False, separators=(",", ":")) + "\n"
    a.output.parent.mkdir(parents=True, exist_ok=True)
    if a.output.suffix == ".gz":
        with gzip.GzipFile(a.output, "wb", mtime=0) as fh:
            fh.write(text.encode("utf-8"))
    else:
        a.output.write_text(text, encoding="utf-8")
    qa = {"features": len(features), "invalid_after_rounding_repaired": invalid, "empty": empty,
          "uncompressed_bytes": len(text.encode("utf-8"))}
    Path(str(a.output) + ".qa.json").write_text(json.dumps(qa, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in qa.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
