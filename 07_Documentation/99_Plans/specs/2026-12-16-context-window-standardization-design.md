# Design Specification: Context Window Utilization Standardization (`G01 v4.3.0`)

**Date:** `2026-12-16`  
**Owner / Approver:** Hary Irfantri  
**Status:** Approved (Issue `#271`)  
**Scope:** `Irvantri-Standards/standards-design` (upstream normative standard, templates, adoption guide, tests, release gate) and downstream rollout to `standards-pageworks`, `standards-array-framework`, and `standards-bridgeworks` (`G01 §5.9.3`).

---

## 1. Intent & Why

AI coding sessions across Irvantri Standards repositories currently suffer from two problems:

1. **Counterproductive sub-ceiling compaction rules:** `G01 (v4.2.0) §5.10.2` and three repository `AGENTS.md` files (`standards-design`, `standards-pageworks`, `standards-bridgeworks`) still instruct agents to *"cap the window well below the model's maximum"* (illustrated by the `400K` Claude Code example in `PUB-05 §9.2`). On 1M-context models—and equally on smaller sub-1M models—artificially capping the context window wastes permissible working memory and triggers mid-task compaction right when exact diffs, line numbers, and multi-file state matter most.
2. **Governance drift and unaddressed gaps across repositories:**
   - `G01 §5.10` consists entirely of `SHOULD` clauses with **no conformance check** in `G01 §6`.
   - `TPL-G01-01` (`AGENTS.md` skeleton) and `TPL-G01-07` (Chat-Platform Instruction) **omit `§5.10` completely**, causing new repositories to miss session and compaction rules.
   - `standards-array-framework/AGENTS.md` has **zero** `§5.10` / compaction guidance.
   - Nothing currently states how compaction interacts with `H02 §5.4.2` (Untrusted Input taint) or `H02 §5.8.2`–`§5.8.3` (Owner Authorization).

This change establishes one consistent, cross-platform standard for context window utilization across all Irvantri Standards developments:
- **Maximize the full permissible context window** allowed by the active platform, model, and reasoning level—never prescribe or configure an artificial sub-ceiling cap (neither `400K`/`500K` on a `1M` window, nor any sub-ceiling cap on smaller windows).
- **Compact (or reset via a fresh session) only at completion boundaries**—after an issue, pull request, or coherent chain of related development activities has completed—never voluntarily in the middle of an edit or unfinished task.
- **Stop cleanly at a Checkpoint before the true wall (`90%` manual Checkpoint safety net):** if an unfinished task or chain reaches `90%` of the active session's permissible context window (`100%` = the maximum window permitted by the platform, model, and reasoning level) where live usage is visible, or approaches the platform's own compaction limit where usage is not visible, stop at a safe break, save a recoverable Checkpoint (`G01 §5.2.16`, `§5.5.7`), and compact or hand off to a fresh session before resuming.
- **Preserve security and evidence invariants across compaction:** compaction never clears `H02 §5.4.2` Untrusted Input status (only a fresh session does), never substitutes for live verification of `H02 §5.8.3` Owner Authorizations, and always requires post-compaction live re-reading (`G01 §5.10.4`).

---

## 2. Goals, Non-Goals, and Anti-Goals

### Goals
1. Revise `G01 §5.10` as a non-breaking `MINOR` release (`G01 v4.3.0` per `A01 §5.5.4`) without renumbering `5.10.1`–`5.10.5`, adding `5.10.6` and `G01-C13`, with explicit prospective-from-adoption language on new `SHALL`/`SHALL NOT` requirements (`5.10.2`, `5.10.6`) and `A01 §5.5.4` justification recorded in `REC-A04-084`.
2. Keep normative clauses strictly compliant with `A01-C4` (uppercase `SHALL`/`SHALL NOT`/`SHOULD`/`SHOULD NOT`/`MAY`, zero prohibited synonyms, every `SHALL`/`SHALL NOT` objectively testable against repository artifacts or PR/issue records) and `G01` Principle 2 (mechanisms over prose; no vendor names in normative clauses).
3. Embed concise `§5.10` rules into standalone `TPL-G01-01` and `TPL-G01-07`, explicitly allow `AGENTS.md`-embedded `TPL-G01-07` blocks to incorporate `AGENTS.md §2` by preface reference, and re-pin all `TPL-G01-01` through `TPL-G01-11` to `G01 (v4.3)`.
4. Update `PUB-05` (`v1.11.0`, Minor) with a practical cross-platform **Sessions & Context Window Utilization** section (and annotate, rather than falsify, the historical `5aa7537` `400K` example in `PUB-05 §9.2`).
5. Propagate the standard to `standards-design`, `standards-pageworks`, `standards-array-framework`, and `standards-bridgeworks` in upstream-first order (`G01 §5.9.3`), keeping every `AGENTS.md` within the 150-line limit (`G01 §5.8.1`).

### Non-Goals
- Creating a new standalone standard (`G04`) or triggering a breaking `MAJOR` revision (`G01 v5.0.0`).
- Adding a new synced repository skill across all four repositories.
- Adding a new mandatory compaction-disclosure field to `TPL-G01-03`, `.github/pull_request_template.md`, or `pr_body_check` *(design call: chat transcripts are disposable under `G01 §1`, and `H02 §5.4.3` already requires Untrusted Input disclosure on `R2` PRs)*.
- Modifying `H02` normative text (existing `H02 §5.4.2`, `§5.4.3`, and `§5.8.2`–`§5.8.3` already hold; `G01 §5.10.4` explicitly aligns compaction behavior to them).
- Prescribing vendor-specific settings files or CLI flags inside normative `G01` clauses (vendor notes belong in `PUB-05` and informative notes).
- Activating optional `G01 §5.2.17`–`§5.2.21` consolidated assessment reuse in `standards-pageworks`, or backfilling `G01 v3.0.0`–`v4.2.0` into private preview `standards-bridgeworks`.

### Anti-Goals (Failure Conditions)
- Introducing subjective unmeasured adjectives (such as *"well below"* or *"large enough"*) into `SHALL`/`SHALL NOT` clauses (`A01-C4`).
- Treating the `90%` Checkpoint trigger as an automatic-compaction threshold (which would contradict `§5.10.2`).
- Exceeding `150` lines in any repository's `AGENTS.md` (especially `standards-pageworks/AGENTS.md`, currently `149/150` lines).
- Introducing backtick-quoted non-existent local file paths in `AGENTS.md` (which breaks `G01 §5.8.9` doc checks and SAF's `scripts/verify.mjs`).
- Implying that compaction resets `H02 §5.4.2` Untrusted Input taint or carries `H02 §5.8.2` Owner Authorizations across sessions.
- Modifying historical `REC-A04-*` records, `Accepted` ADRs, or historical `5aa7537` snapshot facts in `PUB-05 §9`.

---

## 3. Constraints

- **Document Control (`A01` / `A04`):**
  - `G01` bumps `v4.2.0` → `v4.3.0` (`MINOR` per `A01 §5.5.4`): no existing `SHALL`/`SHALL NOT` clause is altered or removed (prior `§5.10.2` was a `SHOULD`), no clause is renumbered, and the new `SHALL`/`SHALL NOT` rules in `§5.10.2` and `§5.10.6` apply prospectively from adoption of `G01 (v4.3.0)` (with mandatory conformance governed by `G01 §2.3`, `2027-03-05`). `REC-A04-084 §4` records this `A01 §5.5.4` rationale explicitly.
  - All 11 `TPL-G01-01`..`TPL-G01-11` headers and `G01 §7` pin `G01 (v4.3)` (`A01 §5.7.4`).
  - `PUB-05` bumps `v1.10.0` → `v1.11.0` (`MINOR`); `PUB-02` refreshes its `G01` source pin if referenced in its build manifest (`bump.py --dry-run` confirms all affected `PUB-*` files).
  - `Library-Index.md` and `README.md` (`build_readme.py`) stay synchronized (`A01 §5.8.1`), and `REC-A04-084` (`new_rec.py --register` + `--cite-ci`) gates the `standards-design` PR.
  - Post-merge `drive-mirror.yml` must complete with zero drift (`REC-A04-071`) before downstream merges.
- **Repository Line & Doc Checks (`G01 §5.8.1`, `§5.8.9`):**
  - `standards-design/AGENTS.md`: currently `122/150` lines.
  - `standards-pageworks/AGENTS.md`: currently `149/150` lines (**hard ceiling: 0 net lines added**).
  - `standards-array-framework/AGENTS.md`: currently `110/150` lines; `scripts/verify.mjs` rejects backticked paths that do not exist locally in SAF.
  - `standards-bridgeworks/AGENTS.md`: currently `53/150` lines; `tests/test_documentation.py` currently asserts `"G01 (v2.3.0)" in rules`.
- **Multi-Repo Order & Security (`G01 §5.9.3`, `H02 §5.4.2`, `§5.8`):**
  - Upstream `standards-design` PR merges to `main` first; downstream PRs sync/cite the merged upstream revision.
  - Every PR touches R2 paths (`AGENTS.md`, templates, tests, `Library-Index.md`, `docs/adr/`), so every PR is classed `risk:R2`, requires `H02 §5.4.3` Untrusted Input disclosure (and `H02 §5.4.2` pre-push Owner confirmation if Untrusted Input was read), requires `G01 §5.5.9` self-re-review, and merges only on explicit per-PR Owner Authorization (`H02 §5.8`).
  - Every downstream PR changing a decision includes an ADR (`G01 §5.7.1`, `§5.8.8`) and states its stale-text search (`G01 §5.7.2`).
  - Git author/committer uses `Hary Irfantri <57269799+haryirfantri@users.noreply.github.com>`.
  - Repository Owner executes nothing on their local PC; all commands run via agent/CI.

---

## 4. Approaches Considered

| Approach | Summary | Trade-offs | Decision |
| :--- | :--- | :--- | :--- |
| **Approach 1 (Picked)** | Revise `G01 §5.10` (`v4.3.0` Minor) + `G01-C13` + `TPL-G01-01`/`07` + `PUB-05 v1.11.0` + downstream `AGENTS.md` rollout | Single authoritative workflow standard (`G01`), non-breaking `MINOR` bump, fits Pageworks' 149/150-line budget, centralizes platform specifics in `PUB-05`. | **Selected by Owner (with `90%` Checkpoint threshold)** |
| **Approach 2** | Create standalone `G04 — Agent Context & Session Management` and shrink `G01 §5.10` to a cross-reference | Forces a breaking `G01 v5.0.0` `MAJOR` bump (`Sync Required` across all 11 templates), fragments coupled `§5.5.7`/`§5.10` rules, adds another Conformance row to tight `AGENTS.md` files. | Rejected |
| **Approach 3** | Approach 1 + committed `.agents/skills/context-management/` mirrored to `.claude/skills/` in all 4 repos | Adds 4-repo skill maintenance overhead for future tweaks when `PUB-05` already provides one central operational playbook. | Rejected |

---

## 5. Detailed Design

### 5.1 `G01 (v4.3.0)` Normative Clauses (`01_Standards/G_Processes-and-Delivery/G01_Change-Workflow-and-Roles.md`)

Keep `G01 §1` Principle 8 unchanged (it governs lean shared instruction files and progressive loading, which complements full session windows). Revise `§5.10 Sessions & Context` without renumbering `5.10.1`–`5.10.5`, and add `5.10.6`:

- **`5.10.1` (Session scope & fresh-session boundaries):**  
  An agent SHOULD scope each session to one issue or one coherent chain of related development activities, and SHOULD start a fresh session when switching to unrelated work or another repository, or when a clean `H02 §5.4.2` Untrusted Input boundary is needed.

- **`5.10.2` (Full permissible context window; no artificial sub-ceiling cap):**  
  `AGENTS.md`, `TPL-G01-07` platform instructions, and repository configuration SHALL NOT prescribe an artificial context-window cap or an automatic-compaction threshold below the maximum context window permitted by the active platform, model, and reasoning level. Each session SHOULD utilize the full context window permitted by the active platform, model, and reasoning level, keeping any configurable automatic-compaction threshold unset or at that maximum permissible ceiling (raising or removing lower defaults where the platform allows it) rather than capping below it. The repository-artifact prohibition in this clause applies prospectively from adoption of `G01 (v4.3.0)`; previously compliant work need not be redelivered.

- **`5.10.3` (Completion-boundary compaction & `90%` manual Checkpoint safety net):**  
  An agent SHOULD trigger context compaction, or start a fresh session, only at a completion boundary—after an issue, pull request, or coherent chain of related development activities has completed—and SHOULD NOT compact in the middle of an edit or unfinished task. Where an unfinished task or chain reaches `90%` of the active session's permissible context window (`100%` being the maximum context window permitted by the platform, model, and reasoning level) where live usage is visible, or approaches the platform's own compaction limit where usage is not visible, the agent SHOULD stop at a safe break, preserve a recoverable Checkpoint (`5.2.16`, `5.5.7`), and then compact or hand off to a fresh session before resuming. The `90%` threshold is a manual Checkpoint stop trigger, not a sub-ceiling automatic-compaction cap (`5.10.2`). When compacting, the agent SHOULD retain task scope, settled decisions, changed paths, check results, and remaining work.

- **`5.10.4` (Post-compaction re-verification & `H02` boundary invariants):**  
  After any compaction, whether boundary-triggered or platform-forced, and before reporting any setting, check result, or status, an agent SHOULD re-read applicable instructions and affected files and re-check Git state, pull request states, settings, and figures from their live sources, because a summary is not evidence. Context compaction SHALL NOT be treated as clearing `H02 §5.4.2` Untrusted Input status for that session—only a fresh session establishes a clean Untrusted Input boundary, and where status after compaction is unknown `H02 §5.4.3` applies—and SHALL NOT substitute for live verification of a recorded `H02 §5.8.3` Owner Authorization.

- **`5.10.5` (Context input hygiene):**  
  An agent SHOULD delegate heavy reading, such as broad searches and long logs, to a subagent where supported and permitted so that only concise conclusions enter the main context window.

- **`5.10.6` (Shared-file coverage):**  
  `AGENTS.md` (`5.8.1`) and any standalone `TPL-G01-07` chat-platform instruction (`5.8.6`) SHALL state the repository's session and context-window discipline aligned with `5.10.1`–`5.10.5`, covering full permissible window utilization without sub-ceiling caps, completion-boundary compaction with the `90%` manual Checkpoint safety net, post-compaction live re-verification, and `H02` session-boundary preservation. Where a `TPL-G01-07` instruction block is embedded inside `AGENTS.md`, an explicit preface stating that the `AGENTS.md` session and compaction guidance is included with each block satisfies this clause without duplicating those lines inside the fenced block *(design call: preserves the `150`-line budget in `AGENTS.md`)*. This clause applies prospectively from adoption of `G01 (v4.3.0)`; previously compliant work need not be redelivered.

- **Informative Note (after `5.10.6`, replacing the old `autoCompactWindow` capping note):**  
  Explains why `90%` provides safe landing room across `1,000K` (`100K` left), `200K` (`20K` left), and `128K` (`13K` left) windows to finish an atomic step, run checks, save a recoverable Checkpoint, and stay ahead of hidden platform output, reasoning, and compaction buffers. Notes that platform-specific configuration guidance lives in `PUB-05`.

### 5.2 `G01 §6` Conformance & Verification

Add check **`G01-C13`** to the `G01 §6` table *(design call: scoped to auditable repo files and observable PR/comment claims; no new compaction-disclosure field added to `TPL-G01-03` or `pr_body_check`)*:

| Check ID | Verification Criterion | Method |
| :--- | :--- | :--- |
| `G01-C13` | `AGENTS.md` and standalone `TPL-G01-07` entries (or embedded blocks with an explicit `AGENTS.md` preface reference) include session and context-window guidance aligned with `5.10.1`–`5.10.6` (`5.10.6`); `AGENTS.md`, `TPL-G01-07` entries, and repository configuration prescribe no sub-ceiling context-window or automatic-compaction cap (`5.10.2`); sampled `R2` pull requests and Restricted Action comments carry live `H02 §5.4.3` and `H02 §5.8.3` records and do not claim that compaction cleared `H02 §5.4.2` Untrusted Input status or substituted for a live authorization (`5.10.4`). | Profile review, PR sample |

### 5.3 Templates (`standards-design/03_Templates/`)

1. **`TPL-G01-01_Agents-Playbook-Skeleton.md`** (pin → `G01 (v4.3)`): Add two concise bullets in `§2 Workflow & Scope Discipline`:
   - **Sessions (`G01 §5.10`):** Scope each session to one issue or coherent chain; maximize the full context window permitted by the platform, model, and reasoning level with no artificial sub-ceiling cap. Compact (or start a fresh session) only after an issue, PR, or chain completes—never mid-edit; if unfinished work reaches `90%` of the permissible window (or nears the platform limit), stop at a Checkpoint (`G01 §5.5.7`) before compacting or handing off. Retain scope, decisions, changed paths, checks, and open work.
   - **After compaction (`G01 §5.10.4`):** Re-read applicable instructions and affected files, and re-verify live Git state, GitHub PRs, settings, and figures before reporting. Compaction never clears `H02 §5.4.2` Untrusted Input status (only a fresh session does) or substitutes for a live `H02 §5.8.3` Owner Authorization. Delegate heavy reading to subagents where permitted (`G01 §5.10.5`).
2. **`TPL-G01-07_Chat-Platform-Instruction.txt`** (pin → `G01 (v4.3)`): Add one concise bullet covering full permissible window (no sub-ceiling cap), completion-boundary compaction with `90%` manual Checkpoint fallback, post-compaction live re-read, and `H02` session boundaries.
3. **`TPL-G01-02`–`06` and `TPL-G01-08`–`11`**: Update header pin `G01 (v4.2)` → `G01 (v4.3)` and `G01 §7` table pins.

### 5.4 `standards-design` Repository Updates

1. **`AGENTS.md`** (stays `122/150` lines):
   - Replace lines 17–18 (`Sessions (G01 §5.10)` and `After compaction`) in place with the `G01 v4.3.0 §5.10` wording above.
   - Update Conformance table `G01 (v4.2.0)` → `G01 (v4.3.0)`.
   - Keep line 79's preface (`Include the session and post-compaction guidance from §2 with each block`) which explicitly satisfies `G01 §5.10.6` for the embedded `Gemini (Task)` block.
2. **`08_Tools/tests/test_agent_shims.py`**:
   - Assert `AGENTS.md` contains `G01 §5.10`, `90%`, and `H02 §5.4.2`, and does **not** contain the retired phrase `cap the window well below`.
   - Assert `03_Templates/TPL-G01-01_Agents-Playbook-Skeleton.md` and `03_Templates/TPL-G01-07_Chat-Platform-Instruction.txt` both include `§5.10` and `90%` and do not prescribe sub-ceiling capping.
3. **`04_Publications/PUB-05_AI-Assisted-Development-Adoption-Guide.md`** (`v1.11.0`, Minor):
   - Sync header, Precedence Notice compile date, `§1.1` Source Manifest (`G01 v4.3.0`, updated `Library-Index.md`), and `§1.2` Revision History.
   - Update `§3` Crosswalk row `A12` (`G01 §5.10.1`–`§5.10.6`) and the "What did not carry over" paragraph (removing stale reference to Claude Code capping note).
   - Update `§4` New-Repository Checklist Practice item (`G01 §5.10.2`–`§5.10.3`).
   - Annotate `§9.2` historical `5aa7537` `400K` line with an explicit parenthetical noting it is a historical `2026-12-05` setting superseded by `G01 (v4.3.0) §5.10.2`.
   - Add **Section 12: Sessions & Context Window Utilization (`G01 §5.10`)** covering:
     - Full-window principle (1M and sub-1M models; reasoning-level interaction; keeping configurable auto-compaction caps unset or at maximum rather than setting sub-ceiling limits).
     - Completion-boundary compaction vs. fresh-session decision table (including `H02 §5.4.2` Untrusted Input reset and `H02 §5.8.2` Owner Authorization rules).
     - `90%` manual Checkpoint headroom table (`1M` → `100K`, `200K` → `20K`, `128K` → `13K`; `100%` = active permissible window) and fallback when a platform exposes no live `%` meter.
     - Input hygiene via subagent delegation (`G01 §5.10.5`).
     - Informative platform notes (Antigravity, Claude Code, Codex, Gemini CLI, ChatGPT Web).
4. **`04_Publications/PUB-02_Company-Overview.md`**: Sync `G01 (v4.3.0)` pin and manifest if reported by `bump.py --dry-run`.
5. **Release gate artifacts**:
   - `Library-Index.md` (updated via `bump.py` / `new_rec.py --register`) and regenerated `README.md` (`build_readme.py`).
   - `05_Records/REC-A04-084_Context-Window-Standardization-Pre-Release-Gate.md` (scaffolded via `new_rec.py --register`, completed with measured `make check` output + explicit `A01 §5.5.4` Minor-version rationale in §4, updated via `--cite-ci`).
   - Approved design spec committed at `07_Documentation/99_Plans/specs/2026-12-16-context-window-standardization-design.md` and linked in `07_Documentation/99_Plans/README.md`.

### 5.5 Downstream Repository Rollout (`G01 §5.9.3`)

Executed only **after** the upstream `standards-design` PR squash-merges to `main` and `drive-mirror.yml` reports zero drift:

1. **`Irvantri-Standards/standards-pageworks`:**
   - Create tracking issue (`risk:R2`) and feature branch.
   - Add next sequential ADR in `docs/adr/` adopting `G01 (v4.3.0)` (explicitly recording that optional `G01 §5.2.17`–`§5.2.21` consolidated assessment reuse remains unactivated unless separately adopted) and update `docs/adr/README.md`.
   - Update `AGENTS.md` lines 22–23 **in place (0 net lines added, staying ≤ 150 lines)** with the `G01 v4.3.0 §5.10` rules, update line 5 ADR link and Conformance block (`G01 (v4.3.0)`), keep line 116's preface covering the two embedded `TPL-G01-07` blocks, and verify `npm run check` (`check:static` 150-line check) + CI (`verify`, `e2e`, `pr-body-check`).
2. **`Irvantri-Standards/standards-array-framework`:**
   - Create tracking issue (`risk:R2`) and feature branch (after fast-forwarding scratch clone to `origin/main`).
   - Add next sequential ADR in `docs/adr/` adopting `G01 (v4.3.0)` and update `docs/adr/README.md`.
   - Update `AGENTS.md` (currently `110/150` lines): add concise `G01 §5.10` row(s) to the `§2 Workflow and scope` rule table (with zero backtick-quoted paths that do not exist locally in SAF), update Conformance block (`G01 v4.3.0`), update `docs/standards-conformance.md` reference if applicable, and verify `node --check scripts/verify.mjs && node scripts/verify.mjs` + CI `verify`.
3. **`Irvantri-Standards/standards-bridgeworks`** *(design call: preserve honest private-preview baseline without scope-creeping into a `G01 v3.0.0`–`v4.2.0` backfill)*:
   - Create tracking issue (`risk:R2`) and feature branch.
   - Add a `Proposed` ADR (`docs/adr/0004-adopt-g01-v430-context-window-policy.md`, matching existing `Proposed` ADRs `0001`–`0003`) and link it in `docs/adr/README.md`.
   - Update `AGENTS.md` lines 14–15 with the `G01 v4.3.0 §5.10` rules. In the Conformance table, keep `G01 (v2.3.0)` in `Target versions` (so `tests/test_documentation.py` stays passing and we do not falsely claim `v3.0.0`–`v4.2.0` adoption) while adding a note `plus G01 (v4.3.0) §5.10 context-window policy; Conformance unverified`. Verify `python -m pytest` + Ubuntu/Windows CI.

---

## 6. What Is Left to the Builder

- Exact sentence-level copyediting of `G01 §5.10` and `PUB-05 §12` to satisfy `library_checks.py` (including `A01-C4` regex checks and sentence-length discipline).
- Exact next sequential ADR numbers in `standards-pageworks/docs/adr/` and `standards-array-framework/docs/adr/` (read from live repo at execution time).
- Exact GitHub issue numbers created for upstream and each downstream repository.
- Whether to also add a lightweight stale-phrase guard to `standards-pageworks/scripts/check-static.mjs` or `standards-array-framework/scripts/verify.mjs` in addition to `standards-design/08_Tools/tests/test_agent_shims.py`.
- Confirming the exact set of affected `PUB-*` files from `bump.py --dry-run`.
