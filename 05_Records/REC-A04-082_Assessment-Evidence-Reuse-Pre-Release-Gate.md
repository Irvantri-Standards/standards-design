# REC-A04-082 — Assessment Evidence Reuse Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-082` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-16` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A04 (v1.3.0)`, `G01 (v4.2.0)`, `Library-Index.md (v2.6.3)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, proposed together with `Library-Index.md (v2.6.3)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Optional consolidated assessments under §§5.2.17–5.2.21 | `v4.2.0` |
| `TPL-G01-09`–`11` | Authorized scope, evidence, decisions and catalog `0.2.0` | `G01 (v4.2)` |
| `TPL-G01-01`–`08` | Governing pin only | `G01 (v4.2)` |
| `PUB-02`, `PUB-05` | Source manifests | `v2.12.0`, `v1.10.0` |
| `AGENTS.md` | Conformance pin only | `G01 (v4.2.0)` |

**Trigger.** Issue `#265` proposes sharing evidence without transferring authority. The Approver confirmed the proposed index synchronization from `v2.6.2` to `v2.6.3` under `A01 §5.5.6`. The Owner subsequently approved adoption and release under PR #266.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** Ran `make check` with Python 3.12.14 and Node 22.24.0. Section 3 reports the working tree before record registration. Compared the edited files with `15f5b0a` and traced the synthetic example below.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 161 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.6.3) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 79 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 79 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 412 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Compatibility | `A01 §5.5.4` | Pass | Compared clause text and templates against the base. Five optional-path clauses were added. Existing mandatory clauses and the single-repository example remain unchanged. |
| Planning | `#265 SR-01/02` | Pass | Compared catalog Section 2 with the original and counted IDs in Section 4. All 17 tests are unchanged and mapped once. Claim ID joins handoff, results and decisions. |
| Authority | `#265 SR-03/04` | Pass | Read §§5.2.19–21 against §§5.1.4 and 5.2.15. Local restrictions bind during drift. Preflight confers no inspection role. The independent scan, Owner decision and R2 review remain separate. No registry change. |
| Renewal and migration | `#265 SR-05/06` | Pass | Traced D1 and D2. AC remains due 12 March despite the 15 March BR deadline. Import preserves BR pending and BX blocked. A toolchain change affects BX alone, a connector change all four rows. |
| Consolidated example | `#265 SR-07` | Pass | Recounted 2+2+2+1+1 = 8 and 1+1+2+1+1 = 6 initial checks. Both reads and A’s log check remain. BX ran zero commands. The P2 revision requires another scan. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

| Finding ID | Affected Item | Violated Clause / Check ID | Severity | Assigned Owner | Due Date | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `F-01` | `AGENTS.md` Conformance | `test_governance_profile` | Minor | Repository Owner | `2027-01-15` | Closed |

During drafting, the initial check found `G01 (v4.1.0)` in the profile while the index listed `v4.2.0`. Correcting this editorial pin had zero normative impact. Local `make check` on the tree committed as `5d05256` passed 594/594 tests, including the profile check. The [Approver confirmed closure](https://github.com/Irvantri-Standards/standards-design/pull/266#issuecomment-7758650676) on 2026-12-16 following the corrected pin and successful retest. At `9bb071b`, both the profile and index specify `G01` version `v4.2.0` and [CI run 49713516345](https://github.com/Irvantri-Standards/standards-design/actions/runs/49713516345) passed all 16 library checks with zero findings.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49713259337`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49713259337) on commit `8907984` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** The Repository Owner approved PR #266 on 2026-12-16. Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
