# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Codec for the compact grid-path polygon encoding used by the legacy map files.

A shape is a string of rings: `M<x> <y>l<dx> <dy> <dx> <dy> ...z`, absolute first vertex then relative steps, each
ring closed by `z`; coordinates are grid units (see geometry/grid-mercator-v1.json) and may be fractional.
This module decodes such strings into rings, rebuilds polygons (exterior/hole nesting by containment) and converts
them to lon/lat GeoJSON; it also encodes rings back, so that round trips can be tested.
"""
from __future__ import annotations

import re

import numpy as np
import shapely
from shapely.strtree import STRtree

from .projection import GridSpec

TOKEN = re.compile(r"[Mlz]|-?\d+(?:\.\d+)?")


def decode(path: str) -> list[np.ndarray]:
    """Return the rings of a grid path as closed (n, 2) float arrays."""
    rings: list[np.ndarray] = []
    pts: list[tuple[float, float]] = []
    mode = None
    tokens = TOKEN.findall(path)
    i = 0
    x = y = 0.0
    while i < len(tokens):
        t = tokens[i]
        if t in ("M", "l"):
            mode = t
            i += 1
            continue
        if t == "z":
            if pts:
                pts.append(pts[0])
                rings.append(np.asarray(pts, dtype=float))
            pts = []
            i += 1
            continue
        if i + 1 >= len(tokens):
            raise ValueError("dangling coordinate in grid path")
        a, b = float(tokens[i]), float(tokens[i + 1])
        i += 2
        if mode == "M":
            x, y = a, b
            pts = [(x, y)]
            mode = "l"
        elif mode == "l":
            x, y = x + a, y + b
            pts.append((x, y))
        else:
            raise ValueError("coordinate before M in grid path")
    if pts:
        raise ValueError("unterminated ring (missing z) in grid path")
    return rings


def _number(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.4f}".rstrip("0").rstrip(".")


def encode(rings: list[np.ndarray]) -> str:
    """Encode closed rings (first vertex repeated at the end) as a grid path."""
    out = []
    for ring in rings:
        r = np.asarray(ring, dtype=float)
        if len(r) > 1 and (r[0] == r[-1]).all():
            r = r[:-1]
        d = np.diff(r, axis=0)
        out.append(f"M{_number(r[0][0])} {_number(r[0][1])}l" + " ".join(f"{_number(a)} {_number(b)}" for a, b in d) + "z")
    return "".join(out)


def to_multipolygon(rings: list[np.ndarray]) -> shapely.MultiPolygon:
    """Nest rings into polygons: a ring inside another ring of the same shape is a hole of the smallest such ring.

    Nesting by containment (not by orientation) keeps legacy files that never normalised orientation decodable.
    Rings nested at even depth are exteriors, odd depth holes (an island in a lake becomes its own polygon).
    Containment is tested with a representative interior point of each ring against an STRtree of all rings.
    """
    rings = [r for r in rings if len(r) >= 4]
    if not rings:
        return shapely.MultiPolygon()
    simple = np.array([shapely.Polygon(r) for r in rings])
    areas = np.abs(shapely.area(simple))
    valid = shapely.is_valid(simple)
    reps = np.array([shapely.point_on_surface(p) if v else shapely.Point(r[0]) for p, v, r in zip(simple, valid, rings)])
    parent: dict[int, int] = {}
    if len(rings) > 1:
        tree = STRtree(simple)
        pt_idx, poly_idx = tree.query(reps, predicate="within")
        best: dict[int, tuple[float, int]] = {}
        for i, j in zip(pt_idx, poly_idx):
            if i == j or not valid[j] or areas[j] <= areas[i]:
                continue
            if i not in best or areas[j] < best[i][0]:
                best[i] = (areas[j], int(j))
        parent = {i: j for i, (_, j) in best.items()}

    depth_cache: dict[int, int] = {}

    def depth(i: int) -> int:
        if i not in depth_cache:
            d, k = 0, i
            while k in parent:
                k = parent[k]
                d += 1
            depth_cache[i] = d
        return depth_cache[i]

    exteriors = {i: [] for i in range(len(rings)) if depth(i) % 2 == 0}
    for i, p in parent.items():
        if depth(i) % 2 == 1:
            exteriors[p].append(rings[i])
    parts = []
    for i, holes in exteriors.items():
        poly = shapely.Polygon(rings[i], holes)
        if not poly.is_valid:
            poly = shapely.make_valid(poly)
        parts.extend(g for g in shapely.get_parts(poly) if g.geom_type == "Polygon" and not g.is_empty)
    return shapely.MultiPolygon(parts)


def to_lonlat(geom, grid: GridSpec):
    """Transform a grid-unit geometry to lon/lat degrees."""
    def f(c):
        lon, lat = grid.unproject(c[:, 0], c[:, 1])
        return np.column_stack([lon, lat])
    return shapely.transform(geom, f)


def from_lonlat(geom, grid: GridSpec):
    def f(c):
        x, y = grid.project(c[:, 0], c[:, 1])
        return np.column_stack([x, y])
    return shapely.transform(geom, f)
