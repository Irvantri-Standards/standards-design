# REC-A04-114 — Neutrality Operations and Dispositions Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-114` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-25` |
| **Status** | `Approved` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v2.0.0)`, `G01 (v8.0.0)`, `H01 (v3.1.0)` |
| **Expiry Date** | `None` |

## 1. Context

The [assessment](https://github.com/Irvantri-Standards/standards-design/issues/434#issuecomment-8069406251) of `2026-12-25` found gaps in this repository. The neutrality profile listed only the scan as an operation (`G01 §5.12.1`). Tests for a relocated checkout and missing tools covered little more than the `Makefile` (`§5.12.4`–`§5.12.5`, `H01 §5.10.6`). The change to enforcing mode did not show its coverage before and after (`G01 §5.12.7`), and the current advisory findings had no recorded disposition (`§5.12.8`). Tracked in issue [#436](https://github.com/Irvantri-Standards/standards-design/issues/436).

## 2. Decision

The profile lists four operations. Every workflow runs on `ubuntu-24.04`, and a test compares the workflows with the profile.

| Operation | Environment | Tests |
| :--- | :--- | :--- |
| `verify`: the shared neutrality scan | `Node 22` | Checker tests in `library-checks`; the App verifies each run |
| `library-checks`: lint, types, tests, library checks and generated files | `Python 3.12`, `Node 22` | `test_portability.py`: relocated checkout, missing Git and missing PDF library; `test_makefile_venv.py` |
| `browser-check`: component gallery | `Node 22`, `Chromium` | `e2e/portability.test.mjs`: relocated checkout and missing Playwright, when browser files change |
| `repository-jobs`: pull request text, file size, scheduled, manual and release jobs | `Python 3.12`, `Node 22`, GitHub Actions | The unit tests of their tools in `library-checks` |

* The GitHub workflows cite `REC-A04-094`, which makes GitHub a required platform.
* `file_maintainability.py` finds its own checkout, and stops with a message when Git is missing. Before, it failed with an unexplained error.
* The jobs that release, publish or tag change only their operating system version.

## 3. Coverage

All runs use checker `3b139602bc7803a298740833e1b254ba05e54a0f`.

| Commit | Mode | Tracked | Scanned | Excluded | Blocking | Review |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `9c90f21`, before enforcing mode | report-only | 1,454 | 289 | 1,165 | 0 | 51 |
| `249ebb6`, enforcing mode | enforcing | 1,452 | 287 | 1,165 | 0 | 50 |
| `e1c9839`, before this change | enforcing | 1,452 | 287 | 1,165 | 0 | 50 |
| This change | enforcing | 1,455 | 290 | 1,165 | 0 | 52 |

The change to enforcing mode deleted two scanned paths: `.neutrality/binding.json` and `08_Tools/platform-neutrality/step.test.mjs`. No exclusion changed in either step. The three paths added here are this record and two tests.

## 4. Dispositions

None of the 52 review items is waived. The items stay in the report, because a disposition does not hide a finding.

| Items | Paths under `08_Tools/` | Disposition | Reason |
| ---: | :--- | :--- | :--- |
| 11 | `e2e/verify_pub01.mjs`, `file_maintainability.py`, `inspection/prepare_git.py`, `library_checks.py`, `patch_check.py`, `pin_watch.py`, `platform-neutrality/run.mjs`, `platform-neutrality/source.mjs`, `regenerate.py`, `release_prep.py`, `verify_subject.py` | Intrinsic | They start Git, the current runtime or a declared project tool |
| 19 | `e2e/portability.test.mjs`, five tests in `platform-neutrality/`, 13 files `tests/test_*.py` | Intrinsic | Tests start the same tools |
| 21 | `platform-neutrality/pairs.json`, `platform-neutrality/rules.test.mjs`, `platform-neutrality/cli.test.mjs`, `tests/fixtures/platform_neutrality.json`, `tests/test_makefile_venv.py` | Test data | Deliberate examples that the rules must detect |
| 1 | `platform-neutrality/rules.mjs` | Rule text | The rule matches its own pattern |

## 5. Alternatives and Limits

* One operation per workflow was rejected: eleven entries would repeat the same environments.
* Leaving `ubuntu-latest` was rejected: it moved to a newer system without a change here.
* No other operating system or runtime version is claimed. The `Windows` paths in the `Makefile` are tested as text only.
* The release, publishing and tagging jobs were not run for this change.
* This record is not evidence that the repository conforms to `G01 §5.12` or `H01 §5.10`.

## 6. Review Triggers

* A new workflow, runtime or operating system.
* The end of support for `ubuntu-24.04` on GitHub.
* A new advisory finding.

## 7. Approver Sign-Off

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`). This record has no effect before that merge.
