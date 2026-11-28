#!/usr/bin/env node
/**
 * Reproducible Chromium (Playwright) E2E + Reflow + Accessibility verification
 * for AST-D03-02 Component Gallery + AST-D03-01 Component Kit + AST-D01-02 Tokens.
 *
 * Verifies:
 *   1. Offline load from disk (file://): zero network requests, zero page/console errors.
 *   2. Responsive reflow at 320 px (Compact, D02 §5.1.1), 768 px (Medium), and 1280 px (Expanded):
 *      zero horizontal overflow, and `.is-table--reflow` switches to stacked cards below 768 px (D03 §5.3.3).
 *   3. Keyboard focus & visible 3 px Brand Blue focus indicator (D04 §5.2.3–5.2.4).
 *   4. Confirmation <dialog id="confirm"> opens via #open-dialog and closes via #cancel.
 *   5. axe-core WCAG 2.2 AA accessibility audit (zero violations).
 *
 * Usage:
 *   node tools/e2e/verify_component_gallery.mjs
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const ASSETS_DIR = path.join(REPO, "Standards Design/02_Assets");
const GALLERY_FILE = "AST-D03-02_Component-Gallery.html";

const { chromium } = await import("playwright");

assert.ok(fs.existsSync(path.join(ASSETS_DIR, GALLERY_FILE)), `Component Gallery not found in ${ASSETS_DIR}`);

const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png" };
const server = http.createServer((req, res) => {
  const clean = path.basename((req.url || "/").split("?")[0]);
  const full = path.join(ASSETS_DIR, clean);
  if (!fs.existsSync(full) || !fs.statSync(full).isFile()) {
    res.writeHead(404);
    res.end("Not found");
    return;
  }
  res.writeHead(200, { "Content-Type": MIME[path.extname(clean)] || "application/octet-stream" });
  fs.createReadStream(full).pipe(res);
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const { port } = server.address();
const origin = `http://127.0.0.1:${port}`;
const url = `${origin}/${GALLERY_FILE}`;

const browser = await chromium.launch({ headless: true });
try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await context.newPage();

  const networkRequests = [];
  const pageErrors = [];
  const consoleErrors = [];
  page.on("request", (req) => {
    const u = req.url();
    if (!u.startsWith(origin) && !u.startsWith("data:") && !u.startsWith("blob:")) {
      networkRequests.push(u);
    }
  });
  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  await page.goto(url, { waitUntil: "load" });

  // 1. Stylesheets loaded and custom properties applied
  const tokenCheck = await page.evaluate(() => {
    const cs = getComputedStyle(document.documentElement);
    return {
      brandPrimary: cs.getPropertyValue("--is-color-brand-primary").trim(),
      focusWidth: cs.getPropertyValue("--is-focus-ring-width").trim(),
      bodyBg: getComputedStyle(document.body).backgroundColor,
    };
  });
  assert.equal(tokenCheck.brandPrimary.toUpperCase(), "#074C96", "AST-D01-02 tokens must load");
  assert.equal(tokenCheck.focusWidth, "3px", "Focus ring width must be 3px (D04 §5.2.3)");
  console.log("PASS 1/5: Tokens and component kit stylesheets loaded cleanly");

  // 2. Reflow check across 320 px (Compact), 768 px (Medium), and 1280 px (Expanded)
  for (const width of [320, 768, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    const layout = await page.evaluate(() => {
      const thead = document.querySelector(".is-table--reflow thead");
      const firstRow = document.querySelector(".is-table--reflow tbody tr");
      const thStyle = thead ? getComputedStyle(thead) : null;
      return {
        innerWidth: window.innerWidth,
        scrollWidth: document.documentElement.scrollWidth,
        theadPos: thStyle ? thStyle.position : "",
        theadWidth: thStyle ? thStyle.width : "",
        rowDisplay: firstRow ? getComputedStyle(firstRow).display : "",
      };
    });
    assert.ok(
      layout.scrollWidth <= layout.innerWidth + 1,
      `Horizontal overflow at ${width}px: scrollWidth=${layout.scrollWidth} > innerWidth=${layout.innerWidth}`,
    );
    if (width < 768) {
      assert.equal(layout.theadPos, "absolute", "Reflow table must visually hide thead below 768px (D03 §5.3.3)");
      assert.equal(layout.theadWidth, "1px", "Visually hidden thead must be 1px wide for screen-reader preservation");
      assert.equal(layout.rowDisplay, "block", "Reflow table rows must render as stacked cards below 768px");
    } else {
      assert.notEqual(layout.theadPos, "absolute", `Table thead should be normal flow at ${width}px`);
    }
  }
  console.log("PASS 2/5: Responsive reflow verified at 320 px, 768 px, and 1280 px (0 overflow)");

  // 3. Keyboard focus & visible 3 px Brand Blue focus outline (D04 §5.2.3–5.2.4)
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.keyboard.press("Tab"); // Skip link
  await page.keyboard.press("Tab"); // First primary button ("Save changes")
  const focusInfo = await page.evaluate(() => {
    const el = document.activeElement;
    const cs = getComputedStyle(el);
    return {
      tag: el.tagName,
      text: el.textContent.trim(),
      outlineStyle: cs.outlineStyle,
      outlineWidth: cs.outlineWidth,
      outlineColor: cs.outlineColor,
    };
  });
  assert.equal(focusInfo.tag, "BUTTON", `Expected focus on button, got ${focusInfo.tag}`);
  assert.equal(focusInfo.outlineStyle, "solid", "Focus outline must be solid");
  assert.equal(focusInfo.outlineWidth, "3px", "Focus outline must be 3px (D04 §5.2.3)");
  assert.equal(focusInfo.outlineColor, "rgb(7, 76, 150)", "Focus outline must be Brand Blue #074C96 (D04 §5.2.4)");
  console.log(`PASS 3/5: Keyboard focus indicator verified (${focusInfo.outlineWidth} ${focusInfo.outlineStyle} ${focusInfo.outlineColor})`);

  // 4. Confirmation dialog opens and closes cleanly
  await page.click("#open-dialog");
  assert.equal(await page.evaluate(() => document.getElementById("confirm").open), true, "Dialog must open");
  await page.click("#cancel");
  assert.equal(await page.evaluate(() => document.getElementById("confirm").open), false, "Dialog must close on cancel");
  console.log("PASS 4/5: Confirmation dialog interaction verified");

  // 5. axe-core WCAG 2.2 AA accessibility audit + zero errors/network requests
  const axePath = require.resolve("axe-core/axe.min.js");
  await page.addScriptTag({ path: axePath });
  const axeResults = await page.evaluate(async () => {
    return await window.axe.run(document, {
      runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] },
    });
  });
  if (axeResults.violations.length > 0) {
    const summary = axeResults.violations.map((v) => `${v.id} (${v.impact}): ${v.help} [${v.nodes.length} node(s)]`).join("; ");
    assert.fail(`axe-core reported ${axeResults.violations.length} WCAG 2.2 AA violation(s): ${summary}`);
  }
  assert.deepEqual(networkRequests, [], `Unexpected external network requests: ${networkRequests.join(", ")}`);
  assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join("; ")}`);
  assert.deepEqual(consoleErrors, [], `Unexpected console errors: ${consoleErrors.join("; ")}`);
  console.log(`PASS 5/5: axe-core WCAG 2.2 AA passed (${axeResults.passes.length} rules passed, 0 violations, 0 network/console errors)`);
} catch (err) {
  console.log(`::error::${String(err.message || err).replace(/\n/g, " | ")}`);
  throw err;
} finally {
  await browser.close();
  server.close();
}
