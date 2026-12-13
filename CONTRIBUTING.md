# Contributing

Thank you for helping improve Turquastra World Data. Contributions are welcome for the pipeline code, the
documentation and the data records. Please read the [code of conduct](CODE_OF_CONDUCT.md) first.

## Ground rules for data

1. **Licence first.** Do not add data whose redistribution terms you have not checked against the provider's
   current official page. Record the URL and the date in `provenance/licence-checks.json`.
2. **Never relicense third-party data.** A dataset keeps its source licence; only original processing can be
   dedicated or licensed by contributors.
3. **Pin every input.** Add the source to `manifests/sources.json` with its official URL and SHA-256.
4. **Small files only in git** (< 5 MiB each). Larger artefacts are release assets built under `dist/`.
5. **Record provenance.** Every dataset needs a complete record in `manifests/datasets.json` (the schema enforces
   the fields) and a line in `checksums/SHA256SUMS`. Regenerate the docs tables with `python -m twd.catalogue`.
6. No personal data, credentials, internal hostnames or local absolute paths.

## Code

- Python ≥ 3.11, code under `scripts/`, tests under `tests/` (pytest).
- New source files carry SPDX headers (`AGPL-3.0-only` for code); data and docs are covered by `REUSE.toml`.
- By contributing code you agree that it is licensed under AGPL-3.0-only; documentation under CC BY 4.0.

## Before opening a pull request

```sh
pip install -e ".[test,lint]"
pytest
cd scripts && python -m twd.validate && python -m twd.catalogue --check && cd ..
reuse lint
gitleaks dir . && gitleaks git .
```

Use [Conventional Commits](https://www.conventionalcommits.org) (`feat:`, `fix:`, `docs:`, `data:`, `ci:` …) and
describe licence implications in the pull request template.

## Reporting data problems

Open an issue with the "Data issue" template: dataset id and version, feature id(s), what is wrong and a source
showing the correct value. Boundary disputes are out of scope: we follow the upstream source (see
[docs/accuracy-and-limitations.md](docs/accuracy-and-limitations.md)).
