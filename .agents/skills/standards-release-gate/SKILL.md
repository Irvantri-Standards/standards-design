---
name: standards-release-gate
description: >-
  Execute the full Standards Design controlled release workflow in
  standards-design: bump.py version increments, PUB-01..PUB-05 manifest
  sync, build_readme.py / build_tokens_css.py rebuilds, make check,
  REC-A04 Pre-Release Gate scaffolding, PR CI citation (--cite-ci),
  squash-merge, register-vX.Y.Z release tag verification (tag-release.yml),
  and the audit issue that every MAJOR release needs.
---

# Standards Design Controlled Release Gate (`A01` / `A04`)

Use this playbook whenever modifying controlled library files (`Library-Index.md`, `01_Standards/`-`08_Tools/`).

## 1. Branch & Edit Discipline (`A01 §5.9`)

- Never commit directly to `main`; always create a feature branch.
- Never add version suffixes to active filenames (`01_Standards/`–`05_Records/`).
- Preserve historical closed `REC-A04-*` records verbatim.

## 2. Bump Versions & Refresh Derived Artifacts (`A01 §5.5`, `§5.8`)

1. Preview bumps first:
   ```bash
   python3 08_Tools/bump.py <CODE> <major|minor|errata> --note "..." --dry-run
   ```
2. Apply bumps. When bumping multiple standards in one release, pass `--no-index-bump` on each standard and bump `INDEX` once at the end so `Library-Index.md` increments cleanly once.
3. Refresh every `PUB-` build manifest listed by `bump.py` (`PUB-01`–`PUB-05`), including header Version/Date, Precedence Notice, build manifest tables, Revision History rows, colophons, and `Library-Index.md` Section 6.
4. Rebuild generated files (never hand-edit):
   ```bash
   python3 08_Tools/build_tokens_css.py   # if AST-D01-01 changed
   python3 08_Tools/sync_pub01.py         # if AST-D01-01/02 changed
   python3 08_Tools/build_readme.py       # whenever Library-Index.md changes
   ```

## 3. Measure & Scaffold `REC-A04` Pre-Release Gate (`A04 §5.1.5`)

1. Run the full verification suite (`make setup` once if `.venv` is missing):
   ```bash
   make check
   ```
2. Scaffold and register the Pre-Release Gate record:
   ```bash
   python3 08_Tools/new_rec.py --title "<Title> Pre-Release Gate" --standards A01,A04,... --report check-report/check-report.json --register
   ```
3. Fill in Sections 1, 2, and 4 of the generated `REC-A04-0xx_*.md` (note the exact allocated code and ensure `PUB-` / `Library-Index.md` citations match it), rebuild `README.md`, and re-run `make check` until 0 findings fail. Remove untracked `check-report/` before committing.

## 4. PR, CI Citation (`A04 §5.1.7`) & Merge

1. Push the feature branch and open a Pull Request targeting `main`.
2. Wait for **Library checks** (and **Browser E2E verification** if triggered) to pass.
3. Run the bot's `--cite-ci` command from the PR comment to record the CI run URL and commit SHA in `REC-A04-0xx`, re-verify `make check`, commit, and push.
4. Once updated CI passes, merge only on the Repository Owner's Owner Authorization naming that PR (`AGENTS.md` §2 "Restricted actions" and "Owner approval by Risk Class", which also govern the extra steps for `R2`; `H02 §5.8`). Passing checks and this playbook authorize nothing. Without that authorization, report the PR as ready and stop. With it, squash-merge the PR and delete its branch.

   **Informative example (environments with the `gh` CLI):** `gh pr merge <N> --squash --delete-branch`

## 5. Post-Merge Release Tag Verification (`A01 §5.7.2`)

Whenever `Library-Index.md` changes version, the squash-merge to protected `main` triggers `.github/workflows/tag-release.yml` automatically to create the matching `register-vX.Y.Z` annotated tag. After merge, confirm the workflow succeeded and the tag points to the merge commit. An environment that cannot read workflow runs and tags reports this check as not done and hands it off.

**Informative example (environments with the `gh` CLI):**
```bash
gh api "repos/Irvantri-Standards/standards-design/actions/workflows/tag-release.yml/runs?per_page=1" \
  --jq '.workflow_runs[0]|[.id,.head_sha[0:7],.status,.conclusion]|@tsv'
```

## 6. Audit Issue after a `MAJOR` Release (`A04 §5.1.2`)

If the release raised any standard to a new `MAJOR` version, open its Event-Driven Audit issue in the same session, right after the merge. One issue may cover several standards released together. State in it:

- each standard, its new version and its release date;
- the start date: the audit must be initiated within 15 business days of the release;
- the scope: the changed clauses, and the event-driven review of standards that reference them (`A01 §5.6.3`).

Link the issue in the task report. If you cannot open issues, report this step as not done and hand it off with the start date.
