# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
import copy
import json

import jsonschema
import pytest

from twd import validate
from twd.paths import load_json


def test_repository_validates():
    assert validate.check() == []


@pytest.mark.parametrize("doc,schema", [("manifests/sources.json", "manifests/schema/sources.schema.json"),
                                        ("manifests/datasets.json", "manifests/schema/dataset-record.schema.json")])
def test_schema_valid(doc, schema):
    jsonschema.Draft202012Validator(load_json(schema)).validate(load_json(doc))


def test_schema_rejects_missing_licence():
    doc = copy.deepcopy(load_json("manifests/datasets.json"))
    del doc["datasets"][0]["licence"]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(doc, load_json("manifests/schema/dataset-record.schema.json"))


def test_schema_rejects_oversized_committed_file():
    doc = copy.deepcopy(load_json("manifests/datasets.json"))
    doc["datasets"][0]["files"][0]["bytes"] = 6 * 1024 * 1024
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(doc, load_json("manifests/schema/dataset-record.schema.json"))


def test_every_dataset_has_required_provenance_fields():
    required = {"original_provider", "source_url", "licence", "source_version", "download_date",
                "modification_history", "attribution", "redistribution", "processing", "derivative_database"}
    for d in load_json("manifests/datasets.json")["datasets"]:
        assert required <= d.keys(), d["id"]
        assert d["licence"]["licence_url"].startswith("https://"), d["id"]


def test_blocked_and_script_only_datasets_commit_no_data():
    for d in load_json("manifests/datasets.json")["datasets"]:
        if d["status"] in ("candidate-blocked", "script-only"):
            assert d["files"] == [], d["id"]
            assert d["redistribution"]["permitted"] == "no", d["id"]


def test_odbl_datasets_are_marked_derivative_databases():
    for d in load_json("manifests/datasets.json")["datasets"]:
        if "ODbL-1.0" in d["licence"]["spdx"]:
            assert d["derivative_database"]["status"] == "odbl-derivative-database"
            assert "OpenStreetMap" in d["attribution"]["text"]


def test_release_asset_urls_are_labelled_placeholders():
    for d in load_json("manifests/datasets.json")["datasets"]:
        for a in d.get("release_assets", []):
            assert "placeholder" in a["url_status"] or d["status"] == "candidate-blocked"


def test_published_sources_are_pinned():
    srcs = {s["id"]: s for s in load_json("manifests/sources.json")["sources"]}
    for d in load_json("manifests/datasets.json")["datasets"]:
        if d["status"].startswith("published"):
            for ref in d["sources"]:
                assert srcs[ref["source_id"]]["sha256"], ref["source_id"]


def test_raster_manifests_match_grid(root):
    grid = json.loads((root / "geometry/grid-mercator-v1.json").read_text())
    lay = grid["raster_layout"]
    for d in ("terrain/natural-earth-1-hr", "relief/natural-earth-sr-hr", "satellite/nasa-blue-marble-ng"):
        m = json.loads((root / d / "manifest.json").read_text())
        t = m["tiles"]
        assert (t["tile"], t["cols"], t["rows"], t["width"], t["height"]) == (
            lay["tile"], lay["detail_cols"], lay["detail_rows"], lay["detail_width_px"], lay["detail_height_px"])
        assert t["rows"] == -(-t["height"] // t["tile"])
        assert m["overview"]["width"] == 4096 and abs(m["overview"]["height"] - 4096 * 6943 / 8192) <= 1
