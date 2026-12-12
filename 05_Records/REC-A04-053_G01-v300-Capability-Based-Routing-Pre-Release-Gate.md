# REC-A04-053 — G01 v3.0.0 Capability-Based Routing Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-053` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v3.0.0)`, `Library-Index.md (v2.5.13)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.13)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | `5.2` rewritten around nine Capability Codes with operation qualifiers, operating modes, and assurance states; new `5.2.6`–`5.2.14`; `5.5.4`, `G01-C2`, `G01-C12`, and `§4` definitions revised; clause numbers `5.2.1`–`5.2.5` kept | `v3.0.0` (MAJOR) |
| `TPL-G01-01` to `TPL-G01-11` | Re-pinned; `01`, `02`, `03`, `09`, `10`, `11` and `.github/ISSUE_TEMPLATE/task.md` updated for the new operation format | `G01 (v3.0)` |
| `PUB-02`, `PUB-05` | Re-pinned; `PUB-05` Section 6 capability guidance rewritten | `PUB-02 v2.9.0`, `PUB-05 v1.7.0` |
| `AGENTS.md`, `Library-Index.md`, `README.md` | Conformance version and synchronized register and build outputs | `Library-Index.md v2.5.13` |

**Trigger.** Issue `#121` under the Owner-approved program (plan revision 3, "I approve. Proceed.", `2026-12-12`): routing by operation, mode and assurance instead of five platform-bound codes.

**Choices recorded here (`G01 §5.7.3`).** (1) `MAJOR`, not `MINOR`: the old `5.2.1` said the five codes are the only codes, so replacing them changes a `SHALL` clause (`A01 §5.5.3`); dependent templates were re-pinned in the same release. (2) Clause numbers `5.2.1`–`5.2.5` are kept so existing citations in `PUB-05`, templates, and records stay valid. (3) Migration Date `2027-03-05`, the Conformance Date: legacy five-code rows stay readable until then through the `G01 §5.2.14` mapping but are read as `unverified`, so no platform is grandfathered into `verified`. (4) `AGENTS.md` platform rows are not migrated here; each moves when its assessment report is accepted (`G01 §5.2.11`). (5) A registry entry never grants permission (`G01 §5.2.8`); `H02` and the Repository Owner's authorization still decide what may be done. (6) Machine-readable registry and validators are left to issue `#125`; this release defines only the contract (`G01 §5.2.13`).

**Routing cases (issue `#121` acceptance).** The clauses give these outcomes:

| Case | Outcome | Clause |
| :--- | :--- | :--- |
| Platform has the operation but the issue does not authorize it | Stop and report; capability is not permission | `5.2.3`, `5.2.8` |
| Operation listed but no accepted report | Row reads `unverified`; used only where the issue allows `conditional` | `5.2.3`, `5.2.8` |
| `CI:github-actions:read` verified, `dispatch` not | A dispatch task is routed elsewhere or split; a run result is never claimed from a dispatch that was not observed | `5.2.6` |
| Whole-file replacement without `EDIT:patch` verified | Allowed only with every removed line disclosed and reviewed | `5.2.4`, `5.2.10` |
| `PREVIEW:static` where `PREVIEW:live` is needed | Not a live preview; route to a platform with `PREVIEW:live` | `5.2.2`, `5.2.6` |
| Automation asks to merge, roll back, or change settings | Prohibited in every mode | `5.2.9`, `5.1.2` |

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `make check` (lint, type check, unit tests, `build-check`, `library_checks.py`) on the change set; `python3 tools/pr_body_check.py` on the pull request body. No browser or PDF measurement applies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 132 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.13) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 52 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 170 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `G01` MAJOR re-pin complete | `pin-sync` | Pass | All 47 pins agree with governing versions; `TPL-G01-01`–`11` read `Approved` at `G01 (v3.0)` in `G01 §7` and `Library-Index.md` |
| Publications cite live `G01` | `pub-manifest` | Pass | `PUB-02 v2.9.0` and `PUB-05 v1.7.0` cite `G01 (v3.0.0)`; the two stale-reference findings seen after the bump are cleared |
| Clause numbers preserved | Reviewer judgment | Pass | `G01 §5.2.1`–`§5.2.5` still exist with the same subjects; cited from `PUB-05` and templates without renumbering |
| No grandfathering | Reviewer judgment | Pass | `G01 §5.2.14` reads legacy codes as `unverified`; no platform row is marked `verified` by this release |
| `AGENTS.md` within limit | `G01-C8` | Pass | Line count below 150 |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48921941265`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48921941265) on commit `0c1a0ee` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
