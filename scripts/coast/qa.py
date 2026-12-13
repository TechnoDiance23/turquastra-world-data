# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage 4: topology QA of the conflated regions, plus optional external checks.

Usage: python -m coast.qa <run_dir> <land.npy> [--gshhg <GSHHS_f_L1.shp>] [--worldcover <dir of 3°x3° tiles>]

GSHHG (LGPL-3.0-or-later) and ESA WorldCover (CC BY 4.0) are QA references only: they are read to measure agreement
at the check sites in places.py and never enter any output geometry or any distributed file.
Writes <run_dir>/qa.json.
"""
import argparse
import collections
import json

import numpy as np
import shapely
from shapely.strtree import STRtree

from .common import GR, poly, project
from .places import PLACES


def topology(F, keys, L):
    q = {}
    reasons = [shapely.is_valid_reason(g) for g in F]
    q["regions"] = len(F)
    q["invalid_geometry"] = sum(r != "Valid Geometry" for r in reasons)
    q["self_intersection"] = sum("Self-intersection" in r for r in reasons)
    q["empty_geometry"] = int(shapely.is_empty(F).sum())
    ftree = STRtree(F)
    a, b = ftree.query(F, predicate="intersects")
    ov = []
    for i, j in zip(a, b):
        if i < j:
            x = float(shapely.area(shapely.intersection(F[i], F[j], **GR)))
            if x > 0:
                ov.append([keys[i], keys[j], x])
    q["overlap_pairs"] = len(ov)
    q["overlap_area"] = sum(x[2] for x in ov)
    ltree = STRtree(L)
    sea, sea_area, on_land = [], 0.0, 0.0
    for i, g in enumerate(F):
        near = ltree.query(g, predicate="intersects")
        s = shapely.difference(g, shapely.union_all(L[near], **GR), **GR) if len(near) else g
        x = float(shapely.area(s))
        on_land += float(shapely.area(g)) - x
        if x > 0:
            sea.append([keys[i], x])
            sea_area += x
    a_, b_ = ltree.query(L, predicate="intersects")
    m = a_ < b_
    land_overlap = float(shapely.area(shapely.intersection(L[a_[m]], L[b_[m]], **GR)).sum())
    land_total = float(sum(shapely.area(L))) - land_overlap
    q.update(land_mask_area=land_total, land_piece_overlap_area=land_overlap, regions_with_sea_area=len(sea),
             sea_area=sea_area, land_not_in_any_region_area=land_total - on_land,
             union_vs_land_ratio=(on_land + sea_area) / land_total)
    return q, ftree, ltree


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run")
    ap.add_argument("land")
    ap.add_argument("--gshhg")
    ap.add_argument("--worldcover")
    a = ap.parse_args(argv)
    info = json.load(open(a.run + "/conflate.json", encoding="utf-8"))
    keys, country = info["keys"], info["country"]
    F = shapely.from_wkb(np.load(a.run + "/final.npy", allow_pickle=True))
    L = shapely.from_wkb(np.load(a.land, allow_pickle=True))
    q, ftree, ltree = topology(F, keys, L)
    q["manual_review_area"] = sum(r["area"] for r in info["review"])
    q["unexplained_gap_area"] = q["land_not_in_any_region_area"] - q["manual_review_area"]
    q["fallback_regions"] = info["fallback"]
    q["assignment"] = info["stats"]
    q["ne_input_overlaps"] = len(info["ne_overlaps"])
    rev = collections.Counter()
    for r in info["review"]:
        for k in r["candidates"][:1]:
            rev[country[keys.index(k)]] += 1
    q["review_by_country"] = dict(rev.most_common())
    if a.gshhg or a.worldcover:
        q["sites"] = sites(a, F, ftree, L, ltree)
    json.dump(q, open(a.run + "/qa.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps({k: v for k, v in q.items() if k not in ("review_by_country", "sites")}, indent=1))


def sites(a, F, ftree, L, ltree):
    out = {}
    rng = np.random.default_rng(7)
    GS = gstree = None
    if a.gshhg:
        from pyogrio.raw import read
        _, _, gw, _ = read(a.gshhg)
        GS = shapely.from_wkb(gw)
        gstree = STRtree(GS)
    for name, lon, lat, span in PLACES:
        bb = shapely.box(lon - span / 2, lat - span / 2, lon + span / 2, lat + span / 2)
        pb = project(bb)
        osm = poly(shapely.intersection(shapely.union_all(L[ltree.query(pb, predicate="intersects")], **GR), pb, **GR))
        reg = poly(shapely.intersection(shapely.union_all(F[ftree.query(pb, predicate="intersects")], **GR), pb, **GR))
        site = {"regions_vs_osm_symdiff_pct": float(shapely.area(shapely.symmetric_difference(reg, osm, **GR)))
                / max(float(shapely.area(osm)), 1) * 100}
        if GS is not None:
            gs = poly(shapely.set_precision(shapely.make_valid(project(shapely.intersection(
                shapely.union_all(shapely.make_valid(GS[gstree.query(bb, predicate="intersects")])), bb))), 1.0))
            site["osm_vs_gshhg_symdiff_pct"] = float(shapely.area(shapely.symmetric_difference(osm, gs, **GR))) \
                / max(float(shapely.area(osm)), 1) * 100
        if a.worldcover:
            import rasterio
            fl, fo = np.floor(lat / 3) * 3, np.floor(lon / 3) * 3
            t = f"{'N' if fl >= 0 else 'S'}{abs(int(fl)):02d}{'E' if fo >= 0 else 'W'}{abs(int(fo)):03d}"
            with rasterio.open(f"{a.worldcover}/{t}.tif") as r:
                lo = rng.uniform(lon - span / 2, lon + span / 2, 3000)
                la = rng.uniform(lat - span / 2, lat + span / 2, 3000)
                inside = (lo >= r.bounds.left) & (lo < r.bounds.right) & (la > r.bounds.bottom) & (la <= r.bounds.top)
                lo, la = lo[inside], la[inside]
                v = np.array([x[0] for x in r.sample(zip(lo, la))])
            onmap = shapely.intersects(reg, project(shapely.points(lo, la)))
            water = (v == 80) | (v == 0)  # 80 = permanent water, 0 = no data (open ocean)
            site.update(worldcover_samples=int(len(v)),
                        agree_pct=float(((onmap & ~water) | (~onmap & water)).mean() * 100),
                        map_land_but_wc_water_pct=float((onmap & water).mean() * 100),
                        map_sea_but_wc_land_pct=float((~onmap & ~water).mean() * 100))
        out[name] = site
    return out


if __name__ == "__main__":
    main()
