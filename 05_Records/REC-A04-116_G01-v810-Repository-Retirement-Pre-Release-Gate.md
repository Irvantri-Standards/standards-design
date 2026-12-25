# REC-A04-116 — G01 v8.1.0 Repository Retirement Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-116` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-25` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `G01 (v8.1.0)`, `Library-Index.md (v2.8.18)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.18)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | New §5.13, two new terms in §4, new check `G01-C18`, one clause added to the purpose sentence. No existing numbered clause changed | `v8.1.0` |
| `PUB-02` | Synchronized the `G01` and register pins | `v2.27.0` |
| `PUB-05` | Synchronized the pins and added Section 15 on retiring a repository | `v1.26.0` |
| `AGENTS.md` | Updated the `G01` version in the Conformance block | n/a |

**Trigger.** The Repository Owner instructed work on [issue 441](https://github.com/Irvantri-Standards/standards-design/issues/441) on `2026-12-25`. The choices are in `REC-A04-115`.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** `make lint`, `make build-check`, the Node test suites, and a comparison on paper of §5.13 with two earlier retirements.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 195 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.18) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 113 governance records checked |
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
| Version classification | `A01 §5.5.4` | Pass | §5.13 is added at the end of Section 5 and applies only to a Retirement decided after `2026-12-25`. No clause is altered, removed or renumbered, and no template pin moves to a new `MAJOR`. |
| Hosted case on paper: `standards-mcp` | `G01-C18` | Pass | The rules can be applied to its record (issue `#370` and its ADR 0016). It has a decision, notices, a caller check, archiving by the Repository Owner and evidence that the Worker, domain and `DNS` record are gone. No explicit decision on stored data was found, which §5.13.4 item 3 would now require. |
| Case without a service on paper: `standards-bridgeworks` | `G01-C18` | Pass | The rules can be applied to its record (its ADR 0008, issue 34 and pull request 35). It has a decision, notices, no open work and archiving by the Repository Owner. Its `README.md` notice does not say that there is no replacement, and its tracking issue records no search of other repositories. §5.13.2 and §5.13.3 would now require both. |
| Reserved actions | `G01-C18`, `H02 §5.7`–`§5.8` | Pass | §5.13.6 gives no new authority to agents. It reserves archiving to the Repository Owner and leaves the reservations of `H02 §5.7` in place. |
| Use in practice | `G01-C18` | Not assessed | No retirement has been carried out under §5.13. This record is not evidence that any repository conforms. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51817848399`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51817848399) on commit `7500fed` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
