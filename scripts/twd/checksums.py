# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""SHA-256 helpers and the SHA256SUMS file format (two spaces between digest and path, as sha256sum prints it)."""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

from .paths import ROOT

CHUNK = 1 << 20


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_sums(text: str) -> dict[str, str]:
    """Parse SHA256SUMS text into {relative path: digest}. Comment and blank lines are ignored."""
    out: dict[str, str] = {}
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        digest, sep, name = line.partition("  ")
        if not sep or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError(f"line {n}: not a 'sha256  path' entry: {line!r}")
        name = name.lstrip("*")
        if name in out:
            raise ValueError(f"line {n}: duplicate entry for {name}")
        out[name] = digest
    return out


def format_sums(entries: dict[str, str]) -> str:
    return "".join(f"{entries[name]}  {name}\n" for name in sorted(entries))


def verify(sums_file: Path, base: Path) -> list[str]:
    """Return a list of problems (empty when every listed file exists and matches)."""
    problems = []
    for name, expected in parse_sums(sums_file.read_text(encoding="utf-8")).items():
        target = base / name
        if not target.is_file():
            problems.append(f"missing: {name}")
        elif (actual := sha256_file(target)) != expected:
            problems.append(f"mismatch: {name} expected {expected} got {actual}")
    return problems


def write(paths: list[str], sums_file: Path, base: Path) -> None:
    entries = {p: sha256_file(base / p) for p in paths}
    sums_file.parent.mkdir(parents=True, exist_ok=True)
    sums_file.write_text(format_sums(entries), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("command", choices=["verify", "write"])
    ap.add_argument("--sums", default="checksums/SHA256SUMS")
    ap.add_argument("--base", default=".", help="directory the listed paths are relative to")
    ap.add_argument("paths", nargs="*", help="files to list (write only)")
    a = ap.parse_args(argv)
    base = (ROOT / a.base).resolve()
    sums = (ROOT / a.sums).resolve()
    if a.command == "write":
        write(a.paths, sums, base)
        return 0
    problems = verify(sums, base)
    for p in problems:
        print(p, file=sys.stderr)
    print(f"{sums}: {'FAILED' if problems else 'OK'}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
