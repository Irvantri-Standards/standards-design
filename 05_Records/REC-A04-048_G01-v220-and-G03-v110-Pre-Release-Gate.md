# REC-A04-048 — G01 v2.2.0 and G03 v1.1.0 Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-048` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-10` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v2.2.0)`, `G03 (v1.1.0)`, `Library-Index.md (v2.5.6)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.6)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Added `§5.5.9`: self-re-review is the default depth of review, with independent review triggered only by an explicit Owner order or an unresolved two-pass blocker; amended check `G01-C5` | `v2.2.0` |
| `G03` | Added `§5.7.6`: the same self-re-review default for Inspection roles, explicitly preserving `§5.7.5`'s restriction on self-closing remediation; amended check `G03-C6` | `v1.1.0` |
| `AGENTS.md` | Added `Self-review` row to `§2 Workflow & Scope Discipline` citing `G01 §5.5.9` and `G03 §5.7.6` | `G01 (v2.2)` / `G03 (v1.1)` |
| `PUB-02`, `PUB-05` | Re-pinned `Governing Standards` / Source Manifest and inline clause citations to `G01 (v2.2.0)` and `G03 (v1.1.0)` | `PUB-02 v2.6.0`, `PUB-05 v1.4.0` |
| `REC-A04-047` | Registered the Decision Record (`Decision Record`, not `Pre-Release Gate`) explaining why `§5.5.9`/`§5.7.6` were adopted and why `§5.7.5` closure confirmation is unaffected | `REC-A04-047` |
| `Library-Index.md`, `README.md` | Registered `G01 (v2.2.0)`, `G03 (v1.1.0)`, `REC-A04-047`–`048` (`47` Governance Records registered before this gate; `48` after) | `v2.5.6` |

**Trigger.** Issue `#110` asked the Repository Owner to codify self-re-review as the default depth of review, with a bounded escalation to independent review, across `G01` (pull request review) and `G03` (inspection roles). `REC-A04-047` records that decision; this record documents the Pre-Release Gate that the resulting `G01 (v2.2.0)` and `G03 (v1.1.0)` version increments require (`A04 §5.1.2`), consistent with the standalone gate `REC-A04-046` filed for the prior `G01` Minor release.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report`.
* **Additional measurements:** `make lint` (`ruff`, `mypy`), `make build-check`, manual diff review of `G01 §5.5.9`, `G03 §5.7.6`, and both amended check rows against the pre-change text to confirm no existing `SHALL` clause was altered, removed, or renumbered.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

`python3 tools/library_checks.py` measured commit `d9fc2bd` (branch `docs/110-self-re-review-default-and-escalation`) with verdict `PASS` (`0` failing findings, `0` known issues):

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 123 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.5) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 43 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 47 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 57 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 157 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `G01 §5.5.9` added without altering `§5.1.2`–`§5.1.4` merge authority | `G01-C5` | Pass | New clause text states it does not substitute for the Change Reviewer requirement (`5.1.4`) or the Repository Owner's merge authority (`5.1.2`–`5.1.3`); amended `G01-C5` checks the recorded self-re-review pass. |
| `G03 §5.7.6` added without relieving `§5.7.5` closure confirmation | `G03-C6` | Pass | New clause text states it does not relieve `5.7.5`; amended `G03-C6` checks that independent review appears only on an Owner order or an unresolved two-pass blocker, with `5.7.5` unaffected. |
| `AGENTS.md` self-review row added, file stays within the CI line limit | — | Pass | `AGENTS.md` is 108 lines (`test_agent_shims.py` enforces ≤ 150 lines). |
| Publications and register synchronized | `A01-C10` | Pass | `PUB-02 (v2.6.0)`, `PUB-05 (v1.4.0)`, and `Library-Index.md (v2.5.6)` cite `G01 (v2.2.0)` and `G03 (v1.1.0)` and pass `pub-manifest` / `revision-history`. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` measured commit `d9fc2bd5a3bb9ecb48e3c348c91bddc821fffbb6` (Section 3) with verdict `PASS` (0 failing, 0 known). The continuous integration (`CI`) `Library checks` run [`48666839933`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48666839933) on commit `c92f71ef84f50c184a7f0cae1880e15a4bc2f031` — the pushed commit that adds this record itself — completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
