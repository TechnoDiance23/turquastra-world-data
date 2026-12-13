# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Download pinned upstream inputs from their official providers and verify their SHA-256.

Usage: python -m twd.download <source-id> [<source-id> ...] | --all
A source whose manifest entry has no sha256 yet is downloaded, hashed and reported, but never trusted silently:
the run fails unless --record is given, which prints the digest so a maintainer can pin it in manifests/sources.json.
"""
from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

from .checksums import sha256_file
from .paths import config, resolve, sources

USER_AGENT = "turquastra-world-data-pipeline/0.1 (+https://github.com/TechnoDiance23/turquastra-world-data)"


class ChecksumError(RuntimeError):
    pass


def cache_path(source: dict) -> Path:
    return resolve(config()["paths"]["cache"]) / source["id"] / source["filename"]


def fetch(url: str, dest: Path, expected_sha256: str | None, timeout: int = 120) -> str:
    """Stream url to dest atomically; verify expected_sha256 when given. Returns the actual digest."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False, prefix=".part-") as tmp:
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                shutil.copyfileobj(response, tmp, 1 << 20)
            tmp.close()
            actual = sha256_file(tmp.name)
            if expected_sha256 and actual != expected_sha256:
                raise ChecksumError(f"{url}: SHA-256 mismatch, expected {expected_sha256}, got {actual}")
            Path(tmp.name).replace(dest)
            return actual
        finally:
            if Path(tmp.name).exists():
                Path(tmp.name).unlink()


def ensure(source_id: str, record: bool = False) -> Path:
    """Return the verified cached file for a source, downloading it when absent or stale."""
    source = sources()[source_id]
    dest = cache_path(source)
    expected = source.get("sha256")
    if dest.exists() and expected and sha256_file(dest) == expected:
        return dest
    actual = fetch(source["url"], dest, expected)
    if not expected:
        msg = f"{source_id}: no pinned sha256; downloaded digest is {actual}"
        if not record:
            dest.unlink()
            raise ChecksumError(msg + " (re-run with --record to keep it and pin the digest)")
        print(msg, file=sys.stderr)
    return dest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--all", action="store_true", help="every source that has a direct download URL")
    ap.add_argument("--record", action="store_true", help="accept sources that have no pinned digest yet")
    a = ap.parse_args(argv)
    ids = [s for s, v in sources().items() if v.get("download", True)] if a.all else a.ids
    if not ids:
        ap.error("give source ids or --all")
    for sid in ids:
        path = ensure(sid, a.record)
        print(f"{sid}: {path} {sha256_file(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
