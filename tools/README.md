# Standards Design Tools & Library Checks

`library_checks.py` measures the real controlled files and writes a report that governance records can cite as evidence for the Section 6 checks listed below. It reads its rules from the live library where they are written as data: the palette from `B02` Section 5, versions and statuses from `Library-Index.md`, and checksums from `06_Dependencies/Dependencies-Manifest.md`. The structural PDF preflight (`pdf-preflight`) lives in `library_checks_pdf.py`, which `library_checks.py` imports.

## Run checks

```sh
python -m pip install --require-hashes -r tools/requirements-pip.txt && python -m pip install --require-hashes -r tools/requirements.txt
python3 tools/library_checks.py --report-dir check-report
```

It writes `check-report/check-report.json` (every measurement) and `check-report/check-report.md` (summary), and exits with status `1` if any finding fails and is not listed in `known-issues.json`.

The GitHub Actions workflow `.github/workflows/library-checks.yml` runs the same command on every pull request and every push to `main`, shows the summary on the run page, and keeps the report as an artifact named `library-check-report-<commit>` for 400 days.

## What `library_checks.py` verifies

| Check | What is measured | Evidence for |
| :--- | :--- | :--- |
| `register-sync` | Version, status and next-review date in each standard's header against `Library-Index.md`; every registered path exists (except `Planned`/`Deprecated`); every file in `02_`–`05_` is registered | `A01` header metadata, `A02-C3`, `A02-C5`, `A02-C9` |
| `readme-sync` | Verifies `README.md` status banner and resource counts match `Library-Index.md` via `tools/build_readme.py` | `A01 §5.8.1` |
| `pin-sync` | Every active `AST-`/`TPL-` pin matches its governing standard `MAJOR` version (or is `Sync Required`), is not ahead, and matches the governing standard's Section 7 | `A01 §5.5.3`, `A01 §5.7.4`, `A02 §5.7.2` |
| `pub-manifest` | Every `Approved` `PUB-` Source Manifest cites current live standard versions, and the file includes a visible precedence notice and compile date | `A01-C10`, `A01 §5.7.5` |
| `revision-history` | Newest Revision History row matches header `Version` across all active standards (Section 8) and `Library-Index.md` (Section 10) | `A01 §5.2`, `A01 §5.5.5` |
| `review-due` | `Next Review` dates are valid and not overdue by > 30 calendar days; active (`Open`/`Approved`) waivers have not passed `Expiry Date` | `A01 §5.6.5`, `A04 §5.1.3`, `A04 §5.4.9` |
| `palette` | Every `#RRGGBB` and `rgb()` value in active `.md` (excluding Revision History and terminal `05_Records/`), `.svg`, `.html`, `.json`, `.css` files is a `B02` value and uppercase | `B02-C1`, `B02-C2`, `D01-C2` |
| `token-parity` | `AST-D01-01` colors, `RGB` and `CMYK` against `B02`; every reference resolves; JSON embedded in HTML equals the master; `--is-` custom properties equal their token values | `D01-C2`, `D01-C3`, `B02-C1` |
| `token-css` | Verifies `AST-D01-02_Design-Tokens.css` matches a fresh build from `AST-D01-01` via `tools/build_tokens_css.py`, and that `AST-D03-01_Component-Kit.css` contains zero raw hexadecimal colors | `D01-C3`, `D03-C1` |
| `contrast` | WCAG 2.2 ratios for the pairings in `contrast-pairs.json`, plus ratios quoted in library text checked against the math | `B02-C5`, `D01-C2`, `D04-C1`, `D04-C2` |
| `links` | Relative links in Markdown, HTML and SVG, and backticked library paths in the register and manifest (revision history skipped) | `A02-C5`, `A02-C7`, `E01-C3` |
| `pdf-preflight` | Print: `PDF/X-4` in Info and XMP, one `FOGRA39` CMYK OutputIntent, A4 trim, 3 mm bleed, embedded fonts, CMYK-only operators on `B02` builds, total ink ≤ 300%, no undefined font resources. Digital: exact A4, no bleed, embedded fonts, `sRGB` values on the `B02` palette | `E03-C1`, `E03-C3`, `E03-C4`, `E01-C4` |
| `press-export` | Runs `press_export.py` on each `fixtures/*press-layout.pdf` sample and preflights the `PDF/X-4` result: A4 trim, 3 mm bleed, `FOGRA39`, only `B02` CMYK builds, total ink ≤ 300%, embedded fonts | `E01-C3`, `E03-C1`, `E03-C3`, `E03-C4` |
| `html-master` | For every registered `HTML` template: literal colors in style rules, free-text fields without a declared character limit, `Save filled copy` and unsaved-changes warning, `Press preview` beside a press export, remote requests, fonts and script libraries embedded byte-identical to `06_Dependencies/` (SHA-256), and an `ARIA` Live Region. Enforced only for templates pinned to `E01 (v2.5)` / `E04 (v2.3)` or later (`E01 §5.5.1`) | `E01-C5`, `E04-C4`, `D04-C3` |
| `dependencies` | SHA-256 and byte size of every font and ICC profile against the manifest; no unlisted binaries or scripts (no script library is vendored today); each font folder carries the full OFL-1.1 text, and any vendored script folder would need its licence file with a copyright line | `B03-C2`, `A02-C10`, `E03-C4` |

## Generated CSS Tokens (`AST-D01-02`)

`02_Assets/AST-D01-02_Design-Tokens.css` is generated from `AST-D01-01_Design-Tokens.json`. Never edit it by hand:

```sh
python3 tools/build_tokens_css.py          # regenerates AST-D01-02
python3 tools/build_tokens_css.py --check  # exit 1 on drift
```

## Press export (`E01 §5.3.4`)

```sh
python -m pip install --require-hashes -r tools/requirements-pip.txt && python -m pip install --require-hashes -r tools/requirements.txt
python3 tools/press_export.py cover-press.pdf --title "Document title"
```

Replaces each sRGB color with its fixed `B02 §5.1.1` or `§5.6.1` CMYK build from a lookup table, sets A4 TrimBox and 3 mm BleedBox, attaches `ISOcoated_v2_eci.icc` (`FOGRA39`), writes `PDF/X-4` metadata, and preflights the output.

## Formal documents, covers and decks

Formal documents, covers and `16:9` decks are authored in [Standards Pageworks](https://github.com/Irvantri-Standards/standards-pageworks) (`E01 §5.5.12`, `E04 §5.4.6`). The earlier single-file `HTML` templates (`TPL-E01-03`, `TPL-E01-06`, `TPL-E04-02`) were retired in `REC-A04-027`, and their generators and browser scripts were removed in issue `#216`; their archived copies live in Google Drive `99_Archive/`. The `HTML` Authoring Master profile (`E01 §5.5`) still governs any master registered in `Library-Index.md`, and the `html-master` check measures each one.

The PDF tools below do not depend on any template. `pdf_finish.py` and `press_export.py` accept a PDF exported by any `HTML` authoring master, and `tools/pdf-finish/pdf-finish.js` is the in-browser finisher that such a master can embed. Their regression samples are `tools/fixtures/document_press-layout.pdf` and `tools/fixtures/cover_press-layout.pdf`.

After exporting a digital A4 PDF from an authoring master, finish it so document properties and bookmarks match `E05 §5.9.2`:

```sh
python3 tools/pdf_finish.py "REF-001 Title v1.0.0.pdf"
```

## Publishing one-way to Google Drive (`A01 §5.9.3`)

Google Drive (`Standards Design/`, folder ID `17-hTsw-2MIT-SzA6pRgzocpKTy1vwYin`) mirrors this repository's `main` one-way and hosts the append-only `99_Archive/` Cold Archive. Merges to protected `main` publish automatically through `.github/workflows/drive-mirror.yml` (`tools/drive_publish_job.py`; `REC-A04-071`, see `tools/drive-publication/README.md` §11.14). `publish_drive.py` is preview-only and also supplies the planning code the automatic job reuses: `--apply` is retired and refused before any Drive access (issue #167). Local previews use the signed-in `gdrive` CLI (agent or local Owner session):

```sh
python3 tools/publish_drive.py --dry-run                 # preview planned changes
python3 tools/publish_drive.py --dry-run --fail-on-drift # exit 2 if Drive differs from main
python3 -m unittest discover -s tools/tests -v           # publisher tests
```

Files are updated in place, so Drive file IDs and shared links never change. With the default `--archive-policy versioned`, the outgoing Drive copy goes to `99_Archive/` only when its `vMAJOR.MINOR` changes (`A01 §5.5.3`, `§5.5.4`, `§5.7.2`) or the file is removed (`A01 §5.7.3`); `ERRATA` updates and unversioned assets are updated in place, with Git history and release tags as their record. Nothing in `99_Archive/` is ever modified or deleted.

Annotated release tags (`register-vX.Y.Z`, `A01 §5.7.2`) are created automatically by `.github/workflows/tag-release.yml` whenever `Library-Index.md` changes version on `main`. See `AGENTS.md` for the full release and post-merge checklist.

## Release helpers, design-system exports, governance watch & E2E verification

* **Version bumping (`tools/bump.py`):** updates standard/register headers, Section 8/10 Revision History, `Library-Index.md`, `Sync Required` transitions on `MAJOR` bumps (`A01 §5.5.3`), and `README.md` stats (`python3 tools/bump.py B02 minor --note "..." --dry-run`).
* **Gate record scaffolding (`tools/new_rec.py`):** auto-numbers the next `REC-A04-NNN`, fills measured automated evidence from `check-report/check-report.json`, optionally registers it in `Library-Index.md` Section 7 (`--register`), and patches `A04 §5.1.7` CI citations (`--cite-ci`).
* **PUB-01 token sync (`tools/sync_pub01.py`):** syncs `GENERATED_CSS`, `GENERATED_JSON`, and the `AST-D01-02_Design-Tokens.css` download filename inside `PUB-01_Brand-and-Design-System-Guide.html` (`--check` detects drift).
* **Downstream token exports (`tools/build_tokens_exports.py` / `make build-dist`):** builds `@irvantri/design-system` into `dist/` with `tokens.css`, `components.css`, typed `tokens.ts`, Tailwind CSS v4 `tokens.tailwind.css`, Tailwind v3 `tailwind.preset.cjs`, and `package.json`.
* **Governance calendar watch (`tools/governance_watch.py` + `.github/workflows/governance-watch.yml`):** runs monthly on the 1st to flag standards due within 60 days (`A01 §5.6`), expiring waivers/known issues (`A04 §5.4.9`), and upcoming Scheduled Consistency Reviews (`A04 §5.1.2`).
* **Browser E2E (`tools/e2e/` + `.github/workflows/browser-e2e.yml`):** reproducible Playwright Chromium verification of the `AST-D03-02` Component Gallery (`320`/`768`/`1280 px` reflow, `2 px` Brand Blue focus indicator (`D04 §5.2.4`), dialog, custom listbox and command palette keyboard patterns, status line and polite notice, sticky header scroll region, reduced-motion tokens, `axe-core` WCAG 2.2 AA in light and dark and with overlays open). `tools/e2e/` holds only this script.
* **Design-system package (`tools/build_tokens_exports.py` + `.github/workflows/publish-package.yml`):** manual dispatch that builds the `@irvantri/design-system` bundle and either uploads a dry-run tarball or publishes to GitHub Packages. The package scope must equal the owning GitHub organization, `@irvantri-standards`.
* **Makefile:** `make setup` creates `.venv`; `make check`, `make test`, `make build`, `make build-check`, `make build-dist`, `make publish-dry`, and `make publish` run the standard workflows.

## Citing a run in a record

Every pull request run of `.github/workflows/library-checks.yml` posts a sticky comment with the exact `A04 §5.1.7` citation command (`python3 tools/new_rec.py --cite-ci ...`). Cite the commit, the run URL and the check ID, for example: "`contrast` passed, 42 pairings, minimum 4.87:1 (library checks run `<url>`, commit `<sha>`)".
