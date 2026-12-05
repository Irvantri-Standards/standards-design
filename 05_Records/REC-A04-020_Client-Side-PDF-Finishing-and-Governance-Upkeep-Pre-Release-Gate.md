# REC-A04-020 — Client-Side PDF Finishing and Governance Upkeep Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-020` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-28` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `C01 (v1.1.2)`, `C03 (v1.0.1)`, `D01 (v1.0.4)`, `D04 (v1.2.1)`, `E01 (v2.6.2)`, `E05 (v2.1.0)`, `Library-Index.md (v2.0.4)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.4)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `E05` | `MINOR` update to Clause `5.9.2`: allows authors to finish digital `PDF` exports offline inside the `HTML` Authoring Master (**Finish digital PDF**) or via `tools/pdf_finish.py`, closing `REC-A04-017` observation `U-01` | `v2.1.0` |
| `E01` | `ERRATA` update to Section 7 `TPL-E01-06` description for built-in **Finish digital PDF** and `E05 (v2.1)` (`A01 §5.5.7`) | `v2.6.2` |
| `TPL-E01-06` | Rebuilt from `tools/document-master/` with zero-dependency offline `pdf-finish.js` (ISO 32000-1 incremental updater) and **Finish digital PDF** control; pin unchanged | `E01 (v2.6)` |
| `PUB-04` | `MINOR` update to Step 6 documenting in-browser **Finish digital PDF** (no Python required) and refreshed Section 5 manifest | `v1.1.0` |
| `PUB-01`–`PUB-03` | `ERRATA` manifest refreshes citing `E01 (v2.6.2)`, `E05 (v2.1.0)`, and `Library-Index.md (v2.0.4)` (`PUB-01 v2.1.3`, `PUB-02 v2.1.2`, `PUB-03 v1.3.2`) | `v2.1.3` / `v2.1.2` / `v1.3.2` |
| `A01`–`E05` & `Library-Index.md` | Staggered Year-1 `Next Review` dates into five monthly series waves (all strictly `<=` original 6-month dates per `A01 §5.6.2`): Series A `2027-02-20`, B `2027-03-22`, C `2027-04-15`, D `2027-05-05`, E `2027-05-23` | `Library-Index.md (v2.0.4)` |
| `tools/` & CI | Wired `sync_pub01.py --check` into `library_checks.py` (`token-css`) and `Makefile`; added `tools/tests/test_pdf_finish.mjs` and Chromium E2E + `pypdf` preflight verification of browser-finished digital `PDF`s | — |

**Trigger.** Owner approved tackling roadmap items 3 (`REC-A04-017` observation `U-01`: eliminating the mandatory Python step for digital `PDF` finishing) and 4 (wiring `sync_pub01.py --check` into `library_checks.py` and staggering the May 2027 review crunch across Series `A`–`E`).

## 2. Method

* **Automated checks:** `python3 -m unittest discover -s tools/tests -v` (36 tests), `node tools/tests/test_pdf_finish.mjs` (5 suites covering classic `xref`, real 18-page Chromium fixture, `PDF` 1.5 `/XRef` stream + `PNG` Up predictor + `/ObjStm`, chained `/Prev`, and error guards), `make build-check`, and `CI` `library-checks` (all 15 checks including `pdf-preflight` and `press-export`).
* **Browser & PDF E2E:** `CI` `browser-e2e` runs `tools/e2e/verify_document_master.mjs` in Playwright Chromium, exports a live digital A4 `PDF`, finishes it in-browser via `#f-finish-pdf`, downloads the finished file, and verifies `/Title`, `/Author`, `/Lang` (`en-US`), `/ViewerPreferences /DisplayDocTitle`, `/Outlines`, and `library_checks.pdf_checks()` using `pypdf`.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 78 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.4) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 31 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 20 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 45 files scanned, 654 hex values against 24 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 175 tokens (74 colour) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 172 --is-* references resolved across 4 files |
| `contrast` | `B02-C5`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 42 required pairings, 6 informative, 9 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 130 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Verified in CI run `46177555091` (`pypdf`) |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | Verified in CI run `46177555091` (`pypdf`) |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 2 HTML templates measured; 1 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `TPL-E01-06` | `E05-C9`, `E01-C5`, `C03-C1`, `D04-C3` | Pass | Zero third-party scripts added (`pdf-finish.js` is first-party inline JS; template is `7.70 MB`); **Finish digital PDF** uses verb-object sentence case, announces status/errors via `#live` ARIA Live Region, validates page count, and passes all 8 Playwright E2E checks plus `pypdf` digital preflight in CI (`46177555070`). |
| `PUB-04 (v1.1.0)` | `A01-C10`, `C01-C2` | Pass | Step 6 documents **Finish digital PDF** with zero first-/second-person pronouns and zero contractions; Section 5 manifest cites `E01 (v2.6.2)`, `E05 (v2.1.0)`, and `Library-Index.md (v2.0.4)`. |
| `A01`–`E05` | `A01-C7`, `A01 §5.6.2` | Pass | All 23 `Next Review` dates verified `<=` original 6-month dates and synchronized between every standard header and `Library-Index.md` Section 4. |
| `tools/library_checks.py` | `D01-C3` | Pass | `check_token_css` executes `sync_pub01.check_drift()` on `PUB-01`; regression unit test `test_catches_pub01_drift` verified passing. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None. Upstream observation `U-01` from `REC-A04-017` is closed by `E05 (v2.1.0)` and `TPL-E01-06`.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46177555091`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46177555091) on commit `e1623a4` completed with `success` (`A04 §5.1.7`).
* **Browser E2E & Digital PDF Preflight:** The `CI` `browser-e2e` run [`46177555070`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46177555070) on commit `e1623a4` completed with `success`, verifying `AST-D03-02` WCAG 2.2 AA reflow, all 8 `TPL-E01-06` Playwright checks including in-browser **Finish digital PDF**, and `pypdf` + `library_checks.pdf_checks()` preflight with zero findings.
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
