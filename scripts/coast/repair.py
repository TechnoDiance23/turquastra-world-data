# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage 3b: remove grid-snapping crumbs over the sea and sub-cell overlaps between neighbours; every repair recorded.

An overlap stays with the earlier region (adm1_code order) and is removed from the later one, so no gap appears.
Usage: python -m coast.repair <run_dir> <land.npy>
"""
import json
import shutil
import sys

import numpy as np
import shapely
from shapely.strtree import STRtree

from twd.paths import config

from .common import GR, TOP, W, poly
from .lagoon import open_garabogazkol


def main(argv=None):
    run, land_path = (argv or sys.argv[1:])[:2]
    info = json.load(open(run + "/conflate.json", encoding="utf-8"))
    keys = info["keys"]
    shutil.copy(run + "/final.npy", run + "/final-before-repair.npy")
    F = shapely.from_wkb(np.load(run + "/final.npy", allow_pickle=True))
    L = shapely.from_wkb(np.load(land_path, allow_pickle=True))
    lt = STRtree(L)
    fixed, clipped = [], []
    fb = set(info["fallback"])
    # Repeated until nothing is left over the sea: each pass removes what lies outside the land pieces touched.
    for _ in range(4):
        n = 0
        for i, g in enumerate(F):
            if keys[i] in fb:
                continue
            near = lt.query(g, predicate="intersects")
            sea = poly(shapely.difference(g, shapely.union_all(L[near], **GR), **GR)) if len(near) else shapely.MultiPolygon()
            if shapely.area(sea) > 0:
                F[i] = poly(shapely.difference(g, sea, **GR))
                clipped.append([keys[i], float(shapely.area(sea))])
                n += 1
        print("sea pass", n, flush=True)
        if n == 0:
            break
    for _ in range(3):
        t = STRtree(F)
        a, b = t.query(F, predicate="intersects")
        n = 0
        for i, j in zip(a, b):
            if i < j and shapely.area(shapely.intersection(F[i], F[j], **GR)) > 0:
                before = float(shapely.area(F[j]))
                F[j] = poly(shapely.difference(F[j], F[i], **GR))
                fixed.append([keys[i], keys[j], before - float(shapely.area(F[j]))])
                n += 1
        invalid = [k for k, g in zip(keys, F) if not shapely.is_valid(g)]
        for i, g in enumerate(F):
            if not shapely.is_valid(g):
                F[i] = poly(shapely.make_valid(g))
        print("pass", n, "invalid repaired", len(invalid))
        if n == 0:
            break
    lagoon_region = config()["coast"]["lagoon_region"]
    if lagoon_region in keys:
        k = keys.index(lagoon_region)
        F[k] = poly(open_garabogazkol(F[k], W, TOP))
    np.save(run + "/final.npy", shapely.to_wkb(F), allow_pickle=True)
    info["overlap_repairs"] = fixed
    info["sea_crumbs_clipped"] = clipped
    json.dump(info, open(run + "/conflate.json", "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
