# REC-A04-071 — Automatic Drive Publication Activation Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-071` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-13` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v4.1.0)`, `H01 (v2.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.26)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

This Governance Record (`REC-`) documents the Pre-Release Gate (`A04 (v1.3.0) §5.1.2`, `§5.1.5`) for the items below, released together with `Library-Index.md (v2.5.26)`:

| Item | Change | Version Gated |
| :--- | :--- | :--- |
| `drive-mirror.yml`, `tools/drive_publish_job.py` | Automatic one-way Drive publication on every update to protected `main` (merged in PR #191, issue #167) | `998f117` |
| `AGENTS.md`, `Makefile`, `.github/pull_request_template.md`, `standards-release-gate` skill, `README.md`, `tools/README.md`, `tools/publish_drive.py` | Remove the "production publication stays held" wording and describe `publish_drive.py` as preview and planning code; post-merge step reports the workflow run and receipt | `Library-Index.md (v2.5.26)` |

**Trigger.** Issue #192. On 2026-12-13 at 03:20:34 UTC the Repository Owner authorized PR #191 to be marked ready and squash-merged, "which can trigger the live Drive sync" (Owner Authorization on the PR, `H02 §5.8.2`–`§5.8.3`). The merge at 03:20:54 UTC started the first automatic publication. `REC-A04-070` (`Open`) and the rules text still recorded the earlier production publication hold, and no record documented the activation (`G01 §5.7.3`).

**Decision recorded (automatic publication).** Updates to protected `main` publish to the Drive mirror without a per-merge dispatch, comment or tag ledger, through `.github/workflows/drive-mirror.yml` in the `drive_publication` environment, gated by the repository variable `DRIVE_MIRROR_ENABLED`. The Repository Owner confirmed on 2026-12-13 that the `drive_publication` environment has the required-reviewers setting disabled (Owner-stated; the setting is not readable by the reviewing agent). The Owner also confirmed on 2026-12-13 that the environment's deployment branches are restricted to `main` only (Owner-stated; not readable by the reviewing agent). This restriction is the only control that stops a workflow on another branch from reading the environment secrets, since the `main`-only `if:` guards live in the workflow files themselves. Verified read-only on 2026-12-13: `main` is protected by an active ruleset with no bypass actors (rules: deletion, non-fast-forward, pull request, required status checks) and by branch protection requiring `library-checks` (strict, linear history, no force pushes or deletions) with zero required approving reviews, so R2 review rests on the Owner's practice, not on a branch rule. This supersedes only the production publication hold stated in `REC-A04-070`. Unchanged: `publish_drive.py --apply` stays retired, merge authority stays `on authorization` (`REC-A04-038`), and agent identities and sign-ins stay as in `REC-A04-037`.

**Operating rules.** (1) Stop automatic runs by clearing `DRIVE_MIRROR_ENABLED`; revoke the automation credential to remove access. (2) A run that ends with an uncertain write leaves a private journal that makes later runs refuse to write until the Owner reconciles the Drive state; agents do not rerun or dispatch the workflow in that case and report to the Owner. (3) The WIF `drive-drift.yml` workflow remains a read-only observer. (4) Archive copies are never deleted; the cold archive stays immutable.

## 2. Method

* **Automated check:** `python3 tools/library_checks.py --report-dir check-report` and `python3 -m unittest discover -s tools/tests -v`.
* **Additional measurements:** `make check` (lint, type check, 442 unit tests, drift guards, 15 library checks) run in a virtual environment with the pinned `tools/requirements.txt`; read-only Drive connector and GitHub Actions inspection described in Section 4. No browser or PDF checks, and no Drive write by the reviewing agent.

## 3. Automated Library Check Evidence (`A04 (v1.3.0) §5.1.6`–`§5.1.7`)

| Check | Cites | Result | Measured Scope |
| :--- | :--- | :--- | :--- |
| `register-sync` | `A01 (header metadata)`, `A02-C3`, `A02-C5`, `A02-C9` | Pass | 28 standard headers compared; 148 registered paths resolved |
| `readme-sync` | `A01 §5.8.1` | Pass | README.md checked against Library-Index.md (v2.5.26) |
| `pin-sync` | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` | Pass | 47 active AST-/TPL- pins verified against governing standards and Section 7 |
| `pub-manifest` | `A01-C10`, `A01 §5.7.5` | Pass | 5 publications checked (90 source standard references verified) |
| `revision-history` | `A01 §5.2`, `A01 §5.5.5` | Pass | 29 documents verified (header Version == newest Revision History row) |
| `review-due` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` | Pass | 28 standard review dates (0 due within 30d) and 68 governance records checked |
| `palette` | `B02-C1`, `B02-C2`, `D01-C2` | Pass | 61 files scanned, 1042 hex values against 73 palette entries |
| `token-parity` | `D01-C2`, `D01-C3`, `B02-C1` | Pass | 265 tokens (136 colour, 3 themes) compared with B02; embedded copies compared with master |
| `token-css` | `D01-C3`, `D03-C1` | Pass | AST-D01-02 & PUB-01 drift-free; AST-D03-01 hex-free; 94 --is-* references resolved across 2 files |
| `contrast` | `B02-C5`, `B02-C6`, `D01-C2`, `D04-C1`, `D04-C2` | Pass | 109 required pairings, 7 informative, 12 quoted ratios verified |
| `links` | `A02-C5`, `A02-C7`, `E01-C3` | Pass | 186 relative references resolved |
| `pdf-preflight` | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` | Pass | structural preflight only; not a certified PDF/X validation |
| `press-export` | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` | Pass | — |
| `html-master` | `E01-C5`, `E04-C4`, `D04-C3` | Pass | 0 HTML templates measured; 0 pinned to a profile version and enforced |
| `dependencies` | `B03-C2`, `A02-C10`, `E03-C4` | Pass | 20 checksummed files compared |

## 4. Section 6 Manual / Targeted Verification

| Item | Check ID | Status | Measured Evidence |
| :--- | :--- | :--- | :--- |
| First automatic run | #167, #191 | Pass | Run `49061052030` (`mirror` job) on `998f117`, event `push`, started 2026-12-13T03:21:02Z and finished 03:32:31Z; all steps succeeded, including "Mirror the protected main commit" |
| Drive mirror state (read-only, Drive connector) | #192 | Pass | Mirror root visibility `PRIVATE`; in the first 50 results of a recent-changes query, active files changed between 03:24:24Z and 03:30:37Z and versioned archive copies (for example `Library-Index_v2.4.0.md`) were created in a separate folder with `canEdit: false`; the listing was truncated and file contents were not compared with `main` |
| Wording alignment | #192 | Pass | Searched the repository for "held" and `publish_drive.py` mentions; the files listed in Section 1 were updated, and `REC-A04-070` is left as written because this record supersedes only its hold |
| Zero drift (job log) | #192 | Pass | The job log of run `49067000345` (`f43d99b`) reads "Production mirror verified at zero drift." |
| Branch protection | #192 | Pass | Read through the GitHub API as described in Section 1 |
| Receipt (job log) | #194, #195 | Pass | PR #195 (`32869a3`) made the job print the receipt. Run `49068778586` logged `verified: true`, `halted: false`, `remaining_actions: 0`, `identities_verified`, `archive_inventory_verified` and `appended_bytes_verified` all true, source and final source commit `32869a3`, one `UPDATE` outcome (archive `not-required`, active `verified`), and `receipt_sha256` `a903bfba…` |
| Independent drift check | #196 | Pass | The read-only `drive-drift.yml` workflow (separate workload-identity read-only credential and `tools/drive_readonly.py`, not the publisher's OAuth path) ran as `49069349729` on `32869a3` (dispatched through the reviewing agent's GitHub access) and reported "no drift detected by prototype". The plan compares each controlled file's size and Drive `md5Checksum` with Git |
| Not verified | #196 | Not verified | The private journal contents, secrets, and a direct byte-for-byte download comparison (the independent check relies on Drive's `md5Checksum`) |

## 5. Non-Conformity Register (`A04 (v1.3.0) §5.2.2`)

None.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pass`.
* **Automated Check:** `python3 tools/library_checks.py` passed with zero failing findings. The continuous integration (`CI`) `library-checks` run [`49072033364`](https://github.com/Irvantri-Standards/standards-design/actions/runs/49072033364) on commit `9cc9aef` completed with `success` (`A04 §5.1.7`).
* **Approver Sign-Off:** Merging the release pull request records Approver sign-off (`A01 §5.9.2`). Approver sign-off was instructed by the Repository Owner on 2026-12-13 (issue #200).
* **Approver:** Hary Irfantri
