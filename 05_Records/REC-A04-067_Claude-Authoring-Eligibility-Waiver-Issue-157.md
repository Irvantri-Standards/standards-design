# REC-A04-067 — Claude Authoring Eligibility Waiver for Issue 157

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-067` |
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
| 1 | Waiver ID | `REC-A04-067` |
| 2 | Requestor and Responsible Owner | Hary Irfantri |
| 3 | Target Scope | One pull request on `Irvantri-Standards/standards-design`, authored by `Claude (Code / Web)`: the `G01 (v4.0.0)` revision for issue `#157` with its synchronized templates, skill, `AGENTS.md`, publications, records and register. It also records the closure of `REC-A04-063` on the Approver's instruction. The registry router and its tests are not covered. |
| 4 | Waived Clauses | `G01 (v3.0.0) §5.2.3` (author eligibility). `G01 (v3.0.0) §5.5.4` only for the pre-push repository check where `make` or the pinned toolchain is unavailable, with that stated in the pull request. |
| 5 | Objective Justification | No platform holds `verified` operations for these paths, and the revision that removes that requirement cannot be authored while it applies. |
| 6 | Compensating Controls | One branch and one pull request; no commit to `main`; the pull request lists what it removes or replaces (`G01 (v3.0.0) §5.2.4`, not waived); required checks pass before merge; the Repository Owner reviews the diff and merges or separately authorizes the merge (`H02 (v2.0.0) §5.8`); no permission, credential, setting or ruleset change. |
| 7 | Remediation Plan | Merge or close the pull request, then close this record. No further authoring relies on this waiver. |
| 8 | Expiry Date | `2026-12-31`, or earlier when the pull request is merged or closed. |
| 9 | Disposition and Sign-Off | `Approved`, `2026-12-12`, Hary Irfantri (Approver). Entered by `Claude (Code / Web)` on the Approver's chat reply "Yes, approve waiver". `Closed`, `2026-12-12`, on the Approver's instruction (§4). |

## 2. How It Was Approved

The Approver replied to this question: "Do you approve a new waiver limited to the #157 pull request, so that I can commit and open it?" This record was written after that reply and is filed in the pull request it covers. It grants no capability, assurance or merge authority.

## 3. Findings

| ID | Severity | Finding | Owner | Due | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `NC-01` | Major | The waiver was approved on a one-line description; its record was written afterwards, filed in the pull request it covers, and is not on `main` while that work is committed (`A04 (v1.3.0) §5.4.5`). | Hary Irfantri | `2027-01-01` | `Open` |

## 4. Closure

`Closed` on `2026-12-12` by the Approver, entered by `Claude (Code / Web)` on the instruction "Complete REC-A04-067 closure and remove its active-waiver listing. Its early termination condition was met when #158 merged." The one pull request in scope, `#158`, merged on `2026-12-12` at `b3c380b`, which ended this waiver under §1 item 8. The later registry change for `#157` (`#159`) did not rely on it: it was authored under `G01 (v4.0.0) §5.2.3` and `§5.2.15`. Finding `NC-01` in §3 is not closed by this.
