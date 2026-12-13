# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Stage 2: gbOpen units -> projected, repaired, simplified to the grid. Used as administrative-membership evidence.

Usage: python -m coast.gbproj <work_dir with *-adm?.geojson> <out/gb.npz>
"""
import glob
import os
import sys

import numpy as np
import shapely
from pyogrio.raw import read

from .common import CLIP, project, save_geoms


def main(argv=None):
    src, out_path = (argv or sys.argv[1:])[:2]
    out, iso, name = [], [], []
    for f in sorted(glob.glob(src + "/*-adm?.geojson")):
        try:
            meta, _, wkb, fields = read(f)
        except Exception as e:
            print("skip", f, e)
            continue
        g = shapely.make_valid(shapely.from_wkb(wkb))
        g = project(shapely.intersection(g, CLIP))
        g = shapely.make_valid(shapely.simplify(g, 0.3, preserve_topology=True))
        names = list(fields[list(meta["fields"]).index("shapeName")]) if "shapeName" in meta["fields"] else [""] * len(g)
        for geom, n in zip(g, names):
            parts = shapely.get_parts(geom)
            parts = parts[shapely.get_type_id(parts) >= 3]
            if len(parts) == 0:
                continue
            out.append(shapely.multipolygons(parts))
            iso.append(os.path.basename(f)[:3])
            name.append(n)
        print(os.path.basename(f), len(g), flush=True)
    save_geoms(out_path, out, iso=np.array(iso, dtype=str), name=np.array(name, dtype=str))
    print("units", len(out))


if __name__ == "__main__":
    main()
