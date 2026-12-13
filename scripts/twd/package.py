# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Package large artefacts as deterministic release assets under dist/ (gitignored) with SHA-256 sums.

Release assets are plain, reproducible tar archives: members sorted by name, mtime fixed to the release date,
uid/gid 0, mode 0644, no compression (the tiles are already WebP-compressed). Every asset gets a line in
dist/<version>/SHA256SUMS and an entry in dist/<version>/release-manifest.json. A per-asset LICENSE/ATTRIBUTION
text is embedded at the top of each archive so the archive is self-describing when separated from the repository.

Usage:
  python -m twd.package tiles --version 0.1.0 --name terrain-natural-earth-1-hr-tiles \
      --tiles-dir <dir with {col}_{row}.webp + manifest.json> --notice terrain/natural-earth-1-hr/NOTICE.md
  python -m twd.package sums --version 0.1.0
"""
from __future__ import annotations

import argparse
import io
import json
import tarfile
from datetime import datetime, timezone
from pathlib import Path

from .checksums import format_sums, sha256_file
from .paths import config, resolve

RELEASE_EPOCH = int(datetime(2026, 12, 13, tzinfo=timezone.utc).timestamp())


def _info(name: str, size: int) -> tarfile.TarInfo:
    ti = tarfile.TarInfo(name)
    ti.size = size
    ti.mtime = RELEASE_EPOCH
    ti.mode = 0o644
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = ""
    return ti


def build_tar(dest: Path, prefix: str, files: list[tuple[str, Path]], extra: list[tuple[str, bytes]]) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(dest, "w", format=tarfile.PAX_FORMAT) as tar:
        for name, data in sorted(extra):
            tar.addfile(_info(f"{prefix}/{name}", len(data)), io.BytesIO(data))
        for name, path in sorted(files):
            with open(path, "rb") as fh:
                tar.addfile(_info(f"{prefix}/{name}", path.stat().st_size), fh)


def update_manifest(dist: Path, entry: dict) -> None:
    mpath = dist / "release-manifest.json"
    doc = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {"assets": []}
    doc["assets"] = [a for a in doc["assets"] if a["name"] != entry["name"]] + [entry]
    doc["assets"].sort(key=lambda a: a["name"])
    mpath.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["tiles", "file", "sums"])
    ap.add_argument("--version", required=True)
    ap.add_argument("--name")
    ap.add_argument("--tiles-dir", type=Path)
    ap.add_argument("--file", type=Path, help="(file) a single artefact to copy into dist as-is")
    ap.add_argument("--notice", type=Path, action="append", default=[], help="text files embedded in the archive")
    ap.add_argument("--status", default="ready", help="ready | candidate-blocked")
    a = ap.parse_args(argv)
    dist = resolve(config()["paths"]["dist"]) / a.version
    if a.command == "tiles":
        files = [(p.name, p) for p in a.tiles_dir.iterdir() if p.is_file() and p.suffix == ".webp"]
        extra = [(n.name, n.read_bytes()) for n in a.notice]
        out = dist / f"{a.name}.tar"
        build_tar(out, a.name, files, extra)
        update_manifest(dist, {"name": out.name, "sha256": sha256_file(out), "bytes": out.stat().st_size,
                               "members": len(files) + len(extra), "status": a.status})
        print(out, sha256_file(out))
    elif a.command == "file":
        out = dist / (a.name or a.file.name)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(a.file.read_bytes())
        update_manifest(dist, {"name": out.name, "sha256": sha256_file(out), "bytes": out.stat().st_size,
                               "status": a.status})
        print(out, sha256_file(out))
    else:
        entries = {p.relative_to(dist).as_posix(): sha256_file(p) for p in sorted(dist.rglob("*"))
                   if p.is_file() and p.name not in ("SHA256SUMS",)}
        (dist / "SHA256SUMS").write_text(format_sums(entries), encoding="utf-8")
        print((dist / "SHA256SUMS").read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
