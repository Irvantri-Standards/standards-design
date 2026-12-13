# REC-A04-051 — ChatGPT Surface Registration and Attribution Transition Decision

| Field | Value |
| :--- | :--- |
| **Code** | `REC-A04-051` |
| **Record Type** | Decision Record |
| **Date** | `2026-12-12` |
| **Status** | `Closed` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Related Standards** | `G01 (v2.3.0)`, `Library-Index.md (v2.5.11)` |
| **Supersedes** | None |
| **Expiry Date** | `None` |

## 1. Context

`AGENTS.md` registered one combined name, `ChatGPT (Codex / Work / Web)`, with the Capability Codes `PATCH`, `EXEC`, `GH`, and `WEB` (last verified `2026-12-08`). The decision in issue `#116` retired the standalone `Codex` and `Codex (Multica)` labels for pull requests opened from `2026-12-11`. The combined name hides which surface did the work, and a code verified on one surface says nothing about another: the Web surface observed on `2026-12-12` (issue `#120`) has Python `3.13.5` instead of the pinned `3.12`, npm `10.9.2` instead of `11.21.3`, no Bun, and no native Git route to GitHub (`Could not resolve host`), so it holds neither the pinned toolchain nor demonstrated line-level `PATCH`.

On `2026-12-12` the Repository Owner approved the platform-neutral development program, quoted in issue `#120`: "Yes, I agree with all of this. I approve and you can proceed with all your recommendations." That approval covers the direction and scope. It does not authorize merging any named pull request (`H02 §5.8`).

## 2. Decision

### 2.1 Three surface registrations (`G01 §5.2.5`)

`AGENTS.md` registers `ChatGPT (Web)`, `ChatGPT (Codex)`, and `ChatGPT (Work)` as separate canonical names, each with its own row, reason, and verification date. A surface lists only the Capability Codes observed on that surface. Nothing is inferred from the combined registration or from another surface.

| Surface | Capability Codes registered | Basis |
| :--- | :--- | :--- |
| `ChatGPT (Web)` | `GH` only, limited to issue and CI-log operations | Observed `2026-12-12`: repository and issue reads, issue creation and updates, workflow-run and job-log retrieval (run `48896143992`). Branch, commit, and pull-request writes, `PATCH`, `EXEC` against the pinned toolchain, `WEB`, and `PREVIEW` were not exercised or not met. |
| `ChatGPT (Codex)` | None | No evidence for this surface yet. |
| `ChatGPT (Work)` | None | No evidence for this surface yet. |

Under `G01 §5.2.3` a surface with no registered code cannot take an issue that states one, so these registrations are attribution names that become usable for work as each surface is assessed. The assessment protocol, test catalog, and registry are separate issues (`#121`, `#125`, `#127`, `#128`) and are not part of this decision. The five-code `G01` stays binding.

### 2.2 Forward-only attribution transition

| Pull request opened (UTC) | `Platform:` rule enforced by `tools/pr_body_check.py` |
| :--- | :--- |
| Before `2026-12-11` | Any name in the `AGENTS.md` table, including `Codex` and `Codex (Multica)`. |
| `2026-12-11` to `2026-12-18` | As above, but `Codex` and `Codex (...)` are rejected; `ChatGPT (Codex / Work / Web)` and the three surface names are accepted. |
| From `2026-12-19` | Exactly one `Platform:` field naming a table row, optionally followed by non-empty context in parentheses. `Codex`, `Codex (...)`, and `ChatGPT (Codex / Work / Web)`, with or without context, are rejected. |

* **Cutoff.** The new cutoff, `2026-12-19` (UTC), is prospective and independent of the `2026-12-11` cutoff, which stays. No earlier pull request is invalidated or relabelled; the date compared is the pull request's creation date. The date was proposed by the implementing author as one week after the program approval, and the Repository Owner confirmed it on `2026-12-12` in the working session ("Keep the 2026-12-19 cutoff"; not recorded on an issue). A different date is a one-line change in `tools/pr_body_check.py`, `AGENTS.md`, and this record, and a test fails if they disagree.
* **Field grammar.** After the cutoff the validator ignores HTML comments and fenced code blocks, then requires one line of the form `Platform: ...`, `**Platform:** ...`, `**Platform**: ...`, or the underscore variants, with an optional list or quote prefix. Zero or several fields, an empty value, an unknown name, a suffix after the name, and empty parentheses are all rejected, so optional context cannot bypass retirement. Before the cutoff the historical grammar is unchanged.
* **Bootstrap.** The pull request that introduces this rule is opened before the cutoff, so it is judged by the policy in force on its creation date. The `pr-body-check` workflow runs the validator from the pull request's own tree, so the same pull request is also checked by the new code.
* **Automation.** Pull requests opened by a bot stay exempt (`G01 §5.5.5`).
* **Local check.** `python3 tools/pr_body_check.py --body-file FILE [--as-of YYYY-MM-DD]` applies the policy of a chosen UTC date, today by default.

### 2.3 Rejected alternatives

**Keep the combined name until each surface is assessed.** Rejected: it keeps attributing one surface's work to a registration whose codes no one surface was shown to hold.

**Register the combined name's codes on every surface.** Rejected: it repeats the unsupported inference this decision removes (`G01 §5.2.5`, `§5.2.3`).

**Set the cutoff in the past or retroactively relabel history.** Rejected: pull requests keep the label that was valid when they were opened (`#120`).

**Register `WEB` for `ChatGPT (Web)`.** Rejected for now: the preliminary assessment lists external web retrieval as not tested.

## 3. Dependent Items (`A01 §5.5.3`, `§5.6.3`)

| Item | Action |
| :--- | :--- |
| `AGENTS.md` | Platform table (three surface rows, combined row marked historical) and one project rule |
| `tools/pr_body_check.py` | Surface-transition policy, `COMBINED_RETIRED_FROM`, `--as-of` |
| `tools/tests/test_platform_surface_transition.py` | Historical, new, invalid, duplicate, hidden-field, boundary, and `AGENTS.md` consistency tests |
| `Library-Index.md`, `README.md` | Register this record; `Library-Index.md (v2.5.11)` |
| `standards-pageworks` | Adopts the same names and cutoff by its own decision record (`standards-pageworks#241`), after this pull request merges |

No standard changes version: `G01` is untouched, so no `PUB-` manifest or template pin moves.

## 4. Review Triggers

Revisit this decision when any of the following occurs:

* A surface is assessed under the qualification protocol (`#127`, `#128`) and a code is registered or withdrawn for it.
* The Repository Owner chooses a different cutoff date.
* A pull request opened on or after the cutoff is found attributed to a retired label, or a historical pull request is rejected by the validator.
* The structured registry (`#125`) replaces the `AGENTS.md` platform table as the source for canonical names.

## 5. Approver Sign-Off

| Role | Name | Date | Decision |
| :--- | :--- | :--- | :--- |
| **Owner** | Hary Irfantri | `2026-12-12` | Program approved (issue `#120`); cutoff `2026-12-19` confirmed in the working session |
| **Approver** | Hary Irfantri | `2026-12-13` | Closed on the Approver's instruction of 2026-12-13 ("Do these"), recorded by Claude (Code / Web) |

Merging the pull request that adds this record records Approver sign-off (`A01 §5.9.2`).
