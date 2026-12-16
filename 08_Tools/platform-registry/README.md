<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../../02_Assets/AST-B01-04_Parent-Lockup-White.svg" />
    <source media="(prefers-color-scheme: light)" srcset="../../02_Assets/AST-B01-03_Parent-Lockup.svg" />
    <img src="../../02_Assets/AST-B01-03_Parent-Lockup.svg" alt="Irvantri Standards — A member of Irvantri Group" width="320" />
  </picture>
</p>

[Standards Design](../../README.md) / [Tools](../README.md) / Platform capability registry

# Platform capability registry

Use [registry.json](registry.json) to look up a platform’s operation claims, evidence and limits. Use [registry.py](registry.py) to plan a task or check the [AGENTS.md](../../AGENTS.md) table. Run the commands from the repository root with Python 3. The validator uses the standard library.

**A route is a plan.** Demonstrate each operation in the current run and observe Owner restrictions. If the task needs formal assurance, check the accepted scope and conditions in the [assessment evidence](../platform-assessment/README.md). The registry cannot authorize a restricted action. See [G01 §5.2](../../01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md) and [H02 §5.8](../../01_Standards/H_Quality-Security-and-Integrity/H02_Agent-Access-and-Supply-Chain-Security.md).

## Commands

Start with `validate` and `check-agents`. Use `table` to preview Markdown. The two routing examples compare an ordinary R2 task with a request for conditional assurance.

```sh
python3 08_Tools/platform-registry/registry.py validate
python3 08_Tools/platform-registry/registry.py table                # generated Markdown platform table
python3 08_Tools/platform-registry/registry.py check-agents         # drift against AGENTS.md
python3 08_Tools/platform-registry/registry.py route --op READ:repo --op EDIT:patch --op GH:pr --mode direct \
    --repository Irvantri-Standards/standards-design --path 08_Tools/platform-registry/registry.py --risk R2
python3 08_Tools/platform-registry/registry.py route --op GH:pr --min-assurance conditional --repository Irvantri-Standards/standards-design  # formal only
```

`route` plans one operation at a time for every active platform (issue `#157`, `G01 §5.2.3`, `§5.2.15`, `§5.2.16`). Each operation gets one state, and none of them is a pass:

| State | Meaning |
| :--- | :--- |
| `preflight_required` | The platform may attempt it once current evidence from its own run shows it works: an actual read, a safe probe or an objective result. Listing or assurance in the registry is not needed. |
| `blocked` | An Owner restriction rule applies, or a restriction has no known rule (fail closed). |
| `formal_assurance_missing` | Only with `--min-assurance`: no current accepted entry for that exact operation, accepted mode, repository and `--category`. Fails closed without `--repository`, and for a source write without `--category`. A preflight cannot supply it. |
| `formal_scope_check_required` | Only with `--min-assurance`: an accepted entry exists; its conditions and the target must still be checked. |

A platform contributes the operations that are not blocked and stops at a checkpoint before the rest; it is never rejected for lacking an operation the task needs elsewhere. Inactive platforms are left out. Give `--min-assurance verified|conditional` only where a standard, the task or a risk control explicitly requires formal assurance (`G01 §5.2.11`); `--category` needs it. Qualifiers match exactly: `GH:issue` is not `GH:pr`, and a bare code covers only itself (`G01 §5.2.6`). Assisted entries count only when the task accepts `assisted`. A source write (`EDIT`, `GIT`, `GIT:commit`) needs `--repository`, at least one `--path` and `--risk`; a `CODEOWNERS` path in this repository with a risk below `R2` is rejected. Unsafe operations, modes, repositories, absolute or `..` paths, unknown risks and any `--restricted-action` reject the request with exit `1`. A valid plan exits `0`, which does not mean any preflight passed. The Python `route()` function stays as a formal candidate lookup for compatibility; it is not run admission. The tests in `08_Tools/tests/test_platform_registry.py` run on the committed registry, `CODEOWNERS` and `AGENTS.md` in `make check`.

## Contract (schema version `1.0.0`)

| Field | Rule |
| :--- | :--- |
| `schema_version` | Must equal `1.0.0`; a breaking change raises the major number and ships a migration here. |
| `platforms[].name` | Canonical `Product` or `Product (Surface)`; no colon or model name; unique (`G01 §5.2.5`). |
| `status`, `retired_from` | `candidate`, `active`, `historical`, `suspended`, `retired`. `historical` and `retired` carry the date from which the name is not accepted for new pull requests; earlier pull requests keep their attribution. Other statuses carry none. |
| `qualification` | `unassessed`, `candidate`, `under_assessment`, `qualified`, `reassessment_due`, `suspended`, `retired` (`G01 §5.2.11`, `§5.2.12`). Lifecycle position, not permission. |
| `entry_file`, `role`, `reason`, `last_verified`, `table_label` | Table facts. `table_label` is set only where `AGENTS.md` uses a label other than the canonical name (none now); `check-agents` then notes it. |
| `restrictions`, `restriction_rules` | Repository Owner restrictions, verbatim, each mapped in `restriction_rules` to a known rule: `restricted_action` (no merge, deployment, publication, settings or permission change; blocks `INT:*:publish`) or `no_r2_write` (blocks a source write to a `.github/CODEOWNERS` path, an `R2` change, or a repository whose `R2` paths are not known here). A restriction without a known rule fails validation and blocks every operation of that platform (fail closed). Optional, additive; schema stays `1.0.0`. |
| `evidence_limits`, `owner_decision` | What an assessment did not show, verbatim (`G01 §5.2.15`: a limitation of evidence, not a restriction), and the Standards GitHub URL of the Owner decision. Neither blocks planning. Optional. |
| `operations[].operation` | `CODE` or `CODE:segment[:segment…]`, at most three segments of lowercase letters, digits and hyphens, code among the nine (`G01 §5.2.6`). Unknown or unsafe values are rejected. |
| `operations[].mode` | `direct`, `delegated`, `assisted` (names `assisting_role`), or `unavailable` (always `unverified`). |
| `operations[].method` | Required: the method or provider. |
| `operations[].assurance`, `basis` | `unverified` is `claimed` and has no acceptance record. `conditional` and `verified` are `accepted`, carry an `acceptance` record, and `conditional` records `conditions`. A claim is never promoted by editing one field. |
| `acceptance` | `report_id` (`PA-YYYYMMDD-NNN`), `test_ids` from the catalog (`TPL-G01-11`), `accepted_by` (not the candidate), `accepted_on`, `review_due` (after `accepted_on`, within three calendar months, `G01 §5.2.12`), `baseline_sha`, `fixture_digest`, `evidence_digest`, `evidence_ref` (a Standards GitHub URL), and `scope` with environment, account and repository. |
| Lapse | After `review_due` an accepted operation routes as `unverified`. Event-driven lapse (runtime, scope, toolchain change) is recorded by a registry edit that sets `qualification` to `reassessment_due` and the entry back to `unverified`. |
| Secrets | A credential-shaped value anywhere in the file fails validation. |

## Historical profile provenance (issue #162)

Optional `profile` contains a non-empty `environment` description and `evidence` entries with `kind` (`declared` or `observed_report`), `source` (Standards GitHub URL), `summary`, and `operations` (listed operation codes, or an empty list for context-only provenance). An observed report is attributed historical evidence, not independently reproduced evidence or an acceptance. Unverified entries retain `basis: claimed`. Profile evidence is not read by either router as admission evidence; current preflight, scope and authority remain separate. `last_verified` preserves the existing registration/assessment date and is not updated merely by this metadata refresh. Historical identities stay unchanged. Missing Work evidence is not a restriction or a reason to delay normalization.

## Migration state

Legacy five-code operations remain expanded under `G01 §5.2.14` and unverified. Issue `#162` adds optional historical profile provenance and specific unverified operation claims supported by attributed reports. `ChatGPT (Codex)` lists preliminary observations; `ChatGPT (Work)` has an active identity and an explicit evidence gap. Neither requires formal assessment for ordinary operation preflight.

**First accepted entry · ChatGPT (Web)** (issue `#144`, assessment `PA-20261212-001`, Owner acceptance on issue `#141` comment `7645618549`, 2026-12-12): nine `direct` operations at `conditional` assurance, scope `Irvantri-Standards/standards-design`, review due `2027-03-12`, `qualification` `qualified`. `CAP-EXEC-02` and `CAP-CI-02` stay `BLOCKED` and are not listed; `PREVIEW`, `WEB`, `INT` and other repositories were not assessed. Evidence: the sealed report at `2f60de7` (seal `sha256:b39fea41…`), preserved on branch `test/141-chatgpt-web-assessment`; trusted evaluator run `48937235983` (`ACCEPTABLE_FOR_REVIEW`, no findings, artifact expires 2027-03-12, archive `sha256:c1bee77a…`). Its fixture, toolchain, dispatch, unassessed-operation and other-repository limits are recorded as `evidence_limits` (`REC-A04-066` §2); only its bar on merge, deployment, publication, settings and permission changes is a restriction.

With `--min-assurance conditional`, `route` prints the entry's `conditions`, which it cannot enforce (for example, `EDIT:patch` was observed on a synthetic fixture only); with `verified` it reports `formal_assurance_missing`. `--repository owner/name` counts an accepted operation scoped to another repository as `unverified`.

`AGENTS.md` is not regenerated from this file yet: it is checked against it for drift on name, entry file, last-verified date and historical marking. The one non-canonical `AGENTS.md` label (`Gemini (Task: Linux sandbox + GitHub MCP)`) was renamed to `Gemini (Task)` (issue `#125` follow-up), so the registry and the table agree on every name.

## Consolidated capability ledger pilot (`G01 v4.2.0`, active)

[consolidated.json](consolidated.json) and [consolidated.py](consolidated.py) implement the opt-in companion contract (`irvantri.platform-assessment-ledger`, schema `1.0.0`, issue `#267`, `REC-A04-083`) for the two-repository pilot covering `Irvantri-Standards/standards-design` and `Irvantri-Standards/standards-array-framework` only.

- **Compatibility:** [registry.json](registry.json), [registry.py](registry.py), `08_Tools/tests/test_platform_registry.py`, and `AGENTS.md` remain unchanged and continue to govern single-repository registrations and ordinary preflight planning (`G01 §5.2.15`). The companion ledger (`pilot_status: "active"`) applies only when a caller supplies an exact local commit/decision pin and verified current context; it never silently merges with or replaces legacy routing.
- **No authority grant:** The ledger is read-only data (`G01 §5.2.8`). `consolidated.py` uses only the Python standard library and performs no network requests, subprocess execution, repository mutations, or automatic promotions.
- **Preserved source inventory:** Imports 19 historically accepted operation claims (`PA-20261212-001` × 9, `PA-SAF-20261215-001` × 4, `PA-SAF-20261215-002` × 2, `PA-SAF-20261216-003` × 3 via `saf.owner.7759777525`, `PA-SAF-20261216-004` × 1 via `saf.owner.7761642883`), 0 pending claims, and 4 blocked records (`PA-20261212-001` `CAP-EXEC-02`/`CAP-CI-02`, `PA-SAF-20261216-003` `CAP-EXEC-01`, and `PA-SAF-20261216-004` `CAP-EXEC-01`) by reference, retaining original dates (`2027-03-12` earliest review deadline), restrictions, safety snapshots (`CAP-SAFE-01` and independent `CAP-SAFE-02`), and actual provenance without fabricating digests.
- **Commands (read-only, deterministic JSON output; exit `1` on invalid input/ledger or non-resolved `resolve`):**

```sh
python3 08_Tools/platform-registry/consolidated.py validate
python3 08_Tools/platform-registry/consolidated.py inventory
python3 08_Tools/platform-registry/consolidated.py review-due --as-of 2026-12-16
python3 08_Tools/platform-registry/consolidated.py resolve \
    --repository Irvantri-Standards/standards-array-framework --surface "ChatGPT (Web)" \
    --op GH:issue --mode direct --target issue-6 --as-of 2026-12-16 \
    --pin-sha <40-hex> --pin-decision saf.owner.7725929143 --current-sha <40-hex> --verified-context
```

- **Limitations & rollback:** Offline resolution cannot attest real-world authority or live access; callers must supply verified current context and check source links. Setting `pilot_status` to `inactive` (or omitting exact local commit/decision pins and verified context) fails closed as `unverified` while exposing historical disposition separately. Downstream reliance requires exact local commit/decision pins; rollback restores the last still-valid pinned revision while honoring all subsequent revocations and restrictions (`G01 §5.2.19`).

<details>
<summary>Design history · proposed downstream adoption</summary>

## Proposed downstream adoption

- **Proposed adoption path.** A downstream repository (first `standards-pageworks`, by ADR) pins this registry schema by version and upstream commit, keeps its own `registry.json` using the same schema, and runs the pinned validator. It may declare operations with attributed provenance; accepted assurance is scoped to assessed targets (`G01 §5.2.12`). Current operation eligibility remains a repository-specific preflight.
- **Proposed reusable workflow.** A reusable workflow would be called with a full commit SHA, never a branch; declare `permissions: contents: read`; take only fixed inputs (a PR number, a path, a schema version) validated by regex before use; read issue and PR text only as data and never place it in a command, expression or checkout; not publish, tag, release, deploy, or merge; and stay compatible within a schema major version. Required checks stay single-sourced: the downstream workflow calls it once and adds no duplicate job. Safe triggers: `pull_request` (read-only, no secrets), `workflow_dispatch` from the default branch; not `pull_request_target`, not `issue_comment`, not `workflow_run` on untrusted input.

</details>
