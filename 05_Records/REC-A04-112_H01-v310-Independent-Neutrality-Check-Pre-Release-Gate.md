# REC-A04-112 — H01 v3.1.0 Independent Neutrality Check Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-112` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-25` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `H01 (v3.1.0)`, `Library-Index.md (v2.8.17)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.17)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `H01` | New §5.10.7 with an Informative Note, new term in §4, new check `H01-C14`. No existing clause changed | `v3.1.0` |
| `PUB-02` | Synchronized the `H01` and register pins | `v2.26.0` |
| `PUB-05` | Synchronized the pins and explained the Independent Neutrality Check in Sections 2, 4 and 7 | `v1.25.0` |
| `AGENTS.md` | Updated the `H01` version in the Conformance block | n/a |

**Trigger.** The Repository Owner chose to amend `H01` on [issue 418](https://github.com/Irvantri-Standards/standards-design/issues/418#issuecomment-8061132850) on 2026-12-25. The release is tracked in issue `#419`.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** `make lint`, `make build-check`, the Node test suites, and a comparison of §5.10.7 with the enforcing-mode and outage rehearsals recorded on issue `#388`.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 191 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.17) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 109 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 87 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 398 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Version classification | `A01 §5.5.4` | Pass | §5.10.7 is an added option. The diff changes no existing clause of `H01`, and no template pin moves to a new `MAJOR`. |
| Failure cases of §5.10.7 | `H01-C14` | Pass | [Enforcing rehearsal](https://github.com/Irvantri-Standards/standards-design/issues/388#issuecomment-8060699234): a removed scan, an incomplete scan, a blocking finding and a cancelled run each gave an App failure. GitHub reported the merge as blocked for the first three. The cancelled run was superseded before its merge state could be read after the failure. |
| Missing check and ruleset suspension | `H01-C14` | Pass | [Outage drill](https://github.com/Irvantri-Standards/standards-design/issues/388#issuecomment-8061120282): a missing check blocked the merge, and only the separate ruleset was disabled and enabled again. The outage was simulated. |
| Neutral conclusions | `H01 §5.10.7` | Pass | GitHub accepts a neutral conclusion as passing for a required check. `verifier.mjs` returns neutral only in report-only mode. |
| Adoption | `H01-C14` | Not assessed | No product repository requires the check yet. This record is not evidence that any repository conforms. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51756587560`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51756587560) on commit `9c3c862` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
