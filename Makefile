VENV := .venv
PY := $(if $(wildcard $(VENV)/bin/python3),$(VENV)/bin/python3,$(if $(wildcard $(VENV)/Scripts/python.exe),$(VENV)/Scripts/python.exe,python3))

.PHONY: help setup lint test check build build-check build-dist sync-skills publish-dry publish

help: ## Show available targets
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  %-14s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Create .venv and install Python tooling dependencies
	python3 -m venv $(VENV)
	$(VENV)/bin/python -m pip install --require-hashes -r tools/requirements-pip.txt
	$(VENV)/bin/python -m pip install --require-hashes -r tools/requirements.txt

lint: ## Lint (ruff) and type-check (mypy) tools/ (H01 §5.4.3)
	$(PY) -m ruff check
	$(PY) -m mypy

test: ## Run all Python and Node unit tests
	$(PY) -m unittest discover -s tools/tests -v
	node tools/tests/test_pdf_finish.mjs

check: lint test build-check ## Run lint, type check, unit tests, drift guards, and all 15 library checks
	$(PY) tools/library_checks.py --report-dir check-report

build: ## Regenerate all derived artifacts from source
	$(PY) tools/build_tokens_css.py
	$(PY) tools/build_readme.py
	$(PY) tools/sync_pub01.py
	$(PY) tools/sync_skills.py

build-check: ## Verify all generated artifacts are drift-free
	$(PY) tools/build_tokens_css.py --check
	$(PY) tools/build_readme.py --check
	$(PY) tools/sync_pub01.py --check
	$(PY) tools/sync_skills.py --check

sync-skills: ## Mirror .agents/skills into .claude/skills
	$(PY) tools/sync_skills.py

build-dist: ## Build @irvantri/design-system (CSS, TypeScript, Tailwind v3/v4) in dist/
	$(PY) tools/build_tokens_exports.py --out-dir dist

publish-dry: ## Preview Google Drive one-way mirror changes (no mutations)
	$(PY) tools/publish_drive.py --dry-run

publish: ## Retired: merges to main publish automatically via drive-mirror.yml; use publish-dry to preview
	@echo "publish is retired: pushes to protected main publish automatically (drive-mirror.yml). Use make publish-dry to preview." >&2; exit 1
