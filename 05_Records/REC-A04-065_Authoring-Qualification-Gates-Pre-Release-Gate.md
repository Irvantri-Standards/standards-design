# REC-A04-065 — Authoring Qualification Gates Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-065` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Open` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A04 (v1.3.0)`, `G01 (v3.0.0)`, `H02 (v2.0.0)`, `Library-Index.md (v2.5.21)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

Pre-Release Gate (`A04 (v1.3.0) §5.1.5`) for the `#147` change made under waiver `REC-A04-063` (expires `2026-12-31`).

| Item | Change |
| :--- | :--- |
| `tools/platform-registry/registry.py` | Fail-closed routing by repository, path category and verification; evidence rules for categories |
| `tools/platform-assessment/r2a_check.py`, `fixtures/_template-r2a/` | R2-A checker and synthetic fixture |
| `tools/platform-assessment/categories.md` | Designs for all seven categories |
| `tools/tests/` | New negative tests; existing routing tests moved to the new rule |

## 2. Decisions (`G01 §5.7.3`)

1. Routing an `EDIT` needs this repository and the changed paths. A stated category can add one, never remove one.
2. Real-source work also needs `CI:github-actions:read`; `R2` work also needs execution accepted with `CAP-EXEC-02`.
3. A real-source category must cite its edit and safety tests; `fixture` cannot be combined with one.
4. Controlled folders `01_` to `05_` route as `R2-B`, stricter than their `G01` risk class may require.
5. No registry entry is changed. Because `ChatGPT (Web)` records no category, the router now qualifies it for no edit, including its accepted synthetic-fixture scope. Its acceptance record and its conditions are unchanged.

## 3. Evidence

Local, Windows, not a pinned `make check`; see the pull request for results and the `library-checks` run.

## 4. Not Done for `#147`

* No `R0`/`R1` or `R2-B` to `R2-F` fixtures.
* No `TPL-G01-09` handoff, approved manifest or assessment; no capability acceptance.
* No normative definition of the categories.
* The router is advisory: nothing enforces it on a pull request.

## 5. Findings

This record raises no new finding.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pending` (no independent review, no assessment).
* **Automated Check:** the `library-checks` run [`48957446437`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48957446437) on commit `532d19e` completed with `success` (`A04 §5.1.7`).
* **Approver:** Hary Irfantri
