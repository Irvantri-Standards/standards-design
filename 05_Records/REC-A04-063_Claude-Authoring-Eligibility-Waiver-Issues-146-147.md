# REC-A04-063 — Claude Authoring Eligibility Waiver for Issues 146 and 147

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-063` |
| **Record Type** | Waiver |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v3.0.0)` |
| **Expiry Date** | `2026-12-31` |

## 1. Waiver Request (`A04 (v1.3.0) §5.4.5`)

| # | Field | Value |
| :--- | :--- | :--- |
| 1 | Waiver ID | `REC-A04-063` |
| 2 | Requestor and Responsible Owner | Hary Irfantri |
| 3 | Target Scope | Two pull requests on `Irvantri-Standards/standards-design`, authored by `Claude (Code / Web)`: one for the remaining scope of issue `#146` and one for the remaining scope of issue `#147`, each with its tests, documentation, Governance Record and register rows. The `#146` pull request includes recording the runner defects listed in §2 in `REC-A04-062`. |
| 4 | Waived Clauses | `G01 (v3.0.0) §5.2.3` (author eligibility). `G01 (v3.0.0) §5.5.4` only for the pre-push repository check where `make` or the pinned toolchain is unavailable, with that stated in the pull request. |
| 5 | Objective Justification | No platform holds `verified` operations for these protected paths, and this infrastructure is needed to assess a platform. |
| 6 | Compensating Controls | See §3. |
| 7 | Remediation Plan | See §4. |
| 8 | Expiry Date | `2026-12-31`, or earlier when both pull requests are merged or closed. |
| 9 | Disposition and Sign-Off | `Approved`, `2026-12-12`, Hary Irfantri (Approver). Entered by `Claude (Code / Web)` on the Approver's chat instruction: "Do it all for me. I authorise you." `Closed`, `2026-12-12`, on the Approver's instruction (§7). |

## 2. Known Defects to Fix First

`.github/workflows/verify-full.yml` (merged in `#151`) has not been dispatched and SHALL NOT be used as evidence until fixed:

1. It sets `GITHUB_SHA` in a step, which GitHub does not allow to override, so evidence would name the wrong commit.
2. It takes the evidence tool, `Makefile` and requirements from the commit under test, contrary to its header.
3. Code under test runs before the evidence steps in the same job and can affect them.
4. A final evidence verification failure is suppressed with `|| true`.
5. Its guard tests match text and did not detect these.

## 3. Compensating Controls

* One branch and one pull request per issue; no commits to `main`.
* The record for each change is in the pull request that makes it.
* A complete `make check` with the pinned toolchain runs in CI on the head commit before merge.
* Each pull request lists every removed line or block, and the Change Reviewer confirms each removal (`G01 (v3.0.0) §5.2.4`, not waived).
* The Repository Owner reviews each diff and authorizes each merge separately, recorded before the merge (`H02 (v2.0.0) §5.8`).
* No permission, credential, setting or ruleset change.
* Each pull request discloses `REC-A04-063` and its expiry date (`A04 (v1.3.0) §5.4.8`).
* No capability, acceptance or registry assurance is granted or raised by this waiver.

## 4. Remediation Plan

1. Fix the defects in §2 as the first change under `#146`.
2. Assess `Claude (Code / Web)` under `G01 (v3.0.0) §5.2.11` before any further protected authoring.
3. Close this record when both pull requests are merged or closed.

## 5. Limits

This waiver does not cover `#148`, any other repository, or any merge. It does not cure or close findings `NC-01` to `NC-04` in `REC-A04-062`. `Claude (Code / Web)` drafted this text, so it benefits its drafter; the decision is the Approver's alone.

## 6. Findings

| ID | Severity | Finding | Owner | Due | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `NC-01` | Major | The pull request filing this record was prepared, committed and merged by `Claude (Code / Web)` on the Repository Owner's instruction, before this waiver was in force and outside its scope (`G01 (v3.0.0) §5.2.3`). | Hary Irfantri | `2027-01-01` | `Open` |

## 7. Closure

`Closed` on `2026-12-12` by the Approver, entered by `Claude (Code / Web)` on the instruction "Close REC-A04-063 and remove it from the active-waiver list, since #155 is merged and #156 is closed." `#155` merged and `#156` closed unmerged, so both pull requests in scope have ended. Finding `NC-01` in §6 is not closed by this.
