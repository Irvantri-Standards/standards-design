# REC-A04-076 — Inspection Findings Errata Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-076` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-13` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.1)`, `A04 (v1.3.0)`, `Library-Index.md (v2.5.33)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.33)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `Library-Index.md` | Section 7 Status of `REC-A04-062` and `REC-A04-064` corrected from `Open` to `Closed`; stale summary text removed | `v2.5.33` |
| `PUB-01` | Compile date and colophon corrected to the registered `2026-12-13` | `v2.2.15` |
| `PUB-02` | Compile date, Table 6 and colophon corrected | `v2.11.3` |
| `PUB-03` | Compile date in the precedence notice corrected | `v1.6.4` |
| `PUB-04` | Compile date in the precedence notice corrected | `v1.3.5` |
| `PUB-05` | Compile date in the precedence notice corrected | `v1.9.3` |

**Trigger.** Approver instruction of 2026-12-13 to fix the findings of the root documentation inspection (issue 230). Findings left to the Approver: the Status of `REC-A04-048`, `REC-A04-050` and `REC-A04-051`, and the title of `PUB-04`.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** two checks were tightened in `tools/library_checks.py` (`register-sync` compares a record's register Status with its header; `pub-manifest` compares the notice, caption and colophon with the registered compile date and version), with unit tests; before the content fixes they reported exactly the eight stale items, and after them none. The README diagrams and `tools/README.md` wording on `06_Dependencies/` were corrected.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 153 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.33) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 73 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 190 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Check detection | `register-sync`, `pub-manifest` | Pass | Eight intended findings before the fixes (two record Status, six publication stamps); zero after; 5 new unit tests in `test_library_checks_registers.py` pass |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49109901561`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49109901561) on commit `7fb263a` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
