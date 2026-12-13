# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Guards for the owner's publication rules: no internal identifiers, personal paths or oversized files in git."""
import re
import subprocess

import pytest

DATA_DIRS = ["boundaries", "adjacency", "geometry", "coastlines", "manifests", "provenance", "checksums",
             "terrain", "relief", "satellite", "hydrography", "elevation"]
# Application-specific identifiers and policy names from the private source project that must never ship.
FORBIDDEN = [r"melikgazi", r"muratpasa", r"\bkktc\b", r"\bgkry\b", r"Senendec", r"Doğu Türkistan", r"\bUYG\b",
             r"world-groups", r"municipality"]
PERSONAL_PATH = re.compile(r"/home/(user|claude)/|C:\\Users\\", re.I)


def tracked(root):
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root, capture_output=True, text=True,
                         check=True).stdout.split()
    return [p for p in out if not p.startswith("dist/")]


def test_no_internal_identifiers_in_data(root):
    hits = []
    for p in tracked(root):
        if p.split("/")[0] in DATA_DIRS and not p.endswith(".webp"):
            text = (root / p).read_text(encoding="utf-8", errors="ignore")
            hits += [(p, f) for f in FORBIDDEN if re.search(f, text)]
    assert hits == []


def test_no_personal_paths(root):
    hits = [p for p in tracked(root) if not p.endswith((".webp", ".geojson"))
            and (root / p).is_file() and PERSONAL_PATH.search((root / p).read_text(encoding="utf-8", errors="ignore"))]
    assert hits == []


def test_no_large_files_in_git(root):
    big = [p for p in tracked(root) if (root / p).is_file() and (root / p).stat().st_size > 5 * 1024 * 1024]
    assert big == []


def test_dist_is_ignored(root):
    r = subprocess.run(["git", "check-ignore", "-q", "dist/x.tar"], cwd=root)
    assert r.returncode == 0


@pytest.mark.parametrize("name", ["LICENSE", "DATA-LICENSES.md", "ATTRIBUTION.md", "README.md"])
def test_top_level_documents_exist(root, name):
    assert (root / name).is_file()


def test_readme_credit_line(root):
    assert ("Developed by Mehmet Timur AKGÜL with AI-assisted tooling, including Claude (Anthropic) and OpenAI Codex."
            in (root / "README.md").read_text(encoding="utf-8"))
