# REC-A04-101 — G01 v7.0.0 Reply Screen Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-101` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v7.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.9)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.9)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Changed `§5.5.10` to require the reply screen with every chat response where a reply-screen tool is connected; extended `G01-C5` | `v7.0.0` |
| `TPL-G01-01`, `TPL-G01-07`, `TPL-G01-08` | Replaced the short-answer exemption with the new rule | `G01 (v7.0)` |
| `TPL-G01-02`–`TPL-G01-06`, `TPL-G01-09`–`TPL-G01-11` | Re-pinned; no other change | `G01 (v7.0)` |
| `PUB-02` | Synchronized the manifest | `v2.21.0` |
| `PUB-05` | Updated Section 13 and synchronized the manifest | `v1.20.0` |
| `AGENTS.md`, `response-form` skill and mirror, two test files | Aligned the reply rules and tests | — |
| `Library-Index.md`, `Records-Index.md`, `Library-Revision-History.md`, `README.md` | Synchronized the register and registered `REC-A04-100` and `REC-A04-101` | `v2.8.9` |

**Trigger.** Issue `#362`, which applies the Repository Owner's instructions recorded in `REC-A04-100`. `G01` increments `MAJOR` because a short reply that followed `v6.0.0` does not follow the new `SHALL` (`A01 §5.5.3`).

## 2. Method

* **Automated check:** `make check` (lint, type check, Python and Node tests, drift guards and library checks), on Linux with Python `3.12.3` and Node `v22.24.0`. One Python test was skipped because its baseline commit is not in the local clone.
* **Additional measurements:** clause review against `A01`, `H02` and issue `#362`; text search for the old rule; size count of `AGENTS.md`. No browser or PDF check was run, because no layout or export asset changed. No reply-screen trial was run.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 181 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.9) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 99 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 84 files scanned, 1053 hex values against 72 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 116 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 378 relative references resolved |
| `layer-readmes` | `A02 §5.5.6`, `A02 §5.5.7`, `A02-C5` | Pass | 17 README/entry files verified across root, 07_Documentation/, and 08_Tools/ |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | Not applicable: no active HTML templates, so nothing was tested |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| New rule | `G01 §5.5.10`, `G01-C5` | Pass | The clause requires the view once with every chat response where the tool is connected, and complete text where it is unavailable or fails. Tests cover both |
| Unchanged limits | `G01 §5.5.10`, `H02 §5.4.7`, `§5.8` | Pass | The single-delivery exception, complete text on GitHub and the Owner Authorization rule are unchanged |
| Platform neutrality | `A01 §5.3.6`–`§5.3.10` | Pass | `§5.5.10` names no platform, product or tool |
| Old rule removed | `A01-C8`, `A01 §5.5.3` | Pass | All 11 `TPL-G01-*` files were searched for reply rules. Only `-01`, `-07` and `-08` state them, and all three were updated before returning to `Approved`. No active text still exempts short answers |
| Playbook size | `G01-C8` | Pass | `AGENTS.md` has 130 lines and 23,529 characters |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51495707159`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51495707159) on commit `d20ffad` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
