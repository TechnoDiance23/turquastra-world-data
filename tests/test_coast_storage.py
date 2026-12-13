# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""The coast pipeline's intermediate files hold WKB bytes and plain arrays only, so they load without pickling."""
import ast
from pathlib import Path

import numpy as np
import pytest
import shapely
from coast.common import load_arrays, load_geoms, save_geoms

COAST = Path(__file__).resolve().parents[1] / "scripts" / "coast"


def test_round_trip_is_exact_and_pickle_free(tmp_path):
    # Coordinates whose WKB ends in zero bytes would be cut by a fixed-width bytes array; offsets keep them intact.
    geoms = [
        shapely.box(0, 0, 10, 10),
        shapely.MultiPolygon(),
        shapely.Polygon([(0, 0), (4, 0), (4, 4), (0, 4)], [[(1, 1), (2, 1), (2, 2), (1, 2)]]),
    ]
    path = tmp_path / "x.npz"
    save_geoms(str(path), geoms, iso=np.array(["TUR", "GRC", "CYP"]), cut=np.int64(2))
    back = load_geoms(str(path))
    assert len(back) == 3
    assert all(shapely.to_wkb(a) == shapely.to_wkb(b) for a, b in zip(geoms, back))
    arrays = load_arrays(str(path))
    assert arrays["iso"].tolist() == ["TUR", "GRC", "CYP"] and int(arrays["cut"]) == 2
    with np.load(path, allow_pickle=False) as z:
        assert all(z[k].dtype != object for k in z.files)


def test_named_geometry_sets(tmp_path):
    path = tmp_path / "stage.npz"
    save_geoms(str(path), core_geoms=[shapely.box(0, 0, 1, 1)], left_geoms=[], sea=np.array([0.5]))
    assert len(load_geoms(str(path), "core")) == 1
    assert len(load_geoms(str(path), "left")) == 0
    assert load_arrays(str(path))["sea"].tolist() == [0.5]


def test_object_arrays_are_refused(tmp_path):
    with pytest.raises(TypeError):
        save_geoms(str(tmp_path / "bad.npz"), [], meta=np.array([{"a": 1}], dtype=object))


def test_no_module_enables_pickle():
    for f in COAST.glob("*.py"):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.keyword) and node.arg == "allow_pickle":
                assert isinstance(node.value, ast.Constant) and node.value.value is False, f"{f.name} enables pickle"

