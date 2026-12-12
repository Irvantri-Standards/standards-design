# CI verification evidence and artifact retention

Issue `#122`. Tooling: `tools/ci_evidence.py` (build and verify a manifest); tests: `tools/tests/test_ci_evidence.py`. Related: `A04 §5.1.7` (CI citation), `H01 §5.7.1` (least privilege), `#128` (assessment results), `#125` (registry).

## 1. What was measured (2026-12-12)

Read through the GitHub REST API (`GET /repos/…/actions/artifacts`) for `standards-design`, public repository:

| Artifact | Created (UTC) | Expires (UTC) | Days | Requested |
| :--- | :--- | :--- | :--- | :--- |
| `library-check-report-65918659…` | 2026-12-12 03:09:52 | 2027-03-12 03:09:33 | 90 | `retention-days: 400` |
| `library-check-report-daf91d2b…` | 2026-12-12 03:10:47 | 2027-03-12 03:10:24 | 90 | `400` |
| `library-check-report-c7e4b1e6…` | 2026-12-12 03:12:05 | 2027-03-12 03:11:43 | 90 | `400` |
| `irvantri-design-system-c7e4b1e6…` | 2026-12-12 03:12:06 | 2027-03-12 03:11:43 | 90 | `retention-days: 90` |

The listing also reports about 13.9 KB per report and about 107 KB per design-system bundle. The same finding was observed independently on run `48896143992` (artifact `16581390019`, expiry `2027-03-11`). `standards-pageworks` lists **0 artifacts** and its workflows contain no upload step.

**Reading.** Reports requested for 400 days expire after 90. A cap at the repository, organization or plan level is the likely cause, but the settings endpoint is not reachable from this session (the proxy returned 403), so the cause, the maximum allowed value, and any storage cost are **not verified**. These are observations for these runs, not a policy GitHub guarantees; the requested value in the workflow is therefore not evidence of any retention.

## 2. Policy

1. **No retention guarantee is claimed.** An artifact is a convenience copy that may expire in about 90 days, or earlier if deleted. A manifest records `retention.guarantee: "none"` and the validator rejects any other value.
2. **Durable evidence is the governance record in git.** A `REC-` record cites the commit SHA, the CI run URL (`new_rec.py --cite-ci`, `A04 §5.1.7`) and the measured results copied into it. Those survive artifact expiry; the run page itself may not.
3. **Bind evidence to a subject.** Every claim names the full commit SHA, workflow, run ID, run attempt, toolchain, commands with exit codes, results, and the artifact name with a SHA-256 for each file. In a `library-checks` run, if the library report passes but a recorded command fails, the manifest verdict is `fail` and the finding counts still describe the library report. A pass for another SHA, a different run, an unlisted or altered file, or an unknown verdict is not evidence.
4. **An expired artifact is cited by its record**, never re-created and passed off as the original.
5. **Longer-lived copies are a separate, Owner-decided step.** If the Owner wants an archive beyond 90 days, the options are (a) commit a sanitized manifest (no raw logs) to a path outside the Drive mirror, or (b) an access-controlled archive. Neither is built here; no credential, setting, or Drive change is made.

## 3. Manifest (`schema_version` `1.0.0`)

`subject` (repository, full `commit_sha`, ref, event), `run` (workflow, `run_id`, `run_attempt`, `run_url`), `toolchain` (Python version, runner OS), `commands` (text and integer exit code), `results` (`pass` or `fail` verdict, failing and known counts, check count, the commit the report itself names), `artifacts` (name and per-file path, SHA-256, bytes), `retention` (`guarantee: "none"`). `verify` rejects: wrong schema or mode; short or missing SHA; non-numeric run ID or attempt; a run URL that does not match the repository and run; a different expected SHA or run; missing toolchain or commands; `unknown` verdicts; a `pass` with failing findings or a non-zero exit code; a report that names another commit; missing, altered, extra or unsafe-path files; and a retention guarantee. With `--now` and `--artifact-expires` it reports an expired artifact and points to the record.

```sh
python3 tools/ci_evidence.py build --report-dir check-report --mode full --command "make check=0" --out check-report/evidence-manifest.json
python3 tools/ci_evidence.py verify --manifest check-report/evidence-manifest.json --report-dir check-report --expect-sha <SHA> --expect-run-id <ID>
```

## 4. Modes

Only modes with a distinct subject and result are defined: **`full`** (`library-checks`: every command of `make check` — lint and type check, tests, the four build-check drift guards, the library checks — run as separate steps, each recorded with its exit code; a test fixes this against the `Makefile`, issue `#146`) and **`browser`** (`browser-e2e`: the browser measurements). **`quick`** is not defined: `make check` is the one pinned entry and a faster subset would be a second, weaker definition of a pass. **`print`** is not defined: no print-specific workflow exists to describe. Add either with a workflow that runs it and a test that fixes its meaning. `verify-full.yml` (issue `#146`, `REC-A04-064`) also records `full` evidence: a dispatch from `main` that runs `make check` on one explicit commit SHA. It is not a required check. It admits (`tools/verify_subject.py`) only a commit already merged into `main`, or one covered by an approved assessment manifest on `main` that authorizes `CAP-EXEC-02`, states a test window that includes today (UTC), and whose `fixture_digest` matches the fixture template at its baseline, with every change since the manifest baseline inside `tools/platform-assessment/fixtures/<ID>/`. Either way the commit may differ from `main` only in library content and assessment data. The manifest is built in a separate job from `main` and records the raw `make check` exit code, `subject.workflow_sha`, the source artifact ID and digest, the GitHub actor, and `run.dispatch`, which is always `assisted`: with one shared identity, delegation cannot be verified.

**Executable changes are not covered.** A change to `tools/`, `.github/`, `.agents/`, `.claude/`, the `Makefile`, dependency files or tool settings cannot be verified by this runner before merge. Verify it by: (1) the pull request's `library-checks` run, which is pinned to Python `3.12` but runs its own list of commands, not `make check`; (2) `make check` by the author where the toolchain allows, recorded in the pull request; (3) the Change Reviewer reading the whole diff; (4) after merge, a `verify-full.yml` run on the merged commit. None of (1) to (3) is `CAP-EXEC-02` evidence.

## 5. Workflows: what changed

`library-checks.yml` now (issue `#122`, Owner-approved, `REC-A04-058`): (a) builds and verifies the manifest after the checks, binding it to `GITHUB_SHA` and `GITHUB_RUN_ID` and recording the pull request head SHA when there is one (on `pull_request`, `GITHUB_SHA` is the merge commit GitHub builds, and `A04 §5.1.7` cites the head); the manifest is uploaded with the report; (b) requests `retention-days: 90`, the value GitHub honored, instead of 400. The manifest step is `if: always()`, so a missing or inconsistent report turns the job red, and a failing check still produces a `fail` manifest that verifies.

Unchanged: required check names (`library-checks`, `e2e`, `pr-body-check`), the `pull_request`, `push` and `workflow_dispatch` triggers, `permissions`, and pinned action SHAs (tests pin these facts). `workflow_dispatch` access and token scope were not tested here; the dispatch path of `#128` is the first live test. Manifest build and verify use only the Python standard library and read no event text except the pull request head SHA.
