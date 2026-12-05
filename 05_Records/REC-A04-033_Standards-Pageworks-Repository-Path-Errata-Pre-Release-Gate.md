# REC-A04-033 — Standards Pageworks Repository Path Errata Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-033` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-03` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A03 (v1.3.0)`, `A04 (v1.2.1)`, `E01 (v2.7.1)`, `E04 (v2.4.1)`, `Library-Index.md (v2.1.1)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.1.1)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `E01` | `ERRATA` release (`v2.7.0` → `v2.7.1`): updated **Standards Pageworks** repository location to `haryirfantri/standards-pageworks` in Section 4 and `§5.5.12`. | `v2.7.1` |
| `E04` | `ERRATA` release (`v2.4.0` → `v2.4.1`): updated **Standards Pageworks** repository location to `haryirfantri/standards-pageworks` in `§5.4.6`. | `v2.4.1` |
| `REC-A03-001` | Updated active `Product Repository Path` and Section 2 prose to `haryirfantri/standards-pageworks` (noting migration from `haryirfantri/irvantri`, `apps/Standards-Pageworks/`). | `Approved` |
| `PUB-01` | `ERRATA` refresh (`v2.2.5` → `v2.2.6`): synced hero tags, provenance date, colophon, and Table 6 build manifest to `E01 (v2.7.1)`, `E04 (v2.4.1)`, and `Library-Index.md (v2.1.1)`. | `v2.2.6` |
| `PUB-02` | `ERRATA` refresh (`v2.2.2` → `v2.2.3`): synced Governing Standards, Table 6 build manifest, and colophon to `E01 (v2.7.1)`, `E04 (v2.4.1)`, `PUB-01 (v2.2.6)`, and `Library-Index.md (v2.1.1)`. | `v2.2.3` |
| `PUB-03` | `ERRATA` refresh (`v1.5.0` → `v1.5.1`): updated **Standards Pageworks** repository path to `haryirfantri/standards-pageworks` and synced Source Standards, Precedence Notice, and Table 5 manifest to `E01 (v2.7.1)`, `E04 (v2.4.1)`, and `Library-Index.md (v2.1.1)`. | `v1.5.1` |
| `PUB-04` | `ERRATA` refresh (`v1.3.0` → `v1.3.1`): updated **Standards Pageworks** repository path to `haryirfantri/standards-pageworks` in Sections 1 and 2 and synced Governing Standards and Section 5.1 manifest to `E01 (v2.7.1)`, `E04 (v2.4.1)`, and `Library-Index.md (v2.1.1)`. | `v1.3.1` |
| `Library-Index.md` | `ERRATA` release (`v2.1.0` → `v2.1.1`): synced `E01 (v2.7.1)`, `E04 (v2.4.1)`, `PUB-01`–`PUB-04`, `REC-A03-001` summary, and registered `REC-A04-033`. | `v2.1.1` |

**Trigger.** Cross-repository audit confirmed **Standards Pageworks** now lives in its dedicated repository `haryirfantri/standards-pageworks`, leaving stale `haryirfantri/irvantri` (`apps/Standards-Pageworks/`) links in active standards, publications, `REC-A03-001`, `README.md`, and `.github/workflows/browser-e2e.yml`. Historical closed gate records (`REC-A04-026`, `REC-A04-027`, `REC-A04-029`) remain unmodified as historical audit evidence.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report`, `make build-check`, and `python3 -m unittest discover -s tools/tests -v` (including new `tools/tests/test_agent_shims.py` verifying `AGENTS.md`/`CLAUDE.md`/`GEMINI.md` and `.agents/skills` + `.claude/skills` symlink parity).
* **Additional measurements:** Verified zero remaining active references to `haryirfantri/irvantri` (`apps/Standards-Pageworks/`) across `README.md`, `.github/`, `01_Standards/`, `04_Publications/`, and `REC-A03-001`.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 87 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.1.1) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 29 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (73 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 31 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 43 files scanned, 967 hex values against 67 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 253 tokens (124 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 96 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 126 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `E01`, `E04`, `PUB-03`, `PUB-04`, `REC-A03-001`, `README.md`, `browser-e2e.yml` | `A01 §5.8.1`, `E01 §5.5.12`, `E04 §5.4.6` | Pass | `rg` scan confirmed all active references now point to `haryirfantri/standards-pageworks`; historical closed records (`REC-A04-026`/`027`/`029`) preserved verbatim. |
| Repository tooling & agent shims | `tools/tests/test_agent_shims.py` | Pass | Migrated `.claude/skills/` → `.agents/skills/` with `.claude/skills` symlink and verified `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, and all 16 `SKILL.md` frontmatters pass `make test`. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`47122925508`](https://github.com/haryirfantri/irvantri-standards/actions/runs/47122925508) on commit `9ad4b5c` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
