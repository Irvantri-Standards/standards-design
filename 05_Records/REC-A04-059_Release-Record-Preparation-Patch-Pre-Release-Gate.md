# REC-A04-059 — Release Record Preparation Patch Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-059` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `H01 (v2.0.0)`, `Library-Index.md (v2.5.19)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.19)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `tools/release_prep.py`, `tools/tests/test_release_prep.py`, `tools/release-prep/README.md` | New driver (`propose`, `check-patch`, `verify-citation`), 12 tests, and operating notes | issue `#126` |
| `.github/workflows/release-prep.yml` | New dispatch-only, read-only workflow that uploads a proposed record patch and manifest | R2 path |
| `Library-Index.md`, `README.md` | Register this record | `Library-Index.md v2.5.19` |

**Trigger.** Issue `#126`, within the Owner-approved platform-neutral program (`2026-12-12`, `#120`). No standard, template or pin changes.

**Choices recorded here (`G01 §5.7.3`).** (1) The workflow only proposes: it never commits, pushes, opens a pull request, tags, releases, merges or publishes; `tag-release.yml` stays the only tagger. (2) It proposes a record only if `library_checks.py` passes and its report names the exact reviewed commit; otherwise `rejected`. (3) The proposal is declared `record_complete: false`; Sections 1, 2 and 4, the CI citation and Owner review stay human. (4) The measurement and record tools run from the named commit under a read-only token with no secrets, while the driver comes from `main`, as in `#123`. (5) `verify-citation` makes post-citation commits visible (`current`, `citation-only`, `stale`, `unrelated`) instead of silently accepting them.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** Unit tests of the driver and the workflow's properties; a dry run of `propose` and `check-patch` on a clean clone of `main` at `170ddf7` (the proposal named the next record and `check-patch` returned OK); no browser or PDF check applies.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 138 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.19) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 58 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 176 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| Driver and workflow properties | `python3 -m unittest tools.tests.test_release_prep` | Pass | 12 tests: clean proposal bound to the commit; wrong SHA and dirty tree refused; failing measurement and wrong-commit report proposed nothing; input validation; tamper and scope checks; five citation statuses; workflow read-only, dispatch-only, pinned, no tag, push or publish |
| Dry run on the real repository | Manual | Pass | `propose` on `170ddf7` in a scratch clone: verdict `proposed`, three files changed, report commit equal to base SHA, `check-patch` OK |
| Live workflow run | Not run | Not done | The workflow cannot be dispatched before it is on `main`; a first dry run needs an Owner decision after merge |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`48927075329`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48927075329) on commit `94d1fe9` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`).
* **Approver:** Hary Irfantri
