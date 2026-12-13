# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
"""geoBoundaries downloads: ISO codes are validated, URLs are https on an allow-list, and each file's digest is kept."""
import hashlib
import json

import pytest
from coast import gbdl


def test_gbdl_validates_iso_and_hosts_and_records_sha256(tmp_path):
    def entry(iso, url):
        return {"boundaryISO": iso, "boundaryLicense": "Public Domain", "boundaryID": f"{iso}-ADM1",
                "licenseSource": "x", "boundarySource": "x", "boundaryYearRepresented": "2020",
                "gjDownloadURL": url}

    good = "https://github.com/wmgeolab/geoBoundaries/raw/abc/releaseData/gbOpen/TUR/ADM1/x.geojson"
    (tmp_path / "adm1.json").write_text(json.dumps([
        entry("TUR", good),
        entry("../x", good),
        entry("GRC", "http://github.com/wmgeolab/geoBoundaries/raw/abc/x.geojson"),
        entry("CYP", "https://example.com/x.geojson"),
    ]), encoding="utf-8")
    (tmp_path / "adm2.json").write_text("[]", encoding="utf-8")
    cached = tmp_path / "TUR-adm1.geojson"
    cached.write_bytes(b'{"type":"FeatureCollection","features":[]}')
    gbdl.main([str(tmp_path)])
    log = {x["iso"]: x for x in json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))}
    assert log["TUR"]["used"] and log["TUR"]["sha256"] == hashlib.sha256(cached.read_bytes()).hexdigest()
    assert log["TUR"]["url"].startswith("https://media.githubusercontent.com/")
    assert log["../x"]["reason"] == "invalid_boundaryISO"
    assert log["GRC"]["reason"] == "url_not_allowed" and log["CYP"]["reason"] == "url_not_allowed"
    assert not list(tmp_path.glob("*.part"))
    with pytest.raises(ValueError):
        gbdl.check_url("https://media.githubusercontent.com:8443/x")
