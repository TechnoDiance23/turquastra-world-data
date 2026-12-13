# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Download geoBoundaries gbOpen country files (ADM2, else ADM1) whose licence is on the configured allow-list.

Usage: python -m coast.gbdl <work_dir>
<work_dir> must hold the gbOpen metadata listings adm1.json and adm2.json from the geoBoundaries API
(https://www.geoboundaries.org/api/current/gbOpen/ALL/ADM1/ and .../ADM2/). Every decision is written to
<work_dir>/manifest.json: used files with licence, licence source, URL and SHA-256; skipped countries with the
reason. boundaryISO must be three upper-case letters (it becomes part of a file name), and every download URL must be
https on one of ALLOWED_HOSTS, before and after redirects.
The allow-list lives in config/pipeline.toml [coast] gbopen_allow; licences in gbopen_review / gbopen_exclude are
never downloaded unless a maintainer moves them to the allow-list after a documented legal review.
"""
import datetime
import hashlib
import json
import os
import re
import sys
import urllib.parse
import urllib.request

from twd.download import USER_AGENT
from twd.paths import config

# gjDownloadURL points at github.com/wmgeolab/geoBoundaries/raw/...; it is rewritten to media.githubusercontent.com
# (Git LFS), and GitHub may redirect to raw.githubusercontent.com. geoboundaries.org serves the same files.
ALLOWED_HOSTS = frozenset({"github.com", "raw.githubusercontent.com", "media.githubusercontent.com",
                           "www.geoboundaries.org"})


def check_url(url: str) -> str:
    """Return url if it is https on an allowed host, else raise ValueError."""
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in ALLOWED_HOSTS or u.username or u.password or u.port not in (None, 443):
        raise ValueError(f"download URL not allowed: {url!r}")
    return url


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, out: str) -> str:
    """Download url to out (atomically) and return the SHA-256 of the bytes written."""
    req = urllib.request.Request(check_url(url), headers={"User-Agent": USER_AGENT})
    h = hashlib.sha256()
    tmp = out + ".part"
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            check_url(r.geturl())  # the final URL after redirects must be allowed too
            with open(tmp, "wb") as fh:
                for chunk in iter(lambda: r.read(1 << 20), b""):
                    h.update(chunk)
                    fh.write(chunk)
        os.replace(tmp, out)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return h.hexdigest()


def main(argv=None):
    d = (argv or sys.argv[1:])[0]
    cfg = config()["coast"]
    allow = set(cfg["gbopen_allow"])
    review = set(cfg["gbopen_review"])
    meta = {}
    for lvl in ("adm1", "adm2"):
        for a in json.load(open(f"{d}/{lvl}.json", encoding="utf-8")):
            meta.setdefault(a["boundaryISO"], {})[lvl] = a
    log = []
    for iso, m in sorted(meta.items()):
        if not isinstance(iso, str) or not re.fullmatch(r"[A-Z]{3}", iso):
            log.append({"iso": str(iso), "used": False, "reason": "invalid_boundaryISO"})
            continue
        pick = None
        for lvl in ("adm2", "adm1"):
            a = m.get(lvl)
            if a and a["boundaryLicense"] in allow:
                pick = (lvl, a)
                break
        if not pick:
            lic = {k: v["boundaryLicense"] for k, v in m.items()}
            reason = "needs_legal_review" if any(v in review for v in lic.values()) else "licence_not_allowed"
            log.append({"iso": iso, "used": False, "reason": reason, "licenses": lic})
            continue
        lvl, a = pick
        url = a["gjDownloadURL"].replace("https://github.com/wmgeolab/geoBoundaries/raw/",
                                         "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/")
        out = f"{d}/{iso}-{lvl}.geojson"
        try:
            check_url(url)
        except ValueError as e:
            log.append({"iso": iso, "used": False, "reason": "url_not_allowed", "error": str(e)})
            continue
        if os.path.exists(out):
            digest = sha256_file(out)
        else:
            try:
                digest = download(url, out)
            except Exception as e:  # recorded, never silently dropped
                log.append({"iso": iso, "used": False, "reason": "download_failed", "error": str(e)})
                continue
        log.append({"iso": iso, "used": True, "level": lvl.upper(), "boundaryID": a["boundaryID"],
                    "license": a["boundaryLicense"], "licenseSource": a["licenseSource"],
                    "source": a["boundarySource"], "year": a["boundaryYearRepresented"],
                    "buildDate": a.get("buildDate"), "url": url, "sha256": digest,
                    "downloadDate": datetime.date.today().isoformat()})
        print(iso, lvl, flush=True)
    json.dump(log, open(f"{d}/manifest.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("used", sum(x["used"] for x in log), "of", len(log))


if __name__ == "__main__":
    main()
