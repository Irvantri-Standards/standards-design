# REC-A04-068 — Repository-First Delivery Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-068` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v4.1.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.24)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.24)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Repository-first delivery and retrievable checkpoints (§5.5.11 and G01-C5) | `v4.1.0` |

**Trigger.** Issue #163 records the Owner’s request to standardize repository-first handoff. The new clause applies prospectively and preserves existing verification, confidentiality, publication and authorization requirements. A01 §5.5.4 classifies this additive change as Minor.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** Review the issue checkpoint, template and skill references, version pins, and the #157 and #162 repository handoffs.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| Full pinned local `make check` and the exact PR CI run | — | Pending | — |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Repository checkpoints | G01-C5 | Checked | Recovered the four-file #163 patch from its issue and the five-file #162 checkpoint from its issue comment. Both applied against the reviewed working baseline. #157 records a separate handoff and resume. |
| Downstream adoption and Drive publication | A01 §5.7.2 | Pending | Pageworks uses G01 v4.0.0. Review a version-pin change after upstream adoption. Archive and publish only on separate authorization. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48969097807`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48969097807) on commit `0a27d71` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`). Approver sign-off was instructed by the Repository Owner on 2026-12-13 (issue #200).
* **Approver:** Hary Irfantri
