# REC-A04-019 — Publication Index Citation Sync Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-019` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-28` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A04 (v1.2.1)`, `Library-Index.md (v2.0.3)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.3)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `PUB-01`, `PUB-02`, `PUB-03` | Library-Index citation sync (`PUB-01` and `PUB-03`); `PUB-02` correction of its `PUB-01` reference (per the `Library-Index.md` Revision History, `v2.0.3`) | `PUB-01 v2.1.2`, `PUB-02 v2.1.1`, `PUB-03 v1.3.1` |

**Trigger.** Routine citation synchronization released as `Library-Index.md (v2.0.3)` per `A01 §5.5.6`, `§5.8.1` and `A04 §5.1.5`. The original trigger text was not filled in when the record was scaffolded; this wording is restored from the Revision History row and states nothing beyond it.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** None recorded when the record was scaffolded.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 77 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.3) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 31 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 18 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 45 files scanned, 655 hex values against 24 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 175 tokens (74 colour) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 drift-free; AST-D03-01 hex-free; 172 --is-* references resolved across 4 files |
| `contrast` | `B02-C5`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 42 required pairings, 6 informative, 9 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 129 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 2 HTML templates measured; 1 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| None recorded | n/a | n/a | No manual or targeted verification was recorded when the record was closed; the automated evidence is in Section 3 |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`46154051716`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46154051716) on commit `176b633` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
