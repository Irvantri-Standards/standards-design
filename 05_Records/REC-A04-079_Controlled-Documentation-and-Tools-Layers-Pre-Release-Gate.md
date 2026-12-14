# REC-A04-079 — Controlled Documentation and Tools Layers Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-079` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-14` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v4.0.0)`, `A02 (v5.0.0)`, `A04 (v1.3.0)`, `Library-Index.md (v2.6.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.6.0)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `A01` | Eight-layer Drive mirror scope (`01_Standards/`–`08_Tools/`, Git-tracked files) and staged cutover (`§5.9.3`, `A01-C11`) | `v4.0.0` |
| `A02` | `07_Documentation/` and `08_Tools/` layout, naming exceptions, nested-README contract, and `90`–`99` Drive reservation (`§2.1`–`§2.2`, `§5.5.1`, `§5.5.5`–`§5.5.7`, `A02-C5`) | `v5.0.0` |
| `PUB-01`, `PUB-02`, `PUB-03`, `PUB-05` | Refreshed `A01 (v4.0.0)` and `A02 (v5.0.0)` source manifests, compile dates, and Revision History entries | `v2.2.16`, `v2.11.4`, `v1.6.5`, `v1.9.4` |
| `REC-A04-078` | Decision Record establishing `07_Documentation/` and `08_Tools/` and two-step sequencing with issue `#247` | `Approved` |
| `Library-Index.md` & `README.md` | Registered `A01`, `A02`, `PUB-*` refreshes, `REC-A04-078`, and `REC-A04-079`, and synced `README.md` | `v2.6.0` |

**Trigger.** Issue `#246`, Owner scope expansion to refresh `PUB-01`, `PUB-02`, `PUB-03`, and `PUB-05`, and decision `REC-A04-078`.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report`, `python3 -m unittest discover -s tools/tests -v`, `node tools/tests/test_pdf_finish.mjs`, `ruff`, and `build-check` (`build_tokens_css.py --check`, `build_readme.py --check`, `sync_pub01.py --check`, `sync_skills.py --check`).
* **Additional measurements:** Reviewed the boundary between the standards amendment (`#246`) and the deferred migration/enforcement (`#247`), verified `REC-A04-078` against the `REC-A04-040` structure, and verified all four refreshed `PUB-` headers, manifests, compile dates, and Revision History rows.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 157 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.6.0) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 77 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 198 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 16 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `A01` and `A02` | `A01-C11`, `A02-C5` | Pass | Verified staged cutover wording against `REC-A04-078` so `docs/`, `tools/`, and the six-layer mirror remain active until issue `#247`. |
| `PUB-01`, `PUB-02`, `PUB-03`, `PUB-05` | `A01-C10`, `E02 §5.1.3` | Pass | Verified header tables, compile dates (`2026-12-14`), source manifests (`A01 (v4.0.0)`, `A02 (v5.0.0)`), and Revision History rows (`v2.2.16`, `v2.11.4`, `v1.6.5`, `v1.9.4`). |
| `REC-A04-078` | `G01 §5.7.3` | Pass | Verified Context, Decision, Consequential normative amendment, Sequencing, Dependent Items, Review Triggers, and Approver Sign-Off against `REC-A04-040`. |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49217683305`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49217683305) on commit `0c55e56` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
