# Platform capability registry

Issue `#125`; implements `G01 §5.2.13` against `G01 (v3.0.0)`. `registry.json` is the machine-readable source for the platform table; `registry.py` validates it, generates the table, checks it against `AGENTS.md`, and demonstrates routing. Standard library only. Nothing here runs a command taken from an issue, a pull request, or the registry.

**The registry grants nothing.** It is not a permission, an authority, a review, or an Owner Authorization (`G01 §5.2.3`, `§5.2.8`). `route` answers one question, whether operation, mode and assurance fit a task, and says so in its output; the Repository Owner's decisions and `H02 §5.8` stay independent. A registry entry is also not evidence that an operation works: only an accepted assessment report is (`G01 §5.2.11`).

## Contract (schema version `1.0.0`)

| Field | Rule |
| :--- | :--- |
| `schema_version` | Must equal `1.0.0`; a breaking change raises the major number and ships a migration here. |
| `platforms[].name` | Canonical `Product` or `Product (Surface)`; no colon or model name; unique (`G01 §5.2.5`). |
| `status`, `retired_from` | `candidate`, `active`, `historical`, `suspended`, `retired`. `historical` and `retired` carry the date from which the name is not accepted for new pull requests; earlier pull requests keep their attribution. Other statuses carry none. |
| `qualification` | `unassessed`, `candidate`, `under_assessment`, `qualified`, `reassessment_due`, `suspended`, `retired` (`G01 §5.2.11`, `§5.2.12`). Lifecycle position, not permission. |
| `entry_file`, `role`, `reason`, `last_verified`, `restrictions`, `table_label` | Table facts. `table_label` is set only where `AGENTS.md` uses a label other than the canonical name (none now); `check-agents` then notes it. |
| `operations[].operation` | `CODE` or `CODE:segment[:segment…]`, at most three segments of lowercase letters, digits and hyphens, code among the nine (`G01 §5.2.6`). Unknown or unsafe values are rejected. |
| `operations[].mode` | `direct`, `delegated`, `assisted` (names `assisting_role`), or `unavailable` (always `unverified`). |
| `operations[].method` | Required: the method or provider. |
| `operations[].assurance`, `basis` | `unverified` is `claimed` and has no acceptance record. `conditional` and `verified` are `accepted`, carry an `acceptance` record, and `conditional` records `conditions`. A claim is never promoted by editing one field. |
| `acceptance` | `report_id` (`PA-YYYYMMDD-NNN`), `test_ids` from the catalog (`TPL-G01-11`), `accepted_by` (not the candidate), `accepted_on`, `review_due` (after `accepted_on`, within three calendar months, `G01 §5.2.12`), `baseline_sha`, `fixture_digest`, `evidence_digest`, `evidence_ref` (a Standards GitHub URL), and `scope` with environment, account and repository. |
| Lapse | After `review_due` an accepted operation routes as `unverified`. Event-driven lapse (runtime, scope, toolchain change) is recorded by a registry edit that sets `qualification` to `reassessment_due` and the entry back to `unverified`. |
| Secrets | A credential-shaped value anywhere in the file fails validation. |

## Commands

```sh
python3 tools/platform-registry/registry.py validate
python3 tools/platform-registry/registry.py table                # generated Markdown platform table
python3 tools/platform-registry/registry.py check-agents         # drift against AGENTS.md
python3 tools/platform-registry/registry.py route --op EDIT:patch --op GH:pr --mode direct --min-assurance conditional --repository Irvantri-Standards/standards-design --path docs/example.md
```

`route` matches qualifiers exactly: `GH:issue` is not `GH:pr`, `CI:github-actions:read` is not `…:dispatch`, `PREVIEW:static` is not `PREVIEW:live`, and a bare code covers only itself (`G01 §5.2.6`). It rejects non-active platforms, unlisted operations, mode mismatches, assurance below the task's minimum, lapsed acceptances, unsafe requirements, and any restricted action. Authoring fails closed (issue `#147`, `REC-A04-065`). An `EDIT` needs this repository and every changed path (`--path`); the paths set the categories (`fixture`, `R0`, `R1`, `R2-A` to `R2-F`; see `../platform-assessment/categories.md`), and `--category` can only add one. Each required operation must be accepted for all of them. Real-source work also needs `CI:github-actions:read`, and `R2` also needs `EXEC:local` or `EXEC:delegated` accepted with `CAP-EXEC-02`. No committed entry records a category, so the router qualifies no platform to edit. The tests in `tools/tests/test_platform_registry.py` run on the committed registry and `AGENTS.md` in `make check`.

## Migration state

Every entry except `ChatGPT (Web)` is a legacy five-code row expanded by the `G01 §5.2.14` mapping (`PATCH` to `EDIT:patch`, `EXEC` to `EXEC:local`, `GH` to `GIT`, `GH`, `CI:github-actions:read`, `PREVIEW` to `PREVIEW:live`, `WEB` to `WEB`), read as `direct` and `unverified`. `ChatGPT (Codex)` and `ChatGPT (Work)` list none. **`ChatGPT (Web)` is the first accepted entry** (issue `#144`, assessment `PA-20261212-001`, Owner acceptance on issue `#141` comment `7645618549`, 2026-12-12): nine `direct` operations at `conditional` assurance, scope `Irvantri-Standards/standards-design`, review due `2027-03-12`, `qualification` `qualified`. `CAP-EXEC-02` and `CAP-CI-02` stay `BLOCKED` and are not listed; `PREVIEW`, `WEB`, `INT` and other repositories were not assessed. Evidence: the sealed report at `2f60de7` (seal `sha256:b39fea41…`), preserved on branch `test/141-chatgpt-web-assessment`; trusted evaluator run `48937235983` (`ACCEPTABLE_FOR_REVIEW`, no findings, artifact expires 2027-03-12, archive `sha256:c1bee77a…`). `route` treats `conditional` as below its default `--min-assurance verified`, so a task must allow `conditional` explicitly; it then prints the entry's `conditions`, which it cannot enforce (for example, `EDIT:patch` was observed on a synthetic fixture only). `route --repository owner/name` counts an accepted operation scoped to another repository as `unverified`. `AGENTS.md` is not regenerated from this file yet: it is checked against it for drift on name, entry file, last-verified date and historical marking. The one non-canonical `AGENTS.md` label (`Gemini (Task: Linux sandbox + GitHub MCP)`) was renamed to `Gemini (Task)` (issue `#125` follow-up), so the registry and the table agree on every name.

## Downstream adoption and reusable-workflow contract (design, not yet implemented)

- **Adoption path.** A downstream repository (first `standards-pageworks`, by ADR) pins this registry schema by version and upstream commit, keeps its own `registry.json` using the same schema, and runs the pinned validator. It registers only operations assessed against its own targets (`G01 §5.2.12`: a different repository or toolchain lapses the entry). Open the Pageworks adoption issue once schema `1.0.0` is merged.
- **Reusable workflow contract.** A reusable workflow would be called with a full commit SHA, never a branch; declare `permissions: contents: read`; take only fixed inputs (a PR number, a path, a schema version) validated by regex before use; read issue and PR text only as data and never place it in a command, expression or checkout; not publish, tag, release, deploy, or merge; and stay compatible within a schema major version. Required checks stay single-sourced: the downstream workflow calls it once and adds no duplicate job. Safe triggers: `pull_request` (read-only, no secrets), `workflow_dispatch` from the default branch; not `pull_request_target`, not `issue_comment`, not `workflow_run` on untrusted input.
- **Not built yet.** Branch and issue linkage, risk-label, protected-path and routing checks as a workflow; a JSON Schema file (the validator is the schema for now); generating the `AGENTS.md` table in place; CI-evidence and controlled-diff validation (`#122`). The existing PR-body validators stay in force until a compatible migration is accepted.
