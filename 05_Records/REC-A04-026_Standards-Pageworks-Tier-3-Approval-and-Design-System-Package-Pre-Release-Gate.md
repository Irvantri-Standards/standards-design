# REC-A04-026 — Standards Pageworks Tier 3 Approval and Design System Package Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-026` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-11-29` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v2.0.0)`, `A02 (v2.0.0)`, `A03 (v1.2.0)`, `A04 (v1.2.1)`, `B01 (v2.1.1)`, `C02 (v1.3.0)`, `D01 (v1.1.0)`, `D03 (v2.0.1)`, `Library-Index.md (v2.0.10)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.2.1) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.0.10)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `REC-A03-001` | Formal Approver authorization establishing `Standards Pageworks` as an `Active` `Tier 3` Endorsed Sub-Brand (`A03 §5.1.3`–`§5.1.5`) for the internal authoring software product (`haryirfantri/irvantri`, `apps/Standards-Pageworks/`). | `Approved` |
| `A03` | `MINOR` release (`v1.1.1` → `v1.2.0`) per `A03 §5.7.1`, linking `REC-A03-001` in Section 7 Linked Artifacts and Section 8 Revision History. | `v1.2.0` |
| `C02` | `MINOR` release (`v1.2.0` → `v1.3.0`) per `C02 §5.5.2`, registering `Standards Pageworks` (`Tier 3`, `Active`, effective `2026-11-29`) in Clause `5.3.2`. | `v1.3.0` |
| `PUB-01`, `PUB-02`, `PUB-03` | Refreshed `PUB-01 (v2.2.3)` and `PUB-03 (v1.4.3)` manifests; released `PUB-02 (v2.2.0)` (`MINOR`) adding `Standards Pageworks` to Section 3.1 / Table 3 and syncing Table 6 to `A03 (v1.2.0)`, `C02 (v1.3.0)`, `PUB-01 (v2.2.3)`, and `Library-Index.md (v2.0.10)`. | `PUB-01 (v2.2.3)`, `PUB-02 (v2.2.0)`, `PUB-03 (v1.4.3)` |
| Package Tooling & Workflow | Extended `tools/build_tokens_exports.py` to emit runtime ESM + TypeScript declarations (`tokens.mjs`/`tokens.d.ts`, `marks.mjs`/`marks.d.ts`), canonical `AST-B01` `SVG` marks (`marks/*.svg`), and favicon/app icons (`icons/*`) with typed `package.json` `exports` and `--version` override; updated `.github/workflows/publish-package.yml` and expanded `tools/tests/test_design_system_tools.py`. | `@haryirfantri/design-system` |

**Trigger.** Owner approval of Phase 1 of the **Standards Pageworks** implementation plan (governance registration and `@haryirfantri/design-system` package readiness prior to bootstrapping the private Group product repository `haryirfantri/irvantri`).

## 2. Method

* **Automated checks:** `make test` (`39` Python unit tests + `6/6` Node `test_pdf_finish.mjs` suites), `make build-check` (`5` drift guards), and `python3 tools/library_checks.py --report-dir check-report` (local checks without `pypdf`; full `15/15` suite verified in GitHub Actions `library-checks` CI).
* **Package verification:** `python3 tools/build_tokens_exports.py --out-dir /tmp/ds-pack-test --scope @haryirfantri --registry https://npm.pkg.github.com` + `npm pack --dry-run` (`25` files, `83.6 kB` compressed tarball) + Node ESM `import()` check on `tokens.mjs` and `marks.mjs` + CommonJS `require()` check on `tailwind.preset.cjs`.

## 3. Automated Library Check Evidence (`A04 (v1.2.1) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 23 standard headers compared; 86 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.0.10) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 32 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 4 publications checked (72 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 24 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 23 standard review dates (0 due within 30d) and 27 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 46 files scanned, 1174 hex values against 46 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 201 tokens (96 colour, 2 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 246 --is-* references resolved across 5 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 73 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 139 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | Verified in GitHub Actions `library-checks` run `46258962241` with `pypdf` (`15/15` passing, `0` failing) |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | Verified in GitHub Actions `library-checks` run `46258962241` with `pypdf` (`15/15` passing, `0` failing) |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 3 HTML templates measured; 2 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| `REC-A03-001`, `A03 (v1.2.0)` | `A03-C1`, `A03-C8` | Pass | `Standards Pageworks` maps to `Tier 3` Endorsed Sub-Brand with `REC-A03-001` approval, `A03 §5.1.4` standalone software rationale, `A03 §5.1.5` mandatory `Irvantri Standards` primary header attribution, and `A03 §5.7.1` `MINOR` revision. |
| `C02 (v1.3.0)`, `PUB-02 (v2.2.0)` | `C02-C3`, `C02-C5`, `C02-C6` | Pass | `Standards Pageworks` registered in `C02 §5.3.2` and mirrored in `PUB-02` Table 3 with exact controlled statuses (`Tier 3`, `Active`) and zero prohibited terms. |
| `tools/build_tokens_exports.py` | `D01-C3`, `B01-C1` | Pass | `npm pack --dry-run` verified `25` files (`83.6 kB`), `11` canonical `AST-B01` `SVG` marks (`viewBox` metadata intact), `4` binary favicon/app icons, and live Node ESM `import()` of `tokens.mjs` and `marks.mjs`. |

## 5. Non-Conformity Register (`A04 (v1.2.1) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.2.1) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings (`15/15` checks passing). The continuous integration (`CI`) `library-checks` run [`46258962241`](https://github.com/haryirfantri/irvantri-standards/actions/runs/46258962241) on commit `93b3c39` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
