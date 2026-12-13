# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Fetch Terrarium elevation tiles (Terrain Tiles on AWS Open Data) for a bounding box, and decode them.

Turquastra World Data does NOT redistribute elevation tiles: their upstream sources carry per-source terms
(see docs/attribution-guide.md and the tilezen/joerd attribution document). This script lets a user fetch the tiles
they need directly from the official bucket, records a SHA-256 manifest of what was fetched, and writes the
attribution text that must accompany any use.

Terrarium encoding: elevation_m = R * 256 + G + B / 256 - 32768.

Usage: python -m twd.terrarium --bbox <west> <south> <east> <north> --zoom 8 --out .cache/terrarium
"""
from __future__ import annotations

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .checksums import sha256_file
from .download import fetch
from .paths import config, resolve

ATTRIBUTION = [
    "Terrain Tiles was accessed on {date} from https://registry.opendata.aws/terrain-tiles.",
    "ArcticDEM terrain data DEM(s) were created from DigitalGlobe, Inc., imagery and funded under National Science "
    "Foundation awards 1043681, 1559691, and 1542736;",
    "Australia terrain data © Commonwealth of Australia (Geoscience Australia) 2017;",
    "Austria terrain data © offene Daten Österreichs – Digitales Geländemodell (DGM) Österreich;",
    "Canada terrain data contains information licensed under the Open Government Licence – Canada;",
    "Europe terrain data produced using Copernicus data and information funded by the European Union - EU-DEM layers;",
    "Global ETOPO1 terrain data U.S. National Oceanic and Atmospheric Administration",
    "Mexico terrain data source: INEGI, Continental relief, 2016;",
    "New Zealand terrain data Copyright 2011 Crown copyright (c) Land Information New Zealand and the New Zealand "
    "Government (All rights reserved);",
    "Norway terrain data © Kartverket;",
    "United Kingdom terrain data © Environment Agency copyright and/or database right 2015. All rights reserved;",
    "United States 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey.",
]


def decode(rgb: np.ndarray) -> np.ndarray:
    """(h, w, 3) uint8 Terrarium pixels -> float32 metres."""
    rgb = rgb.astype(np.float32)
    return rgb[..., 0] * 256.0 + rgb[..., 1] + rgb[..., 2] / 256.0 - 32768.0


def encode(metres: np.ndarray) -> np.ndarray:
    """Inverse of decode (to 1/256 m), for tests and synthetic fixtures."""
    v = np.clip(np.asarray(metres, dtype=np.float64) + 32768.0, 0, 65535.996)
    r = np.floor(v / 256.0)
    g = np.floor(v - r * 256.0)
    b = np.round((v - r * 256.0 - g) * 256.0)
    carry = b >= 256
    b[carry] = 0
    g[carry] += 1
    return np.stack([r, g, b], axis=-1).astype(np.uint8)


def lonlat_to_tile(lon: float, lat: float, z: int) -> tuple[int, int]:
    """Slippy-map tile containing lon/lat at zoom z (Web Mercator, y down)."""
    n = 2 ** z
    lat = max(-85.05112878, min(85.05112878, lat))
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n)
    return min(max(x, 0), n - 1), min(max(y, 0), n - 1)


def tiles_for_bbox(west: float, south: float, east: float, north: float, z: int) -> list[tuple[int, int, int]]:
    x0, y0 = lonlat_to_tile(west, north, z)
    x1, y1 = lonlat_to_tile(east, south, z)
    return [(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def main(argv: list[str] | None = None) -> int:
    cfg = config()["terrain_tiles"]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bbox", nargs=4, type=float, required=True, metavar=("W", "S", "E", "N"))
    ap.add_argument("--zoom", type=int, required=True)
    ap.add_argument("--out", type=Path, default=resolve(".cache/terrarium"))
    a = ap.parse_args(argv)
    if not 0 <= a.zoom <= cfg["max_zoom"]:
        ap.error(f"zoom must be 0..{cfg['max_zoom']}")
    tiles = tiles_for_bbox(*a.bbox, a.zoom)
    if len(tiles) > cfg["max_tiles_per_run"]:
        ap.error(f"{len(tiles)} tiles requested; the per-run limit is {cfg['max_tiles_per_run']}")
    records = []
    for z, x, y in tiles:
        dest = a.out / str(z) / str(x) / f"{y}.png"
        url = f"{cfg['upstream']}/{z}/{x}/{y}.png"
        if not dest.exists():
            fetch(url, dest, None)
        records.append({"z": z, "x": x, "y": y, "url": url, "sha256": sha256_file(dest)})
    today = datetime.now(timezone.utc).date().isoformat()
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "manifest.json").write_text(json.dumps({"accessed": today, "tiles": records}, indent=1), encoding="utf-8")
    (a.out / "ATTRIBUTION.txt").write_text("\n".join(l.format(date=today) for l in ATTRIBUTION) + "\n", encoding="utf-8")
    print(f"{len(records)} tiles in {a.out}; see ATTRIBUTION.txt before any use or redistribution")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
