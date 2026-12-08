# REC-A04-046 — G01 v2.1.0 Canonical Platform Naming Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-046` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-08` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v2.1.0)`, `Library-Index.md (v2.5.1)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.1)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | Canonical platform naming, exact-prefix PR attribution, and updated `G01-C2` verification | `v2.1.0` |
| `TPL-G01-01`, `TPL-G01-03` | Canonical naming guidance in the playbook skeleton and pull request template | `G01 (v2.1)` |
| `PUB-02`, `PUB-05` | Re-pinned publication manifests and adoption guidance | `PUB-02 v2.5.0`, `PUB-05 v1.3.0` |
| `AGENTS.md`, `Library-Index.md`, `README.md` | Canonical platform profile and synchronized register/build outputs | `Library-Index.md v2.5.1` |

**Trigger.** Issue `#97` proposed a deterministic canonical platform naming convention across Standards Design and adopting repositories.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `python3 -m ruff check`, `python3 -m mypy`, `node tools/tests/test_pdf_finish.mjs`, and generated artifact drift checks.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 121 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.1) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 43 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 45 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 57 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 155 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Canonical platform-name and PR-prefix clauses | `G01-C2` | Pass | `G01 §5.1.5` and `§5.2.5` define exact-prefix attribution and `Product` / `Product (Surface)` names; `G01-C2` verifies both. |
| Templates and Project Profile synchronized | `G01-C8` | Pass | `TPL-G01-01`, `TPL-G01-03`, and `AGENTS.md` contain canonical naming guidance; template pins match `G01 (v2.1)`. |
| Publications and register synchronized | `A01-C10` | Pass | `PUB-02 (v2.5.0)`, `PUB-05 (v1.3.0)`, and `Library-Index.md (v2.5.1)` cite `G01 (v2.1.0)` and pass `pub-manifest` / `revision-history`. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` measured commit `2d93a4f` with verdict `PASS` (0 failing, 0 known). Cite the `CI` run URL once pull request checks pass (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
