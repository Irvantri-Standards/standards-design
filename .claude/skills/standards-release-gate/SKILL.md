---
name: standards-release-gate
description: >-
  Execute the full Standards Design controlled release workflow in
  standards-design: bump.py version increments, PUB-01..PUB-04 manifest
  sync, build_readme.py / build_tokens_css.py rebuilds, make check,
  REC-A04 Pre-Release Gate scaffolding, PR CI citation (--cite-ci),
  squash-merge, and the automatic one-way Google Drive publish (drive-mirror.yml).
---

# Standards Design Controlled Release Gate (`A01` / `A04`)

Use this playbook whenever modifying controlled library files (`Library-Index.md`, `01_Standards/`-`08_Tools/`).

## 1. Branch & Edit Discipline (`A01 §5.9`)

- Never commit directly to `main`; always create a feature branch.
- Never edit files directly in Google Drive and never add version suffixes to active filenames (`01_Standards/`–`05_Records/`).
- Preserve historical closed `REC-A04-*` records verbatim.

## 2. Bump Versions & Refresh Derived Artifacts (`A01 §5.5`, `§5.8`)

1. Preview bumps first:
   ```bash
   python3 08_Tools/bump.py <CODE> <major|minor|errata> --note "..." --dry-run
   ```
2. Apply bumps. When bumping multiple standards in one release, pass `--no-index-bump` on each standard and bump `INDEX` once at the end so `Library-Index.md` increments cleanly once.
3. Refresh every `PUB-` build manifest listed by `bump.py` (`PUB-01`–`PUB-04`), including header Version/Date, Precedence Notice, build manifest tables, Revision History rows, colophons, and `Library-Index.md` Section 6.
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
4. Once updated CI passes, squash-merge the PR (`gh pr merge <N> --squash --delete-branch`).

## 5. Post-Merge Google Drive Publish (`A01 §5.9.3`, `REC-A04-071`)

The squash-merge to protected `main` triggers `.github/workflows/drive-mirror.yml`; nothing is run by hand. After merge:
```bash
gh api "repos/Irvantri-Standards/standards-design/actions/workflows/drive-mirror.yml/runs?per_page=1" \
  --jq '.workflow_runs[0]|[.id,.head_sha[0:7],.status,.conclusion]|@tsv'
```

Report the run's conclusion and whether its receipt shows zero drift (the job log prints the receipt; read it with `gh api repos/Irvantri-Standards/standards-design/actions/jobs/<job_id>/logs`, or use the run page). If the run failed, was skipped, or the receipt shows an unverified write, stop: do not rerun or dispatch it, because later runs refuse to write until the Owner reconciles the private journal. Record the state in a `TPL-G01-05` Handoff Note comment on the PR/issue. `python3 08_Tools/publish_drive.py --dry-run` remains an optional local preview (it needs a signed-in `gdrive`); `--apply` is retired.
