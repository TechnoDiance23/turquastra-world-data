# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Validate manifests, dataset records, committed files, checksums and licence references.

Usage: python -m twd.validate [--dist dist/0.1.0]
Exit status 1 with one line per problem when anything is inconsistent.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import jsonschema

from .checksums import parse_sums, sha256_file
from .paths import ROOT, load_json

MAX_COMMITTED_BYTES = 5 * 1024 * 1024
LICENCE_TOKEN = re.compile(r"[A-Za-z0-9.+-]+")


def schema_problems(doc_path: str, schema_path: str) -> list[str]:
    doc = load_json(doc_path)
    schema = load_json(schema_path)
    validator = jsonschema.Draft202012Validator(schema)
    return [f"{doc_path}: {'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
            for e in sorted(validator.iter_errors(doc), key=lambda e: list(e.absolute_path))]


def licence_ids(expression: str) -> set[str]:
    return {t for t in LICENCE_TOKEN.findall(expression) if t not in ("AND", "OR", "WITH")}


def check(dist: Path | None = None) -> list[str]:
    problems: list[str] = []
    problems += schema_problems("manifests/sources.json", "manifests/schema/sources.schema.json")
    problems += schema_problems("manifests/datasets.json", "manifests/schema/dataset-record.schema.json")
    sources = {s["id"]: s for s in load_json("manifests/sources.json")["sources"]}
    datasets = load_json("manifests/datasets.json")["datasets"]
    available = {p.stem for p in (ROOT / "LICENSES").glob("*.txt")}
    sums = parse_sums((ROOT / "checksums" / "SHA256SUMS").read_text(encoding="utf-8"))
    listed: set[str] = set()
    ids = [d["id"] for d in datasets]
    if len(ids) != len(set(ids)):
        problems.append("manifests/datasets.json: duplicate dataset id")
    for d in datasets:
        for ref in d["sources"]:
            if ref["source_id"] not in sources:
                problems.append(f"{d['id']}: unknown source {ref['source_id']}")
        for lid in licence_ids(d["licence"]["spdx"]) if d["files"] else ():
            if lid not in available:
                problems.append(f"{d['id']}: licence {lid} has no text in LICENSES/")
        for f in d["files"]:
            p = ROOT / f["path"]
            listed.add(f["path"])
            if not p.is_file():
                problems.append(f"{d['id']}: missing file {f['path']}")
                continue
            if p.stat().st_size != f["bytes"]:
                problems.append(f"{d['id']}: {f['path']} size {p.stat().st_size} != recorded {f['bytes']}")
            if p.stat().st_size > MAX_COMMITTED_BYTES:
                problems.append(f"{d['id']}: {f['path']} exceeds the 5 MiB limit for committed data")
            if sha256_file(p) != f["sha256"]:
                problems.append(f"{d['id']}: {f['path']} SHA-256 differs from manifests/datasets.json")
            if sums.get(f["path"]) != f["sha256"]:
                problems.append(f"{d['id']}: {f['path']} not listed (or different) in checksums/SHA256SUMS")
        if dist is not None:
            for a in d.get("release_assets", []):
                if d["status"] == "candidate-blocked":
                    continue
                p = dist / a["name"]
                if not p.is_file():
                    problems.append(f"{d['id']}: release asset {a['name']} not found in {dist}")
                elif sha256_file(p) != a["sha256"]:
                    problems.append(f"{d['id']}: release asset {a['name']} SHA-256 differs")
    for name in sorted(set(sums) - listed):
        if not (ROOT / name).is_file():
            problems.append(f"checksums/SHA256SUMS lists missing file {name}")
    for name, digest in sums.items():
        if (ROOT / name).is_file() and sha256_file(ROOT / name) != digest:
            problems.append(f"checksums/SHA256SUMS: {name} mismatch")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dist", type=Path, help="also verify release assets in this directory")
    a = ap.parse_args(argv)
    problems = check(a.dist.resolve() if a.dist else None)
    for p in problems:
        print(p, file=sys.stderr)
    print("validation:", "FAILED" if problems else "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
