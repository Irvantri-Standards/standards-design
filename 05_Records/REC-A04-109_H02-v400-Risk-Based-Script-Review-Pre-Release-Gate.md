# REC-A04-109 — H02 v4.0.0 Risk-Based Script Review Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-109` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.1)`, `A04 (v2.0.0)`, `H02 (v4.0.0)`, `Library-Index.md (v2.8.15)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, proposed for release together with `Library-Index.md (v2.8.15)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `H02` | `5.6.3` altered, with a new informative note; check `H02-C6` | `v4.0.0` |
| `PUB-05` | §8 steps 2 and 4, adoption checklist and manifest | `v1.23.0` |
| `PUB-02` | Version references synchronized | `v2.24.0` |
| `AGENTS.md` | Conformance pin | `H02 (v4.0.0)` |

**Trigger.** Issue #386. The former clause required a statement that every bundled script was read, which cannot be truthful for tools with large third-party bundles. Altering a `SHALL` clause makes this `MAJOR` (`A01 §5.5.3`). No `AST-` or `TPL-` file pins `H02`, so none becomes `Sync Required`.

**Decision.** On `2026-12-24` the Repository Owner was shown four options in an agent session and chose Option 2:

| Option | Rule | Outcome |
| :--- | :--- | :--- |
| 1 | Read every script in full (former clause) | Not chosen |
| 2 | Read high-risk scripts in full; scan the rest where a full read is not practicable; read every match in context | **Chosen** |
| 3 | As Option 2, but unread matches may be disclosed instead | Not chosen |
| 4 | Pin, digest and publisher signature only | Not chosen |

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** a diff review of the clause, check row and publications, and a desk check of the pinned-tools tables against the recorded reviews. No third-party script was read or scanned again. No browser or PDF check was run by hand: no layout or export asset changed. One of the 422 Python unit tests, `test_packed_export_uses_committed_bytes`, cannot run in the authoring session because its Git `2.43.0` lacks `--no-lazy-fetch`; it fails the same way on the unchanged base `3b13960`. The `CI` run in Section 6 is the evidence for it.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 189 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.15) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 107 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 86 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 395 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 18 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Clause and check agree | `H02-C6` | Pass | `H02-C6` tests the statement, the full read, the condition for scanning, the reading of every match and each recorded item of `5.6.3` |
| Truthful statement | `H02 §5.6.3` | Pass | The statement is now that every script was reviewed; content that could not be reviewed is recorded |
| Small tools | `H02 §5.6.3` | Pass | Reading every script in full still satisfies the clause |
| Other clauses | `A01 §5.5.3` | Pass | No other `H02` clause, and no Pin in the pinned-tools table, is changed |
| Residual risk | `H02 §5.6.3` | Pass | A scan can miss behavior written to avoid it; the informative note says so |

**Existing pinned tools against `5.6.3`.** The clause applies to pull requests that add a tool or change its Pin, so a gap below is not a non-conformity of this release. The table rests on the records cited, not on a new review.

| Tool | Recorded review | Gap against the revised clause |
| :--- | :--- | :--- |
| `archify` `3.3.5` | #235: scripts listed and searched for process and network use, "not read line by line" | High-risk scripts not read in full; no record that every match was read; scan narrower than the clause |
| `archify-pr` `3.3.5` | #235, as above; the full read in #68 covers `3.3.4` only | No recorded full read of its entry point at the current Pin |
| `diagram-design` | #68 and #70: 11 scripts scanned, every match read in context | No recorded full read, including `mcp_server.py` and the scripts an agent is told to run |
| `mattpocock/skills`, `security-audit-skill` | #68: installed scripts that an agent is told to run read in full; the rest scanned, every match read | Only the categories scanned are recorded, not the patterns |
| `modern-web-guidance`, `verification-before-completion`, `find-skills` | #68 and `AGENTS.md`: no bundled scripts | None |
| `chrome-devtools-mcp` `1.17.0` (Standards Pageworks) | Its ADR 0051: 21 scripts read in full, the rest scanned, every match viewed in context | None found from the record; the exact scan patterns are not in the ADR |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass` locally, except for the unit test named in Section 2. The proposed `Closed` status takes effect only on the authorized release merge after `CI` verification.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51567759073`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51567759073) on commit `ce6483e` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
