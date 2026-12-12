# REC-A04-066 — Progressive Capability Revision Pre-Release Gate

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-066` |
| **Record Type** | Pre-Release Gate |
| **Date** | `2026-12-12` |
| **Status** | `Open` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `A01 (v3.0.0)`, `A04 (v1.3.0)`, `G01 (v4.0.0)`, `H02 (v2.0.0)` |
| **Expiry Date** | `None` |

## 1. Review Scope & Trigger

Pre-Release Gate (`A04 (v1.3.0) §5.1.5`) for `G01 (v4.0.0)` and its synchronized templates, skill, `AGENTS.md`, `PUB-02` and `PUB-05` (issue `#157`). The Repository Owner adopted the revision objective; approval of this text is separate.

## 2. Decisions (`G01 §5.7.3`)

1. A task is platform-neutral; an active registered platform contributes the operations it can show it performs, and stops at a checkpoint otherwise.
2. A Capability Preflight establishes ordinary eligibility and changes no assurance state. An Owner-imposed restriction binds until lifted; a limitation of assessment evidence does not.
3. Formal assessment governs accepted assurance claims, and stays required where a standard, task or risk control explicitly requires it.
4. `R2` work does not by itself require formal assurance; Every `R2` safeguard is unchanged (`G01 §5.3`). API and scripted edits need a controlled baseline, stale-write protection, a complete diff and exact readback.
5. Clause numbers are kept; the two new clauses are appended as `5.2.15` and `5.2.16`.

The Repository Owner confirmed decisions 2 to 4 in review on `2026-12-12`.

Reading applied to committed entries, with no registry change: the `ChatGPT (Web)` limits on production editing, pinned toolchain and unassessed operations are limitations of evidence; its bar on merge, deployment, publication, settings and permission changes, and the `Gemini (Task)` bar on `R2` paths, remain restrictions.

## 3. Evidence

Prepared by `Claude (Code / Web)` under waiver `REC-A04-067` (expires `2026-12-31`).

Stale-text search (`G01 §5.7.2`): searched for the handoff, split-the-issue, eligibility and `G01 (v3` wording outside records, publications and `G01`. Corrected: the chat-platform block in `AGENTS.md`. Left for the router change: the generated table text in `tools/platform-registry/registry.py` and its test, and the `G01 (v3.0.0)` reference in the registry `README.md`.

Local checks on Windows, not a pinned `make check`; the pull request's `library-checks` run is the evidence of record.

## 4. Not Done

* The registry router and its tests still apply the earlier whole-task rule.
* Cold Archive of `G01 (v3.0.0)` and Drive publication follow the merge (`A01 §5.7.2`).

## 5. Findings

This record raises no new finding.

## 6. Closure Verification (`A04 (v1.3.0) §5.2.3`, `§5.1.7`)

* **Gate Verdict:** `Pending`.
* **Automated Check:** the `library-checks` run [`48960791915`](https://github.com/Irvantri-Standards/standards-design/actions/runs/48960791915) on commit `e9305d8` completed with `success` (`A04 §5.1.7`).
* **Approver:** Hary Irfantri
