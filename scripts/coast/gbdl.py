# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""Download geoBoundaries gbOpen country files (ADM2, else ADM1) whose licence is on the configured allow-list.

Usage: python -m coast.gbdl <work_dir>
<work_dir> must hold the gbOpen metadata listings adm1.json and adm2.json from the geoBoundaries API
(https://www.geoboundaries.org/api/current/gbOpen/ALL/ADM1/ and .../ADM2/). Every decision is written to
<work_dir>/manifest.json: used files with licence, licence source and URL; skipped countries with the reason.
The allow-list lives in config/pipeline.toml [coast] gbopen_allow; licences in gbopen_review / gbopen_exclude are
never downloaded unless a maintainer moves them to the allow-list after a documented legal review.
"""
import datetime
import json
import os
import sys
import urllib.request

from twd.download import USER_AGENT
from twd.paths import config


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
        if not os.path.exists(out):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(req, timeout=300) as r, open(out, "wb") as fh:
                    fh.write(r.read())
            except Exception as e:  # recorded, never silently dropped
                log.append({"iso": iso, "used": False, "reason": "download_failed", "error": str(e)})
                continue
        log.append({"iso": iso, "used": True, "level": lvl.upper(), "boundaryID": a["boundaryID"],
                    "license": a["boundaryLicense"], "licenseSource": a["licenseSource"],
                    "source": a["boundarySource"], "year": a["boundaryYearRepresented"],
                    "buildDate": a.get("buildDate"), "url": url,
                    "downloadDate": datetime.date.today().isoformat()})
        print(iso, lvl, flush=True)
    json.dump(log, open(f"{d}/manifest.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("used", sum(x["used"] for x in log), "of", len(log))


if __name__ == "__main__":
    main()
