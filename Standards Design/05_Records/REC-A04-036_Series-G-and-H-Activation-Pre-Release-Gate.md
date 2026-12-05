# REC-A04-036 — Series G and H Activation Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-036` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-05` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v3.0.0)`, `A04 (v1.2.1)`, `C02 (v1.4.0)`, `G01 (v1.0.0)`, `G02 (v1.0.0)`, `H01 (v1.0.0)`, `H02 (v1.0.0)`, `Library-Index.md (v2.2.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.2.0)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| *Item code* | *Summary of change* | *Version or pin* |

**Trigger.** *State the trigger event or Approver decision.*

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** *List any browser, PDF, or manual checks performed.*

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 27 standard headers compared; 107 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.2.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 41 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (86 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 28 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 27 standard review dates (0 due within 30d) and 34 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 54 files scanned, 967 hex values against 67 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 253 tokens (124 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 96 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 142 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| *Item* | *Check ID* | Pass | *Measured evidence or reviewer judgment* |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`47466920664`](https://github.com/haryirfantri/irvantri-standards/actions/runs/47466920664) on commit `586f40f` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
