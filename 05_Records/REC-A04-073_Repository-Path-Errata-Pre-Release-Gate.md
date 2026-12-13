# REC-A04-073 — Repository Path Errata Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-073` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-13` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.1)`, `A04 (v1.3.0)`, `E01 (v2.7.2)`, `E04 (v2.4.2)`, `Library-Index.md (v2.5.30)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.30)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `A01` | `ERRATA` release (`v3.0.0` → `v3.0.1`): the Authoring Repository path in the Definitions entry and `§5.9.1` is `Irvantri-Standards/standards-design`, the repository's current owner. No change to the rule. | `v3.0.1` |
| `E01` | `ERRATA` release (`v2.7.1` → `v2.7.2`): Standards Pageworks path in Section 4 and `§5.5.12` is `Irvantri-Standards/standards-pageworks`; the press-export note on the retired `TPL-E01-03` is in the past tense. | `v2.7.2` |
| `E04` | `ERRATA` release (`v2.4.1` → `v2.4.2`): Standards Pageworks path in `§5.4.6`. | `v2.4.2` |
| `PUB-01`–`PUB-05` | `ERRATA` refreshes (`v2.2.13`, `v2.11.1`, `v1.6.2`, `v1.3.4`, `v1.9.1`): manifests synchronized to `A01 (v3.0.1)`, `E01 (v2.7.2)` and `E04 (v2.4.2)`; Pageworks path updated in `PUB-03`, `PUB-04`, `PUB-05`. | see left |
| `REC-A03-001`, `update-design-tokens` skill and its mirror | Active `Product Repository Path` and downstream sync references updated. | n/a |

**Trigger.** Issue #212, finding 1 of the full repository evaluation (#211). `A01 §5.9.1` (a `SHALL`) and its Definitions entry named `haryirfantri/standards-design`, but the repository is `Irvantri-Standards/standards-design`; `E01`, `E04` and the publications named `haryirfantri/standards-pageworks`. The Repository Owner decided to release the correction as `ERRATA`, as `REC-A04-033` did for the earlier Pageworks path change: the rule's meaning is unchanged (the Authoring Repository of Record is the repository holding `main`), only the owner segment of its name. Dated revision-history rows and earlier records keep the names that were true when they were written. Written Approver confirmation (`A01 §5.5.5`) is the Owner's comment on the pull request.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `grep -rn "haryirfantri/" 01_Standards 04_Publications .agents .claude` returns only dated revision-history rows; `tools/sync_pub01.py --check` and `tools/sync_skills.py --check` are clean.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 150 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.30) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 70 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 188 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Stale repository path removed from current text | `A01 §5.9.1` | Pass | `grep` as above; `pub-manifest` verifies 5 publications against live versions |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49082163013`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49082163013) on commit `6b967fd` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
