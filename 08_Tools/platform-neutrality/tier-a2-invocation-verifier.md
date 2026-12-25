# Tier A2 invocation verifier specification

[Option A design](option-a-trust-source.md) · [Prototype](prototype.md) · [Issue 298](https://github.com/Irvantri-Standards/standards-design/issues/298) · [REC-A04-094](../../05_Records/REC-A04-094_GitHub-and-Cloudflare-Platform-Dependency-Decision.md)

> **Status:** Design specification and local pure verifier module (`verifier.mjs`, `verifier-input.schema.json`) for the **Tier A2** direction selected by the Repository Owner on `2026-12-23` ([issue #298 comment](https://github.com/Irvantri-Standards/standards-design/issues/298#issuecomment-7978516794)). Deployed as the Worker and GitHub App `standards-neutrality` ([issue #388](https://github.com/Irvantri-Standards/standards-design/issues/388)). The three product repositories run in enforcing mode (`REC-A04-113`). Since `2026-12-25` an active `Neutrality` ruleset requires its check on `main` in all three.

## 1. Why Tier A2 needs an independent invocation verifier

Under Tier A2, consumer repositories call the SHA-pinned reusable workflow ([option-a-reusable-workflow.yml](option-a-reusable-workflow.yml)) hosted in `Irvantri-Standards/standards-hub`. Because a GitHub Free/Team plan does not provide Organization Ruleset `workflows` enforcement, a pull request could edit `.github/workflows/` to delete the call, swap the reusable workflow SHA, or spoof a passing job name.

An independent **GitHub App** backed by a **Cloudflare Worker** (`REC-A04-094`) closes that gap:

- Each repository's `main` Ruleset requires the check run `standards-neutrality` with the expected source set strictly to that GitHub App (not GitHub Actions).
- A pull request editing consumer workflows cannot emit, spoof or suppress the App's check run.
- The Worker resolves the trusted binding from `standards-design` at its own deployed `TRUST_MANIFEST_REV` and evaluates [verifier.mjs](verifier.mjs) against GitHub API metadata plus the downloaded `report.json` artifact.

## 2. Attack matrix and `verifier.mjs` checks

| Attack | What the attacker changes | Rejecting check in `verifier.mjs` | `failedStage` |
| :--- | :--- | :--- | :--- |
| Workflow deletion / job-name spoofing | Removes reusable workflow call or renames a custom job to match | `workflowRun.referencedWorkflows` must include exact `expectedWorkflow.{repository, path, revision}` | `provenance` |
| Reusable workflow SHA substitution | Points `uses:` to an unapproved commit SHA | Exact 40-char SHA comparison against `expectedWorkflow.revision` | `provenance` |
| Subject SHA or repository substitution | Reuses a report or run from another commit or repo | `workflowRun.repository`, `workflowRun.headSha`, and `report.subject` must match PR `subject` | `subject` / `report` |
| Skipped / incomplete / failing execution | Leaves job unfinished, uses wrong job name, or masks failure | `workflowRun.status` and `checkJob.status` must be `completed`, `name === jobName`; in enforcing mode both conclusions must be `success` | `execution` |
| Missing, tampered, or mode-downgraded report | Drops artifact, alters digests/mode, or drops coverage | `validate('report', report)`, exact binding/digest/mode match, complete coverage reconciliation, and zero unwaived blocking findings in enforcing mode | `report` / `coverage` / `findings` |

An invalid or missing `binding` always fails closed as `verdict: "untrusted"`, `conclusion: "failure"`, `failedStage: "trust"`, regardless of any caller-expected mode.

## 3. Minimal GitHub App permissions

Request only these repository permissions on the `Irvantri-Standards` GitHub App:

- **Checks:** `Read & write` (publishes `standards-neutrality` check runs)
- **Actions:** `Read-only` (reads `workflow_run`, `referenced_workflows`, jobs, and artifact ZIP)
- **Contents:** `Read-only` (reads `trust-manifest.json` from `standards-design` at `TRUST_MANIFEST_REV`)
- **Metadata:** `Read-only` (required baseline)

Explicitly **denied**: `Contents: Write`, `Pull requests: Write`, `Workflows`, `Administration`, `Secrets`, and `Variables`.

## 4. Cloudflare Worker runtime contract

1. **Webhook ingress:** Verify `X-Hub-Signature-256` using HMAC-SHA256 in constant time before parsing JSON. Subscribe only to `workflow_run` (`completed`), `pull_request` (`opened`, `synchronize`, `reopened`), and `check_suite` (`rerequested`).
2. **Immutable Worker pins:** Deploy `TRUST_MANIFEST_REV`, `TRUST_MANIFEST_PATH`, `EXPECTED_WORKFLOW_REPO`, `EXPECTED_WORKFLOW_PATH`, `EXPECTED_WORKFLOW_SHAS`, `EXPECTED_JOB_NAME`, and `TARGET_REPOSITORIES` as Worker configuration outside every consumer repository. `EXPECTED_WORKFLOW_SHAS` holds the current workflow commit and, only while consumers rotate, the previous one. The previous commit verifies only while the repository's binding is unchanged.
3. **Secrets custody (`H02 §5.8`):** Store the GitHub App private key and webhook secret strictly as Owner-managed Cloudflare Worker secrets. Agents never request, view or handle credential values.
4. **Bounded artifact read:** Fetch `neutrality-report-<head_sha>` with an explicit byte ceiling (default 2 MiB), parse strictly via `parseStrict` (no duplicate keys), and validate with `validate('report', report)`.
5. **Fail-closed availability:** If GitHub API, `standards-design`, or artifact download fails, emit a `failedStage: "trust"` / `"report"` check run (`failure` in enforcing mode, `neutral` in report-only mode). Never emit a synthetic `success` on error.
6. **Report provenance:** [worker/a2-worker.mjs](worker/a2-worker.mjs) accepts a report only when the job log's runner-printed `Uses:` line names the pinned workflow and commit, and the artifact ID and digest in that log match the downloaded artifact. Job names alone prove nothing. Build the deployable modules with `node 08_Tools/platform-neutrality/worker/a2-worker-build.mjs <directory>`.
7. **CPU budget:** The webhook handler only checks the signature and routes the event. A SQLite-backed Durable Object, `Verifier`, reads the evidence and publishes the check, because Workers Free allows a Worker 10 ms of CPU time and a full report needs about 55 ms. It stores nothing. One object handles one commit and runs its jobs in order.
8. **Enforcing rehearsal:** `Irvantri-Standards/standards-hub` was the first repository enrolled in enforcing mode, with [its own policy](policy/enforcing-standards-hub.json). The rehearsal ran against its `enforcing-test` branch, never `main`. The three product repositories follow under `REC-A04-113`. In that mode a blocked scan fails its own job, so the verifier rejects it at `execution`. The Worker then evaluates the report once more only to show the reason in the check. That second evaluation never changes the conclusion.
9. **CLI parity:** Local rehearsals and CI harnesses invoke the exact same logic via:
   `node 08_Tools/platform-neutrality/run.mjs --verify-invocation <bundle.json>`
10. **Repeated results:** The App verifies again whenever a pull request workflow completes, whichever workflow it is. It updates its open check run, or creates a new one when the last is already complete. One commit can therefore show the same result more than once. The newest result counts, so a later event can also repair a missing or outdated one. Accepted behavior ([issue #435](https://github.com/Irvantri-Standards/standards-design/issues/435)).

## 5. Rollout sequence

This is the original plan with its target dates. Enforcing mode and the required check have been active in all three product repositories since `2026-12-25`.

1. Create `Irvantri-Standards/standards-hub` and commit the approved reusable workflow (`neutrality-verify.yml`) referencing an immutable `TRUST_MANIFEST_REV`.
2. Commit `trust-manifest.json` enrolling the active pilot repositories (`standards-design`, `standards-array-framework`, `standards-pageworks`). `standards-mcp` and `standards-bridgeworks` are archived.
3. Deploy the Cloudflare Worker and install the GitHub App in **report-only** mode (`conclusion: "neutral"` on incomplete runs, `"success"` on verified runs).
4. Collect complete report-only runs across all enrolled repositories (target `2027-02-05`).
5. Complete the `2027-02-19` readiness review (`REC-A04-095` §4).
6. Only on separate Owner authorization (`H02 §5.8`), add `standards-neutrality` (expected source = GitHub App) to each `main` Ruleset and rotate `trust-manifest.json` entries from `report-only` to `enforcing` (`2027-03-05` conformance target).
