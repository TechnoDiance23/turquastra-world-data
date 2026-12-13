# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Render the generated tables in docs/ from manifests/datasets.json and manifests/sources.json.

Generated sections sit between <!-- BEGIN GENERATED: name --> and <!-- END GENERATED: name --> markers; the rest of
each document is hand-written. --check exits 1 when a document is out of date (used in CI).
"""
from __future__ import annotations

import argparse
import re
import sys

from .paths import ROOT, load_json

STATUS = {"published": "in git", "published-with-release-assets": "in git + release asset",
          "candidate-blocked": "BLOCKED (not published)", "script-only": "script only (no data)"}


def _cell(v) -> str:
    return str(v if v not in (None, "") else "–").replace("|", "\\|").replace("\n", " ")


def catalogue_table() -> str:
    rows = ["| Dataset | Status | Files in git | Release assets | Provider | Source version | Licence (SPDX) |",
            "|---|---|---|---|---|---|---|"]
    for d in load_json("manifests/datasets.json")["datasets"]:
        files = "<br>".join(f"`{f['path']}`" for f in d["files"]) or "–"
        assets = "<br>".join(f"`{a['name']}`" for a in d.get("release_assets", [])) or "–"
        rows.append(f"| **{_cell(d['name'])}** (`{d['id']}`) | {STATUS[d['status']]} | {files} | {assets} | "
                    f"{_cell(d['original_provider'])} | {_cell(d['source_version'])} | `{d['licence']['spdx']}` |")
    return "\n".join(rows)


def provenance_table() -> str:
    rows = ["| Dataset | Source URL | Licence URL | Download date | SHA-256 (committed files) | Derivative-database status | Reproducible |",
            "|---|---|---|---|---|---|---|"]
    for d in load_json("manifests/datasets.json")["datasets"]:
        shas = "<br>".join(f"`{f['sha256'][:16]}…` {f['path'].rsplit('/', 1)[-1]}" for f in d["files"]) or "–"
        rows.append(f"| `{d['id']}` | {_cell(d['source_url'])} | {_cell(d['licence']['licence_url'])} | "
                    f"{_cell(d['download_date'])} | {shas} | {d['derivative_database']['status']} | "
                    f"{d['processing']['reproducible']} |")
    return "\n".join(rows)


def licensing_table() -> str:
    rows = ["| Dataset | Source licence | Licence of this repository's files | Redistribution | Attribution required | Conditions |",
            "|---|---|---|---|---|---|"]
    for d in load_json("manifests/datasets.json")["datasets"]:
        r = d["redistribution"]
        cond = "; ".join(r["conditions"]) or "–"
        rows.append(f"| `{d['id']}` | {_cell(d['licence']['source_licence'])} | `{d['licence']['spdx']}` | "
                    f"**{r['permitted']}** | {'yes' if d['attribution']['required'] else 'no (given anyway)'} | {_cell(cond)} |")
    return "\n".join(rows)


def sources_table() -> str:
    rows = ["| Source id | Provider | Version | Role | Licence | SHA-256 pinned |", "|---|---|---|---|---|---|"]
    for s in load_json("manifests/sources.json")["sources"]:
        pinned = "yes, verified " + s["sha256_verified_on"] if s.get("sha256_verified_on") else (
            "recorded, not re-verified" if s.get("sha256") else "no (rolling or per-file)")
        rows.append(f"| `{s['id']}` | {_cell(s['provider'])} | {_cell(s['version'])} | {', '.join(s['roles'])} | "
                    f"`{s['licence']}` | {pinned} |")
    return "\n".join(rows)


GENERATORS = {"catalogue": catalogue_table, "provenance": provenance_table, "licensing": licensing_table,
              "sources": sources_table}
DOCS = ["docs/dataset-catalogue.md", "docs/licensing-matrix.md", "docs/provenance.md"]
MARK = re.compile(r"(<!-- BEGIN GENERATED: (\w+) -->\n)(.*?)(<!-- END GENERATED: \2 -->)", re.S)


def render(text: str) -> str:
    return MARK.sub(lambda m: m.group(1) + GENERATORS[m.group(2)]() + "\n" + m.group(4), text)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    stale = []
    for doc in DOCS:
        p = ROOT / doc
        old = p.read_text(encoding="utf-8")
        new = render(old)
        if new != old:
            stale.append(doc)
            if not a.check:
                p.write_text(new, encoding="utf-8")
    if a.check and stale:
        print("out of date (run python -m twd.catalogue):", ", ".join(stale), file=sys.stderr)
        return 1
    print("docs:", "updated " + ", ".join(stale) if stale and not a.check else "up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
