# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
import json

import numpy as np
import pytest
import shapely

from twd import gridpath, terrarium
from twd.projection import GridSpec


@pytest.fixture(scope="module")
def grid(root):
    return GridSpec.load(root / "geometry/grid-mercator-v1.json", "detail")


def test_grid_spec_consistency(root, grid):
    spec = json.loads((root / "geometry/grid-mercator-v1.json").read_text())
    ov = GridSpec.load(root / "geometry/grid-mercator-v1.json", "overview")
    assert grid == ov.scaled(8)
    assert grid.north == pytest.approx(spec["levels"]["detail"]["north_lat"], abs=1e-9)
    assert grid.south == pytest.approx(spec["levels"]["detail"]["south_lat"], abs=1e-9)
    b = spec["epsg3857_bounds"]
    assert grid.raster_bounds_3857() == pytest.approx((b["minx"], b["miny"], b["maxx"], b["maxy"]))


def test_projection_roundtrip(grid):
    rng = np.random.default_rng(1)
    lon = rng.uniform(-180, 180, 1000)
    lat = rng.uniform(-79.9, 83.6, 1000)
    x, y = grid.project(lon, lat)
    lon2, lat2 = grid.unproject(x, y)
    assert np.allclose(lon, lon2, atol=1e-9) and np.allclose(lat, lat2, atol=1e-9)


def test_projection_matches_pyproj_web_mercator(grid):
    pyproj = pytest.importorskip("pyproj")
    t = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
    lon, lat = np.array([-120.5, 0.0, 29.0, 151.2]), np.array([45.0, 0.0, 41.0, -33.9])
    mx, my = t.transform(lon, lat)
    gx, gy = grid.project(lon, lat)
    ex, ey = grid.to_epsg3857(gx, gy)
    assert np.allclose(mx, ex, atol=1e-3) and np.allclose(my, ey, atol=1e-3)


def test_latitude_clamp(grid):
    _, y_pole = grid.project(0, 89.9)
    _, y_clamp = grid.project(0, grid.lat_max)
    assert y_pole == y_clamp


def test_gridpath_roundtrip_with_hole_and_island():
    outer = np.array([[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]], float)
    hole = np.array([[2, 2], [2, 8], [8, 8], [8, 2], [2, 2]], float)
    island = np.array([[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]], float)
    path = gridpath.encode([outer, hole, island])
    assert path.startswith("M0 0l") and path.count("z") == 3
    rings = gridpath.decode(path)
    assert [r.tolist() for r in rings] == [outer.tolist(), hole.tolist(), island.tolist()]
    mp = gridpath.to_multipolygon(rings)
    assert mp.is_valid and len(mp.geoms) == 2 and mp.area == pytest.approx(100 - 36 + 4)


def test_gridpath_fractional_and_errors():
    rings = gridpath.decode("M1.5 2l0.0625 0 0 1 -0.0625 -1z")
    assert rings[0][1].tolist() == [1.5625, 2.0]
    with pytest.raises(ValueError):
        gridpath.decode("M0 0l1 0 0 1")
    with pytest.raises(ValueError):
        gridpath.decode("0 0l1 1z")


def test_gridpath_lonlat_roundtrip(grid):
    g = shapely.Polygon([(28.9, 41.0), (29.1, 41.0), (29.1, 41.2), (28.9, 41.2)])
    back = gridpath.to_lonlat(gridpath.from_lonlat(g, grid), grid)
    assert shapely.equals_exact(g, back, tolerance=1e-9)


def test_terrarium_decode_known_values():
    px = np.array([[[128, 0, 0], [0, 0, 0], [134, 160, 128]]], dtype=np.uint8)
    assert terrarium.decode(px).tolist() == [[0.0, -32768.0, 1696.5]]


def test_terrarium_encode_decode_roundtrip():
    m = np.array([-10994.0, -0.5, 0.0, 8848.86, 123.00390625])
    assert np.allclose(terrarium.decode(terrarium.encode(m)), m, atol=1 / 256)


def test_tile_math():
    assert terrarium.lonlat_to_tile(0, 0, 1) == (1, 1)
    assert terrarium.lonlat_to_tile(-180, 85, 3) == (0, 0)
    assert terrarium.lonlat_to_tile(179.999, -85, 3) == (7, 7)
    tiles = terrarium.tiles_for_bbox(-1, -1, 1, 1, 4)
    assert {(x, y) for _, x, y in tiles} == {(7, 7), (7, 8), (8, 7), (8, 8)}
