# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Reproject a global equirectangular (EPSG:4326, 180°W..180°E, 90°N..90°S) image onto the cropped Mercator grid.

Produces, as the legacy build-map-terrain-hr.py did:
  <out>/overview.webp            whole-world overview (config raster.overview_width wide)
  <out>/tiles/<col>_<row>.webp   detail tiles, 512 px, 40 columns (20480 px for 360°), rows to the crop height
  <out>/tiles/manifest.json      layout + source digest

Each output row samples the source rows at its own latitude with linear interpolation (pixel centres); columns are
first resampled with Lanczos. Used for Natural Earth I (terrain), Natural Earth SR_HR (relief) and Blue Marble NG
(satellite). Input may be an image file or a .zip holding one .tif.

Usage: python -m twd.raster <input(.zip|.tif|.png)> <out_dir> --source-id <id> [--quality-overview 86 --quality-tiles 80]
"""
from __future__ import annotations

import argparse
import io
import json
import math
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

from .checksums import sha256_file
from .paths import config, resolve, sources
from .projection import GridSpec

Image.MAX_IMAGE_PIXELS = None


def open_source(path: Path) -> np.ndarray:
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            name = next(n for n in archive.namelist() if n.lower().endswith((".tif", ".tiff")))
            with archive.open(name) as fh:
                image = Image.open(io.BytesIO(fh.read())).convert("RGB")
    else:
        image = Image.open(path).convert("RGB")
    image.load()
    return np.asarray(image)


def reproject(src: np.ndarray, grid: GridSpec, width: int) -> np.ndarray:
    """Equirectangular source -> cropped Mercator image `width` pixels wide."""
    src_h = src.shape[0]
    cols = np.asarray(Image.fromarray(src).resize((width, src_h), Image.Resampling.LANCZOS))
    height = round(width * grid.height / grid.width)
    out = np.empty((height, width, 3), dtype=np.uint8)
    for y in range(height):
        mercator_y = grid.top + (y + 0.5) * grid.height / height
        latitude = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * mercator_y / grid.width))))
        sy = min(src_h - 1, max(0, (90 - latitude) / 180 * src_h - 0.5))
        lower = int(sy)
        upper = min(src_h - 1, lower + 1)
        f = sy - lower
        out[y] = np.rint(cols[lower] * (1 - f) + cols[upper] * f).astype(np.uint8)
    return out


def tile(detail: np.ndarray, out_dir: Path, size: int, cols: int, quality: int) -> int:
    rows = math.ceil(detail.shape[0] / size)
    out_dir.mkdir(parents=True, exist_ok=True)
    total = 0
    for ty in range(rows):
        for tx in range(cols):
            block = detail[ty * size:(ty + 1) * size, tx * size:(tx + 1) * size]
            if block.shape[0] < size:  # pad the last row with its own bottom line so every tile has one size
                block = np.concatenate([block, np.repeat(block[-1:], size - block.shape[0], axis=0)])
            p = out_dir / f"{tx}_{ty}.webp"
            Image.fromarray(block).save(p, "WEBP", quality=quality, method=6)
            total += p.stat().st_size
    return rows


def main(argv: list[str] | None = None) -> int:
    cfg = config()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", type=Path)
    ap.add_argument("out_dir", type=Path)
    ap.add_argument("--source-id", required=True, help="id in manifests/sources.json (digest is checked)")
    ap.add_argument("--allow-unpinned", action="store_true", help="accept an input whose digest differs (records it)")
    ap.add_argument("--quality-overview", type=int, default=86)
    ap.add_argument("--quality-tiles", type=int, default=80)
    a = ap.parse_args(argv)
    meta = sources()[a.source_id]
    digest = sha256_file(a.input)
    if meta.get("sha256") and digest != meta["sha256"] and not a.allow_unpinned:
        raise SystemExit(f"{a.input}: SHA-256 {digest} differs from pinned {meta['sha256']}")
    grid = GridSpec.load(resolve(cfg["grid"]["spec"]), "overview")
    r = cfg["raster"]
    src = open_source(a.input)
    a.out_dir.mkdir(parents=True, exist_ok=True)
    overview = reproject(src, grid, r["overview_width"])
    Image.fromarray(overview).save(a.out_dir / "overview.webp", "WEBP", quality=a.quality_overview, method=6)
    detail = reproject(src, grid, r["detail_cols"] * r["tile"])
    rows = tile(detail, a.out_dir / "tiles", r["tile"], r["detail_cols"], a.quality_tiles)
    manifest = {"version": 2, "tile": r["tile"], "cols": r["detail_cols"], "rows": rows,
                "width": r["detail_cols"] * r["tile"], "height": int(detail.shape[0]),
                "overview": {"width": int(overview.shape[1]), "height": int(overview.shape[0])},
                "grid": "geometry/grid-mercator-v1.json#overview", "source": meta["title"],
                "sourceId": a.source_id, "sourceSha256": digest}
    (a.out_dir / "tiles" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    print(json.dumps(manifest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
