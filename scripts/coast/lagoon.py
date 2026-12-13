# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Restore the shared OSM shoreline of the Caspian Sea and the Garabogazköl lagoon (Turkmenistan).

At the grid's resolution the strip of land separating the lagoon from the sea collapses; this rebuilds it from the
OSM extract in coastlines/garabogazkol/garabogazkol-osm.geojson (ODbL 1.0) at 1/16 grid-unit precision.
"""
import json
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import Point, box, shape
from shapely.ops import split

from twd.paths import resolve

GARABOGAZKOL_GRID = 1 / 16
EXTRACT = resolve("coastlines/garabogazkol/garabogazkol-osm.geojson")


def open_garabogazkol(land, width, top, extract: Path = EXTRACT):
    with Path(extract).open(encoding="utf-8") as source:
        features = {f["id"] if "id" in f else f["properties"].get("id"): f for f in json.load(source)["features"]}

    def project(coordinates):
        lon, lat = coordinates.T
        x = (lon + 180) / 360 * width
        y = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) * width / 2 - top
        return np.column_stack((x, y))

    coast = features["caspian-coast"]
    west, south, east, north = coast["properties"]["window"]
    corners = project(np.array([[west, north], [east, south]]))
    left, upper, right, lower = np.rint(corners).ravel()
    window = box(left, upper, right, lower)
    shore = shapely.transform(shape(coast["geometry"]), project)
    halves = list(split(window, shore).geoms)
    if len(halves) != 2:
        raise ValueError("Caspian shoreline must cross the coastal window once")
    eastern_edge = Point(right, (upper + lower) / 2)
    eastern_land = next(part for part in halves if part.covers(eastern_edge))
    lagoon = shapely.transform(shape(features["lagoon-banks"]["geometry"]), project)
    # Both water footprints use the same OSM seam, so the real inlet survives rounding.
    coastal_land = shapely.difference(eastern_land, lagoon, grid_size=GARABOGAZKOL_GRID)
    overview = shapely.set_precision(shapely.transform(shape(features["lagoon-overview"]["geometry"]), project), 1.0)
    wide_land = shapely.difference(land, overview, grid_size=1.0)
    outside = shapely.difference(wide_land, window, grid_size=GARABOGAZKOL_GRID)
    return shapely.union(outside, coastal_land, grid_size=GARABOGAZKOL_GRID)
