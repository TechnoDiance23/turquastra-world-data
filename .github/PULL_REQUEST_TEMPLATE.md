## Summary

<!-- What changes and why. -->

## Data and licensing checklist

- [ ] No new third-party data, **or** its licence was checked on the provider's official page and recorded in `provenance/licence-checks.json`
- [ ] New/changed inputs are pinned in `manifests/sources.json` with SHA-256
- [ ] `manifests/datasets.json` records updated (version, modification history, attribution, redistribution)
- [ ] `checksums/SHA256SUMS` updated; no committed file is larger than 5 MiB
- [ ] `python -m twd.catalogue` run; `pytest`, `python -m twd.validate`, `reuse lint` and `gitleaks` pass
- [ ] Version bump follows `docs/versioning-policy.md`
