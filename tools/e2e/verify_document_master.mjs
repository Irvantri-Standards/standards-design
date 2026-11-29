#!/usr/bin/env node
/**
 * Reproducible Chromium (Playwright) E2E verification for TPL-E01-06 Formal Document Master.
 *
 * Reproduces the measured browser checks cited in REC-A04-015 / REC-A04-017:
 *   1. Offline single-file load from disk (file://): zero network requests, zero page errors.
 *   2. Opening state: Draft, v0.1.0, today's ISO date, open guide panel, 1-row Revision History.
 *   3. Sample load & replace-document confirmation (only shown when dirty; Keep returns focus).
 *   4. Sample renders paged output cleanly with zero Export checks.
 *   5. Press Preview toggles aria-pressed="true" and renders press sheets.
 *   6. Export Blocks: broken body stops export, updates #issues-n, announces via #live,
 *      and "Go to" selects the offending body text.
 *   7. Digital A4 PDF export produces a non-empty PDF (optionally saved via --export-pdf).
 *
 * Usage:
 *   node tools/e2e/verify_document_master.mjs
 *   node tools/e2e/verify_document_master.mjs --export-pdf /tmp/sample-digital.pdf
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const MASTER = path.join(REPO, "Standards Design/03_Templates/TPL-E01-06_Formal-Document-Master.html");

const args = process.argv.slice(2);
const pdfIdx = args.indexOf("--export-pdf");
const exportPdfPath = pdfIdx >= 0 ? path.resolve(args[pdfIdx + 1]) : null;
const finIdx = args.indexOf("--finished-pdf");
const finishedPdfPath = finIdx >= 0 ? path.resolve(args[finIdx + 1]) : null;

const { chromium } = await import("playwright");

assert.ok(fs.existsSync(MASTER), `Template not found: ${MASTER}`);
const url = pathToFileURL(MASTER).href;

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: true });
const page = await context.newPage();

const networkRequests = [];
const pageErrors = [];
page.on("request", (req) => {
  const u = req.url();
  if (!u.startsWith("file:") && !u.startsWith("data:") && !u.startsWith("blob:")) {
    networkRequests.push(u);
  }
});
page.on("pageerror", (err) => pageErrors.push(err.message));

// Capture window.print() so export clicks never block headless Chromium
await page.addInitScript(() => {
  window.__printCalls = 0;
  window.print = () => {
    window.__printCalls += 1;
  };
});

const waitIdle = () => page.waitForFunction(() => !document.documentElement.dataset.busy, null, { timeout: 45000 });
const readySeq = async () => {
  await waitIdle();
  return page.evaluate(() => Number(document.documentElement.dataset.ready || 0));
};
const waitRenderAfter = (prev) =>
  page.waitForFunction(
    (n) => Number(document.documentElement.dataset.ready || 0) > n && !document.documentElement.dataset.busy,
    prev,
    { timeout: 45000 },
  );

await page.goto(url, { waitUntil: "load" });
await waitRenderAfter(0);

// 1. Opening state: blank Draft at v0.1.0 with guide open
const initial = await page.evaluate(() => ({
  status: document.querySelector("#f-status").value,
  version: document.querySelector("#f-version").value,
  date: document.querySelector("#f-date").value,
  history: document.querySelector("#f-history").value,
  guideOpen: document.querySelector("#guide").open,
  title: document.querySelector("#f-title").value,
}));
assert.equal(initial.status, "Draft", "Blank document must start as Draft");
assert.equal(initial.version, "v0.1.0", "Blank document must start at v0.1.0 (E02 §5.1.4)");
assert.match(initial.date, /^\d{4}-\d{2}-\d{2}$/, "Issue date must be ISO 8601");
assert.ok(initial.history.includes("v0.1.0") && initial.history.includes("Pre-Release"), "Initial Revision History must have v0.1.0 Pre-Release row");
assert.equal(initial.guideOpen, true, "Guide panel must open by default");
assert.equal(initial.title, "", "Blank document must have an empty title");
console.log("PASS 1/10: Opening blank Draft state verified");

// 2. Replace confirmation only appears when dirty, and Keep preserves edits
await page.fill("#f-title", "Temporary Unsaved Draft");
await page.click("#btn-sample");
await page.waitForSelector("#start-confirm:not([hidden])");
await page.click("#btn-start-no");
assert.equal(await page.isHidden("#start-confirm"), true, "Confirmation should hide after Keep");
assert.equal(await page.inputValue("#f-title"), "Temporary Unsaved Draft", "Keep must preserve edits");
console.log("PASS 2/10: Replace-document confirmation verified");

// 3. Load sample document via confirmation and wait for full layout + showIssues()
const seqBeforeSample = await readySeq();
await page.click("#btn-sample");
await page.waitForSelector("#start-confirm:not([hidden])");
await page.click("#btn-start-yes");
await waitRenderAfter(seqBeforeSample);
const sampleInfo = await page.evaluate(() => ({
  title: document.querySelector("#f-title").value,
  owner: document.querySelector("#f-owner").value,
  pages: document.querySelectorAll("#stage .pagedjs_page").length,
  issuesCount: document.querySelector("#issues-n").textContent.trim(),
  outline: window.__tpl.collectOutline(),
}));
assert.ok(sampleInfo.title.length > 0, "Sample title must populate");
assert.ok(sampleInfo.pages >= 10, `Expected multi-page sample render, got ${sampleInfo.pages}`);
assert.equal(sampleInfo.issuesCount, "", `Sample should have zero export checks, got: ${sampleInfo.issuesCount}`);
assert.ok(sampleInfo.outline.length >= 5, `Expected multi-entry outline from sample, got ${sampleInfo.outline.length}`);
console.log(`PASS 3/10: Sample loaded cleanly (${sampleInfo.pages} pages, ${sampleInfo.outline.length} outline headings, 0 export checks)`);

// 4. Press preview toggle
await page.click("#btn-press-preview");
await page.waitForFunction(() => document.querySelector("#btn-press-preview").getAttribute("aria-pressed") === "true", null, { timeout: 15000 });
const pressSheets = await page.locator("#stage .press-sheet").count();
assert.equal(pressSheets, sampleInfo.pages, "Press preview must render one press sheet per page");
await page.click("#btn-press-preview");
await page.waitForFunction(() => document.querySelector("#btn-press-preview").getAttribute("aria-pressed") === "false", null, { timeout: 15000 });
console.log(`PASS 4/10: Press preview toggled cleanly (${pressSheets} sheets)`);

// 5. Export A4 PDF succeeds on clean sample and triggers window.print()
await page.click("#btn-pdf");
await page.waitForFunction(() => window.__printCalls >= 1, null, { timeout: 45000 });
const rawPdfPath = exportPdfPath || path.join(os.tmpdir(), `tpl-e01-06-raw-${Date.now()}.pdf`);
await page.emulateMedia({ media: "print" });
await page.pdf({ path: rawPdfPath, preferCSSPageSize: true, printBackground: true });
await page.emulateMedia({ media: "screen" });
const rawSize = fs.statSync(rawPdfPath).size;
assert.ok(rawSize > 10000, "Exported PDF should be non-trivial");
console.log(`PASS 5/10: Export A4 PDF succeeded (${rawSize} bytes)`);

// 6. Finish digital PDF directly in the browser (E05 §5.9.2, no Python required)
const downloadPromise = page.waitForEvent("download", { timeout: 30000 });
await page.setInputFiles("#f-finish-pdf", rawPdfPath);
const download = await downloadPromise;
const targetFinished = finishedPdfPath || path.join(os.tmpdir(), `tpl-e01-06-finished-${Date.now()}.pdf`);
await download.saveAs(targetFinished);
await page.waitForFunction(() => /Finished digital PDF saved/i.test(document.querySelector("#live").textContent), null, { timeout: 15000 });
const finBytes = fs.readFileSync(targetFinished);
assert.ok(finBytes.length > rawSize, "Finished PDF must append incremental update bytes");
const finTail = finBytes.subarray(rawSize).toString("latin1");
assert.ok(finTail.includes("/Lang (en-US)"), "Finished PDF must declare /Lang (en-US)");
assert.ok(finTail.includes("/DisplayDocTitle true"), "Finished PDF must declare DisplayDocTitle");
assert.ok(finTail.includes("/Type /Outlines"), "Finished PDF must contain /Outlines");
if (!exportPdfPath) fs.unlinkSync(rawPdfPath);
if (!finishedPdfPath) fs.unlinkSync(targetFinished);
console.log(`PASS 6/10: In-browser Finish digital PDF succeeded (${finBytes.length} bytes, ${sampleInfo.outline.length} bookmarks, ${download.suggestedFilename()})`);

// 7. Export Blocks stop export, announce via ARIA Live Region (30ms delay after settle), and Go to selects body text
const priorPrints = await page.evaluate(() => window.__printCalls);
const seqBeforeBreak = await readySeq();
await page.fill("#f-body", "# Broken Chapter\n\nMissing footnote[^99] and broken ref [Table](#tbl-missing).\n");
await waitRenderAfter(seqBeforeBreak);
await page.click("#btn-pdf");
await page.waitForFunction(() => /Export stopped/i.test(document.querySelector("#live").textContent), null, { timeout: 45000 });
const blockInfo = await page.evaluate(() => ({
  prints: window.__printCalls,
  live: document.querySelector("#live").textContent.trim(),
  issuesN: document.querySelector("#issues-n").textContent.trim(),
}));
assert.equal(blockInfo.prints, priorPrints, "Export must stay stopped when Export Blocks exist");
assert.match(blockInfo.live, /Export stopped/i, `Expected assertive Live Region announcement, got: ${blockInfo.live}`);
const gotoBtn = page.locator("#issues button", { hasText: "Go to" }).first();
await gotoBtn.click();
const selLen = await page.evaluate(() => {
  const ta = document.querySelector("#f-body");
  return ta.selectionEnd - ta.selectionStart;
});
assert.ok(selLen > 0, "Go to button must select the offending text in #f-body");
console.log(`PASS 7/10: Export Blocks (${blockInfo.issuesN}), Live Region, and Go to selection verified`);

// 8. Optional UI dark mode keeps document stage strictly light; watermark + circular footnote + reserved ID guards work
await page.selectOption("#ui-theme", "dark");
const themeCheck = await page.evaluate(() => {
  const uiBg = getComputedStyle(document.querySelector(".ui")).backgroundColor;
  const stageBg = getComputedStyle(document.querySelector(".stage")).backgroundColor;
  const pageBg = getComputedStyle(document.querySelector("#stage .pagedjs_page")).backgroundColor;
  return { attr: document.documentElement.dataset.uiTheme, uiBg, stageBg, pageBg };
});
assert.equal(themeCheck.attr, "dark", "UI theme attribute must switch to dark");
assert.equal(themeCheck.uiBg, "rgb(17, 28, 46)", "Authoring UI must use approved dark surface #111C2E");
assert.equal(themeCheck.stageBg, "rgb(241, 245, 249)", "Document stage backdrop must stay light #F1F5F9");
assert.equal(themeCheck.pageBg, "rgb(255, 255, 255)", "Document A4 page must stay light #FFFFFF");
await page.selectOption("#ui-theme", "light");

const seqBeforeReg = await readySeq();
await page.evaluate(() => {
  const st = window.__tpl.sampleState();
  st.fields["f-status"] = "Draft";
  st.options["o-watermark"] = true;
  st.fields["f-body"] = "# Reserved {#live}\n\nLoop[^a].\n\n[^a]: Self[^a].\n";
  window.__tpl.apply(st);
  window.__tpl.preview();
});
await waitRenderAfter(seqBeforeReg);
const regCheck = await page.evaluate(() => {
  const msgs = window.__tpl.allIssues(false).map((i) => i.msg);
  const wmPage = document.querySelector("#stage .pagedjs_main_page.wm");
  return {
    wmSet: !!(wmPage && wmPage.style.getPropertyValue("--wm-text")),
    hasCycleBlock: msgs.some((m) => /refers to itself/i.test(m)),
    hasReservedBlock: msgs.some((m) => /reserved by the template/i.test(m)),
    liveIntact: document.getElementById("live") && document.getElementById("live").classList.contains("live"),
  };
});
assert.equal(regCheck.wmSet, true, "Watermark --wm-text must propagate onto main pages");
assert.equal(regCheck.hasCycleBlock, true, "Circular footnote must raise an Export Block");
assert.equal(regCheck.hasReservedBlock, true, "Reserved ID {#live} must raise an Export Block");
assert.equal(regCheck.liveIntact, true, "UI #live element must not be hijacked by body ID");
console.log("PASS 8/10: Optional dark mode (light stage preserved), watermark, circular footnote, and reserved ID guards verified");

// 9. Consolidated audit regression checks (CRIT-01/02, MAJ-01/04/05/06/07/08/09/10, MIN-01/02)
// 9a. Sample blockquote attribution kept with quote (MAJ-10) & two-sided H1-only recto breaks (MIN-02)
const seqBeforeSample2 = await readySeq();
await page.evaluate(() => window.__tpl.startWith("sample"));
await waitRenderAfter(seqBeforeSample2);
const bqCheck = await page.evaluate(() => {
  const bq = [...document.querySelectorAll("#stage blockquote")].find((b) => b.textContent.includes("Brand principles"));
  const p = bq && bq.querySelector("p:not(.attrib)");
  const a = bq && bq.querySelector(".attrib");
  return {
    pPage: p && p.closest(".pagedjs_page") ? Number(p.closest(".pagedjs_page").dataset.pageNumber) : 0,
    aPage: a && a.closest(".pagedjs_page") ? Number(a.closest(".pagedjs_page").dataset.pageNumber) : 0,
  };
});
assert.ok(bqCheck.pPage > 0 && bqCheck.pPage === bqCheck.aPage, `Quotation attribution must not orphan on next page (got quote p.${bqCheck.pPage}, attrib p.${bqCheck.aPage})`);

const seqBeforeTs = await readySeq();
await page.evaluate(() => {
  const st = window.__tpl.sampleState();
  st.options["o-twosided"] = true;
  window.__tpl.apply(st);
  window.__tpl.preview();
});
await waitRenderAfter(seqBeforeTs);
const tsCheck = await page.evaluate(() => {
  const pages = [...document.querySelectorAll("#stage .pagedjs_page")];
  const h1s = [];
  pages.forEach((pg) => {
    const h1 = pg.querySelector(".pagedjs_area h1:not(.toc h1):not(.lot h1)");
    if (h1 && !h1.hasAttribute("data-split-from")) h1s.push(Number(pg.dataset.pageNumber));
  });
  return { total: pages.length, even: pages.length % 2 === 0, allOdd: h1s.every((n) => n % 2 === 1) };
});
assert.equal(tsCheck.even, true, "Two-sided total pages must be even");
assert.equal(tsCheck.allOdd, true, "Every H1/appendix must start on an odd page in two-sided mode");
assert.ok(tsCheck.total <= 24, `Two-sided sample should not insert front-matter recto bloat (got ${tsCheck.total} pages)`);

// 9b. CRIT-01 (quoted data: URI XSS), CRIT-02 (case-sensitive SVG FOREIGNOBJECT/ONLOAD), MAJ-07 (GIF reject)
const seqBeforeSec = await readySeq();
await page.evaluate(() => {
  window.__xss1 = false;
  window.__xss2 = false;
  const badSvg = btoa('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><FOREIGNOBJECT><IFRAME srcdoc="&lt;script&gt;parent.__xss2=true&lt;/script&gt;"/></FOREIGNOBJECT><rect width="10" height="10" fill="#074C96" ONLOAD="window.__xss2=true"/></svg>');
  const st = window.__tpl.sampleState();
  st.fields["f-body"] = [
    "# Security",
    "",
    '![bad](<data:image/png;base64,AAAA" onerror="window.__xss1=true"> "Bad raster {#fig-r}")',
    "",
    `![svg](data:image/svg+xml;base64,${badSvg} "Bad svg {#fig-s}")`,
    "",
    '![gif](data:image/gif;base64,R0lGODlhAQABAAAAACw= "Gif {#fig-g}")',
  ].join("\n");
  window.__tpl.apply(st);
  window.__tpl.preview();
});
await waitRenderAfter(seqBeforeSec);
const secCheck = await page.evaluate(() => {
  const msgs = window.__tpl.allIssues(false).map((i) => i.msg);
  return {
    xss1: !!window.__xss1,
    xss2: !!window.__xss2,
    badRasterBlocked: msgs.some((m) => /invalid raster image URI/i.test(m)),
    badSvgBlocked: msgs.some((m) => /disallowed SVG content/i.test(m)),
    gifBlocked: msgs.some((m) => /unsupported image format/i.test(m)),
  };
});
assert.equal(secCheck.xss1, false, "CRIT-01: Quoted data: URI must never execute script");
assert.equal(secCheck.xss2, false, "CRIT-02: Mixed-case SVG FOREIGNOBJECT/ONLOAD must never execute script");
assert.equal(secCheck.badRasterBlocked, true, "CRIT-01: Invalid raster data URI must raise Export Block");
assert.equal(secCheck.badSvgBlocked, true, "CRIT-02: Disallowed SVG elements must raise Export Block");
assert.equal(secCheck.gifBlocked, true, "MAJ-07: GIF image format must raise Export Block");

// 9c. MAJ-01 (maxlength), MAJ-04 (inline blur overflow + long running-header H1), MAJ-05 (banner mono), MAJ-06 (polite live), MAJ-08 (ui-theme IDs), MAJ-09 (paste resilience)
const seqBeforeMaj = await readySeq();
await page.evaluate(() => {
  const st = window.__tpl.sampleState();
  st.fields["f-status"] = "Draft";
  st.fields["f-version"] = "v0.1.0";
  st.fields["f-history"] = "| Version | Date | Type | Summary of Changes | Approver |\n| :--- | :--- | :--- | :--- | :--- |\n| v0.1.0 | 2026-11-28 | Pre-Release | Draft | — |";
  st.fields["f-title"] = "Extraordinarily Long Corporate Standards Title That Overflows Running Footer Width Easily";
  st.options["o-section"] = true;
  st.fields["f-body"] = "# An Exceptionally Long Chapter Heading Title That Exceeds The Ninety-Two Millimeter Running Header Slot {#ui-theme}\n\n## Sub {#h-ui-theme}\n\nText.";
  window.__tpl.apply(st);
  const el = document.getElementById("f-title");
  el.dispatchEvent(new Event("input", { bubbles: true }));
  el.dispatchEvent(new Event("blur", { bubbles: true }));
});
await waitRenderAfter(seqBeforeMaj);
const majCheck = await page.evaluate(async () => {
  const msgs = window.__tpl.allIssues(false).map((i) => i.msg);
  const coverBver = document.querySelector("#stage .cover .banner code.bver");
  const hdrBver = document.querySelector("#stage .run-hdr-right .banner.hb code.bver");
  const allIds = [...document.querySelectorAll("[id]")].map((e) => e.id);
  const dupIds = allIds.filter((id, i) => allIds.indexOf(id) !== i);

  // Check MAJ-01 maxlength preservation + Export Block
  document.getElementById("f-title").value = "X".repeat(120);
  const lenMsgs = window.__tpl.allIssues(false).map((i) => i.msg);

  // Check MAJ-09 resilient paste
  const ta = document.getElementById("f-body");
  ta.value = "# Base\n\n";
  ta.selectionStart = ta.selectionEnd = ta.value.length;
  await window.__tpl.onPaste({
    target: ta,
    preventDefault() {},
    clipboardData: {
      files: [],
      getData: (t) => (t === "text/html" ? '<p>Preserved clipboard text</p><img src="data:image/png;base64,%%%BAD%%%" alt="bad">' : ""),
    },
  });

  return {
    inlineTitleOverflow: document.getElementById("e-title").textContent.includes("running footer"),
    secOverflowBlocked: msgs.some((m) => /overflows the running header/i.test(m)),
    coverBannerMono: !!(coverBver && /Mono/i.test(getComputedStyle(coverBver).fontFamily)),
    hdrBannerMono: !!(hdrBver && /Mono/i.test(getComputedStyle(hdrBver).fontFamily)),
    issuesDecoupled: !document.getElementById("issues").hasAttribute("aria-live") && document.getElementById("live-polite").getAttribute("aria-live") === "polite",
    uiThemeBlocked: msgs.some((m) => /#ui-theme/.test(m)) && msgs.some((m) => /#h-ui-theme/.test(m)),
    dupIds,
    maxLenBlocked: lenMsgs.some((m) => /exceeds its 90-character limit by 30 characters/i.test(m)),
    pastePreserved: ta.value.includes("Preserved clipboard text"),
  };
});
assert.equal(majCheck.inlineTitleOverflow, true, "MAJ-04: Overflow must render inline under #e-title on blur");
assert.equal(majCheck.secOverflowBlocked, true, "MAJ-04: Long H1 running header overflow must raise Export Block");
assert.equal(majCheck.coverBannerMono, true, "MAJ-05: Cover banner version must use monospace font");
assert.equal(majCheck.hdrBannerMono, true, "MAJ-05: Running-header banner version must use monospace font");
assert.equal(majCheck.issuesDecoupled, true, "MAJ-06: #issues must be decoupled from aria-live into #live-polite");
assert.equal(majCheck.uiThemeBlocked, true, "MAJ-08: {#ui-theme} and {#h-ui-theme} must be reserved");
assert.deepEqual(majCheck.dupIds, [], `MAJ-08: Duplicate DOM IDs found: ${majCheck.dupIds.join(", ")}`);
assert.equal(majCheck.maxLenBlocked, true, "MAJ-01: Exceeding maxlength must raise blocking Export Check");
assert.equal(majCheck.pastePreserved, true, "MAJ-09: Malformed pasted image must not discard valid pasted text");

// 9d. MIN-01: Two-tab autosave isolation
const page2 = await context.newPage();
await page2.goto(url, { waitUntil: "load" });
await page2.waitForFunction(() => Number(document.documentElement.dataset.ready || 0) >= 1, null, { timeout: 45000 });
const key1 = await page.evaluate(() => window.__tpl.STORE_KEY);
const key2 = await page2.evaluate(() => window.__tpl.STORE_KEY);
assert.notEqual(key1, key2, "MIN-01: Separate tabs must use distinct autosave keys");
await page.evaluate(() => localStorage.setItem(window.__tpl.STORE_KEY, JSON.stringify({ at: new Date().toISOString(), state: { fields: { "f-title": "Tab 1" } } })));
await page2.evaluate(() => {
  localStorage.setItem(window.__tpl.STORE_KEY, JSON.stringify({ at: new Date().toISOString(), state: { fields: { "f-title": "Tab 2" } } }));
  window.__tpl.saveFilledCopy();
});
const tab1Intact = await page.evaluate(() => !!localStorage.getItem(window.__tpl.STORE_KEY));
assert.equal(tab1Intact, true, "MIN-01: Saving Filled Copy in tab 2 must not wipe tab 1 autosave");
await page2.close();
console.log("PASS 9/10: Consolidated audit security, maxlength, blur overflow, banner mono, live region, paste, blockquote, and two-tab regressions verified");

// 10. Zero network requests and zero page errors across entire run
assert.deepEqual(networkRequests, [], `Unexpected external network requests: ${networkRequests.join(", ")}`);
assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join("; ")}`);
console.log("PASS 10/10: Zero external network requests and zero page errors");

await browser.close();
