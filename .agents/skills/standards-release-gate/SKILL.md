---
name: standards-release-gate
description: >-
  Execute the full Standards Design controlled release workflow in
  standards-design: bump.py version increments, PUB-01..PUB-04 manifest
  sync, build_readme.py / build_tokens_css.py rebuilds, make check,
  REC-A04 Pre-Release Gate scaffolding, PR CI citation (--cite-ci),
  squash-merge, and one-way Google Drive publish (publish_drive.py).
---

# Standards Design Controlled Release Gate (`A01` / `A04`)

Use this playbook whenever modifying controlled library files (`Library-Index.md`, `01_Standards/`-`06_Dependencies/`).

## 1. Branch & Edit Discipline (`A01 §5.9`)

- Never commit directly to `main`; always create a feature branch.
- Never edit files directly in Google Drive and never add version suffixes to active filenames (`01_Standards/`–`05_Records/`).
- Preserve historical closed `REC-A04-*` records verbatim.

## 2. Bump Versions & Refresh Derived Artifacts (`A01 §5.5`, `§5.8`)

1. Preview bumps first:
   ```bash
   python3 tools/bump.py <CODE> <major|minor|errata> --note "..." --dry-run
   ```
2. Apply bumps. When bumping multiple standards in one release, pass `--no-index-bump` on each standard and bump `INDEX` once at the end so `Library-Index.md` increments cleanly once.
3. Refresh every `PUB-` build manifest listed by `bump.py` (`PUB-01`–`PUB-04`), including header Version/Date, Precedence Notice, build manifest tables, Revision History rows, colophons, and `Library-Index.md` Section 6.
4. Rebuild generated files (never hand-edit):
   ```bash
   python3 tools/build_tokens_css.py   # if AST-D01-01 changed
   python3 tools/sync_pub01.py         # if AST-D01-01/02 changed
   python3 tools/build_readme.py       # whenever Library-Index.md changes
   ```

## 3. Measure & Scaffold `REC-A04` Pre-Release Gate (`A04 §5.1.5`)

1. Run the full verification suite (`make setup` once if `.venv` is missing):
   ```bash
   make check
   ```
2. Scaffold and register the Pre-Release Gate record:
   ```bash
   python3 tools/new_rec.py --title "<Title> Pre-Release Gate" --standards A01,A04,... --report check-report/check-report.json --register
   ```
3. Fill in Sections 1, 2, and 4 of the generated `REC-A04-0xx_*.md` (note the exact allocated code and ensure `PUB-` / `Library-Index.md` citations match it), rebuild `README.md`, and re-run `make check` until 0 findings fail. Remove untracked `check-report/` before committing.

## 4. PR, CI Citation (`A04 §5.1.7`) & Merge

1. Push the feature branch and open a Pull Request targeting `main`.
2. Wait for **Library checks** (and **Browser E2E verification** if triggered) to pass.
3. Run the bot's `--cite-ci` command from the PR comment to record the CI run URL and commit SHA in `REC-A04-0xx`, re-verify `make check`, commit, and push.
4. Once updated CI passes, squash-merge the PR (`gh pr merge <N> --squash --delete-branch`).

## 5. Mandatory Post-Merge Google Drive Publish (`A01 §5.9.3`)

Run from `main` immediately after merge (never from a feature branch):
```bash
git checkout main && git pull --ff-only
python3 tools/publish_drive.py --dry-run
python3 tools/publish_drive.py --dry-run --fail-on-drift
```

`--apply` is retired and production publication stays held (`REC-A04-070`), so report the planned actions instead of expecting `Planned actions: 0`. If `gdrive` is unavailable in the session, notify the Owner clearly and record the pending Drive publish in a `TPL-G01-05` Handoff Note comment on the PR/issue.
