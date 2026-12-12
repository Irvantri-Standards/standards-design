# Release record preparation (patch only)

Issue [#126](https://github.com/Irvantri-Standards/standards-design/issues/126). Prepares the mechanical part of a controlled release without a local toolchain. It builds on `tools/regenerate.py` (#123), `tools/ci_evidence.py` (#122) and the existing `new_rec.py --register` and `--cite-ci` steps.

**What it does.** `.github/workflows/release-prep.yml` (dispatch only, from `main`, read-only, no secrets) checks out the trusted driver from `main` and the named commit separately, runs `library_checks.py` on that commit, and only if the measurement passes and its report names that exact commit runs `new_rec.py --register` and `bump.py INDEX errata`. It uploads `release.patch`, `release-manifest.json` and the measured `check-report.json` (90 days requested; GitHub gives no retention guarantee).

**What it never does.** Commit, push, open a pull request, tag, release, publish to Drive, merge, or accept a release. The record it proposes is declared `record_complete: false`: Sections 1, 2 and 4 and the decision are written by the author, the pull request is opened by the normal path, and the CI run is cited with `new_rec.py --cite-ci`. `tag-release.yml` stays the only workflow that tags the register, after the Owner merges.

**Evidence is bound to the commit.** The manifest records `base_sha`, the report's own `commit` (must equal `base_sha`), the report SHA-256, the verdict, and the patch SHA-256. A failing measurement or a report for another commit produces `rejected` and no record. Measurements are never typed in by hand.

**Commits after citation.** `python3 tools/release_prep.py verify-citation --rec 05_Records/REC-....md` compares the commit the record cites with `HEAD`:

| Status | Meaning | Action |
| :--- | :--- | :--- |
| `uncited` | No CI citation yet | Cite after checks pass |
| `current` | Record cites `HEAD` | None |
| `citation-only` | Only the record's own citation line changed since the cited commit | Expected; the CI run on the new head verifies it |
| `stale` | Anything else changed after the cited commit | Re-run checks on the head and re-cite |
| `unrelated` / `unknown-commit` | Cited commit is not an ancestor of, or not in, this checkout | Re-measure and re-cite |

`check-patch` re-validates a downloaded patch against its manifest: digest, allowed paths (`05_Records/REC-*.md`, `Library-Index.md`, `README.md` only), exactly one record, no modes, renames or symlinks.

**Apply.** Download the artifact, run `check-patch`, then `git apply release.patch` on a branch from the same commit, finish the record, and open the pull request. The Owner reviews the record and PR and authorizes any merge by name.

Tests: `python -m unittest tools.tests.test_release_prep`.
