#!/usr/bin/env node
/**
 * Reproducible Chromium (Playwright) E2E + Accessibility verification
 * for TPL-E04-02 Presentation Deck Master (E04 §5.2, §5.4.4; E01 §5.5).
 *
 * Verifies:
 *   1. Offline load from disk (zero external requests, zero page/console errors,
 *      1920 x 1080 px 16:9 canvas, 6 starter slides, clean preflight).
 *   2. E04 §5.2.6 minimum 24 px slide text across all slides & E04 §5.2.2 attribution
 *      (Parent-Endorsed Lockup >= 260 px on cover & closing, copyright line on closing).
 *   3. Slide CRUD (add Section divider -> 7 slides), dark theme toggle, and E04 §5.2.5
 *      non-approved Draft cover banner.
 *   4. E01 §5.5.5 live 1920 x 1080 canvas overflow detection & export blocking.
 *   5. E01 §5.5.6 Save filled copy round-trip restoration, Present Mode keyboard navigation,
 *      and clean 16:9 PDF export (window.print() + 7 print-deck slides).
 *   6. axe-core WCAG 2.2 AA audit in both Light and Dark themes (0 violations).
 *
 * Usage:
 *   node tools/e2e/verify_presentation_master.mjs [--export-pdf /tmp/tpl-e04-02.pdf]
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const MASTER = path.join(REPO, "Standards Design/03_Templates/TPL-E04-02_Presentation-Master.html");

let exportPdfPath = null;
for (let i = 2; i < process.argv.length; i++) {
  if (process.argv[i] === "--export-pdf" && process.argv[i + 1]) {
    exportPdfPath = process.argv[++i];
  }
}

const { chromium } = await import("playwright");
assert.ok(fs.existsSync(MASTER), `Presentation master not found: ${MASTER}`);

const browser = await chromium.launch({ headless: true });
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: true });
  const page = await context.newPage();

  const remoteRequests = [];
  const pageErrors = [];
  const consoleErrors = [];
  await page.route("**/*", (route) => {
    const u = route.request().url();
    if (u.startsWith("file:") || u.startsWith("data:") || u.startsWith("blob:")) {
      return route.continue();
    }
    remoteRequests.push(u);
    return route.abort();
  });
  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  await page.addInitScript(() => {
    window.__printCalls = 0;
    window.print = () => {
      window.__printCalls += 1;
    };
  });

  await page.goto(pathToFileURL(MASTER).href, { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);

  // 1. Offline load, 6 slides, 1920 x 1080 canvas, clean preflight
  const init = await page.evaluate(() => {
    const slide = document.querySelector("#stage-scaler .slide");
    const cs = getComputedStyle(slide);
    return {
      slideCount: document.querySelectorAll("#slide-list .slide-item").length,
      width: cs.width,
      height: cs.height,
      pill: document.querySelector("#dock-pill").textContent.trim(),
      coverLockupW: document.querySelector("#stage-scaler .slide-lockup svg")?.getBoundingClientRect().width || 0,
    };
  });
  assert.equal(init.slideCount, 6, `Expected 6 starter slides, got ${init.slideCount}`);
  assert.equal(init.width, "1920px", "Slide canvas width must be 1920px (E04 §5.2.1)");
  assert.equal(init.height, "1080px", "Slide canvas height must be 1080px (E04 §5.2.1)");
  assert.equal(init.pill, "Ready to export", `Starter deck must pass preflight, got: ${init.pill}`);
  assert.deepEqual(remoteRequests, [], `Zero remote requests allowed (E01 §5.5.8): ${remoteRequests.join(", ")}`);
  console.log("PASS 1/6: Offline load, 1920 × 1080 px canvas, 6 starter slides, and clean preflight verified");

  // 2. E04 §5.2.6 minimum 24 px slide text across all slides & E04 §5.2.2 attribution
  const typographyCheck = await page.evaluate(() => {
    const host = document.querySelector("#measure-host");
    const slides = Array.from(host.querySelectorAll(".slide"));
    let minPx = Infinity;
    for (const s of slides) {
      for (const el of s.querySelectorAll("h2, h3, p, li, th, td, span")) {
        if (!el.textContent.trim()) continue;
        const px = parseFloat(getComputedStyle(el).fontSize);
        if (px < minPx) minPx = px;
      }
    }
    const coverLockup = slides[0]?.querySelector(".slide-lockup");
    const closingSlide = slides[slides.length - 1];
    const closingLockup = closingSlide?.querySelector(".slide-lockup");
    const closingLegal = closingSlide?.querySelector(".closing-legal")?.textContent || "";
    return {
      count: slides.length,
      minPx,
      coverLockupCssW: coverLockup ? parseFloat(getComputedStyle(coverLockup).width) : 0,
      closingLockupCssW: closingLockup ? parseFloat(getComputedStyle(closingLockup).width) : 0,
      hasCopyright: /© 2026 Irvantri Standards Pte\. Ltd\. All rights reserved\./.test(closingLegal),
    };
  });
  assert.ok(typographyCheck.minPx >= 24, `Slide text found below 24 px (${typographyCheck.minPx}px, E04 §5.2.6)`);
  assert.ok(typographyCheck.coverLockupCssW >= 260, `Cover lockup width ${typographyCheck.coverLockupCssW}px < 260px minimum (B01 §5.2.1)`);
  assert.ok(typographyCheck.closingLockupCssW >= 260, `Closing lockup width ${typographyCheck.closingLockupCssW}px < 260px minimum (B01 §5.2.1)`);
  assert.equal(typographyCheck.hasCopyright, true, "Closing slide must carry mandatory A03 §5.6.1 copyright notice (E04 §5.2.2)");
  console.log(`PASS 2/6: Minimum slide text ${typographyCheck.minPx} px (>= 24 px) and cover/closing attribution verified`);

  // 3. Slide CRUD, dark theme toggle, and E04 §5.2.5 non-approved Draft banner
  await page.selectOption("#new-slide-layout", "section");
  await page.click("#btn-add-slide");
  assert.equal(await page.locator("#slide-list .slide-item").count(), 7, "Adding section slide must yield 7 slides");

  await page.click("#btn-theme");
  const darkState = await page.evaluate(() => ({
    theme: document.documentElement.dataset.theme,
    pressed: document.querySelector("#btn-theme").getAttribute("aria-pressed"),
  }));
  assert.equal(darkState.theme, "dark", "Dark theme toggle must set data-theme=dark");
  assert.equal(darkState.pressed, "true", "Dark theme toggle must set aria-pressed=true");

  // Switch to Deck Details -> Draft + v0.1.0 -> verify Cover banner
  await page.click('[data-select="0"]');
  await page.selectOption("#m-status", "Draft");
  await page.fill("#m-version", "v0.1.0");
  const draftBanner = await page.locator("#stage-scaler .slide-cover-banner").textContent();
  assert.ok(draftBanner && draftBanner.includes("Draft · v0.1.0"), `Non-approved cover must show Draft banner (E04 §5.2.5), got: ${draftBanner}`);
  await page.selectOption("#m-status", "Approved");
  await page.fill("#m-version", "v1.0.0");
  await page.fill("#m-title", "Quarterly Architecture Review");
  console.log("PASS 3/6: Slide CRUD (7 slides), dark theme toggle, and non-approved cover banner verified");

  // 4. E01 §5.5.5 Live 1920 x 1080 canvas overflow detection & export blocking
  await page.click("#tab-slides");
  await page.click('[data-select="1"]');
  const originalBullets = await page.inputValue("#s-bullets");
  const overflowBullets = Array.from({ length: 18 }, (_, i) => `Overflow check item ${i + 1} exceeding vertical slide height`).join("\n");
  await page.fill("#s-bullets", overflowBullets);
  const beforeBlockedPrint = await page.evaluate(() => window.__printCalls);
  await page.click("#btn-export");
  const blockState = await page.evaluate(() => ({
    dlgOpen: document.querySelector("#block-dlg").open,
    blockText: document.querySelector("#block-list").textContent,
    printCalls: window.__printCalls,
  }));
  assert.equal(blockState.dlgOpen, true, "Export must open #block-dlg when a slide overflows 1920 x 1080 (E01 §5.5.5)");
  assert.ok(blockState.blockText.includes("overflows the 1920 × 1080 px canvas"), `Block dialog must name slide overflow: ${blockState.blockText}`);
  assert.equal(blockState.printCalls, beforeBlockedPrint, "Overflow must block window.print()");
  await page.click("#block-close");
  await page.fill("#s-bullets", originalBullets);
  assert.equal(await page.locator("#dock-pill").textContent(), "Ready to export", "Restoring bullets must clear overflow");
  console.log("PASS 4/6: Live 1920 × 1080 overflow detection and export blocking verified");

  // 5. Filled Copy save & reload round-trip + Present Mode + clean 16:9 PDF export
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.click("#btn-save"),
  ]);
  const savedPath = await download.path();
  assert.ok(savedPath && fs.existsSync(savedPath), "Save filled copy must produce a downloadable HTML file");
  const savedHtml = `${savedPath}.html`;
  fs.copyFileSync(savedPath, savedHtml);

  // Reload Filled Copy in a fresh page to verify E01 §5.5.6 full restoration
  const page2 = await context.newPage();
  await page2.goto(pathToFileURL(savedHtml).href, { waitUntil: "load" });
  const restored = await page2.evaluate(() => ({
    slideCount: document.querySelectorAll("#slide-list .slide-item").length,
    title: document.querySelector("#m-title").value,
    theme: document.documentElement.dataset.theme,
  }));
  assert.equal(restored.slideCount, 7, `Filled Copy must restore 7 slides, got ${restored.slideCount}`);
  assert.equal(restored.title, "Quarterly Architecture Review", "Filled Copy must restore edited Deck Title");
  assert.equal(restored.theme, "dark", "Filled Copy must restore selected theme");
  await page2.close();
  fs.unlinkSync(savedHtml);

  // Present mode keyboard navigation
  await page.click("#btn-present");
  assert.equal(await page.locator("#present-overlay").isVisible(), true, "Present mode overlay must open");
  await page.keyboard.press("ArrowRight");
  await page.keyboard.press("Escape");
  assert.equal(await page.locator("#present-overlay").isVisible(), false, "Escape must exit Present mode");

  // Clean 16:9 PDF export
  const beforeCleanPrint = await page.evaluate(() => window.__printCalls);
  await page.click("#btn-export");
  const cleanExport = await page.evaluate(() => ({
    calls: window.__printCalls,
    printSlides: document.querySelectorAll("#print-deck .slide").length,
  }));
  assert.equal(cleanExport.calls, beforeCleanPrint + 1, "Clean deck export must invoke window.print()");
  assert.equal(cleanExport.printSlides, 7, "Print deck must render all 7 slides");

  if (exportPdfPath) {
    await page.pdf({ path: exportPdfPath, preferCSSPageSize: true, printBackground: true });
    assert.ok(fs.existsSync(exportPdfPath) && fs.statSync(exportPdfPath).size > 10_000, "Exported 16:9 PDF must be non-empty");
  }
  console.log("PASS 5/6: Filled Copy round-trip, Present mode keyboard nav, and 16:9 PDF export verified");

  // 6. axe-core WCAG 2.2 AA in both Dark and Light themes
  const axePath = require.resolve("axe-core/axe.min.js");
  await page.addScriptTag({ path: axePath });
  const runAxe = async (label) => {
    const res = await page.evaluate(async () => {
      return await window.axe.run(document, {
        runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] },
      });
    });
    if (res.violations.length > 0) {
      const summary = res.violations.map((v) => `${v.id} (${v.impact}): ${v.help} [${v.nodes.length} node(s)]`).join("; ");
      assert.fail(`[${label}] axe-core reported ${res.violations.length} WCAG 2.2 AA violation(s): ${summary}`);
    }
    return res.passes.length;
  };
  const darkPasses = await runAxe("dark");
  await page.click("#btn-theme"); // back to light
  const lightPasses = await runAxe("light");

  assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join("; ")}`);
  assert.deepEqual(consoleErrors, [], `Unexpected console errors: ${consoleErrors.join("; ")}`);
  console.log(`PASS 6/6: axe-core WCAG 2.2 AA passed in Dark (${darkPasses} rules) and Light (${lightPasses} rules) themes (0 violations, 0 errors)`);
} catch (err) {
  console.log(`::error::${String(err.message || err).replace(/\n/g, " | ")}`);
  throw err;
} finally {
  await browser.close();
}
