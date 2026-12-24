# REC-A04-111 — H02 v4.1.0 Warning-First Authorization Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-111` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `H02 (v4.1.0)`, `Library-Index.md (v2.8.16)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released with `Library-Index.md (v2.8.16)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| H02 | Eligible proactive warning, authorization evidence and merge revalidation | v4.1.0 candidate |
| PUB-02 | Synchronize the H02 and register manifests | v2.25.0 candidate |
| PUB-05 | Explain the two authorization procedures | v1.24.0 candidate |
| AGENTS.md, TPL-G01-01, TPL-G01-07 | Synchronize guidance with the candidate clauses | Candidate diff |

**Trigger.** The Owner accepted the evaluation in #397 for drafting. The Owner confirmed the Minor release classification on #400. The Approver signed off on #401 before the release merge.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** Compared §§5.4.7–5.4.8, §§5.8.3 and 5.8.7 with H02-C5 and H02-C8 and the usage examples in the #398 evaluation. The cases are desk checks. No live authorization used the proposal.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 190 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.16) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 108 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 87 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 396 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Eligibility and evidence | H02-C5 | Pass | A proactive warning applies only to eligible changes. Prior Owner requests still require repetition. Missing evidence and security or authority changes cannot use the proactive route. |
| Merge control | H02-C8 | Pass | A changed base or effective diff with an unchanged head stops execution. Check status and protections are revalidated, and a relayed confirmation cannot authorize merge. |
| Guidance alignment | H02-C5, H02-C8 | Pass | Checked both platform templates, AGENTS.md and PUB-05 §14 for the two procedures and separate merge evidence. |
| Version classification | A01 §5.5.3–§5.5.4 | Confirmed | The [Owner confirmed the Minor v4.1.0 classification](https://github.com/Irvantri-Standards/standards-design/issues/400#issuecomment-8033142782). Release approval remains pending. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `PASS`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51586630634`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51586630634) on commit `8b6c2e8` completed with `success` (`A04 §5.1.7`).
* **Final CI:** All four checks passed on `ae2755ea73859680294f1e48a0a8ba6e3bf2cc44`, including [library-checks run 51586991673](https://github.com/Irvantri-Standards/standards-design/actions/runs/51586991673).
* **Approver Sign-Off:** The [Owner approved the release and authorized the squash merge of #401](https://github.com/Irvantri-Standards/standards-design/pull/401#issuecomment-8033271437) before the merge.
* **Release verification:** Merge `674e5e5712f58ae2b4208ee77fafb318e9917a37` matches the tested head's tree. [Tag run 51587419346](https://github.com/Irvantri-Standards/standards-design/actions/runs/51587419346) succeeded. The annotated `register-v2.8.16` tag resolves to the squash commit.
* **Approver:** Hary Irfantri
