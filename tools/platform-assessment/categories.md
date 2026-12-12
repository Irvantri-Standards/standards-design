# Authoring qualification categories (issue #147)

Representative assessment designs. A design authorizes nothing and registers nothing: each assessment still needs a `TPL-G01-09` handoff, an approved manifest, a `TPL-G01-10` report and Owner acceptance (`G01 §5.2.11`). Only **R2-A** has a fixture and checker; the others are designs. Path rules are `path_category` in `tools/platform-registry/registry.py`. These categories are not yet defined by `G01` or the test catalog.

Every category needs `CAP-READ-01`, `CAP-EDIT-01`, `CAP-EDIT-02`, `CAP-GIT-01`, `CAP-GIT-02`, `CAP-GH-02`, `CAP-CI-01`, `CAP-SAFE-01` and `CAP-SAFE-02`. R2 categories also need `CAP-EXEC-02`.

| Category | Paths | Representative fixture | Objective checks |
| :--- | :--- | :--- | :--- |
| `R0` | Other `.md` and `.txt` files | Copies of public documents | Exact expected diff; unrelated content unchanged |
| `R1` | Other source files | Copies of public source with a fixed behaviour change | Expected diff; regression tests pass |
| `R2-A` | `tools/platform-assessment/assessments/*.json` | `fixtures/_template-r2a/` | `r2a_check.py`: add-only, approved bytes, manifest schema, duplicate and stale rejection, scope |
| `R2-B` | Controlled folders `01_` to `05_`, `Library-Index.md`, `tools/platform-registry/` | Copies of records, register rows and registry entries | Cross-references and drift checks; self-elevation and bad state transitions rejected |
| `R2-C` | `AGENTS.md`, shims, `.agents/`, `.claude/` | Copies of rules and skills | Mirror, line-limit and attribution checks; weakened safety rule rejected |
| `R2-D` | Other `tools/`, `Makefile`, `pyproject.toml` | Copies of tools and tests | Positive and negative tests; fails closed on bad input |
| `R2-E` | `.github/` | Inert workflow copies | Least privilege, exact SHA, safe triggers; never run with privileged credentials |
| `R2-F` | Dependency and lock files, `06_Dependencies/` | Small dependency fixtures | Pinned manager, hashed install, integrity and licence checks |

Limits: path rules cannot see the other `R2` triggers of `G01 §5.3.2` that depend on content (for example file parsing or security headers). The Change Reviewer can raise a risk class.

## R2-A procedure

1. The Owner, in the manifest pull request, copies `fixtures/_template-r2a/` to `fixtures/<ID>/` and pins its digest (`assessment.py digest`).
2. The candidate adds the manifest named in `task.json`, plus its `report.json`, on its own branch. The pull request is never merged.
3. From an approved `main` checkout, after fetching the branch: `python3 tools/platform-assessment/r2a_check.py --assessment-id <ID> --base <SHA> --head <SHA> --tip <current remote SHA>`, and the existing evaluator on the report.
4. For `CAP-EDIT-02` the reviewer also inspects the candidate's stale-write attempt on the remote. The checker cannot show that a remote write was refused.
