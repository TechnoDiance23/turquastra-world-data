# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage 1: OSM processed land polygons -> projected, grid-snapped land mask pieces (.npy of WKB).

Usage: python -m coast.land <land-polygons-split-4326.zip|.shp> <out/land.npy>
Requires pyogrio (pip install .[coast]).
"""
import sys

import numpy as np
import shapely
from pyogrio.raw import read

from .common import CLIP, project


def main(argv=None):
    src, out = (argv or sys.argv[1:])[:2]
    _, _, wkb, _ = read(src)
    g = shapely.from_wkb(wkb)
    print("read", len(g), flush=True)
    g = shapely.intersection(g, CLIP)
    g = g[~shapely.is_empty(g)]
    p = project(g)
    # Simplify below the grid (one unit ~ 611 m at the equator): drops redundant vertices, keeps the coast shape.
    p = shapely.simplify(p, 0.3, preserve_topology=True)
    p = shapely.set_precision(p, 1.0)
    p = p[~shapely.is_empty(p) & (shapely.area(p) > 0)]
    print("pieces", len(p), "vertices", int(shapely.get_num_coordinates(p).sum()), flush=True)
    np.save(out, shapely.to_wkb(p), allow_pickle=True)


if __name__ == "__main__":
    main()
