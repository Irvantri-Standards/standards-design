# REC-A04-080 — Controlled Documentation and Tools Layers Migration Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-080` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-14` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A02 (v5.0.0)`, `A04 (v1.3.0)`, `Library-Index.md (v2.6.1)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.6.1)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `07_Documentation/` | Migrated `docs/` to `07_Documentation/`, moved `superpowers/` to `99_Plans/`, and added root/chapter/plan `README.md` hubs with lockups and breadcrumbs (`A02 §5.5.6`) | `REC-A04-078` (`issue #247`) |
| `08_Tools/` | Migrated `tools/` to `08_Tools/`, added missing `e2e/`, `pdf-finish/`, and `tests/` `README.md` guides, updated workflow/tool/skill paths, and regenerated `AST-D01-02` / `PUB-01` token CSS (`A02 §5.5.7`) | `REC-A04-078` (`issue #247`) |
| `publish_drive.py` & `library_checks.py` | Expanded Drive mirror scope `ACTIVE_TOP` to eight controlled layers (`01_Standards/`–`08_Tools/`) with `__pycache__`/`.pyc` exclusion in `local_tree()` and enforced `layer-readmes` plus `07_Documentation`/`08_Tools` checks (`A01 §5.9.3`, `A02 §5.5.6`–`§5.5.7`) | `A01 (v4.0.0)`, `A02 (v5.0.0)` |
| `Library-Index.md` & `README.md` | Registered `07_Documentation/README.md`, `08_Tools/README.md`, and `REC-A04-080`, synced `README.md`, and updated structure diagrams | `v2.6.1` |

**Trigger.** Issue `#247` executing the staged migration and eight-layer Drive mirror cutover defined by `REC-A04-078`, `A01 (v4.0.0)`, and `A02 (v5.0.0)`.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report`, `python3 -m unittest discover -s 08_Tools/tests -v`, `node 08_Tools/tests/test_pdf_finish.mjs`, `ruff check 08_Tools`, and `build-check` (`build_tokens_css.py --check`, `sync_pub01.py --check`, `build_readme.py --check`, `sync_skills.py --check`).
* **Additional measurements:** Verified Git renames (`docs` -> `07_Documentation`, `tools` -> `08_Tools`, `superpowers` -> `99_Plans`), `publish_drive.local_tree()` tracking eight controlled layers excluding untracked/cache files, and preserved non-migrated historical/external references in `05_Records/`, `06_Dependencies/`, vendored `archify`, `product-inspections.json`, and commit-pinned `registry.json` URLs.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 159 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.6.1) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 77 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 80 files scanned, 1064 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 382 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `07_Documentation/` & `08_Tools/` hubs | `layer-readmes`, `links` | Pass | Verified 18 README/entry files (`07_Documentation/`, `08_Tools/`, `CONTRIBUTING.md`) carry theme-adaptive lockups, breadcrumbs, and compliant naming, and 382 relative links resolve. |
| Drive mirror 8-layer cutover | `A01 §5.9.3`, `A01-C11` | Pass | Verified `publish_drive.ACTIVE_TOP` covers `01_Standards`–`08_Tools` and `local_tree()` excludes `__pycache__`/`.pyc` while detecting untracked/ignored files across all 8 layers. |
| Workflows, skills & docs paths | `A02-C5` | Pass | Verified `.github/`, `Makefile`, `pyproject.toml`, `AGENTS.md`, `README.md`, `CONTRIBUTING.md`, and `.agents/`/`.claude/` skill mirrors pass `sync_skills.py --check`, `build_readme.py --check`, and `test_docs_paths.py`. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49225358727`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49225358727) on commit `ba9a35e` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
