# HANDOFF.md — Active Session Baton

> Rolling current-state baton shared across **Antigravity, Claude, and Gemini**.
> Lives at the repository root (outside `Standards Design/`) so refreshing it never triggers a register version bump, `REC-A04`, or Google Drive publish.
> Overwrite this file (keep under ~50 lines) at task/PR completion or before switching platforms mid-task.
> Durable governance decisions live in `Standards Design/05_Records/` (`REC-A03-*`, `REC-A04-*`)—do not create a separate `DECISIONS.md`.

- **Last Updated:** 2026-12-05
- **Active Branch / PR:** `main` (clean; `chore/core-tier-and-windows-parity` merged; `REC-A04-036` synced to Drive)
- **Register Baseline:** `Library-Index.md` `v2.2.0` (`27` Normative standards, `35` Governance records, latest `REC-A04-036`)
- **Google Drive Mirror (`17-hTsw-2MIT-SzA6pRgzocpKTy1vwYin`):** In sync (`0` pending actions)
- **Current Status:** Idle — backfilled `REC-A04-036`, fixed Windows parity (`.gitattributes`, `publish_drive.py`, `test_publish_drive.py`, `Makefile`), mirrored repo skills by copy in `.claude/skills/`, pruned unused third-party skills, added `.github/ISSUE_TEMPLATE/task.md`, and SHA-pinned CI workflows.

## Recently Completed
- **Core-Tier Alignment & Windows Parity PR:** Backfilled `REC-A04-036` Sections 1/2/4 and updated `README.md` tree; added `.gitattributes` (LF enforcement + binary/dependency exclusions); fixed `test_publish_drive.py` LF write, `publish_drive.py` Windows `shutil.which("gdrive")`, and `Makefile` `.venv/Scripts/python.exe`; mirrored repo skills to `.claude/skills/` (`G01 §5.8.7`) and pruned 16 unused third-party skills; added `.github/ISSUE_TEMPLATE/task.md`; SHA-pinned all `.github/workflows/*.yml` actions (`v7` SHAs) plus `playwright@1.65.2` / `axe-core@4.14.1`.
- **PR #52 (`b682162`, tag `register-v2.2.0`):** Activated Series `G` & `H` (`G01`, `G02`, `H01`, `H02` `v1.0.0`, Conformance Date `2027-03-05`), 12 templates, `PUB-05 v1.0.0`, `A02 v3.0.0`, `C02 v1.4.0`, `REC-A04-034`–`036`, Drive-published, and marked standalone `multi_platform_development_standard_v2.md` superseded.

## Next Planned / Watch Items
- Complete remaining `haryirfantri/irvantri-standards` Series G/H core-tier items before `2027-03-05`: review `AGENTS.md §6` alignment and verify GitHub ruleset/secret-scanning settings (`H01`/`H02`).
- Open a `haryirfantri/standards-pageworks` ADR amending `ADR 0011` to cite `G01`–`H02`; Pageworks is also ready to define **Milestone 8**.
- Watch item: `E05 §5.6.4` specifies **Deep Navy** (`#092B55`) diagram connectors; if that should change to another token, author the upstream PR here first (`REC-A04-031`).
- Next scheduled standard review dates: check `governance-watch.yml` (`0` due within 30 days).

## Open Questions / Pending Drive Publishes
- None currently pending.
