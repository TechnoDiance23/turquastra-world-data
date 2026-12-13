# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
from twd import catalogue


def test_generated_doc_tables_are_current():
    assert catalogue.main(["--check"]) == 0
