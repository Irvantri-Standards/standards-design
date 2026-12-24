# PUB-04 — Standards Pageworks Quick-Start

| Field | Value |
| :--- | :--- |
| **Code** | `PUB-04` |
| **Title** | Standards Pageworks Quick-Start |
| **Entity** | Irvantri Standards (`Irvantri Standards Pte. Ltd.`) |
| **Affiliation** | A member of Irvantri Group |
| **Version** | `v1.4.3` |
| **Status** | `Approved` |
| **Effective Date** | `2026-12-24` |
| **Owner** | Hary Irfantri |
| **Approver** | Hary Irfantri |
| **Governing Standards** | `C03 (v1.0.1)`, `C04 (v1.0.2)`, `E01 (v2.8.0)`, `E02 (v2.0.0)`, `E03 (v1.1.1)`, `E04 (v2.4.3)`, `E05 (v2.2.3)` |

---

> **Precedence Notice (`A01 §5.1.4`, `§5.7.5`):** This compiled publication (`PUB-04`) is an informative reference copy compiled on `2026-12-24` from **Standards Design**. Active normative standards prevail in the event of any conflict between this publication and an underlying standard.

---

## 1. What Standards Pageworks Is

**Standards Pageworks** (`REC-A03-001`, `Irvantri-Standards/standards-pageworks`) is the dedicated offline-capable Progressive Web Application (`PWA`) that makes every formal document, formal cover, and `16:9` presentation (`E01 §5.5.12`, `E04 §5.4.6`). It supersedes the retired single-file `HTML` authoring masters (`TPL-E01-03`, `TPL-E01-06`, and `TPL-E04-02`, retired per `REC-A04-027`). The cover geometry, running header and footer, typography, and colors are locked to canonical `Standards Design` tokens and marks, so every deliverable matches the brand without design work.

## 2. Make a Formal Document in Six Steps

A formal document is a list of **sections**: the cover, distribution list, contents, opening, numbered chapters, lettered appendices, glossary, references, revision history and back page. The **outline** lists them in that order; chapters and appendices are numbered for you. On a phone (under `840 px`) each task has its own screen (outline, section, preview, export). On a wider screen the outline, one writing column and the paged **Pages** preview sit side by side, and **Search or run a command** (`Ctrl K` / `⌘ K`) reaches every section, heading, action and check.

1. Open **Standards Pageworks** (`Irvantri-Standards/standards-pageworks`). From Workspace Home, choose **New Formal Document** (or **Load Sample** to inspect every rendered element), or drop a legacy Filled Copy `.html` from retired `TPL-E01-03`, `TPL-E01-06`, or `TPL-E04-02`, or a single-body `.pageworks.json`, to migrate it losslessly into sections in your local workspace.
2. Open **Cover** in the outline and fill it. **Document title**, **Identifier**, **Version**, **Issue date**, **Owner** and **Approver** are required. A new document starts as `Draft` at `v0.1.0` (`E02 §5.1.4`). The distribution list and revision history are rows in their own sections; the newest revision row goes first.
3. Write each chapter in its own section, in Markdown, or paste from Word or Google Docs. Pasting keeps headings, lists, tables and images and drops fonts and colors (`E05 §5.1.4`); pasted level-1 headings can be split into new chapters with **Split here**. Type `/` at the start of a line (or press **+**) to insert a heading, list, requirement clause, callout, informative note, example, table, landscape table, figure, sign-off, page break, link, cross-reference or footnote; the items that need details open a short form. Add, rename, reorder (drag, the row menu, or `Alt ↑` / `Alt ↓`) and delete sections in the outline; a delete can be undone. Add images under **Document settings and images**.
4. Read the checks. Each section shows its own checks under its text, and the outline shows a count beside each section; **Export** lists every check grouped by section. Each blocking item states what to change; press **Show** or **Fix** to select the line or field it refers to.
5. Changes autosave in this browser (IndexedDB); the status reads **Saved in this browser**. Documents are not synced, so use **Save copy** (`.pageworks.json`) or **Export Markdown** (`.md`) to back up, share, or move a document, and **Open saved copy** to bring it back (`E01 §5.5.6`).
6. Press **Export** and follow its steps:
   * **Digital PDF** for screen, email and office printing. **Step 1:** print to PDF; in the print dialog choose **Save as PDF**, `A4`, with margins set to **None**. **Step 2:** **Finish the PDF** you saved to add bookmarks, title, author and `en-US` language offline in the browser, with no Python step required (`E05 §5.9.2`; `08_Tools/pdf_finish.py` remains available for command-line workflows).
   * **Commercial press** appears only for an `Approved` document going to a commercial printer. Check the `3 mm` bleed and crop marks with **Press Preview** first, then export **Press HTML**. The Owner converts the exported press sheet with `08_Tools/press_export.py`, and an Owner color proof precedes any press run (`E01 §5.3.4`, `E03 §5.4.3`).

## 3. The Five Most Common Export Blocks

**Standards Pageworks** refuses export while any blocking check fails (`E01 §5.5.5`). These five are the most frequent for a new author:

Table: Common export blocks and their fixes

| Message starts with | Why it blocks | Fix |
| :--- | :--- | :--- |
| `Document title is empty` (also Identifier, Owner, Approver) | Cover metadata has no blank required fields (`E01 §5.1.3`). | Fill the named field. |
| `The newest revision history row is …` | The first Revision History row records the current version (`E02 §5.1.3`). | Add a row for the version at the top of the **Revision history** section, or correct **Version** on the cover. |
| `Table N has no caption` or `… the cell is blank` | Tables carry captions and no blank cells (`E05 §5.4.1`, `§5.4.5`). | Add a `Table: caption` line above the table; enter `None` or `—` in empty cells. |
| `Figure N has no alternative text` or `… is not in Images` | Figures are described and stored inside the workspace, which works offline (`E05 §5.6.1`, `E01 §5.5.8`). | Describe the image inside `![...]` (or use the **Figure** form); add the file under **Document settings and images** and refer to it by name. |
| `Press files need Approved status` or `… is a raster image` | Press files are for Approved documents and accept vector figures only (`E03 §5.3.1`, `§5.4.2`). | Use the **Digital PDF** steps for drafts; replace photos and screenshots with `SVG` figures for press. |

## 4. Where the Rules Live

* Body elements and their styles: `E05` Document Body Elements.
* Cover, header, footer, and authoring environment rules: `E01 §5.1`, `§5.2`, and `§5.5`.
* `16:9` presentations and letterheads: `E04`.
* Status, version and banners: `E02`.
* Print specification: `E03`.

## 5. Publication Build Manifest & Revision History (`A01 §5.7.5`, `E02 §5.1.3`)

### 5.1 Source Manifest (`A01 §5.7.5`)

| Source | Version |
| :--- | :--- |
| `C03` | `v1.0.1` |
| `C04` | `v1.0.2` |
| `E01` | `v2.8.0` |
| `E02` | `v2.0.0` |
| `E03` | `v1.1.1` |
| `E04` | `v2.4.3` |
| `E05` | `v2.2.3` |
| `Library-Index.md` | `v2.8.12` |

### 5.2 Revision History (`E02 §5.1.3`)

| Version | Date | Type | Summary of Changes | Approver |
| :--- | :--- | :--- | :--- | :--- |
| `v1.4.3` | `2026-12-24` | Errata | Updated the manifest to `Library-Index.md (v2.8.12)` (#376). | Hary Irfantri |
| `v1.4.2` | `2026-12-24` | Errata | Synchronized the source manifest to `Library-Index.md (v2.8.11)` and corrected two `08_Tools/` paths (issue `#368`). | Hary Irfantri |
| `v1.4.1` | `2026-12-20` | Errata | Synchronized governing standards and Section 5.1 source manifest to `E02 (v2.0.0)` and `Library-Index.md (v2.7.0)` and removed the retired `99_Archive/` note in Section 1 (issue `#283`). | Hary Irfantri |
| `v1.4.0` | `2026-12-13` | Minor | Retitled to "Standards Pageworks Quick-Start" and renamed the file to `PUB-04_Standards-Pageworks-Quick-Start.md`, so the title matches the content (issue 232). | Hary Irfantri |
| `v1.3.5` | `2026-12-13` | Errata | Corrected the compile dates in the precedence notice, build-manifest caption and colophon to the registered date, and the colophon version (inspection finding, issue 230). | Hary Irfantri |
| `v1.3.4` | `2026-12-13` | Errata | Synchronized governing standards and Section 5.1 source manifest to `E01 (v2.7.2)` and `E04 (v2.4.2)`, and updated the Standards Pageworks repository path to `Irvantri-Standards/standards-pageworks` (issue #212). | Hary Irfantri |
| `v1.3.3` | `2026-12-08` | Errata | Synchronized Section 5.1 source manifest to `Library-Index.md (v2.5.2)` (issue #94); no change to governing standards or authoring guidance. | Hary Irfantri |
| `v1.3.2` | `2026-12-06` | Errata | Synchronized governing standards and Section 5.1 source manifest to `E05 (v2.2.2)` (aligned formal document part title from `Contents` to `Table of Contents`). | Hary Irfantri |
| `v1.3.1` | `2026-12-03` | Errata | Updated **Standards Pageworks** repository location to `haryirfantri/standards-pageworks` in Sections 1 and 2 and synced Section 5.1 source manifest to `E01 (v2.7.1)`, `E04 (v2.4.1)`, and `Library-Index.md (v2.1.1)` (`REC-A04-033`). | Hary Irfantri |
| `v1.3.0` | `2026-11-30` | Minor | Updated Sections 2 and 3 for the sectioned **Standards Pageworks** editor (outline of sections, per-section checks, slash menu, command palette, phone screens, two-step **Digital PDF** export) and synced Section 5.1 manifest to `Library-Index.md (v2.0.12)` (`REC-A04-029`). | Hary Irfantri |
| `v1.2.0` | `2026-11-29` | Minor | Updated authoring workflow to **Standards Pageworks** (`v1.0`, `REC-A03-001`, `E01 §5.5.12`, `E04 §5.4.6`) following retirement of `TPL-E01-03`, `TPL-E01-06`, and `TPL-E04-02` (`REC-A04-027`); synced Section 5.1 manifest to `E01 (v2.7.0)`, `E04 (v2.4.0)`, `E05 (v2.2.1)`, and `Library-Index.md (v2.0.11)`. | Hary Irfantri |
| `v1.1.2` | `2026-11-29` | Errata | Refreshed governing standards and Section 5.1 source manifest to `E05 (v2.2.0)` and `Library-Index.md (v2.0.8)` (`REC-A04-024`). | Hary Irfantri |
| `v1.1.1` | `2026-11-29` | Errata | Refreshed Section 5.1 `Library-Index.md` source manifest citation to `v2.0.7` (`REC-A04-023`). | Hary Irfantri |
| `v1.1.0` | `2026-11-28` | Minor | Updated Step 6 to document the built-in browser **Finish digital PDF** control (removing the mandatory Python step for digital releases, closing `REC-A04-017` `U-01`) and refreshed the Section 5 manifest to `E01 (v2.6.2)`, `E05 (v2.1.0)`, and `Library-Index.md (v2.0.4)` (`REC-A04-020`). | Hary Irfantri |
| `v1.0.0` | `2026-11-28` | Major | Initial approved quick-start for `TPL-E01-06` authors: six-step workflow and the five most common export blocks. | Hary Irfantri |
