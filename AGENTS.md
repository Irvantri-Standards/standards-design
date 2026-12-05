# Agent & Contributor Playbook (`irvantri-standards`)

Read this before modifying files in `Standards Design/` or `tools/`.

## 1. Repository rules
- **Authoring Repository of Record (`A01 §5.9.1`):** `Standards Design/` on GitHub `main`. Never edit files directly in Google Drive.
- **Branching (`A01 §5.9.2`):** Author all changes on a feature branch and open a Pull Request. Never commit directly to `main`. Never create a `98_Drafts/` folder.
- **No version suffixes in active filenames (`A01 §5.7.1`):** Active files in `01_Standards/`–`05_Records/` follow `CODE_Title-Words.ext` with no version number.

## 2. Never hand-edit generated files
Rebuild these from their sources and verify with `--check`:

| Generated file | Source | Rebuild command |
| :--- | :--- | :--- |
| `Standards Design/02_Assets/AST-D01-02_Design-Tokens.css` | `AST-D01-01_Design-Tokens.json` | `python3 tools/build_tokens_css.py` |
| `README.md` (status & counts blocks) | `Standards Design/Library-Index.md` | `python3 tools/build_readme.py` |

## 3. Release checklist (before opening a PR)
1. Use `python3 tools/bump.py <CODE|INDEX> <major|minor|errata> --note "..."` (preview with `--dry-run` first) to update headers, Section 8/10 Revision History, `Library-Index.md`, `Sync Required` transitions on `MAJOR` bumps (`A01 §5.5.3`), and `README.md` stats together.
2. Refresh any `PUB-` build manifests listed by `bump.py` and update `AST-`/`TPL-` pins (`A01 §5.7.4`) as needed.
3. Run `make check` (or `python3 tools/library_checks.py --report-dir check-report`) and scaffold the Pre-Release Gate record with measured evidence (`A04 §5.1.5`):
   ```sh
   python3 tools/new_rec.py --title "<Title> Pre-Release Gate" --standards A01,A04,... --report check-report/check-report.json --register
   ```
4. Re-run `make check` (one-time local setup: `make setup`) to confirm all unit tests, drift checks, and library checks pass.
5. After CI passes on the PR, copy the `--cite-ci` command from the bot's PR comment to record the CI run URL and commit SHA in `REC-A04-0xx` (`A04 §5.1.7`).

## 4. After merging to `main` (Google Drive publish — required)
Google Drive (`Standards Design/`, folder ID `17-hTsw-2MIT-SzA6pRgzocpKTy1vwYin`) is published **one-way from `main`** by the agent or Owner using the signed-in `gdrive` CLI (`A01 §5.9.3`):

```sh
git checkout main && git pull --ff-only
python3 tools/publish_drive.py --dry-run   # review planned actions
python3 tools/publish_drive.py --apply     # updates in place; archives MAJOR/MINOR & removals only
python3 tools/publish_drive.py --dry-run --fail-on-drift  # confirm 0 pending actions
```

- Always run on `main` **after** the PR is merged (never from a feature branch).
- The default `--archive-policy versioned` snapshots outgoing files to `99_Archive/` only on `MAJOR`/`MINOR` changes (`A01 §5.7.2`) or file removals (`A01 §5.7.3`). Never delete anything in `99_Archive/`.
- If `gdrive` is not connected in your session, tell the Owner clearly that Drive still needs publishing from `main`.
- GitHub Actions (`.github/workflows/tag-release.yml`) automatically creates the annotated `register-vX.Y.Z` tag on `main` when `Library-Index.md` changes.

## 5. Agent skills & guardrails
- [archify explainer: on-demand]
- [archify pr: on-demand]
- **`archify` / `archify-pr`:** Use for internal engineering diagrams, PR walkthroughs, and local Code Analysis only. Never place raw Archify HTML inside `Standards Design/` (brand/visual deliverables remain governed by `B01`–`B05` and `D01`–`D05`). Keep `ARCHIFY_UPDATE_CHECK_DISABLED=1` and `ARCHIFY_UPDATE_NOTICE_DISABLED=1` set.
- **`modern-web-guidance`:** Use for modern web platform APIs, accessibility, sanitization, and performance on top of `Standards Design` tokens (`AST-D01`, `AST-D03`, `PUB-03`). Verify Chromium `@media print` / E2E parity (`tools/e2e/`) before adopting new CSS features in `TPL-E01-*` masters.
- **`security-audit`:** Use Guidance mode for focused reviews and Full Audit mode only for explicit codebase audits. Keep audit outputs outside this repository (`~/security-audit-skill/...`).
- **Repo-local Standards Design skills (`.agents/skills/`, mirrored by copy in `.claude/skills/` per `G01 §5.8.7`):**
  - `standards-release-gate` — controlled `A01`/`A04` release playbook (`bump.py`, `PUB-` manifests, `make check`, `new_rec.py`, `--cite-ci`, and post-merge `publish_drive.py`)
  - `update-design-tokens` — upstream-first `D01` / `REC-A04-031` token edit, CSS/PUB-01 rebuild, WCAG 2.2 contrast check, and `standards-pageworks` downstream sync reminder
- **Engineering & verification skills (`domain-modeling`, `codebase-design`, `improve-codebase-architecture`, `tdd`, `diagnosing-bugs`, `writing-for-agents`, `verification-before-completion`):** Follow these for module design, behavior-first tests, root-cause debugging, and fresh verification evidence before any completion claim (`A04` measured-gate discipline); keep `Standards Design/` terminology and precedence authoritative (`A01 §5.1.4`, `C02`).

## 6. Multi-Platform Development Protocol (`Antigravity`, `Claude`, `Gemini`)
- **Single source of truth:** `AGENTS.md` is authoritative across all three platforms; `CLAUDE.md` and `GEMINI.md` stay thin `@AGENTS.md` shims (enforced by `tools/tests/test_agent_shims.py`).
- **Session continuity (`HANDOFF.md`):** Read `HANDOFF.md` at the repository root on session start for active branch, WIP, and pending Drive publish state. Do **not** create a separate `DECISIONS.md`—durable governance decisions belong in `Standards Design/05_Records/` (`REC-A03-*`, `REC-A04-*`).
- **Proactive Agent Reminder Rule:** Gently offer a brief 1-line reminder to refresh `HANDOFF.md` at natural breakpoints (never on every trivial reply):
  1. Right after a PR is **completed, merged, or Drive-published**
  2. Whenever a session pauses with a **pending `--cite-ci` or pending `publish_drive.py --apply`**
  3. After **~4–6 substantive editing turns** without refreshing `HANDOFF.md`, or when the Owner signals pausing or switching platforms

