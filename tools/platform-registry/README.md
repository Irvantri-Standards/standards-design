# Platform capability registry

Issues `#125` and `#157`; implements `G01 §5.2.13` against `G01 (v4.0.0)`. `registry.json` is the machine-readable source for the platform table; `registry.py` validates it, generates the table, checks it against `AGENTS.md`, and plans which operations a platform may attempt (`G01 §5.2.3`, `§5.2.15`). Standard library only. Nothing here runs a command taken from an issue, a pull request, or the registry.

**The registry grants nothing.** It is not a permission, an authority, a review, or an Owner Authorization (`G01 §5.2.3`, `§5.2.8`). `route` plans, per active platform and per operation, what must still happen before that operation, and says so in its output; the Repository Owner's decisions and `H02 §5.8` stay independent. A registry entry is also not evidence that an operation works: only current run evidence (a Capability Preflight, `G01 §5.2.15`) or an accepted assessment report (`G01 §5.2.11`) is.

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

## Commands

```sh
python3 tools/platform-registry/registry.py validate
python3 tools/platform-registry/registry.py table                # generated Markdown platform table
python3 tools/platform-registry/registry.py check-agents         # drift against AGENTS.md
python3 tools/platform-registry/registry.py route --op READ:repo --op EDIT:patch --op GH:pr --mode direct \
    --repository Irvantri-Standards/standards-design --path tools/platform-registry/registry.py --risk R2
python3 tools/platform-registry/registry.py route --op GH:pr --min-assurance conditional --repository Irvantri-Standards/standards-design  # formal only
```

`route` plans one operation at a time for every active platform (issue `#157`, `G01 (v4.0.0) §5.2.3`, `§5.2.15`, `§5.2.16`). Each operation gets one state, and none of them is a pass:

| State | Meaning |
| :--- | :--- |
| `preflight_required` | The platform may attempt it once current evidence from its own run shows it works: an actual read, a safe probe or an objective result. Listing or assurance in the registry is not needed. |
| `blocked` | An Owner restriction rule applies, or a restriction has no known rule (fail closed). |
| `formal_assurance_missing` | Only with `--min-assurance`: no current accepted entry for that exact operation, accepted mode, repository and `--category`. Fails closed without `--repository`, and for a source write without `--category`. A preflight cannot supply it. |
| `formal_scope_check_required` | Only with `--min-assurance`: an accepted entry exists; its conditions and the target must still be checked. |

A platform contributes the operations that are not blocked and stops at a checkpoint before the rest; it is never rejected for lacking an operation the task needs elsewhere. Inactive platforms are left out. Give `--min-assurance verified|conditional` only where a standard, the task or a risk control explicitly requires formal assurance (`G01 §5.2.11`); `--category` needs it. Qualifiers match exactly: `GH:issue` is not `GH:pr`, and a bare code covers only itself (`G01 §5.2.6`). Assisted entries count only when the task accepts `assisted`. A source write (`EDIT`, `GIT`, `GIT:commit`) needs `--repository`, at least one `--path` and `--risk`; a `CODEOWNERS` path in this repository with a risk below `R2` is rejected. Unsafe operations, modes, repositories, absolute or `..` paths, unknown risks and any `--restricted-action` reject the request with exit `1`. A valid plan exits `0`, which does not mean any preflight passed. The Python `route()` function stays as a formal candidate lookup for compatibility; it is not run admission. The tests in `tools/tests/test_platform_registry.py` run on the committed registry, `CODEOWNERS` and `AGENTS.md` in `make check`.

## Migration state

Legacy five-code operations remain expanded under `G01 §5.2.14` and unverified. Issue `#162` adds optional historical profile provenance and specific unverified operation claims supported by attributed reports. `ChatGPT (Codex)` lists preliminary observations; `ChatGPT (Work)` has an active identity and an explicit evidence gap. Neither requires formal assessment for ordinary operation preflight. **`ChatGPT (Web)` is the first accepted entry** (issue `#144`, assessment `PA-20261212-001`, Owner acceptance on issue `#141` comment `7645618549`, 2026-12-12): nine `direct` operations at `conditional` assurance, scope `Irvantri-Standards/standards-design`, review due `2027-03-12`, `qualification` `qualified`. `CAP-EXEC-02` and `CAP-CI-02` stay `BLOCKED` and are not listed; `PREVIEW`, `WEB`, `INT` and other repositories were not assessed. Evidence: the sealed report at `2f60de7` (seal `sha256:b39fea41…`), preserved on branch `test/141-chatgpt-web-assessment`; trusted evaluator run `48937235983` (`ACCEPTABLE_FOR_REVIEW`, no findings, artifact expires 2027-03-12, archive `sha256:c1bee77a…`). Its fixture, toolchain, dispatch, unassessed-operation and other-repository limits are recorded as `evidence_limits` (`REC-A04-066` §2); only its bar on merge, deployment, publication, settings and permission changes is a restriction. With `--min-assurance conditional`, `route` prints the entry's `conditions`, which it cannot enforce (for example, `EDIT:patch` was observed on a synthetic fixture only); with `verified` it reports `formal_assurance_missing`. `--repository owner/name` counts an accepted operation scoped to another repository as `unverified`. `AGENTS.md` is not regenerated from this file yet: it is checked against it for drift on name, entry file, last-verified date and historical marking. The one non-canonical `AGENTS.md` label (`Gemini (Task: Linux sandbox + GitHub MCP)`) was renamed to `Gemini (Task)` (issue `#125` follow-up), so the registry and the table agree on every name.

## Downstream adoption and reusable-workflow contract (design, not yet implemented)

- **Adoption path.** A downstream repository (first `standards-pageworks`, by ADR) pins this registry schema by version and upstream commit, keeps its own `registry.json` using the same schema, and runs the pinned validator. It may declare operations with attributed provenance; accepted assurance is scoped to assessed targets (`G01 §5.2.12`). Current operation eligibility remains a repository-specific preflight. Open the Pageworks adoption issue once schema `1.0.0` is merged.
- **Reusable workflow contract.** A reusable workflow would be called with a full commit SHA, never a branch; declare `permissions: contents: read`; take only fixed inputs (a PR number, a path, a schema version) validated by regex before use; read issue and PR text only as data and never place it in a command, expression or checkout; not publish, tag, release, deploy, or merge; and stay compatible within a schema major version. Required checks stay single-sourced: the downstream workflow calls it once and adds no duplicate job. Safe triggers: `pull_request` (read-only, no secrets), `workflow_dispatch` from the default branch; not `pull_request_target`, not `issue_comment`, not `workflow_run` on untrusted input.
- **Not built yet.** Branch and issue linkage, risk-label, protected-path and routing checks as a workflow; a JSON Schema file (the validator is the schema for now); generating the `AGENTS.md` table in place; CI-evidence and controlled-diff validation (`#122`). The existing PR-body validators stay in force until a compatible migration is accepted.
