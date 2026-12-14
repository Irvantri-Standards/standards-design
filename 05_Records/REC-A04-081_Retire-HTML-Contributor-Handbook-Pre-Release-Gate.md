# REC-A04-081 — Retire HTML Contributor Handbook Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-081` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-14` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A02 (v5.0.0)`, `A04 (v1.3.0)`, `Library-Index.md (v2.6.2)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.6.2)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `07_Documentation/` | Consolidated all 12 handbook topics, worked examples, and workflow/risk Mermaid diagrams into chapters `01_Getting-Started/`–`05_Release-and-Publication/`, updated `07_Documentation/README.md`, and retired `07_Documentation/contributor-handbook.html` | `A02 §5.5.6` |
| `CONTRIBUTING.md` & `README.md` | Kept `CONTRIBUTING.md` as the slim GitHub front-door entrypoint pointing to `07_Documentation/` Markdown chapters and removed raw-HTML download instructions | `v2.6.2` |
| `Library-Index.md` | Updated the `07_Documentation` Section 8 hub summary, registered `REC-A04-081`, and synced `README.md` | `v2.6.2` |

**Trigger.** Repository Owner decision to retire the redundant hand-maintained HTML contributor handbook (`07_Documentation/contributor-handbook.html`) and consolidate contributor guidance into `CONTRIBUTING.md` and `07_Documentation/01_`–`05_` Markdown chapters to eliminate drift.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report`, `test_docs_paths.py`, `test_library_checks.py`, `ruff check 08_Tools`, and `build-check` (`build_tokens_css.py --check`, `sync_pub01.py --check`, `build_readme.py --check`, `sync_skills.py --check`).
* **Additional measurements:** Verified with `git grep -n "contributor-handbook"` that zero active documentation, tool, or index references remain (leaving historical `REC-A04-078` and `07_Documentation/99_Plans/plans/2026-12-14-contributors.md` intact per `A04 §5.5.3`).

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 160 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.6.2) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 78 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 79 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 411 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `07_Documentation/01_`–`05_` & `CONTRIBUTING.md` | `layer-readmes`, `links` | Pass | Verified 18 README/entry files pass lockup/breadcrumb/naming rules and 411 relative references resolve cleanly after removing `contributor-handbook.html`. |
| Active reference cleanup | `A02-C5`, `A04 §5.5.3` | Pass | Confirmed `git grep` finds `contributor-handbook` only in immutable historical record `REC-A04-078` and archived plan `99_Plans/plans/2026-12-14-contributors.md`. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49230440553`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49230440553) on commit `ed52b0f` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
