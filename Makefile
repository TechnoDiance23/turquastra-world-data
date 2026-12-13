# SPDX-FileCopyrightText: 2026 Mehmet Timur AKGÜL
# SPDX-License-Identifier: AGPL-3.0-only
PY ?= python3
.PHONY: test validate docs admin1 water lint release-check

test:
	$(PY) -m pytest

validate:
	cd scripts && $(PY) -m twd.validate

docs:
	cd scripts && $(PY) -m twd.catalogue

admin1:
	cd scripts && $(PY) -m twd.admin1

water:
	cd scripts && $(PY) -m twd.water

lint:
	reuse lint
	cd scripts && $(PY) -m twd.catalogue --check

release-check:
	cd scripts && $(PY) -m twd.validate --dist ../dist/$(VERSION)
