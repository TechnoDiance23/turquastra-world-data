# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Assemble NASA Blue Marble: Next Generation from NASA GIBS (WMS, EPSG:4326) into one equirectangular PNG.

The result is the input for `python -m twd.raster ... --source-id nasa-blue-marble-ng-gibs`, which checks it against
the digest pinned in manifests/sources.json. GIBS renders WMS responses on request, so the assembled mosaic is not
guaranteed to be byte-identical to the one the 0.1.0 satellite overview was built from; the script records the digest
of what it fetched in <output>.json (see docs/reproduction-guide.md for what to do when it differs).

Credit (required by this repository's attribution policy): "NASA Earth Observatory (Reto Stöckli), Blue Marble:
Next Generation; imagery served by NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data
and Information System (ESDIS)." NASA does not endorse this project.
"""
from __future__ import annotations

import argparse
import io
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from .checksums import sha256_file
from .download import USER_AGENT

WMS = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"
LAYER = "BlueMarble_NextGeneration"
BLOCK = 2048  # pixels per request edge, well inside the service limits


def get_block(west, south, east, north, w, h, retries=3) -> Image.Image:
    q = urllib.parse.urlencode({
        "SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.3.0", "LAYERS": LAYER, "STYLES": "",
        "CRS": "EPSG:4326", "BBOX": f"{south},{west},{north},{east}",  # WMS 1.3.0 + EPSG:4326 = lat,lon order
        "WIDTH": w, "HEIGHT": h, "FORMAT": "image/png",
    })
    req = urllib.request.Request(f"{WMS}?{q}", headers={"User-Agent": USER_AGENT})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                if not r.headers.get("Content-Type", "").startswith("image/"):
                    raise RuntimeError(f"GIBS returned {r.headers.get('Content-Type')}")
                return Image.open(io.BytesIO(r.read())).convert("RGB")
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(5 * (attempt + 1))
    raise AssertionError("unreachable")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output", type=Path, help="PNG to write")
    ap.add_argument("--width", type=int, default=21600, help="mosaic width in pixels (height is width / 2)")
    a = ap.parse_args(argv)
    W, H = a.width, a.width // 2
    mosaic = Image.new("RGB", (W, H))
    for top in range(0, H, BLOCK):
        for left in range(0, W, BLOCK):
            w, h = min(BLOCK, W - left), min(BLOCK, H - top)
            west, east = -180 + left / W * 360, -180 + (left + w) / W * 360
            north, south = 90 - top / H * 180, 90 - (top + h) / H * 180
            mosaic.paste(get_block(west, south, east, north, w, h), (left, top))
            print(f"block {left},{top}", flush=True)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    mosaic.save(a.output, "PNG")
    record = {"layer": LAYER, "service": WMS, "width": W, "height": H,
              "retrieved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "sha256": sha256_file(a.output)}
    a.output.with_suffix(".json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
