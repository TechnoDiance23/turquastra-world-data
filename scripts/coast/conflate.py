# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage 3: region = Natural Earth admin-1 region ∩ OSM land mask; land no region covers is assigned only by a
single shared border or by geoBoundaries gbOpen membership; everything ambiguous goes to a manual-review list.

Usage: python -m coast.conflate <ne_admin1.geojson> <land.npy> <gb.npy> <run_dir>
Writes <run_dir>/final.npy (WKB per region, in adm1_code order) and <run_dir>/conflate.json (statistics, overlaps,
review list). Region order is the Natural Earth adm1_code sort order; it decides which region keeps a contested
sliver, so it is part of the method and must not change between runs.
"""
import collections
import json
import os
import sys

import numpy as np
import shapely
from shapely.strtree import STRtree

from .common import CLIP, GR, poly, project


def main(argv=None):
    ne_path, land_path, gb_path, out_dir = (argv or sys.argv[1:])[:4]
    feats = sorted(json.load(open(ne_path, encoding="utf-8"))["features"], key=lambda f: f["properties"]["adm1_code"])
    keys = [f["properties"]["adm1_code"] for f in feats]
    country = [f["properties"]["adm0_a3"] for f in feats]
    src = shapely.make_valid(shapely.from_geojson([json.dumps(f["geometry"]) for f in feats]))
    P = shapely.set_precision(shapely.make_valid(project(shapely.intersection(src, CLIP))), 1.0)
    P = np.array([poly(p) for p in P])
    # Natural Earth partition overlaps are resolved deterministically (the earlier region keeps them) and reported.
    ptree = STRtree(P)
    ne_overlaps = []
    a, b = ptree.query(P, predicate="intersects")
    for i, j in zip(a, b):
        if i < j:
            o = shapely.intersection(P[i], P[j], **GR)
            if shapely.area(o) > 0:
                ne_overlaps.append([keys[i], keys[j], float(shapely.area(o))])
                P[j] = poly(shapely.difference(P[j], P[i], **GR))
    print("ne overlaps", len(ne_overlaps), flush=True)
    L = shapely.from_wkb(np.load(land_path, allow_pickle=True))
    ltree = STRtree(L)
    cache = out_dir + "/stage.npy"
    if os.path.exists(cache):
        cw, lw, meta_c = np.load(cache, allow_pickle=True)
        core = shapely.from_wkb(cw)
        left = shapely.from_wkb(lw)
        cut, sea = meta_c
    else:
        core, cut, sea = [], 0, []
        for p in P:
            near = ltree.query(p, predicate="intersects")
            land = shapely.union_all(L[near], **GR) if len(near) else shapely.Polygon()
            c = poly(shapely.intersection(p, land, **GR))
            if shapely.area(c) < shapely.area(p):
                cut += 1
            sea.append(float(shapely.area(p) - shapely.area(c)))
            core.append(c)
        core = np.array(core)
        print("core", cut, flush=True)
        # Uncovered land: land pieces minus every original region.
        left = []
        for piece in L:
            near = ptree.query(piece, predicate="intersects")
            r = shapely.difference(piece, shapely.union_all(P[near], **GR), **GR) if len(near) else piece
            if not shapely.is_empty(r) and shapely.area(r) > 0:
                left.append(r)
        left = shapely.get_parts(shapely.union_all(left, **GR))
        left = left[shapely.get_type_id(left) == 3]
        print("uncovered components", len(left), flush=True)
        os.makedirs(out_dir, exist_ok=True)
        np.save(cache, np.array([shapely.to_wkb(core), shapely.to_wkb(left), (cut, sea)], dtype=object), allow_pickle=True)

    gw, giso, gname = np.load(gb_path, allow_pickle=True)
    G = shapely.from_wkb(gw)
    gtree = STRtree(G)
    mcache = {}

    def membership(u):
        """gbOpen unit -> the one region holding at least 70% of the unit's area inside the partition, else None."""
        if u in mcache:
            return mcache[u]
        js = ptree.query(G[u], predicate="intersects")
        ar = [(float(shapely.area(shapely.intersection(G[u], P[j], **GR))), int(j)) for j in js]
        tot = sum(x for x, _ in ar)
        best = max(ar) if ar else (0, None)
        mcache[u] = best[1] if tot > 0 and best[0] >= 0.7 * tot else None
        return mcache[u]

    def shared(c, j):
        return float(shapely.length(shapely.intersection(shapely.boundary(c), shapely.boundary(P[j]), **GR)))

    def gb_regions(c):
        """Area of c per region according to gbOpen; key None = a gbOpen unit with no clear region."""
        out = collections.Counter()
        for u in gtree.query(c, predicate="intersects"):
            x = float(shapely.area(shapely.intersection(c, G[u], **GR)))
            if x > 0:
                out[membership(int(u))] += x
        return out

    add = collections.defaultdict(list)
    review = []
    stats = collections.Counter()

    def rv(c, reason, cand):
        x, y = shapely.get_coordinates(shapely.point_on_surface(c))[0]
        review.append({"reason": reason, "area": float(shapely.area(c)), "point": [float(x), float(y)],
                       "candidates": [keys[j] for j in cand]})
        stats["review_" + reason] += 1

    for n, c in enumerate(left):
        js = [int(j) for j in ptree.query(c, predicate="intersects")]
        T = [j for j in js if shared(c, j) > 0]
        if len(T) == 1:
            g = gb_regions(c)
            other = {country[j] for j in g if j is not None} - {country[T[0]]}
            if other and sum(x for j, x in g.items() if j is not None and country[j] != country[T[0]]) > 0.5 * shapely.area(c):
                rv(c, "gbopen_country_conflict", T + [j for j in g if j is not None])
                continue
            add[T[0]].append(c)
            stats["shared_border_single"] += 1
            continue
        if not T:
            g = gb_regions(c)
            cov = sum(g.values())
            known = {j: x for j, x in g.items() if j is not None}
            if known and cov >= 0.5 * shapely.area(c):
                j, x = max(known.items(), key=lambda t: t[1])
                if x >= 0.9 * cov:
                    add[j].append(c)
                    stats["island_gbopen"] += 1
                    continue
            rv(c, "island_no_clear_membership", list(known))
            continue
        # Several bordering regions: split by gbOpen units whose region is one of them.
        rest, done = c, False
        for u in gtree.query(c, predicate="intersects"):
            j = membership(int(u))
            if j in T:
                part = poly(shapely.intersection(rest, G[u], **GR))
                if shapely.area(part) > 0:
                    add[j].append(part)
                    rest = poly(shapely.difference(rest, part, **GR))
                    done = True
                    stats["gbopen_geometry_used"] += 1
        stats["split_gbopen"] += done
        for r in shapely.get_parts(rest):
            if shapely.get_type_id(r) != 3 or shapely.area(r) <= 0:
                continue
            T2 = [j for j in T if shared(r, j) > 0]
            if len(T2) == 1:
                add[T2[0]].append(r)
                stats["remainder_single_border"] += 1
            else:
                rv(r, "ambiguous_multi_border", T)
        if n % 2000 == 0:
            print(n, flush=True)

    final, fallback = [], []
    for i in range(len(P)):
        g = shapely.union_all([core[i]] + add[i], **GR)
        parts = shapely.get_parts(g)
        parts = parts[shapely.get_type_id(parts) == 3]
        if len(parts) == 0:
            fallback.append(keys[i])
            g = P[i]
        else:
            g = shapely.multipolygons(parts)
        final.append(g)
    os.makedirs(out_dir, exist_ok=True)
    np.save(out_dir + "/final.npy", shapely.to_wkb(final), allow_pickle=True)
    json.dump({"keys": keys, "country": country, "ne_overlaps": ne_overlaps, "coast_cut": cut, "sea_removed": sea,
               "stats": stats, "fallback": fallback, "review": review},
              open(out_dir + "/conflate.json", "w", encoding="utf-8"))
    print("done", dict(stats), "fallback", len(fallback))


if __name__ == "__main__":
    main()
