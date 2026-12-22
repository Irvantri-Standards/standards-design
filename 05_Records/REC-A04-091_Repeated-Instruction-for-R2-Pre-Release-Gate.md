# REC-A04-091 — Repeated Instruction for R2 Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-091` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-22` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v5.1.0)`, `A04 (v2.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.4)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.4)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `H02` | `5.4.5` and `5.8.7` altered; new `5.4.7`, `5.4.8`; checks `H02-C5`, `H02-C8` | `v3.0.0` |
| `TPL-G01-01`, `TPL-G01-07` | `R2` sentence replaced | `G01 (v4.6)`, unchanged |
| `PUB-02`, `PUB-05` | Version references synchronized | `v2.18.0`, `v1.16.0` |

**Trigger.** Issue `#313`. The Repository Owner proposed relaxing the `R2` rule in an agent session on `2026-12-22`, asked for the warning to cover `R2` merges that name the number too, and approved the revised wording with any clear go-ahead. Altering `SHALL` clauses makes this `MAJOR` (`A01 §5.5.3`). No `AST-` or `TPL-` file pins `H02`, so none becomes `Sync Required`.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** a diff review of the clause, check-row and template changes. No browser or PDF check was run by hand: no layout or export asset changed.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 170 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.4) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 88 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 84 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 338 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Scope of the relaxation | `H02-C5`, `H02-C8` | Pass | Agent action on `R2` work needs a warning, a second instruction in the session chat and a record quoting both; `R0`/`R1` clauses are unchanged |
| Downstream effect | `H02-C8` | Pass | No other repository is changed. `standards-mcp` (`ADR 0009`) states the replaced rule and needs a follow-up; three adoption issues are held |
| Limit of `5.4.8` | `H02-C5` | Pass | Under the single-identity model GitHub cannot show that the warning and second instruction happened; the check relies on the agent's record |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51017804100`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51017804100) on commit `bdc3c3a` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
