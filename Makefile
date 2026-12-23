PYTHON ?= python3
VENV := .venv
VENV_PY := $(VENV)/$(if $(filter Windows_NT,$(OS)),Scripts/python.exe,bin/python)
PY := $(if $(wildcard $(VENV)/bin/python3),$(VENV)/bin/python3,$(if $(wildcard $(VENV)/Scripts/python.exe),$(VENV)/Scripts/python.exe,$(PYTHON)))

.PHONY: help setup lint test check build build-check build-dist sync-skills

help: ## Show available targets
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  %-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Create .venv and install Python tooling dependencies
	$(PYTHON) -m venv $(VENV)
	$(VENV_PY) -m pip install --require-hashes -r 08_Tools/requirements-pip.txt
	$(VENV_PY) -m pip install --require-hashes -r 08_Tools/requirements.txt

lint: ## Lint (ruff) and type-check (mypy) 08_Tools/ (H01 §5.4.3)
	$(PY) -m ruff check
	$(PY) -m mypy

test: ## Run all Python and Node unit tests
	$(PY) -m unittest discover -s 08_Tools/tests -v
	node 08_Tools/tests/test_pdf_finish.mjs
	node --test 08_Tools/platform-neutrality/*.test.mjs

check: lint test build-check ## Run lint, type check, unit tests, drift guards, and all 15 library checks
	$(PY) 08_Tools/library_checks.py --report-dir check-report

build: ## Regenerate all derived artifacts from source
	$(PY) 08_Tools/build_tokens_css.py
	$(PY) 08_Tools/build_readme.py
	$(PY) 08_Tools/sync_pub01.py
	$(PY) 08_Tools/sync_skills.py

build-check: ## Verify all generated artifacts are drift-free
	$(PY) 08_Tools/build_tokens_css.py --check
	$(PY) 08_Tools/build_readme.py --check
	$(PY) 08_Tools/sync_pub01.py --check
	$(PY) 08_Tools/sync_skills.py --check

sync-skills: ## Mirror .agents/skills into .claude/skills
	$(PY) 08_Tools/sync_skills.py

build-dist: ## Build @irvantri/design-system (CSS, TypeScript, Tailwind v3/v4) in dist/
	$(PY) 08_Tools/build_tokens_exports.py --out-dir dist
