<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Google Drive publication

# Google Drive publication

The [automatic mirror](../../.github/workflows/drive-mirror.yml) synchronizes controlled content from protected `main` to Standards Design on Google Drive. The Library Index and folders 01–08 (Git-tracked files only) are in scope. Host and agent scaffolding stay on GitHub. See [A01 §5.9](../../01_Standards/A_Governance/A01_Document-Control.md) and [repository rules](../../AGENTS.md).

> **Stop on failure or an unverified write.** Report the merge commit, run link and verification state to the Repository Owner. Preserve the journal. Do not retry the run, dispatch another write or edit Drive by hand.

## Verify a merge

1. Find the merge SHA on `main` and open the matching [mirror run](https://github.com/Irvantri-Standards/standards-design/actions/workflows/drive-mirror.yml).
2. Inspect the job summary or log. Report the conclusion and whether the receipt verifies zero drift. Keep private plans, credentials and operational identifiers out of public reports.
3. A `Superseded` result means this run wrote nothing. Follow the newer main commit’s run. A skipped job or a successful exit without a verified receipt cannot establish zero drift.

Existing files update in place. Under the default versioned policy, the mirror saves the outgoing copy before a major or minor version change or a removal. Errata updates stay in place. The Drive-only `99_Archive/` is append-only.

## Preview from a checkout

From the repository root, use an existing authorized `gdrive` sign-in. The [preview tool](../publish_drive.py) compares local files with Drive. To compare against `main`, first confirm a clean checkout of the intended main commit.

```sh
python3 08_Tools/publish_drive.py --dry-run --fail-on-drift
```

Exit code 2 signals planned actions on a completed drift check. Inspect the output for errors. Use `make publish-dry` for a preview without the drift exit code. Both `make publish` and `publish_drive.py --apply` are retired.

## Workflow inventory

| Workflow | Trigger and scope |
| --- | --- |
| [Mirror](../../.github/workflows/drive-mirror.yml) | Automatic push to protected main when enabled. Can write the mirror, archive and journals. |
| [Drift](../../.github/workflows/drive-drift.yml) | Manual read-only observation with a service account. |
| [OAuth verification](../../.github/workflows/drive-oauth-verify.yml) | Manual read-only check of the user credential. |
| [Reconciliation](../../.github/workflows/drive-reconcile.yml) | Owner only. Report reads state. Reconcile changes the journal under digest checks. |
| [Executor rehearsal](../../.github/workflows/drive-sandbox-executor-rehearsal.yml) and [mutation test](../../.github/workflows/drive-sandbox-mutation-test.yml) | Manual sandbox operations. The rehearsal’s verify mode checks production access without writing. |

See [release preparation](../release-prep/README.md) for the earlier patch stage and [CI evidence](../ci-evidence/README.md) for report retention.

## 11.14 Automatic publication after merges

The **Mirror Standards Design to Drive** workflow is triggered by updates to protected `main`, including every merged PR. A run consumes the exact checkout for its triggering SHA and computes a fresh plan from that Git tree and the pinned Drive mirror. The UTC committer date supplies the archive date. There is no per-merge dispatch, deployment review, authorization comment or tag ledger for this path once the repository has approved and enabled automatic publication. The WIF drift workflow remains available for observation.

GitHub Actions serializes production runs and keeps an active run running when a later push arrives. GitHub can coalesce queued runs, and the job rechecks canonical main before any Drive request. When main has moved past the triggering SHA, the run reports `Superseded`, writes nothing and exits successfully, because the newer commit's own run publishes the whole tree; a superseded SHA therefore never overwrites a newer one and never shows as a failure. Every other failed precondition (wrong event, unprotected ref, dirty or different checkout) still refuses and fails the run. The latest run compares the full controlled tree and converges the mirror. This may skip publishing intermediate commits when merges are close together. The workflow needs only GitHub contents-read permission. Existing manual sandbox operations keep their own approval and locking arrangements.

The separate **verify** operation in the protected rehearsal workflow is read-only. It checks the authenticated mirror and archive capabilities and the private journal destination. It does not dispatch or approve production publication.

### Activation reference for the Repository Owner

These settings describe the approved configuration. Changing them requires separate authorization.

1. Use the existing `drive_publication` environment with deployments limited to `main` and no required deployment reviewers. The existing `main` PR and CI rules protect the workflow. GitHub applies the environment setting to the sandbox and verification jobs as well.
2. The workflow reads the existing environment secrets `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` and `GOOGLE_REFRESH_TOKEN`. The OAuth account must be able to write to the pinned mirror and cold archive and be able to create the dedicated `97_Journals` folder inside the mirror. WIF provides the read-only preview for the existing My Drive mirror.
3. Once the reviewed workflow, live sandbox verification and activation are approved, set the repository Actions variable `DRIVE_MIRROR_ENABLED` to `true`. The next merge triggers the automatic publisher. Clear the variable to stop future automatic runs. Revoke the automation credential to stop access if needed.

### Journal and recovery

The writer stores the current run's plan, pending mutation markers and result in `Standards Design automatic publication journal.jsonl` inside the dedicated `97_Journals` folder directly inside the pinned `Standards Design` mirror root (issue #206, `REC-A04-072`). The planner, executor and drift check skip that folder like `98_Drafts/`: it is never read, planned or removed, and its folder timestamp is ignored. If the folder is absent, the first authorized automatic run creates it before the plan is captured, so the observed mirror root cannot change during apply. The writer verifies the folder is owned, unique and directly in the mirror root.

The mirror is shared with the read-only service account, which the folder inherits, so the writer compares sharing instead of requiring none: the folder's permission set must equal the mirror's, the journal file's must equal the folder's, and every entry must be a `user` (never `anyone`, `domain` or `group`). Any added or broader sharing refuses the run before a mirror write.

Journals written before issue #206 stay in the old My Drive folder `Standards Design publication journals`; they are neither read nor changed, and the Owner may keep or trash that folder. Each pending marker is written and read back before the mirror mutation. Each completed run records a public-safe receipt in its GitHub job summary. If the journal ends mid-run or records an uncertain write, future runs refuse to write until the Owner reconciles the Drive state. Follow the Owner reconciliation procedure below. A later merge computes a fresh plan.

**Per-run receipts and retries (issue #202).** Because each run overwrites the journal, a verified run also stores its public-safe receipt as `receipt-<archive date>-<source sha7>-<run id>-<attempt>.json` in the same private journal folder. These files are never replaced or removed by the publisher, and a repeat of the same run attempt does not duplicate one. `99_Archive/` is not used for them: it is the Cold Archive of outgoing snapshots (`A01 §5.9.3`), the executor requires its inventory to equal its previous contents plus the run's own copies, and the journal holds private evidence. Failing to store the receipt file prints a warning and does not change the run's result; the receipt is also in the job log. Reads (`GET`) and the OAuth token exchange are retried up to four attempts with capped exponential backoff on HTTP 429, 500, 502, 503, 504 and network errors (`08_Tools/drive_retry.py`). Every write is sent once: an unproven write still halts the run and needs reconciliation.

**Journal report and reconcile (issue #204).** When a run leaves a journal that blocks later runs, the Owner uses the manual workflow `drive-reconcile.yml` (`08_Tools/drive_reconcile.py`), which runs only on protected `main`, for the Owner login, on the first attempt, in the `drive_publication` environment, and shares the mirror's concurrency group. *Report* writes nothing: it prints the journal state (`interrupted`, `uncertain`, `finished`, `resumable` or malformed), the journal's SHA-256, event counts, and whether a fresh read-only plan of current `main` against live Drive builds (with its action count). It prints no Drive identity or path. *Reconcile* needs the report's SHA-256 as input and refuses unless the journal is `interrupted` or `uncertain`, the digest equals the journal's current bytes and the fresh plan builds. It then stores a byte-verified copy as `journal-reconciled-<first 16 hex of the digest>.jsonl` in the private folder and trashes the original, using the same expectation checks as every other write. A repeat after an interruption reuses an identical copy and refuses a different file under that name. Reconcile never applies a plan and never resumes a write: the next merge to `main` publishes from live Drive state. An `uncertain` or `interrupted` state means a Drive write may have happened, so the Owner should read the report and the Drive mirror before reconciling.

## Historical research and pilots

<details>
<summary>Original proposal and implementation history · issues #124 and #167</summary>

The following sections preserve the assumptions and evidence available at each stage. Earlier commands, authorization proposals and rollback options are historical. Follow the current procedure above for production.

Issue [#124](https://github.com/Irvantri-Standards/standards-design/issues/124). **Research, a decision proposal and a non-mutating prototype only.** No Google Cloud, GitHub or Drive setting, credential, permission, archive or published file was created or changed, and no publication was run. Implementing any option needs a separate Owner-approved scope.

## 0. Evidence status (read first)

The official documentation hosts needed for this research (`docs.github.com`, `developers.google.com`, `docs.cloud.google.com`) were refused by this session's network policy, so **no claim below was checked against current official documentation**. Everything marked *Unverified* is from general knowledge and must be confirmed from the named official page, or by the sandbox test in section 6, before any decision relies on it. Facts about this repository (the publish contract, the backend interface, the current workflows) were read from the code and are not marked.

## 1. The contract to preserve (from `08_Tools/publish_drive.py`, `A01 §5.9.3`)

| Property | Where it lives today |
| :--- | :--- |
| One-way `main` to Drive; Drive is a read-only mirror plus append-only `99_Archive/` | module docstring; `build_plan` never plans work for `99_Archive/` except snapshots |
| Stable Drive file IDs: existing files are **updated in place**, not replaced | `DriveBackend.update` |
| Archive never deleted; snapshots by `--archive-policy` | `should_archive`, `apply_plan` |
| Dry-run by default; `--apply` explicit; `--dry-run --fail-on-drift` exits 2 | `main` |
| No long-lived Drive credential in GitHub; the Owner's or an agent's existing `gdrive` sign-in is used | docstring, `AGENTS.md §4`, `REC-A04-037` |
| Owner authority over publication | `AGENTS.md §2`, `§4` |

The backend interface is already a seam: `DriveBackend` has six methods (`list`, `download`, `update`, `upload`, `mkdir`, `trash`), so a different credential path needs a new backend, not a new publisher.

## 2. Options

| | Option | Credential lifetime | Verdict |
| :--- | :--- | :--- | :--- |
| A | **Status quo**: signed-in `gdrive` CLI on the Owner's or an agent's machine | The Owner's existing session | Works; ties apply and drift checks to a person or agent with a sign-in |
| B | **GitHub OIDC to Google Workload Identity Federation (WIF) to a service account** | Minutes (OIDC token), then about an hour (Google access token); *Unverified* | Best candidate for a short-lived, no-stored-secret path; blockers in section 4 |
| C | A service-account key or OAuth refresh token stored as a GitHub secret | Long-lived | **Rejected**: contradicts the documented design; a leak is full Drive write |
| D | Self-hosted runner holding a signed-in session | Long-lived session on a host | **Not recommended** for a public repository: a self-hosted runner may execute code from untrusted workflow runs; needs a dedicated, isolated host and a private-only trigger |
| E | **Hybrid**: B with a *read-only* grant for dry-run and drift detection in CI; `--apply` stays with the Owner or an authorized agent using A | Minutes | **Recommended first stage**: removes the platform dependency for detection with no write capability to protect |

## 3. Option B in outline (*Unverified until checked against the official pages*)

1. GitHub issues each job an OIDC token (needs `id-token: write` in that job only) with claims such as `repository`, `ref`, `environment` and `workflow`.
2. A Google WIF pool and provider trust GitHub's issuer; an **attribute condition** admits only `repository == Irvantri-Standards/standards-design`, `ref == refs/heads/main` and, for write, `environment == drive-publish`.
3. The federated principal impersonates one service account (`roles/iam.workloadIdentityUser` on that account only); the access token is requested with the narrowest Drive scope that works.
4. The service account is shared **only** on the mirror folder `17-hTsw-2MIT-SzA6pRgzocpKTy1vwYin`: Viewer for stage 1, Editor only if stage 2 is approved. Domain-wide delegation is not used (it would grant account-wide reach).
5. A GitHub Environment `drive-publish` with the Owner as required reviewer gates any write job, so each apply is an explicit Owner action and shows in the audit trail.

Identity: the service account is a distinct, non-human identity; this changes the `single-identity model` and `Credentials: existing sign-ins` entries of `REC-A04-037`, so adopting it needs a new Owner decision record.

## 4. Feasibility findings and blockers

| # | Finding | Status |
| :--- | :--- | :--- |
| 1 | **Read path is feasible and low-risk.** A Viewer service account with the `drive.readonly` scope can list and download the mirror; the prototype (section 7) implements the dry-run half against exactly that interface | Unverified against a live Drive; unit-tested against a fake |
| 2 | **Scope breadth.** The narrow per-app Drive scope generally covers only files the app created or opened, so updating existing files (needed to keep file IDs) would require the full Drive scope. Exposure is bounded by sharing only one folder, not by the scope | Unverified |
| 3 | **Consumer account quota.** For a personal Google account (no Workspace), files *created* by a service account may count against the service account's own storage, which is typically unusable for consumer Drive. Updating files the Owner already owns would still work, but `99_Archive/` snapshots are new files, so the archive step may fail or leave files owned by the service account | Unverified; the largest feasibility risk; decides whether stage 2 is possible without a Workspace or Shared Drive |
| 4 | **Append-only archive is not enforceable by permission.** An Editor can trash anything in the folder, including `99_Archive/`. Append-only stays a code guarantee (`should_archive`, no trash path for archive) plus Drive version history and Git, not a permission | Follows from the roles model; *Unverified* for the exact roles |
| 5 | **File IDs.** In-place `update` keeps IDs; `trash` plus `upload` would not. The write backend must map `update` to a media update of the same ID and must refuse any delete-then-create path | Contract; testable in the sandbox |
| 6 | **The runner sees the Drive token.** Any code in the job (the checked-out repository, installed packages) can use it during the run; the existing `regenerate.yml` model (trusted driver from `main`, subject checkout) applies, and a write job must run only from `main` after review | Design rule |

## 5. Threat model (stage 2 write path; stage 1 is the same minus write)

| Threat | Control | Residual |
| :--- | :--- | :--- |
| A pull request or branch workflow reaches the credential | WIF attribute condition on `ref == refs/heads/main` and environment; `pull_request` never triggers the job; workflow file is an R2 path under `CODEOWNERS` | A merged malicious workflow change; Owner review is the control |
| Stolen OIDC or Google token | Lifetimes of minutes to an hour; scope limited to one shared folder | A token is usable inside its lifetime |
| Over-broad service account | One account, one folder, no domain-wide delegation, no keys created | Full Drive scope inside that folder |
| Wrong or surprise publication | Dry-run plan produced first and uploaded as an artifact; apply bound to the plan digest; Environment approval by the Owner | Owner approving without reading the plan |
| Archive tampering or deletion | Code never trashes in `99_Archive/`; Drive version history; Git history; periodic `--fail-on-drift` | A compromised Editor could still delete (finding 4) |
| Credential persistence | No stored secret; no keys; WIF provider and service account can be disabled in one step | None stored |
| Supply chain in the job | Pinned actions by SHA, hashed Python lockfiles (`H01 §5.4.2`) | As today |

## 6. Cost and effort

| Item | Estimate |
| :--- | :--- |
| Google Cloud project, WIF, IAM, Drive API | No charge at this volume (*Unverified*; confirm current pricing). Needs a billing-enabled project only if an API used requires it |
| GitHub Actions minutes | A dry run is a few minutes per run on a hosted runner; negligible for this repository |
| Owner time | One-time setup (project, pool, provider, service account, folder share, Environment) and a review per apply |
| Engineering | Stage 1: about the size of the prototype plus a workflow and a record. Stage 2: a write backend, a sandbox test and a decision record |
| Ongoing | Key-free, so no rotation; provider and condition reviews with the registry cadence |

## 7. Rollback and failure handling

* **Disable access:** remove the service account's share on the folder (Drive), disable the WIF provider or delete the service account (Google), or delete the `drive-publish` Environment (GitHub). Each is independent and takes effect immediately for new tokens.
* **Bad publication:** Drive version history for in-place updates (*Unverified* retention), `99_Archive/` snapshots for versioned changes, and Git plus the `register-vX.Y.Z` tags to re-publish a known-good commit.
* **Partial apply:** the plan is recomputed from Drive and Git on every run and in-place updates are idempotent, so a re-run converges; a run that stops mid-way is reported by `--fail-on-drift` on the next dry run.
* **Auth failure:** the job fails before any mutation; nothing falls back to a stored credential.

## 8. Recommendation and decisions needed

**Recommendation: adopt option E in two stages, each its own approved scope.**

1. **Stage 1, read-only drift detection in CI.** Create the Google-side WIF pool, a Viewer service account and a read-only scheduled or dispatched workflow that runs `08_Tools/drive_readonly.py --fail-on-drift`. No write capability exists, so Drive cannot be changed by this path. `--apply` stays as today.
2. **Stage 2, decide after a sandbox test.** In a *separate sandbox folder* (never the mirror), test findings 2, 3 and 5 for a write path: in-place update by ID, creation of an archive snapshot, and the consumer-account quota behavior. Only if they pass, propose a write backend behind the `drive-publish` Environment with Owner approval per apply.

Decisions needed from the Repository Owner (none is made here):

1. Approve stage 1 as a new scope (Google Cloud project, WIF pool and provider, one Viewer service account, one folder share, one workflow)? This changes `REC-A04-037`'s credential statement and needs a new record.
2. Allow the three official-documentation hosts for this session, or confirm the *Unverified* items yourself, so the decision rests on current documentation.
3. Approve a sandbox Drive folder for the stage 2 test, or decide that publication stays with the signed-in session (option A).

## 9. Non-mutating prototype

`08_Tools/drive_readonly.py` (tests: `08_Tools/tests/test_drive_readonly.py`) is a `DriveBackend` that reads Drive through the REST API with a short-lived token from an environment variable, and a dry-run entry point that reuses `publish_drive.build_plan` unchanged. Only `GET` requests are built; `update`, `upload`, `mkdir` and `trash` raise; the token is never printed or put in a URL. No workflow calls it, it holds no credential, and `publish_drive.py` is unchanged. It has not been run against a live Drive because no token exists and none was requested.

## 10. Manual read-only federation pilot (issue #167)

The Owner reports that the Drive API, supporting IAM APIs, dedicated Workload Identity pool and provider, Service Account impersonation and Viewer share are configured. The Owner also reports applying the stricter repository ID, owner ID, main ref, workflow ref and manual-dispatch condition from the #167 WIF checkpoint. These are reported configuration facts, not proof of successful authentication.

The candidate `.github/workflows/drive-drift.yml` runs only on manual dispatch from `main`. It checks out the exact triggering commit with no persistent GitHub credential, uses the existing pinned Python toolchain and a SHA-pinned authentication action, requests a short-lived `drive.readonly` access token, and calls the existing read-only prototype. No new long-lived secret or service account key is required. No production publish job is added. The prior research and prototype history above remain historical; Section 9 describes the original prototype at #139.

Interpret the first run by its exact SHA, workflow run URL and sanitized summary:
- Exit 0: prototype reports no drift (not full exact-byte verification; checksum-less size-matching binaries can be skipped).
- Exit 2: prototype reports drift; successful authentication/read probe, not synchronization success.
- Exit 5, 6 or 7: the token could not be shown to read the intended mirror (root not a listable folder, `Library-Index.md` not readable as raw bytes with the reported size, or an incomplete listing). Drift is only reported after these access checks pass, so an empty or unshared result is never a drift verdict.
- Other exit or authentication error: probe failed, not a drift verdict. If an unexpected exit 2 is possible from argument parsing, distinguish it from the explicit drift exit by checking the command contract during review.

No raw plan, file IDs, tokens or unfiltered diagnostics are published. A successful pilot is not a release gate or permission to publish. Keep the account as Viewer; the signed-in CLI remains the production write path, subject to the existing publication hold. Disable the dedicated provider or remove its impersonation binding/Viewer share to stop future access if needed. Existing GitHub agent sign-ins and merge authority in REC-A04-037 are unchanged. The separate read-only automation decision is recorded in `REC-A04-070`; the older records are not edited in place.

Future changes (including a schedule, a second workflow, write access, or production apply) need separately scoped review. Do not change the provider condition merely to make an untrusted branch run authenticate.

## 11. Portable read-only plan candidate (issue #167)

Use `python3 08_Tools/drive_readonly.py --portable-plan /authorized/private/plan.json --fail-on-drift` from a clean checkout of current canonical main with a short-lived read-only token. This option is separate from legacy `--plan-json`; it never executes mutations. Full plans may reveal restricted paths and content fingerprints; do not commit or upload them to public CI. The destination must be outside the repository, must not exist (checked, together with the configured-root restriction, before any Drive request) and is created exclusively with mode 0600. Exit 8 means the portable plan was refused (unsafe or unverifiable input); exits 5 to 7 are access failures as above, and a repeated or malformed page token counts as exit 7. Only the digest and action count are printed by this path. The manual WIF workflow was not changed by this candidate; section 11.1 records its later extension.

The candidate uses Git blobs, exact current main, SHA-256 of every raw active file, a frozen backend observation, stable Drive identities, archive collision state and the existing planner. It refuses ambiguous inputs and verifies planner actions against exact SHA-256 differences. The root and the known `Library-Index.md` anchor are re-verified immediately before and after the capture, and an empty or index-less frozen mirror is refused. A second metadata listing detects observed changes but is not an atomic snapshot or protection against all concurrent writes. Exclusive creation with mode 0600 and no symlink following protects only the final path component: use an Owner-controlled private directory, because replacement of a parent directory and Windows ACLs are not defended. No write backend, apply approval, or receipt is implemented. Plan digests are integrity references, not authority. A later executor must revalidate source and target, preserve IDs, verify archives before mutation, enforce single-writer/conditional checks and record actual outcomes. No production publication is authorized.

### 11.1 First live run through the manual workflow

`Drive drift (read-only)` has a `portable_plan` input (default `false`, main only). When `true`, the job runs the portable export on the runner with the keyless Viewer-only token, keeps the plan and log in a private temporary directory removed by an exit trap on every outcome, validates the plan with `08_Tools/portable_plan_summary.py`, and records only the source SHA, the action count by kind and the plan digest in the job summary. Failures print fixed messages and never relay log text. The plan file is never uploaded or printed, so it is not recoverable from CI. The digest binds Drive identities and so cannot be recomputed from public data; it is an observation reference, not an authorization, and it does not prove that the mirror matches the source.

### 11.2 Archive-aware duplicate-name policy

The first live runs showed that the production `99_Archive/` holds names that repeat under distinct Drive IDs and a few historical subfolders. The portable export keeps strict rejection of duplicate names, missing identities and non-raw files in the root and the active tree, and now inventories the archive instead of refusing it: every archive entry, including subfolders and their contents, is recorded by path, name and Drive ID (ordered by path, name and ID), repeated names are recorded as collision state with their sorted IDs, and both are bound into the target snapshot digest. Archive content is never downloaded, renamed, consolidated or changed, and a duplicate or missing Drive identity, a non-raw file, or an oversized or too deeply nested archive still refuses the plan. Future archive names keep the planner's existing collision-safe suffixing, which works from the set of existing names. Refusal messages now name the place: `duplicate name in root`, `duplicate name in active folder`, `missing file identity in root`, `missing file identity in active folder` or `missing file identity in archive`.

### 11.3 Recoverable, reviewable private plan

A plan is recoverable only as a private file the Owner keeps; the manual workflow deliberately discards it. `python3 08_Tools/drive_readonly.py --portable-plan` produces that file on an Owner-controlled machine with a short-lived read-only token, and `python3 08_Tools/portable_plan_review.py PLAN_JSON [--verify-source] [--current-main]` then reviews it offline. The reviewer validates the schema, digest, action kinds, repository paths (limited to the active mirror) and fingerprint shapes, and that every update or removal requires its outgoing bytes to be archived first. With `--verify-source` it checks each `after` hash against the Git blob at the plan's source commit in the local repository, and with `--current-main` it asks the canonical remote whether that commit is still main (exit 3 when not). It prints a Markdown report of repository paths and SHA-256 values only, with no Drive IDs, tokens or file contents, so the Owner may post it on the issue as retrievable review evidence. It touches neither Drive nor the network except the optional `ls-remote`. A report is review evidence, not an Owner Authorization and not proof of Drive state, and a later executor must still revalidate source and target before any write.

### 11.4 Public-safe plan report from the workflow

Owner decision: the recoverable plan form is public-safe and lives in the repository and issue record, not in private storage or Drive. With `plan_report` set (it needs `portable_plan`; default `false`), the manual workflow also runs `08_Tools/portable_plan_review.py --verify-source --current-main` on the runner's plan and appends its Markdown report to the job summary: repository paths, action kinds, before/after SHA-256 values, the source commit and the digest. Drive IDs, tokens, file contents and raw diagnostics are never printed; the plan file is still discarded on every outcome. The Owner or agent copies the report to issue #167 as retrievable review evidence. If validation or source verification fails the step prints a fixed message and exits 10. The report lists which mirror files differ by path and hash, which is visible on this public repository, and it is not an Owner Authorization. The target digest binds Drive IDs, so a later apply must re-read Drive, rebuild the plan and refuse to proceed unless the digest equals the one the Owner authorized.

#### Dated production mirror preview

In **Drive drift (read-only)**, set `portable_plan` and `plan_report` to true and supply `archive_date` in `YYYY-MM-DD` format. The existing WIF identity generates a read-only plan against **Irvantri Group / Irvantri Standards / Standards Design**. The review report includes the source commit, the plan and target snapshot digests, and the planned actions. The plan digest changes if the archive date changes.

`08_Tools/drive_mirror.py` can also preview locally from a clean checkout of current main with a short-lived `DRIVE_ACCESS_TOKEN`. Run `python3 08_Tools/drive_mirror.py --archive-date YYYY-MM-DD --report`.

The candidate production apply function reuses the guarded executor and adds a check of the pinned folder hierarchy and a private, append-only journal. The journal records the verified plan before mutation, a pending marker before each Drive request that may change state, and the final receipt and identity evidence. A run that ends without a final receipt requires reconciliation. The CLI and WIF workflow only preview. Section 11.14 documents the automatic production job and its one-time activation.

### 11.5 Guarded write backend

`08_Tools/drive_rest_write.py` is a `DriveBackend` that can write through the Drive REST API, and the sandbox workflows in 11.12 and 11.13 are its only live callers. It implements the transport. An executor apply requires an Owner Authorization bound to the exact source commit, plan digest and target snapshot digest.

What the transport does: it builds only fixed request shapes (explicit method, path and ID pattern; never DELETE, permissions, copy, emptyTrash, watch or sharing). `update` and `trash` need an expectation registered from the authorized plan with an explicit MD5, parent folder and name, and refuse a target whose ID, explicit non-trashed state, raw type, name, parent or MD5 differs. An expectation is consumed by one operation, so a second write needs a newly registered observation. `upload` and `mkdir` first read the destination folder's metadata (exact ID, folder type, not trashed, can add and list children), check a safe name, and refuse an existing name or a malformed listing. After every mutation an independent metadata read validates ID, name, type, parent and trashed state, and file bytes are downloaded and compared by SHA-256. If a request was sent and its result cannot be proven (lost response, failed read-back), the backend raises `DriveWriteUncertain` and refuses all further writes: state may have changed, so stop and reconcile instead of retrying. Errors carry fixed text and an HTTP status, never a body, ID or path.

What it does not do: root containment, immutable `99_Archive/` exclusion, archive-before-update ordering, single-writer exclusion and plan freshness belong to the executor. Drive has no atomic compare-and-swap, so check-then-write (including list-then-create) narrows the race but cannot close it, and refusing a duplicate name is not idempotency.

### 11.6 Digest-bound executor

`08_Tools/portable_apply.py` holds `apply_authorized`, a library function whose only workflow caller is the sandbox rehearsal in 11.13. It takes a backend, an exclusive-writer lock held for the whole run, and an `Authorization` naming the exact source commit, plan digest and target snapshot digest the Owner approved, with a reference to the quoted authorization. It captures canonical main and live Drive afresh and refuses unless all three digests reproduce, so a change to main, to Drive or to the plan writes nothing. It resolves every step first (identities, parents, the existing `99_Archive/` folder, collision-safe archive names) and refuses to create the archive folder. Folders are created first; for each update or removal that requires an archive copy it downloads the live outgoing bytes, checks them against the plan's SHA-256, uploads them to the archive and has the backend verify that upload, and only then updates the active file in place (identity preserved) or moves it to Drive trash. The first refusal or unproven write stops the run, nothing is retried, and the result lists each action as applied, failed or not attempted with repository paths and hashes only. After a complete run a fresh capture must show zero remaining actions or the result is not verified. It does not create authorizations, does not hold the lock itself (the later workflow must provide a concurrency group or equivalent), and does not write the receipt. Production enablement still needs an Owner Authorization bound to a plan digest and a write-capable credential that only the Owner can issue.


### 11.7 Executor hardening and receipt

The executor revalidates folder ancestry and sibling identity before mutations, compares live outgoing bytes and staged incoming bytes to the authorized SHA-256 and size, and passes the verified immutable byte objects to the transport. The source must remain current main at each action boundary. Archive and active effects are recorded separately; an uncertain effect stops all remaining actions. The receipt binds source, target and plan digests, the authorization reference, archive date, before/after fingerprints, per-phase outcomes and final verification. Public receipt output excludes Drive IDs; private identity evidence is bound by a digest and can be written exclusively outside the repository to an Owner-controlled directory. Do not serialize the whole ApplyResult to a public destination. Final verification requires the approved source, zero drift, expected active identities, preservation of historical archive inventory metadata (not an independent raw-byte audit of every historical file), and raw SHA-256 verification of newly appended archive files. Archive inventory now also binds actual parent IDs, so prior plan digests must be regenerated. Non-atomic Drive reads/writes, lock effectiveness, real Owner approval validation, one-use enforcement, interruption-safe receipt persistence, trusted date policy and actual write credential feasibility remain activation requirements. The sandbox uses the limited workflow in 11.13. Production publication remains held.

### 11.8 User OAuth verification workflow (read-only)

The Owner configured a browser-only user OAuth credential and stored `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` and `GOOGLE_REFRESH_TOKEN` in the GitHub environment `drive_publication`. No agent has seen or requested a value. `.github/workflows/drive-oauth-verify.yml` is a manual, main-only check of that credential. It has no checkout, no third-party action, no pull-request trigger, no artifact and no job summary. Its only step exchanges the refresh token at the Google token endpoint, requires the granted scope to be exactly the full `drive` scope, reads the account identity, and finds exactly one non-trashed folder named `Standards Design — Publication Backend Sandbox (2026-12-12)` owned by that account with list and add-children capabilities. Any failure prints one fixed line naming the stage (credential presence, OAuth token exchange, Drive account read, sandbox lookup and capability check) and exits 1; success prints three fixed lines including `Drive mutations: NONE`. It sends one token POST and two Drive GET requests and nothing else.

What a pass proves: the credential works and carries the full scope, and the named sandbox is unique and owned by the account. What it does not prove: that writes work (only a later, separately reviewed sandbox mutation test can), that the environment is protected, or anything about the production mirror. The main-only guard inside the file can be edited on another branch, so the real protection of the secrets is the environment's own settings, which the Owner must confirm: deployment branches limited to `main`, a required reviewer and no bypass. The scope inside a refresh token is the one requested when the Owner signed in, not the one listed in the Google console; a token issued with `drive.file` fails at the token exchange, because `drive.file` cannot see the sandbox or the existing mirror files. The full `drive` scope covers the whole Drive of that account, and refresh tokens of an app in test mode expire after about seven days. A fresh, independently approved governance decision is needed before any production write or durable use of this credential; `REC-A04-037`, `REC-A04-060`, `REC-A04-070` and the production hold stay in force.

### 11.9 Owner Authorization comment validator (offline)

`08_Tools/owner_authorization.py` accepts one already-fetched GitHub comment and returns the `Authorization` that `portable_apply.apply_authorized` needs, or refuses with fixed text. The comment must be by the named Repository Owner account `haryirfantri`, in this repository, never edited, at most 24 hours old, absent from the caller's consumed set, and consist of exactly the block below. The validator accepts `OWNER` and `MEMBER` for that login because GitHub reports the Owner as `MEMBER` on this organization repository.

```
Owner Authorization: apply portable plan
Source commit: <40 hex>
Plan SHA-256: <64 hex>
Target snapshot SHA-256: <64 hex>
```

The validator makes no network call. The sandbox workflow in 11.13 fetches the PR comment and validates it. It proves only that the Owner's account posted the comment; any tool holding the Owner's token can do the same, so the `drive_publication` environment's required reviewer stays the real approval gate. Production activation still requires the consumed-authorization ledger and single-writer lock to be operational for every writer, durable receipt storage, an approved production archive-date policy and a reviewed production apply workflow.

### 11.10 One-use authorization ledger and writer lock

`08_Tools/apply_ledger.py` needs nothing outside the repository. It relies on one atomic fact: GitHub refuses to create a Git ref that already exists. `consume_authorization(send, comment_id, sha)` creates `refs/tags/drive-apply-authorization-<comment id>`, so a second use of the same Owner Authorization comment is refused, and the module never deletes that tag. `WriterLock` creates `refs/tags/drive-apply-lock` for the whole run and deletes it on exit; if the delete cannot be proven, the tag stays and blocks the next run until the Owner removes it (fail closed). Requests are fixed (POST `git/refs`; DELETE of the single lock tag), redirects are refused and errors are fixed text.

What it does not do: it binds only writers that call it, so `publish_drive.py --apply` and any other Drive writer must be retired or gated before this is a single-writer guarantee; it does not decide who may create tags, so the apply workflow change must restrict tag creation by rule and give its token only the permission it needs. Section 11.13 uses it for the sandbox rehearsal.

### 11.11 `publish_drive.py --apply` retired

On the Owner's agreement to retire the obsolete write scripts (2026-12-12T16:46:42Z), `publish_drive.py --apply` is refused before any Drive access (exit 3, fixed message), `make publish` fails with a fixed message, and the PR template, `AGENTS.md` §4, the release-gate skill and `08_Tools/README.md` no longer tell anyone to apply. Dry-run and `--dry-run --fail-on-drift` remain. The file and its `apply_plan` function stay for a later removal in a separate reviewed change, but nothing can reach them from the command line. Until the governed apply path (11.3 to 11.10 plus a reviewed apply workflow) is enabled, there is no route that writes to the production mirror, which matches the standing production publication hold.

### 11.12 Sandbox mutation test (manual, sandbox folder only)

Under the Owner's decision of 2026-12-12T16:40:23Z ("Sandbox first, production after"), `drive-sandbox-mutation-test.yml` is a manual, main-only workflow in the `drive_publication` environment that runs `08_Tools/sandbox_mutation_test.py`. After the token exchange (full `drive` scope required) and the unique owned sandbox lookup used by the verification workflow, it walks the sandbox's parent chain and refuses to continue if the sandbox or any ancestor is the production mirror root. It then uses the reviewed `WriteRestBackend` to create a timestamp-named folder inside the sandbox, upload a small file, update it in place and move it to Drive trash, each step verified by an independent metadata read and a SHA-256 read-back. Output is fixed text: `Sandbox containment: verified`, `Sandbox mutations: 4 verified` and `Production mirror touched: NO`, or one failure line naming the stage. An unproven write prints an uncertain-outcome line and stops. The backend cannot trash folders, so each run leaves one empty folder in the sandbox for the Owner to clear by hand.

What a pass proves: the credential can create, update and trash files in the sandbox through the guarded backend. What it does not prove: anything about the production mirror, the archive, the executor against real Drive, or the environment's protection. It writes no repository, summary or artifact output. Dispatching it is the Owner's act. The production hold and the rest of 11.10 and 11.11 are unchanged.

### 11.13 Sandbox executor rehearsal (issue #167)

**Drive sandbox executor rehearsal** is manual and Owner-dispatched from `main`. The `drive_publication` environment must independently limit deployments to `main`, require a reviewer and disallow bypass. All operations share a concurrency group with the sandbox mutation test. Each dispatch needs its own recent, unedited Repository Owner Authorization on the reviewed pull request and the required deployment approval. The workflow takes the numeric GitHub comment number after `#issuecomment-` as **authorization_comment**. Keep the authorization time and platform in the PR conversation. The exact authorization block goes in a separate comment for validation.

The rehearsal validates the comment author against the pinned GitHub login and numeric account ID. GitHub's repository association field is not part of this sandbox identity check. The required environment reviewer remains the independent approval gate.

| Operation | Authorization and behavior |
| :--- | :--- |
| `fixture` | Use the two-line block below with `fixture`. It creates the fixed **Portable executor rehearsal - issue 167** folder as a direct child of the unique Owner-owned sandbox. It seeds a synthetic index, an obsolete file and a preexisting archive entry. It refuses an existing fixture, including a partially created one. Leave **archive_date** empty. |
| `preview` | Use the same block with `preview`, using the current `main` commit. Supply an explicit rehearsal **archive_date** in `YYYY-MM-DD` format. The job summary displays the sandbox label, date, digests and reviewable action details. This operation only reads Drive. The date forms part of the plan digest and does not establish a production archive-date policy. |
| `apply` | Use the authorization block in §11.9 with the exact source SHA, plan SHA-256 and target snapshot SHA-256 from the reviewed preview. Use the same archive date. The job takes the writer lock, resolves the fresh plan and records the one-use authorization before writing. It checks sandbox ancestry at each write and publishes a public-safe receipt to the job summary. The receipt verifies zero drift, preserved active identities, historical archive inventory and newly archived bytes. |

```
Owner Authorization: <fixture or preview> sandbox executor rehearsal
Source commit: <40 hex>
```

Before the apply operation, verify the repository tag rules protect the consumed-authorization references and the writer lock, with the workflow allowed to create both and release only the lock. Only the apply job requests `contents: write`. GitHub Actions has no ref-scoped token permission for this operation. The workflow sends only the ledger's fixed ref requests. Durable receipt storage and the governed production apply workflow remain separate work.

If the main commit, the fixture or the date changes, review a fresh preview before authorizing apply. After a partial or uncertain write, inspect the fixture before authorizing any recovery. A rerun does not reuse an authorization, and the workflow refuses GitHub's rerun action. Drive ancestry checks and writes are separate requests, so keep the fixture free of other writers during rehearsal. The containment check requires the fixture's parent chain to reach the sandbox and the account's My Drive root without crossing the production mirror. The production publication hold remains in force.

</details>
