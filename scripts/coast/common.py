# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Shared helpers: the detail grid (geometry/grid-mercator-v1.json, level "detail") and polygon utilities."""
from __future__ import annotations

import numpy as np
import shapely
from shapely.geometry import box

from twd.paths import config, resolve
from twd.projection import GridSpec

GRID = GridSpec.load(resolve(config()["grid"]["spec"]), "detail")
W = GRID.width
TOP = GRID.top
# Inputs are clipped to the grid's latitude band before projecting: the latitude clamp would otherwise fold
# everything south of 80°S (Antarctica) onto one line.
CLIP = box(-180, GRID.lat_min, 180, GRID.lat_max)
GR = dict(grid_size=1.0)  # overlay precision: one grid unit (~611 m at the equator)


def project(g):
    """lon/lat geometry -> detail-grid geometry, unrounded (grid snapping happens later)."""
    def f(c):
        x, y = GRID.project(c[:, 0], c[:, 1])
        return np.column_stack([x, y])
    return shapely.transform(g, f)


def unproject_pt(x, y):
    return GRID.unproject(x, y)


def poly(g):
    """Polygonal part only: overlays can leave stray lines or points where shapes touch."""
    parts = shapely.get_parts(g)
    parts = parts[shapely.get_type_id(parts) == 3]
    return shapely.multipolygons(parts) if len(parts) else shapely.MultiPolygon()
