# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Repository paths and pipeline configuration (config/pipeline.toml)."""
from __future__ import annotations

import json
import tomllib
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def resolve(path: str | Path) -> Path:
    """Resolve a configured path against the repository root unless it is already absolute."""
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


@lru_cache(maxsize=1)
def config() -> dict:
    with open(ROOT / "config" / "pipeline.toml", "rb") as fh:
        return tomllib.load(fh)


def load_json(path: str | Path):
    with open(resolve(path), encoding="utf-8") as fh:
        return json.load(fh)


def sources() -> dict[str, dict]:
    """Pinned upstream inputs keyed by id (manifests/sources.json)."""
    return {s["id"]: s for s in load_json("manifests/sources.json")["sources"]}


def datasets() -> list[dict]:
    """Dataset records (manifests/datasets.json)."""
    return load_json("manifests/datasets.json")["datasets"]
