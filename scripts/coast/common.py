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


def pack_wkb(geoms) -> dict[str, np.ndarray]:
    """Geometries -> plain arrays (concatenated WKB bytes + offsets) that np.savez stores without pickling."""
    blobs = shapely.to_wkb(np.asarray(geoms, dtype=object))
    offsets = np.zeros(len(blobs) + 1, dtype=np.int64)
    np.cumsum([len(b) for b in blobs], out=offsets[1:])
    return {"wkb": np.frombuffer(b"".join(blobs), dtype=np.uint8), "offsets": offsets}


def unpack_wkb(data: np.ndarray, offsets: np.ndarray) -> np.ndarray:
    """Inverse of pack_wkb: an object array of shapely geometries."""
    raw = data.tobytes()
    blobs = np.array([raw[offsets[i]:offsets[i + 1]] for i in range(len(offsets) - 1)], dtype=object)
    return shapely.from_wkb(blobs)


def save_geoms(path: str, geoms=None, **arrays) -> None:
    """Write geometries (as WKB bytes) and plain numeric/string arrays to an .npz archive. Nothing is pickled.

    Further geometry sets can be passed as keyword arguments named ``<name>_geoms``.
    """
    out = {}
    sets = {"": geoms} if geoms is not None else {}
    sets.update({k[: -len("_geoms")] + "_": v for k, v in arrays.items() if k.endswith("_geoms")})
    for prefix, g in sets.items():
        packed = pack_wkb(g)
        out[prefix + "wkb"] = packed["wkb"]
        out[prefix + "offsets"] = packed["offsets"]
    for k, v in arrays.items():
        if not k.endswith("_geoms"):
            out[k] = np.asarray(v)
            if out[k].dtype == object:
                raise TypeError(f"{k}: object arrays would need pickling")
    with open(path, "wb") as f:
        np.savez(f, **out)


def load_geoms(path: str, name: str = "") -> np.ndarray:
    """Read one geometry set written by save_geoms (``name`` as passed without ``_geoms``), never unpickling."""
    prefix = name + "_" if name else ""
    with np.load(path, allow_pickle=False) as z:
        return unpack_wkb(z[prefix + "wkb"], z[prefix + "offsets"])


def load_arrays(path: str) -> dict[str, np.ndarray]:
    """All plain arrays of a save_geoms archive, loaded with allow_pickle=False."""
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def poly(g):
    """Polygonal part only: overlays can leave stray lines or points where shapes touch."""
    parts = shapely.get_parts(g)
    parts = parts[shapely.get_type_id(parts) == 3]
    return shapely.multipolygons(parts) if len(parts) else shapely.MultiPolygon()
