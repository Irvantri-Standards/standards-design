# REC-A04-050 — G01 v2.3.0 Agent Response Form Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-050` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-11` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v2.3.0)`, `Library-Index.md (v2.5.10)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.10)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Added `§5.5.10`, the defined term `Agent Response`, `TPL-G01-08` in `Governs` and Section 7, and extended check `G01-C5` | `v2.3.0` |
| `TPL-G01-08` | New template: the Agent Response form, its four variants, and the optional rich and interactive element rules | `G01 (v2.3)` |
| `TPL-G01-07`, `AGENTS.md` | One line, one `§2` bullet, and the same line in the Gemini chat block citing the form (`AGENTS.md` is 110 of 150 lines) | `G01 (v2.3)` |
| `PUB-02`, `PUB-05` | Governing Standards, Series G table, and Source Manifest re-pinned to `G01 (v2.3.0)` | `PUB-02 v2.7.0`, `PUB-05 v1.5.0` |
| `REC-A04-049` | Registered the Decision Record explaining the form and the limits on interactive elements | `REC-A04-049` |
| `Library-Index.md`, `README.md` | Registered `G01 (v2.3.0)`, `TPL-G01-08`, `REC-A04-049`–`050` (`48` Governance Records registered before this gate; `50` after) | `v2.5.10` |

**Trigger.** Repository Owner decision on issue `#112` (`REC-A04-049`).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `make check` (lint, unit tests, `build-check`, `library_checks.py`) run on the committed change set; no browser or PDF measurement applies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 126 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.10) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 44 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 49 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 58 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 160 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `TPL-G01-08` registered | `pin-sync` | Pass | Listed in `G01` Section 7 and `Library-Index.md`, pin `G01 (v2.3)` not ahead of `G01 (v2.3.0)` |
| `AGENTS.md` within limit | `G01-C8` | Pass | 110 lines of 150 |
| No restated normative text in `AGENTS.md` | `G01 §5.8.2` | Pass | The `§2` bullet summarizes `§5.5.10` and cites it by reference |
| Authorization rules unchanged | `H02 §5.8` | Pass | `§5.5.10` states an interactive control is never an Owner Authorization and changes no restricted-action rule |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48780499580`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48780499580) on commit `64adf58` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
