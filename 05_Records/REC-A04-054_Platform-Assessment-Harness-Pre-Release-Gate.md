# REC-A04-054 — Platform Assessment Harness Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-054` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v3.0.0)`, `Library-Index.md (v2.5.14)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.14)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/platform-assessment/` | New trusted evaluator (`assessment.py`), synthetic fixture template, README with procedure | issue `#128` |
| `.github/workflows/platform-assessment.yml` | New dispatch-only, `main`-only, read-only evaluator workflow | R2 path |
| `tools/tests/test_platform_assessment.py` | 23 tests: success, failure, blocked, tampered report, out-of-scope paths, unavailable dispatch, secrets, workflow boundary | n/a |
| `Library-Index.md`, `README.md` | Register this record | `Library-Index.md v2.5.14` |

**Trigger.** Issue `#128` under the Owner-approved program (`2026-12-12`): a bounded, reproducible assessment path inside Standards Design, with no new repository. No standard, template, or pin changes, so no version is gated; this record covers the new tooling and workflow.

**Choices recorded here (`G01 §5.7.3`).** (1) The evaluator is standard-library Python run from `main`; it reads the candidate's changed-file list and report as data only and never runs candidate content. (2) Its verdicts are `ACCEPTABLE_FOR_REVIEW` and `REJECTED`; it sets no assurance and registers nothing (`G01 §5.2.8`). (3) The manifest must be merged to `main` before an assessment starts, so scope, baseline, fixture digest and Owner citation are the approved copy and not the candidate's. (4) The only path an assessment pull request may change is `fixtures/<ID>/`; this is a detection control and the README says so. (5) The workflow is `workflow_dispatch` only, runs only from `main`, holds `contents: read` and `pull-requests: read`, uses no secrets, and has no tag, release, Drive, or deploy step; a test asserts this. (6) The report digest detects alteration but is not a signature. (7) Result artifacts are kept 90 days as a placeholder until `#122` and `#125` fix retention and the durable location. (8) Cleanup of assessment branches and pull requests is a named Owner-authorized step, not automatic.

**Not verified here.** The workflow cannot be dispatched until it is on `main`, so its live behavior (API fetches, artifact upload, run identity fields) is untested; the unit tests cover the evaluator and the workflow text only. No candidate has been assessed and no registration changes.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** *List any browser, PDF, or manual checks performed.*

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 133 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.14) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 53 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 171 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Workflow boundary | Unit tests | Pass | Dispatch-only, `main`-only, read permissions only, no secrets, actions pinned to full SHAs, no `${{ }}` in run blocks, no candidate checkout |
| Harness outside Drive mirror | Unit test | Pass | `tools` is not in `publish_drive.py` `ACTIVE_TOP` |
| Existing checks intact | `make check` | Pass | No existing workflow or check file edited |
| Live dispatch | Not measured | n/a | Requires the workflow on `main`; first run is the Owner-authorized pilot |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48922967080`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48922967080) on commit `ddcc796` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
