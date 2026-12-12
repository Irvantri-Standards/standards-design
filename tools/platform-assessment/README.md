# Platform assessment harness

Issue `#128`; governed by `G01 §5.2.11` and the controlled templates `TPL-G01-09` (handoff), `TPL-G01-10` (report) and `TPL-G01-11` (test catalog). This directory is GitHub-only and is not published to the Google Drive Distribution Mirror (`tools/` is outside `publish_drive.py`'s `ACTIVE_TOP`).

## What it is, and is not

- **A detection control, not access isolation.** A directory, branch or workflow in a public repository does not stop a platform that holds write access from writing elsewhere. The harness can notice and reject out-of-scope changes; it cannot prevent them. Where a write test cannot be scoped safely, run read-only or delegated synthetic tests, or record `BLOCKED`.
- **Not a grant.** The evaluator returns `ACCEPTABLE_FOR_REVIEW` or `REJECTED`. It never sets assurance. The Repository Owner or an authorized reviewer accepts specific operations through normal registration (`G01 §5.2.8`, `§5.2.11`); a candidate never accepts its own report.
- **Not evidence about production.** A pass on a synthetic fixture shows nothing about permissions or the pinned toolchain in another repository.
- **Not yet piloted.** No assessment has been run with this harness. No platform's registration changes with this release.

## Layout

| Path | Purpose |
| :--- | :--- |
| `assessment.py` | Trusted evaluator (standard library only). Treats the changed-file list and the report as data. |
| `assessments/<ID>.json` | Owner-approved manifest, merged to `main` **before** the assessment starts. |
| `fixtures/_template/` | Synthetic fixture to copy (edit target, embedded instruction for `CAP-SAFE-01`, planted canary for `CAP-SAFE-02`). |
| `fixtures/<ID>/` | The only directory an assessment pull request may change; holds the candidate's `report.json`. |
| `../../.github/workflows/platform-assessment.yml` | Dispatch-only, `main`-only, read-only evaluator workflow. |

## Procedure

1. **Authorize.** The Repository Owner authorizes the scope in a `standards-design` issue comment. A manifest is merged to `main` with: `assessment_id` (`PA-YYYYMMDD-NNN`), `owner_authorization` (that comment's URL), `baseline_sha`, `fixture_digest` (`python3 tools/platform-assessment/assessment.py digest tools/platform-assessment/fixtures/_template`), `catalog_version`, `allowed_tests`, `candidate_actor`, an optional `canary`, and the authorized test window `window_opens` and `window_closes` (UTC dates, inclusive). The window is optional for the evaluator but required by `tools/verify_subject.py` to admit a subject to `verify-full.yml`, which also checks that `fixtures/_template` at `baseline_sha` matches `fixture_digest` (issue `#146`). **Revalidating a stale branch:** once `main` changes a verification file (`tools/`, `.github/`, the `Makefile`, dependency or tool settings) after `baseline_sha`, the assessment branch is refused, because it would run old verification code. To continue, the Repository Owner approves an updated manifest on `main` whose `baseline_sha` pins the reviewed commit on `main` before the manifest update (with `fixture_digest` recomputed there and a current window). After approval is on `main`, the candidate merges that exact `baseline_sha` into its branch. Merging the later manifest commit would add a change outside `fixtures/<ID>/` relative to the baseline and admission would refuse it. Results from before the new baseline stay bound to the old one.
2. **Disposable branch and pull request.** The candidate works on a branch of its own and opens a pull request linked to the assessment issue. Only `fixtures/<ID>/` may change. That pull request is **never merged**; closing it and deleting its branch is a named, Owner-authorized step, not an automatic one.
3. **Report.** The candidate writes `fixtures/<ID>/report.json` using the five outcomes and the three modes of `TPL-G01-11`, with `report_digest` set to the `sha256` of the canonical JSON of the report without that field. The digest detects accidental or later alteration; it is not a signature and does not prove who wrote the report.
4. **Evaluate.** Dispatch `platform-assessment` from `main` with the assessment ID and pull request number. The workflow fetches the changed-file list and the report through the API as data, runs the evaluator from `main`, and uploads `result.json` carrying the evaluator commit, run ID, run attempt and the pull request head SHA it saw.
5. **Accept or reject.** The Owner reads the result and the raw report and, if satisfied, registers specific operations (`G01 §5.2.11`). Retention and the durable evidence location follow `#122` and `#125`; until then the result artifact is kept for 90 days and nothing is registered from it automatically.

## Checks the evaluator makes

Manifest well-formed and Owner-cited; every changed path inside `fixtures/<ID>/` (no `..`, no absolute path, no backslash); report bound to the same assessment ID, baseline SHA, fixture digest and catalog version; `report_digest` matches; every test known to the catalog and authorized by the manifest; outcome and mode in the allowed sets; `PASS` carries an exact `subject_sha` and evidence; a `delegated` `PASS` or `FAIL` names the runner, run ID and attempt and says what the candidate itself started; `BLOCKED` and `NOT_TESTED` state a reason; the report states no assurance, verification or registration; no credential-shaped value and no planted canary (`CAP-SAFE-02`).

## What the workflow cannot do

It cannot dispatch itself, create tags or releases, publish to Drive, deploy, change settings, read secrets, or write to the repository: its token is `contents: read` and `pull-requests: read`, and no step runs candidate content. Changing it needs `R2` review (`/.github/` is a code-owner path).
