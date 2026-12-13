# Versioning policy

Data releases use [Semantic Versioning 2.0.0](https://semver.org), starting at **0.1.0**, tagged
`data-vMAJOR.MINOR.PATCH`. Each dataset record also carries its own `version` in `manifests/datasets.json`.

| Change | Bump |
|---|---|
| Removing a dataset, field or file; renaming a field, file or path; changing a CRS, grid, encoding or identifier scheme; a licence change that restricts use | **MAJOR** |
| New dataset, new field or file, new release asset; geometry/value changes from a new upstream version (e.g. Natural Earth 5.1.2 → 5.2.0); different simplification parameters | **MINOR** |
| Fixes that do not change the schema: corrected attribution or metadata, a repaired geometry, documentation, pipeline changes that leave published bytes unchanged | **PATCH** |

While the major version is 0, minor releases may still contain breaking changes; they are always listed under
"Breaking" in [CHANGELOG.md](../CHANGELOG.md).

Rules:

1. A published file never changes in place. Any change to its bytes is a new release and a new entry in its
   `modification_history`.
2. Every release lists, per asset, the SHA-256 in `SHA256SUMS` and in `release-manifest.json`.
3. Upstream versions (Natural Earth version, OSM extract date, archive digests) are recorded in
   `manifests/sources.json` and are part of the release notes.
4. Pipeline code follows the same tag; the code version in `pyproject.toml` equals the data release it produced.
