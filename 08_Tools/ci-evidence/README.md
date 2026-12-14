<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / CI verification evidence and artifact retention

# CI verification evidence and artifact retention

Use this guide to check whether a report belongs to the commit under review. For the release record itself, see [release preparation](../release-prep/README.md).

**Retention.** The [library checks workflow](../../.github/workflows/library-checks.yml) requests 90 days for `library-check-report-<commit>`. GitHub can expire or delete artifacts earlier. The durable evidence is the measured result, run URL and commit recorded in Git under [A04 §5.1.7](../../01_Standards/A_Governance/A04_Compliance-and-Exceptions.md).

## Verify a downloaded report

1. Open the expected run and confirm the repository, workflow, run attempt and commit. Extract the report artifact into a clean directory.
2. On a pull request, distinguish the **tested merge SHA** (`GITHUB_SHA` in the workflow) from the **PR head SHA** recorded for citation. Use the tested SHA for the manifest check.
3. From the repository root, set `REPORT` to the extracted directory containing the manifest. Set `SHA` and `RUN_ID` from GitHub independently of the downloaded files.

```sh
python3 08_Tools/ci_evidence.py verify \
  --manifest "${REPORT:?}/evidence-manifest.json" --report-dir "$REPORT" \
  --expect-sha "${SHA:?}" --expect-run-id "${RUN_ID:?}"
```

A valid manifest can document a failed run. Check `results.verdict` and command exit codes separately. If the artifact has expired, cite the existing governance record. Identify any new measurement as a separate run.

## Manifest reference

[ci_evidence.py](../ci_evidence.py) builds and verifies schema `1.0.0`. The workflow supplies the actual command results, including failures. A missing or inconsistent report fails verification.

`subject` (repository, full `commit_sha`, ref, event), `run` (workflow, `run_id`, `run_attempt`, `run_url`), `toolchain` (Python version, runner OS), `commands` (text and integer exit code), `results` (`pass` or `fail` verdict, failing and known counts, check count, the commit the report itself names), `artifacts` (name and per-file path, SHA-256, bytes), `retention` (`guarantee: "none"`). `verify` rejects: wrong schema or mode; short or missing SHA; non-numeric run ID or attempt; a run URL that does not match the repository and run; a different expected SHA or run; missing toolchain or commands; `unknown` verdicts; a `pass` with failing findings or a non-zero exit code; a report that names another commit; missing, altered, extra or unsafe-path files; and a retention guarantee. With `--now` and `--artifact-expires` it reports an expired artifact and points to the record.

## Which workflow to use

The required `library-checks` job records `full` evidence from separate steps. A failed command overrides a passing library report. Finding counts still refer to the library measurements. The schema also supports `browser`. The [gallery job](../../.github/workflows/browser-e2e.yml) reports its own results. Check whether it exercised the gallery or exited early.

`verify-full.yml` (issue `#146`, `REC-A04-064`) also records `full` evidence: a dispatch from `main` that runs `make check` on one explicit commit SHA. It is not a required check. It admits (`08_Tools/verify_subject.py`) only a commit already merged into `main`, or one covered by an approved assessment manifest on `main` that authorizes `CAP-EXEC-02`, states a test window that includes today (UTC), and whose `fixture_digest` matches the fixture template at its baseline, with every change since the manifest baseline inside `08_Tools/platform-assessment/fixtures/<ID>/`. Either way the commit may differ from `main` only in library content and assessment data. The manifest is built in a separate job from `main` and records the raw `make check` exit code, `subject.workflow_sha`, the source artifact ID and digest, the GitHub actor, and `run.dispatch`, which is always `assisted`: with one shared identity, delegation cannot be verified.

**Pre-merge limits.** A change to `08_Tools/`, `.github/`, `.agents/`, `.claude/`, the `Makefile`, dependency files or tool settings cannot be verified by this runner before merge. Verify it by: (1) the pull request's `library-checks` run, which is pinned to Python `3.12` but runs its own list of commands, not `make check`; (2) `make check` by the author where the toolchain allows, recorded in the pull request; (3) the Change Reviewer reading the whole diff; (4) after merge, a `verify-full.yml` run on the merged commit. None of (1) to (3) is `CAP-EXEC-02` evidence.

See [platform assessment](../platform-assessment/README.md) for fixture admission and [the verification workflow](../../.github/workflows/verify-full.yml) for its dispatch contract.

## Historical measurements · 2026-12-12

Read through the GitHub REST API (`GET /repos/…/actions/artifacts`) for `standards-design`, public repository:

| Artifact | Created (UTC) | Expires (UTC) | Days | Requested |
| :--- | :--- | :--- | :--- | :--- |
| `library-check-report-65918659…` | 2026-12-12 03:09:52 | 2027-03-12 03:09:33 | 90 | `retention-days: 400` |
| `library-check-report-daf91d2b…` | 2026-12-12 03:10:47 | 2027-03-12 03:10:24 | 90 | `400` |
| `library-check-report-c7e4b1e6…` | 2026-12-12 03:12:05 | 2027-03-12 03:11:43 | 90 | `400` |
| `irvantri-design-system-c7e4b1e6…` | 2026-12-12 03:12:06 | 2027-03-12 03:11:43 | 90 | `retention-days: 90` |

The listing also reported about 13.9 KB per report and about 107 KB per design-system bundle. The same finding was observed independently on run `48896143992` (artifact `16581390019`, expiry `2027-03-11`). `standards-pageworks` listed **0 artifacts** and its workflows contained no upload step.

**Reading.** The sampled reports requested 400 days and received 90. A cap at the repository, organization or plan level is the likely cause, but the settings endpoint was unavailable during that investigation (the proxy returned 403), so the cause, the maximum allowed value, and any storage cost are **not verified**. These are observations for these runs, not a policy GitHub guarantees; the requested value in the workflow is therefore not evidence of any retention.
