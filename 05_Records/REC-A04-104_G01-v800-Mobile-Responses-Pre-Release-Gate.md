# REC-A04-104 — G01 v8.0.0 Mobile Responses Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-104` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-24` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v6.0.0)`, `A04 (v2.0.0)`, `G01 (v8.0.0)`, `H02 (v3.0.0)`, `Library-Index.md (v2.8.10)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v2.0.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.8.10)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `G01` | §5.5.10 and response portion of C5 | `v8.0.0` |
| `TPL-G01-01`–`TPL-G01-11` | Refresh pins and revise 01, 07 and 08 | `G01 (v8.0)` |
| `PUB-02`, `PUB-05` | Manifests and adoption guide §13 | `v2.22.0`, `v1.21.0` |
| Agent instructions, skill, mirror, tests, registers and generated files | Implement `REC-A04-103` and register this gate | `v2.8.10` |

**Trigger.** Issue #370. A view can no longer carry material information omitted from the text. This changes conformance under A01 §5.5.3.

## 2. Method

* **Automated check:** `python3 08_Tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s 08_Tools/tests -v`.
* **Additional measurements:** Linux, Python 3.12.14, Node 22.24.0, make check, source review and a simulated narrow viewport. No physical device, host clipboard, disconnected session or production test.

## 3. Automated Library Check Evidence (`A04 (v2.0.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 184 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.8.10) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 102 governance records checked |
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
| Text completeness | `G01-C5` | Pass | Reviewed v8.0.0 §5.5.10 and C5 against F-102-04. Both require the text regardless of rendering. The skill’s two runs each pass 3/4. Table and raw prose identify the recovered copy labels and newly failed phone wrapping. |
| Action record | `H02 §5.8.3` | Pass | Inspected TPL-G01-08 (v8.0) against F-102-07. Its Decision item puts exact words, time and platform in a prior issue or PR comment. This is a wording review only. |
| Instructions | `G01 §5.8.1` | Pass | GNU wc -lm on AGENTS.md for this release returned 128 lines and 22,357 characters. The skill mirror matched after sync. |
| Narrow example | `G01 §5.5.10` | Pass | Rendered the response-form “Brief. Decision only.” sample with Pandoc 3.1.11.1 (GFM) in Chromium 156.0.8078.79 at 390 CSS px. At 32 px text the original scroll width was 393 px. Shortening both prompts gave 390 px at 16, 24 and 32 px. The warning preceded the choices. Code blocks contained only “Check wrapping” and “Review now”. |

## 5. Non-Conformity Register (`A04 (v2.0.0) §5.2.2`)

No new unresolved automated failures. PR #371 resolved #369 on main at `8e86150`. Its Gemini warning and repeated-instruction rule precede the revised response guidance. Audit findings remain open in REC-A04-102 pending Approver verification. The two proposed wording corrections remain tracked in #368.

## 6. Closure Verification (`A04 (v2.0.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`. Closure takes effect only when the Approver signs off through the authorized release merge.
* **Automated Check:** `python3 08_Tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`51507453099`](https://github.com/Irvantri-Standards/standards-design/actions/runs/51507453099) on commit `da2a2dc` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
