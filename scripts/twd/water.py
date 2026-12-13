# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Inland-water mask raster from Natural Earth 1:10m lakes and rivers, on the cropped Mercator grid.

Output channels (RGB WebP, lossless):
  R  water cover, 0..255 (anti-aliased; 255 inside lakes and on river lines)
  G  relative lake depth proxy, 0 at the shore rising towards the middle of wide lakes (from a blurred lake mask;
     NOT bathymetry)
  B  255 where the water is a river line rather than a lake

Lakes are filled polygons (islands left as land); rivers are lines whose width follows Natural Earth scalerank.
Ported from the legacy build-map-water.py with configurable inputs; the algorithm is unchanged so outputs are
comparable byte-for-byte when Pillow/libwebp versions match.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .paths import config, resolve
from .projection import GridSpec

LAKE_SOURCES = ("natural-earth-lakes-10m", "natural-earth-lakes-europe-10m", "natural-earth-lakes-north-america-10m")
RIVER_SOURCE = "natural-earth-rivers-10m"


def river_width(rank: int) -> float:
    """Output-pixel line width by Natural Earth scalerank (0 = Amazon/Nile, 10 = minor stream)."""
    return 2.4 if rank <= 2 else 1.7 if rank <= 4 else 1.2 if rank <= 6 else 0.8


def _rings(geometry):
    kind, coords = geometry["type"], geometry["coordinates"]
    polygons = [coords] if kind == "Polygon" else coords if kind == "MultiPolygon" else []
    for polygon in polygons:
        yield polygon[0], polygon[1:]


def _lines(geometry):
    kind, coords = geometry["type"], geometry["coordinates"]
    return [coords] if kind == "LineString" else coords if kind == "MultiLineString" else []


def build(lake_files: list[Path], river_file: Path, grid: GridSpec, width: int, ss: int) -> Image.Image:
    W = width * ss
    H = round(grid.height / grid.width * width) * ss
    scale = W / grid.width

    def project(lon, lat):
        lat = max(-85.0, min(85.0, lat))
        t = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / math.pi
        return ((lon + 180) / 360 * W, ((1 - t) * grid.width / 2 - grid.top) * scale)

    lakes = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(lakes)
    for path in lake_files:
        for feature in json.loads(path.read_text(encoding="utf-8"))["features"]:
            for outer, holes in _rings(feature["geometry"]):
                draw.polygon([project(*p[:2]) for p in outer], fill=255)
                for hole in holes:  # islands in a lake stay land
                    draw.polygon([project(*p[:2]) for p in hole], fill=0)

    rivers = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(rivers)
    features = json.loads(river_file.read_text(encoding="utf-8"))["features"]
    for feature in sorted(features, key=lambda f: -(f["properties"].get("scalerank") or 10)):
        rank = feature["properties"].get("scalerank") or 10
        w = max(1, round(river_width(rank) * ss))
        for line in _lines(feature["geometry"]):
            points = [project(*p[:2]) for p in line]
            # A line crossing the antimeridian would be drawn across the whole map; it is split there.
            segment = [points[0]]
            for a, b in zip(points, points[1:]):
                if abs(b[0] - a[0]) > W / 2:
                    if len(segment) > 1:
                        draw.line(segment, fill=255, width=w, joint="curve")
                    segment = []
                segment.append(b)
            if len(segment) > 1:
                draw.line(segment, fill=255, width=w, joint="curve")

    size = (W // ss, H // ss)
    lake_cover = lakes.resize(size, Image.Resampling.BOX)
    river_cover = rivers.resize(size, Image.Resampling.BOX)
    cover = np.maximum(np.asarray(lake_cover), np.asarray(river_cover))
    blurred = np.asarray(lake_cover.filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)
    depth = np.clip((blurred - 128) * 2, 0, 255).astype(np.uint8) * (np.asarray(lake_cover) > 0)
    river = (np.asarray(river_cover) > np.asarray(lake_cover)).astype(np.uint8) * 255
    return Image.fromarray(np.dstack([cover, depth, river]).astype(np.uint8), "RGB")


def main(argv: list[str] | None = None) -> int:
    cfg = config()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-dir", help="directory holding the four Natural Earth GeoJSON files "
                                         "(default: verified downloads of the pinned sources)")
    ap.add_argument("--output", default=cfg["water"]["output"])
    a = ap.parse_args(argv)
    from .download import ensure
    from .paths import sources
    if a.source_dir:
        d = Path(a.source_dir)
        lake_files = [d / sources()[s]["filename"] for s in LAKE_SOURCES]
        river_file = d / sources()[RIVER_SOURCE]["filename"]
    else:
        lake_files = [ensure(s) for s in LAKE_SOURCES]
        river_file = ensure(RIVER_SOURCE)
    grid = GridSpec.load(resolve(cfg["grid"]["spec"]), "detail")
    image = build(lake_files, river_file, grid, cfg["water"]["width"], cfg["water"]["supersample"])
    out = resolve(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, "WEBP", lossless=True, quality=100, method=6)
    print(f"{out}: {image.width}x{image.height}, {out.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
