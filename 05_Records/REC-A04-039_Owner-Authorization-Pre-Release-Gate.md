# REC-A04-039 — Owner Authorization Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-039` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-05` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A04 (v1.2.1)`, `G01 (v2.0.0)`, `G02 (v2.0.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.3.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.3.0)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | `Agents may merge` gains `on authorization`; Author merge only on Owner Authorization; review satisfied by the authorization; principle 5, `5.8.4`, `G01-C1` (`MAJOR`) | `v2.0.0` |
| `G02` | Production Rollback by an agent on Owner Authorization (`5.6.2`, `5.8.1`, `G02-C6`) (`MAJOR`) | `v2.0.0` |
| `H01` | Incident Bypass by an agent on Owner Authorization (`5.1.4`, `H01-C2`) (`MAJOR`) | `v2.0.0` |
| `H02` | Owner Authorization and Restricted Action terms; new `5.8`; `5.7.1` narrowed to owner-only changes, new `5.7.3`; `H02-C7` updated, `H02-C8` added (`MAJOR`) | `v2.0.0` |
| `TPL-G01-01`–`07` | Re-pinned; `01`, `03`, `07` updated for Owner Authorization | `G01 (v2.0)` |
| `TPL-G02-01`–`03` | Re-pinned; `03` updated for authorized agent rollback | `G02 (v2.0)` |
| `TPL-H01-01`–`02` | Re-pinned | `H01 (v2.0)` |
| `PUB-05` | Crosswalk row A9, new-repository checklist, and manifest refreshed | `v1.1.0` |
| `PUB-02` | Governing standards and Table 6 manifest synced | `v2.3.1` |
| `REC-A04-038` | Owner Authorization decision; Authoring Repository `Agents may merge` = `on authorization` | `Approved` |

**Trigger.** Approver decision in `REC-A04-038` (issue `#64`). Event-driven review (`A01 §5.6.3`): no standard outside Series `G` and `H` cites `G01`, `G02`, `H01`, or `H02`, so the `MAJOR` revisions have no upstream impact beyond the dependent items above.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** Normative-lexicon scan of the added text (no `MUST`, `WILL`, or `REQUIRED`); cross-reference review of every clause that named an agent ban (`G01 §1`, `§5.1.2`–`§5.1.4`, `§5.8.4`; `G02 §5.6.2`, `§5.8.1`; `H01 §4`, `§5.1.4`; `H02 §1`, `§5.1.2`, `§5.7`); drift checks `build_tokens_css`, `build_readme`, `sync_pub01`, `sync_skills` (`--check`).

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 27 standard headers compared; 110 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.3.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 41 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (86 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 28 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 27 standard review dates (0 due within 30d) and 37 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 54 files scanned, 967 hex values against 67 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 253 tokens (124 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 96 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 145 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `G01`–`H02` | `A01-C8` | Pass | All 12 dependent `TPL-` items re-pinned to `v2.0` in the same release; none left `Sync Required` (`pin-sync` pass) |
| `H02` | `H02-C1`, `H02-C7`, `H02-C8` | Pass | Checks name each new clause; `on authorization` stays compatible with the single-identity model (`5.1.2` note) |
| `AGENTS.md` | `G01-C8` | Pass | Profile records `Agents may merge: on authorization` (`REC-A04-038`); 77 lines; Conformance block re-pinned to `v2.0.0` |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`47537761287`](https://github.com/haryirfantri/irvantri-standards/actions/runs/47537761287) on commit `5df5f52` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
