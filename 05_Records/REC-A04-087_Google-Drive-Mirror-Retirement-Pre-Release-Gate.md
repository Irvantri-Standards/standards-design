# REC-A04-087 — Google Drive Mirror Retirement Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-087` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-20` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v5.0.0)`, `A02 (v6.0.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, `G01 (v4.4.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.7.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.7.0)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `A01` | Retire Google Drive Distribution Mirror and `99_Archive/` Cold Archive (`§1`, `§2.1`, `§4`, `§5.5.3`–`§5.5.7`, `§5.7.2`–`§5.7.3`, `§5.9`, `A01-C6`, `A01-C11`); designate Git commit history and annotated `register-vX.Y.Z` release tags as the sole canonical historical record | `v5.0.0` (`Major`) |
| `A02` | Retire Google Drive mirror layout, Drive-only `90`–`99` root directories, and `99_Archive/` filename suffix rules (`§2.1`–`§2.2`, `§4`, `§5.4.2`–`§5.4.3`, `§5.5.1`, `§5.5.5`, `§5.6`, `A02-C3`, `A02-C5`, `A02-C6`) | `v6.0.0` (`Major`) |
| `A04` | Replace the `99_Archive/` Scheduled Consistency Review check in `§5.1.3` with Git history and annotated `register-vX.Y.Z` release-tag integrity | `v2.0.0` (`Major`) |
| `C02` | Remove the retired `99_Archive/` path replacement from Clause `5.5.1` prohibited-prefix table | `v2.0.0` (`Major`) |
| `E02` | Replace `99_Archive/` filename-suffix archival rule (`§2.1`, `§5.4.1`, `E02-C5`) with Git history and annotated release-tag preservation | `v2.0.0` (`Major`) |
| `PUB-01`–`PUB-05` | Synchronize headers, Precedence Notices, Source Manifests, Revision Histories, and colophons to `A01 (v5.0.0)`, `A02 (v6.0.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)`, and `Library-Index.md (v2.7.0)`; update `PUB-01` deprecation dialog copy and `PUB-04` Section 1 retirement note | `PUB-01 (v2.2.17)`, `PUB-02 (v2.15.1)`, `PUB-03 (v1.6.6)`, `PUB-04 (v1.4.1)`, `PUB-05 (v1.13.1)` |
| Workflows, Tools & Tests | Remove 6 `.github/workflows/drive-*.yml` workflows, 16 Drive-only Python modules in `08_Tools/`, 17 Drive-only unit test files in `08_Tools/tests/`, `08_Tools/drive-publication/README.md`, and `Makefile` `publish-dry`/`publish` targets; remove retired `publish_drive.py` assertion in `test_platform_assessment.py` | Issue `#283` |
| Operating Rules, Skills & Docs | Update `AGENTS.md` (`122/150` lines), `08_Tools/platform-registry/registry.json`, `README.md`, `.github/assets/readme/*.svg`, `CONTRIBUTING.md`, `.github/pull_request_template.md`, `.agents/skills/` (mirrored to `.claude/skills/`), `07_Documentation/`, `08_Tools/README.md`, `08_Tools/release-prep/README.md`, `08_Tools/tests/README.md`, and `Library-Index.md` | `Library-Index.md (v2.7.0)` |

**Trigger & Decision Recorded (`G01 §5.7.3`).** Issue `#283`. On `2026-12-20`, after `drive-mirror.yml` failed on `555b987` (run `50629688007`) and authorized read-only diagnostics (`50631511772`, `50631548122`) confirmed an OAuth token exchange failure, the Repository Owner evaluated the ongoing maintenance and security footprint of the Drive mirror (`9,265` lines across `39` workflow, Python tool, and test files plus a stored full-Drive-scope OAuth refresh token for an already-public GitHub repository) and decided to retire both the Google Drive Distribution Mirror and the `99_Archive/` Cold Archive entirely. GitHub `main`, canonical Git commit history, and automatic annotated `register-vX.Y.Z` release tags (`tag-release.yml`) now serve as the sole authoritative and historical record. This record supersedes the Drive mirror and Cold Archive provisions of `REC-A04-016`, `REC-A04-060`, `REC-A04-070`, `REC-A04-071`, and `REC-A04-072`; closed historical records remain unmodified for provenance. Repository-owner cloud/secret teardown (`DRIVE_MIRROR_ENABLED`, `drive_publication` secrets, Google OAuth/WIF, and freezing/archiving the Drive folder) remains Repository Owner-only per `H02 §5.7.1`.

## 2. Method

* **Automated check:** `.venv\Scripts\python.exe -m ruff check`, `.venv\Scripts\python.exe -m mypy` (`44` source files), `.venv\Scripts\python.exe -m unittest discover -s 08_Tools/tests -v` (full remaining Python test suite green on Windows after removing POSIX-only Drive-mirror tests; `2` Windows symlink tests skipped where OS symlink privilege is absent), `node 08_Tools/tests/test_pdf_finish.mjs` (`6/6` pass), all four `build-check` drift guards (`build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check`), and `.venv\Scripts\python.exe 08_Tools/library_checks.py --report-dir check-report` (`16/16` checks passed, `0` failing findings). Full Linux `make check` runs in `CI` `library-checks`.
* **Additional measurements:** `git grep` stale-text audit across tracked files (`G01 §5.7.2`), `AGENTS.md` line-count verification (`122/150` lines), `A01-C4` normative verb/testability inspection across `A01`, `A02`, `A04`, `C02`, and `E02`, and `test_docs_paths.py` retired-path verification. Section 3 records the automated snapshot taken immediately before registering `REC-A04-087`; post-registration re-verification confirmed `0` failing findings.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 166 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.7.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 84 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 80 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 408 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `A01 (v5.0.0)`, `A02 (v6.0.0)`, `A04 (v2.0.0)`, `C02 (v2.0.0)`, `E02 (v2.0.0)` | `A01-C4`, `A01-C5`, `A01-C6`, `A01-C11`, `A02-C5`, `A02-C6` | Pass | All five standards incremented `MAJOR` per `A01 §5.5.3` because mandatory `SHALL`/`SHALL NOT` clauses governing the Drive mirror and `99_Archive/` Cold Archive were altered or retired; clause numbering (`A01 §5.9.4`, `A02 §5.7`, `E02 §5.4.2`) was preserved via explicit retired markers so existing cross-references stay valid; zero prohibited synonyms (`MUST`/`WILL`/`REQUIRED`). |
| Drive removal & stale-text search (`G01 §5.7.2`) | `G01-C7`, `A02-C5` | Pass | Removed 40 Drive-only files (6 workflows, 16 Python tools, 17 tests, `08_Tools/drive-publication/README.md`). `git grep` across active tracked files confirmed zero remaining active Drive-sync or `99_Archive/` instructions outside explicit retirement clauses, historical revision logs, pre-retirement `Deprecated` provenance rows (`E01`/`E04`/`Library-Index.md`), closed `05_Records/`, ephemeral `07_Documentation/99_Plans/`, and an unchanged informative mention in `G02 §2.1` (outside issue `#283` scope). |
| `AGENTS.md`, skills, docs, SVGs, `PUB-01`–`PUB-05` | `A01-C10`, `G01-C8`, `G01-C9`, `B02-C1` | Pass | `AGENTS.md` stays at `122/150` lines; `.claude/skills/` synced byte-identically from `.agents/skills/` via `08_Tools/sync_skills.py`; all 4 README SVGs updated within `B02` palette (`palette` pass); `test_docs_paths.py`, `test_agent_shims.py`, and `test_platform_registry.py` passed; all 5 `PUB-` manifests synchronized to `v2.7.0`. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`50635382543`](https://github.com/Irvantri-Standards/standards-design/actions/runs/50635382543) on commit `a5dafcd` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
