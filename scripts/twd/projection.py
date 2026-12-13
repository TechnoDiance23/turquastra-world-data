# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""The cropped spherical-Mercator grid used by every raster and grid-path product.

x runs from 0 at 180°W to `width` at 180°E; y is the spherical-Mercator ordinate scaled so that the full square
(±85.0511°) spans `width` units, then shifted by `top` so that y = 0 is the northern crop edge. Latitudes are
clamped to [lat_min, lat_max] before projecting, exactly as the legacy builders did. The sphere is the Web Mercator
sphere (EPSG:3857 semantics), so a grid unit is a fixed fraction of an EPSG:3857 metre: see GridSpec.to_epsg3857.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np

EPSG3857_HALF = 20037508.342789244  # metres from the antimeridian to 0° on the Web Mercator sphere


@dataclass(frozen=True)
class GridSpec:
    width: float          # grid units for 360° of longitude
    top: float            # Mercator ordinate (grid units, from the top of the full square) of the crop's top edge
    height: float         # grid units from the crop's top edge to its bottom edge
    lat_min: float = -80.0
    lat_max: float = 84.0

    @classmethod
    def load(cls, path: str | Path, level: str = "detail") -> "GridSpec":
        spec = json.loads(Path(path).read_text(encoding="utf-8"))
        lv = spec["levels"][level]
        return cls(lv["width"], lv["top"], lv["height"], spec["clamp"]["lat_min"], spec["clamp"]["lat_max"])

    def scaled(self, factor: float) -> "GridSpec":
        return GridSpec(self.width * factor, self.top * factor, self.height * factor, self.lat_min, self.lat_max)

    # --- forward -----------------------------------------------------------------------------------------------
    def project(self, lon, lat):
        """lon/lat degrees (scalars or arrays) -> grid x, y (floats, no rounding)."""
        lon = np.asarray(lon, dtype=float)
        lat = np.clip(np.asarray(lat, dtype=float), self.lat_min, self.lat_max)
        x = (lon + 180.0) / 360.0 * self.width
        y = (1.0 - np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) / np.pi) / 2.0 * self.width - self.top
        return x, y

    # --- inverse -----------------------------------------------------------------------------------------------
    def unproject(self, x, y):
        """grid x, y -> lon/lat degrees."""
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        lon = x / self.width * 360.0 - 180.0
        lat = np.degrees(np.arctan(np.sinh(np.pi * (1.0 - 2.0 * (y + self.top) / self.width))))
        return lon, lat

    def latitude_of_row(self, y: float) -> float:
        return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + self.top) / self.width))))

    @property
    def north(self) -> float:
        return self.latitude_of_row(0.0)

    @property
    def south(self) -> float:
        return self.latitude_of_row(self.height)

    def to_epsg3857(self, x, y):
        """grid x, y -> EPSG:3857 metres (for GIS tools)."""
        scale = 2 * EPSG3857_HALF / self.width
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        return x * scale - EPSG3857_HALF, EPSG3857_HALF - (y + self.top) * scale

    def raster_bounds_3857(self) -> tuple[float, float, float, float]:
        """(minx, miny, maxx, maxy) of the full crop in EPSG:3857 metres, for georeferencing overview/tiles."""
        x0, y0 = self.to_epsg3857(0.0, 0.0)
        x1, y1 = self.to_epsg3857(self.width, self.height)
        return float(x0), float(y1), float(x1), float(y0)
