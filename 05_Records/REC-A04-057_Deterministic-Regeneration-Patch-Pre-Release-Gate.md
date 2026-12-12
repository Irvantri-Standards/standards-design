# REC-A04-057 — Deterministic Regeneration Patch Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-057` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `H01 (v2.0.0)`, `Library-Index.md (v2.5.17)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.17)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/regenerate.py`, `tools/tests/test_regenerate.py` | New driver: runs a fixed list of four generators on a clean checkout of one reviewed SHA and emits an exact patch and a manifest; `check-patch` validates them; 12 tests | issue `#123` |
| `.github/workflows/regenerate.yml` | New dispatch-only, `main`-only, read-only workflow that uploads the patch and manifest | R2 path |
| `Library-Index.md`, `README.md` | Register this record | `Library-Index.md v2.5.17` |

**Trigger.** Issue `#123` under the Owner-approved program (`2026-12-12`). No standard, template or pin changes.

**Choices recorded here (`G01 §5.7.3`).** (1) The generator list is fixed in the driver (`build_tokens_css`, `build_readme`, `sync_pub01`, `sync_skills`) with an output glob for each; no argument, issue text, or patch text selects a command. (2) The driver refuses a SHA other than the reviewed one, a dirty tree, a failing generator, and any change outside the allowed outputs; it never commits, pushes, or opens a pull request. (3) `git add --intent-to-add` is the only index change, so new generated files appear in the patch. (4) The workflow runs the driver from `main` and the generators from the named commit, with a read-only token, no secrets, and no persisted credentials; generators in that commit are therefore executed code, which is why a change to `tools/` is already an R2 path. (5) The patch is applied only through a reviewed pull request, where the required checks run on the result (`H01`); release scaffolding (`bump.py`, `new_rec.py`) is deliberately not automated here. (6) Canonical standards are never edited to satisfy a generator.

**Not verified.** The workflow has not run (dispatch needs it on `main`); the driver was run locally on a clean `main` checkout (verdict `no-drift`) and on a scratch clone with a stale generated file (verdict `drift`, patch applies to the clean base).

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** *List any browser, PDF, or manual checks performed.*

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 136 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.17) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 56 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 174 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Clean `main` yields no drift | Manual run | Pass | `no-drift`, empty patch, `check-patch` OK |
| Stale generated file yields an exact patch | Manual run | Pass | Scratch clone: `drift`, one file, patch applies to the clean base |
| Scope, tamper and failure cases | Unit tests | Pass | 12 tests: out-of-scope output, failing generator, wrong SHA, dirty tree, tampered patch, other path, traversal, mode change, findings |
| Workflow boundary | Unit tests | Pass | Dispatch-only, read permissions, no writes, no secrets, no push or commit, `persist-credentials: false` |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48924296343`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48924296343) on commit `e0ba8f9` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
