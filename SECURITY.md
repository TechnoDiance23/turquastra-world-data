# Security policy

## Supported versions

Only the latest data release and the `main` branch receive fixes.

## Reporting a vulnerability

Please report security problems privately through GitHub's private vulnerability reporting for this repository
(**Security → Report a vulnerability**). Do not open a public issue.

Relevant reports include: a way to make the pipeline execute untrusted content, checksum or manifest verification
that can be bypassed, a release asset whose content does not match its published SHA-256, or secrets committed to
the repository.

You can expect an acknowledgement within 7 days. Fixes are released as a patch version and credited in the
changelog unless you prefer otherwise.

## Integrity of data downloads

Every release asset is listed with its SHA-256 in the release's `SHA256SUMS` and in `manifests/datasets.json`.
Verify downloads with `sha256sum -c SHA256SUMS --ignore-missing` before use.
