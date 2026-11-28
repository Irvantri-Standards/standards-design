#!/usr/bin/env node
/**
 * Reproducible Chromium (Playwright) E2E verification for TPL-E01-03 Formal Document Cover Template.
 *
 * Verifies:
 *   1. Offline local render (blocking external font CDN): zero page errors, local Noto fonts & tokens loaded.
 *   2. Status switching (`Approved` -> `Draft` -> `In Review` -> `Deprecated`): updates `#banner`
 *      and toggles `#supBox` (Superseded By) visibility (`E02 §5.2`–`§5.3`).
 *   3. Review watermark & active waiver toggles show `#wm` and `#waiverBox`.
 *   4. Live preflight validates required cover fields; clean Approved cover triggers `Export A4 PDF` (`window.print()`).
 *   5. `Export press PDF` triggers `window.print()` with press-layout class applied cleanly.
 *
 * Usage:
 *   node tools/e2e/verify_cover_template.mjs
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const LIB_DIR = path.join(REPO, "Standards Design");
const COVER_REL = "03_Templates/TPL-E01-03_Formal-Cover-Digital.html";

const { chromium } = await import("playwright");

assert.ok(fs.existsSync(path.join(LIB_DIR, COVER_REL)), `Cover template not found: ${COVER_REL}`);

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml",
  ".ttf": "font/ttf",
  ".png": "image/png",
};
const server = http.createServer((req, res) => {
  const reqPath = decodeURIComponent((req.url || "/").split("?")[0]).replace(/^\/+/, "");
  const full = path.resolve(LIB_DIR, reqPath);
  if (!full.startsWith(LIB_DIR) || !fs.existsSync(full) || !fs.statSync(full).isFile()) {
    res.writeHead(404);
    res.end("Not found");
    return;
  }
  res.writeHead(200, { "Content-Type": MIME[path.extname(full)] || "application/octet-stream" });
  fs.createReadStream(full).pipe(res);
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const { port } = server.address();
const origin = `http://127.0.0.1:${port}`;
const url = `${origin}/${COVER_REL}`;

const browser = await chromium.launch({ headless: true });
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();

  const pageErrors = [];
  page.on("pageerror", (err) => pageErrors.push(err.message));

  // Block external Google Fonts CDN so local 06_Dependencies/Fonts/ offline path is exercised
  await page.route("**/*", (route) => {
    const u = route.request().url();
    if (u.startsWith(origin) || u.startsWith("data:") || u.startsWith("blob:")) {
      return route.continue();
    }
    return route.abort();
  });

  await page.addInitScript(() => {
    window.__printCalls = 0;
    window.__pressDuringLastPrint = false;
    window.print = () => {
      window.__printCalls += 1;
      window.__pressDuringLastPrint = document.documentElement.classList.contains("press");
      window.dispatchEvent(new Event("afterprint"));
    };
  });

  await page.goto(url, { waitUntil: "load" });

  // 1. Initial load & token parity (--is-space-9 present, zero page errors)
  const init = await page.evaluate(() => {
    const cs = getComputedStyle(document.documentElement);
    return {
      status: document.querySelector("#f-status").value,
      space9: cs.getPropertyValue("--is-space-9").trim(),
      brandPrimary: cs.getPropertyValue("--is-color-brand-primary").trim().toUpperCase(),
      sheetPresent: Boolean(document.querySelector("#sheet")),
    };
  });
  assert.equal(init.sheetPresent, true, "A4 cover sheet must render");
  assert.equal(init.space9, "36px", "--is-space-9 token must resolve to 36px");
  assert.equal(init.brandPrimary, "#074C96", "Brand Blue token must resolve to #074C96");
  console.log(`PASS 1/5: Cover template loaded offline (status=${init.status}, --is-space-9=${init.space9})`);

  // 2. Status switching updates E02 banner & Superseded By box
  await page.selectOption("#f-status", "Draft");
  const draftBanner = await page.locator("#banner").textContent();
  assert.ok(draftBanner && draftBanner.trim().length > 0, "Draft status must show E02 non-approved banner");

  await page.selectOption("#f-status", "Deprecated");
  const depState = await page.evaluate(() => ({
    banner: document.querySelector("#banner").textContent.trim(),
    supVisible: getComputedStyle(document.querySelector("#supBox")).display !== "none",
  }));
  assert.ok(depState.banner.length > 0, "Deprecated status must show banner");
  assert.equal(depState.supVisible, true, "Deprecated status must reveal Superseded By field");

  await page.selectOption("#f-status", "Approved");
  console.log("PASS 2/5: Status switching, E02 banners, and Superseded By toggle verified");

  // 3. Review watermark & active waiver toggles
  await page.selectOption("#f-status", "In Review");
  await page.check("#watermark");
  const wmText = await page.evaluate(() => document.querySelector("#wm span").textContent.trim());
  assert.ok(wmText.length > 0, "Watermark toggle on In Review must display watermark text");
  await page.uncheck("#watermark");

  await page.check("#waiver");
  const waiverVisible = await page.evaluate(() => getComputedStyle(document.querySelector("#waiverBox")).display !== "none");
  assert.equal(waiverVisible, true, "Active waiver toggle must reveal waiver fields");
  await page.uncheck("#waiver");
  console.log("PASS 3/5: Watermark and waiver toggles verified");

  // 4. Clean Approved cover passes preflight and triggers Export A4 PDF (window.print)
  await page.selectOption("#f-status", "Approved");
  const fieldValues = {
    "#f-category": "Policy",
    "#f-title": "Architecture Governance Guide",
    "#f-subtitle": "Formal operational specifications for internal platforms",
    "#f-identifier": "ARC-001",
    "#f-version": "v1.0.0",
    "#f-issueDate": "2026-11-28",
    "#f-year": "2026",
    "#f-owner": "Hary Irfantri",
    "#f-approver": "Hary Irfantri",
  };
  for (const [sel, val] of Object.entries(fieldValues)) {
    await page.fill(sel, val);
  }
  const beforePrint = await page.evaluate(() => window.__printCalls);
  await page.click("#export");
  const digitalPrint = await page.evaluate(() => ({
    calls: window.__printCalls,
    pressDuring: window.__pressDuringLastPrint,
    dlgOpen: document.querySelector("#exportDlg").open,
  }));
  assert.equal(digitalPrint.dlgOpen, false, "Clean Approved cover must pass preflight without opening #exportDlg");
  assert.equal(digitalPrint.calls, beforePrint + 1, "Export A4 PDF must invoke window.print()");
  assert.equal(digitalPrint.pressDuring, false, "Digital A4 export must not enable press bleed mode");
  console.log("PASS 4/5: Digital A4 PDF preflight and export trigger verified");

  // 5. Press export trigger & zero page errors
  const beforePress = await page.evaluate(() => window.__printCalls);
  await page.click("#pressExport");
  const pressPrint = await page.evaluate(() => ({
    calls: window.__printCalls,
    pressDuring: window.__pressDuringLastPrint,
    pressCleaned: !document.documentElement.classList.contains("press"),
    dlgOpen: document.querySelector("#exportDlg").open,
  }));
  assert.equal(pressPrint.dlgOpen, false, "Clean Approved cover must pass press preflight without opening #exportDlg");
  assert.equal(pressPrint.calls, beforePress + 1, "Export press PDF must invoke window.print()");
  assert.equal(pressPrint.pressDuring, true, "Export press PDF must enable press-bleed class during print");
  assert.equal(pressPrint.pressCleaned, true, "Export press PDF must clean up press-bleed class on afterprint");
  assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join("; ")}`);
  console.log("PASS 5/5: Press PDF export trigger, bleed lifecycle, and zero page errors verified");
} catch (err) {
  console.log(`::error::${String(err.message || err).replace(/\n/g, " | ")}`);
  throw err;
} finally {
  await browser.close();
  server.close();
}
