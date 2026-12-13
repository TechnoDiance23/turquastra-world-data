# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage 5: write the conflated regions as GeoJSON (EPSG:4326) keyed by Natural Earth adm1_code.

Usage: python -m coast.write_geojson <run_dir> <ne_admin1.geojson> <out.geojson[.gz]>

Parts and holes smaller than SPECK grid units² (about 1.5 km² at the equator) are dropped, except a region's largest
part. The output carries the ODbL attribution in every feature and is a Derivative Database of OpenStreetMap.
"""
import gzip
import json
import sys

import numpy as np
import shapely

from twd.gridpath import to_lonlat

from .common import GRID

SPECK = 4.0
ATTRIBUTION = ("© OpenStreetMap contributors (ODbL 1.0); geoBoundaries gbOpen (per-file licences, see "
               "provenance/geoboundaries-gbopen-files.json); Made with Natural Earth")


def despeck(g):
    parts = sorted(shapely.get_parts(g), key=lambda p: -p.area)
    keep, dropped = [], 0
    for i, p in enumerate(parts):
        if p.is_empty:
            continue
        if i > 0 and p.area < SPECK:
            dropped += 1
            continue
        holes = [h for h in p.interiors if shapely.Polygon(h).area >= SPECK]
        dropped += len(p.interiors) - len(holes)
        keep.append(shapely.Polygon(p.exterior, holes))
    return (shapely.MultiPolygon(keep) if keep else g), dropped


def main(argv=None):
    run, ne_path, out = (argv or sys.argv[1:])[:3]
    info = json.load(open(run + "/conflate.json", encoding="utf-8"))
    ne = {f["properties"]["adm1_code"]: f["properties"] for f in json.load(open(ne_path, encoding="utf-8"))["features"]}
    F = shapely.from_wkb(np.load(run + "/final.npy", allow_pickle=True))
    feats, dropped = [], 0
    for k, g in zip(info["keys"], F):
        g, d = despeck(g)
        dropped += d
        g = shapely.orient_polygons(shapely.set_precision(to_lonlat(g, GRID), 1e-5, mode="pointwise"), exterior_cw=False)
        p = ne[k]
        feats.append({"type": "Feature", "id": k, "properties": {
            "adm1_code": k, "adm0_a3": p.get("adm0_a3"), "name": p.get("name"), "attribution": ATTRIBUTION},
            "geometry": json.loads(shapely.to_geojson(g))})
    text = json.dumps({"type": "FeatureCollection", "name": "admin1-osm-coastline", "features": feats},
                      ensure_ascii=False, separators=(",", ":")) + "\n"
    if out.endswith(".gz"):
        with gzip.GzipFile(out, "wb", mtime=0) as fh:
            fh.write(text.encode("utf-8"))
    else:
        open(out, "w", encoding="utf-8").write(text)
    print(json.dumps({"regions": len(feats), "specks_dropped": dropped}))


if __name__ == "__main__":
    main()
