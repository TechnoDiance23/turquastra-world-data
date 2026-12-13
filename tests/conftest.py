# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
import json
from pathlib import Path

import pytest
import shapely

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def admin1():
    doc = json.loads((ROOT / "boundaries/natural-earth-admin1/admin1-simplified.geojson").read_text(encoding="utf-8"))
    geoms = [shapely.from_geojson(json.dumps(f["geometry"])) for f in doc["features"]]
    return doc, geoms
