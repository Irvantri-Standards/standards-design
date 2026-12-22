#!/usr/bin/env node
/**
 * Reproducible Chromium (Playwright) E2E + Contrast + Focus + Accessibility
 * verification for PUB-01 Brand and Design System Guide.
 *
 * Verifies:
 *   1. PUB-01 loads cleanly over local HTTP with zero page/console errors.
 *   2. Dark code toolbar (`.is-code-panel__bar`) renders on `#102F60` and styles
 *      `#download-json-btn` (`.is-btn--primary`) with `#66B2FF` fill, `#0B1120` text,
 *      and `#93C5FD` hover fill (B02 §5.5.1, §5.7.1, §5.7.3; WCAG 2.2 SC 1.4.11).
 *   3. Keyboard `:focus-visible` outlines on `#copy-css-btn` and `#download-json-btn`
 *      render `2px solid #66B2FF` with `2px` offset (5.87:1 on `#102F60`), unclipped
 *      within `.is-code-panel` (D04 §5.2.3–5.2.4; WCAG 2.2 SC 2.4.7, G195, C40).
 *   4. Light-surface primary buttons outside `.is-code-panel__bar` retain `#074C96`
 *      fill, `#FFFFFF` text, and `#074C96` focus rings (no regression).
 *   5. axe-core WCAG 2.2 AA accessibility audit (zero violations).
 *   6. `08_Tools/sync_pub01.py --check` reports zero token drift.
 *
 * Usage:
 *   node 08_Tools/e2e/verify_pub01.mjs
 */
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const PUB_DIR = path.join(REPO, "04_Publications");
const PUB_FILE = "PUB-01_Brand-and-Design-System-Guide.html";

const { chromium } = await import("playwright");

assert.ok(fs.existsSync(path.join(PUB_DIR, PUB_FILE)), `PUB-01 not found in ${PUB_DIR}`);

function findPython() {
  const candidates = process.env.PYTHON
    ? [[process.env.PYTHON, []]]
    : process.platform === "win32"
      ? [
          [path.join(REPO, ".venv/Scripts/python.exe"), []],
          ["py", ["-3"]],
          ["python", []],
          ["python3", []],
        ]
      : [
          [path.join(REPO, ".venv/bin/python3"), []],
          [path.join(REPO, ".venv/bin/python"), []],
          ["python3", []],
          ["python", []],
        ];
  for (const [cmd, prefix] of candidates) {
    if (path.isAbsolute(cmd) && !fs.existsSync(cmd)) continue;
    const probe = spawnSync(cmd, [...prefix, "--version"], { stdio: "ignore" });
    if (!probe.error && probe.status === 0) return [cmd, prefix];
  }
  throw new Error("No usable Python interpreter found (set PYTHON to override).");
}

function parseRgb(rgbStr) {
  const m = rgbStr.match(/^rgba?\(\s*(\d+),\s*(\d+),\s*(\d+)/);
  assert.ok(m, `Expected rgb() color, got: ${rgbStr}`);
  return [Number(m[1]), Number(m[2]), Number(m[3])];
}

function relativeLuminance([r, g, b]) {
  const linear = [r, g, b].map((c) => {
    const s = c / 255;
    return s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2];
}

function contrastRatio(c1, c2) {
  const l1 = relativeLuminance(parseRgb(c1));
  const l2 = relativeLuminance(parseRgb(c2));
  const [hi, lo] = l1 >= l2 ? [l1, l2] : [l2, l1];
  return (hi + 0.05) / (lo + 0.05);
}

const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".png": "image/png" };
const server = http.createServer((req, res) => {
  const clean = path.basename((req.url || "/").split("?")[0]);
  const full = path.join(PUB_DIR, clean);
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
const url = `${origin}/${PUB_FILE}`;

const launchOpts = { headless: true };
if (process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH) {
  launchOpts.executablePath = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH;
}
const browser = await chromium.launch(launchOpts);
try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await context.newPage();

  const pageErrors = [];
  const consoleErrors = [];
  await page.route("**/*", (route) => {
    const reqUrl = route.request().url();
    if (reqUrl.startsWith(origin) || reqUrl.startsWith("data:") || reqUrl.startsWith("blob:")) {
      route.continue();
    } else {
      // Fulfill external font requests locally with empty CSS so offline runs stay clean
      route.fulfill({ status: 200, contentType: "text/css", body: "" });
    }
  });
  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });

  await page.goto(url, { waitUntil: "load" });
  console.log("PASS 1/6: PUB-01 loaded cleanly");

  // 2. Dark code bar primary button colors & hover contrast
  await page.locator(".is-code-panel__bar").scrollIntoViewIfNeeded();
  const barAndBtn = await page.evaluate(() => {
    const bar = document.querySelector(".is-code-panel__bar");
    const btn = document.getElementById("download-json-btn");
    const barCs = getComputedStyle(bar);
    const btnCs = getComputedStyle(btn);
    return {
      barBg: barCs.backgroundColor,
      btnBg: btnCs.backgroundColor,
      btnColor: btnCs.color,
    };
  });
  assert.equal(barAndBtn.barBg, "rgb(16, 47, 96)", ".is-code-panel__bar background must be #102F60");
  assert.equal(barAndBtn.btnBg, "rgb(102, 178, 255)", "#download-json-btn default fill must be #66B2FF");
  assert.equal(barAndBtn.btnColor, "rgb(11, 17, 32)", "#download-json-btn text must be #0B1120");
  const defaultFillContrast = contrastRatio(barAndBtn.btnBg, barAndBtn.barBg);
  const defaultTextContrast = contrastRatio(barAndBtn.btnColor, barAndBtn.btnBg);
  assert.ok(defaultFillContrast >= 3.0, `Primary fill vs bar contrast must be >= 3.0:1, got ${defaultFillContrast.toFixed(2)}`);
  assert.ok(defaultTextContrast >= 4.5, `Primary text vs fill contrast must be >= 4.5:1, got ${defaultTextContrast.toFixed(2)}`);

  await page.hover("#download-json-btn");
  await page.evaluate(() => Promise.all(document.getAnimations().map((a) => a.finished.catch(() => null))));
  const hoverBtn = await page.evaluate(() => {
    const cs = getComputedStyle(document.getElementById("download-json-btn"));
    return { bg: cs.backgroundColor, color: cs.color };
  });
  assert.equal(hoverBtn.bg, "rgb(147, 197, 253)", "#download-json-btn hover fill must be #93C5FD");
  assert.equal(hoverBtn.color, "rgb(11, 17, 32)", "#download-json-btn hover text must remain #0B1120");
  const hoverFillContrast = contrastRatio(hoverBtn.bg, barAndBtn.barBg);
  const hoverTextContrast = contrastRatio(hoverBtn.color, hoverBtn.bg);
  assert.ok(hoverFillContrast >= 3.0, `Hover fill vs bar contrast must be >= 3.0:1, got ${hoverFillContrast.toFixed(2)}`);
  assert.ok(hoverTextContrast >= 4.5, `Hover text vs fill contrast must be >= 4.5:1, got ${hoverTextContrast.toFixed(2)}`);
  // Move pointer away so hover state doesn't interfere with subsequent checks
  await page.mouse.move(0, 0);
  await page.evaluate(() => Promise.all(document.getAnimations().map((a) => a.finished.catch(() => null))));
  console.log(
    `PASS 2/6: Dark code bar primary button contrast verified ` +
    `(fill ${defaultFillContrast.toFixed(2)}:1, text ${defaultTextContrast.toFixed(2)}:1, ` +
    `hover fill ${hoverFillContrast.toFixed(2)}:1, hover text ${hoverTextContrast.toFixed(2)}:1)`,
  );

  // 3. Dark code bar keyboard :focus-visible outlines on both toolbar buttons & pre
  await page.focus("#copy-css-btn");
  await page.keyboard.press("Tab"); // moves to #download-json-btn with :focus-visible
  const readFocus = () => page.evaluate(() => {
    const el = document.activeElement;
    const cs = getComputedStyle(el);
    const panelRect = document.querySelector(".is-code-panel").getBoundingClientRect();
    const elRect = el.getBoundingClientRect();
    return {
      id: el.id,
      matchesFocusVisible: el.matches(":focus-visible"),
      outlineStyle: cs.outlineStyle,
      outlineWidth: cs.outlineWidth,
      outlineColor: cs.outlineColor,
      outlineOffset: cs.outlineOffset,
      marginTop: elRect.top - panelRect.top,
      marginRight: panelRect.right - elRect.right,
      marginBottom: panelRect.bottom - elRect.bottom,
      marginLeft: elRect.left - panelRect.left,
    };
  });

  const downloadFocus = await readFocus();
  assert.equal(downloadFocus.id, "download-json-btn", "Tab from #copy-css-btn must focus #download-json-btn");
  assert.equal(downloadFocus.matchesFocusVisible, true, "#download-json-btn must match :focus-visible");
  assert.equal(downloadFocus.outlineStyle, "solid", "#download-json-btn focus outline must be solid");
  assert.equal(downloadFocus.outlineWidth, "2px", "#download-json-btn focus outline width must be 2px (D04 §5.2.4)");
  assert.equal(downloadFocus.outlineOffset, "2px", "#download-json-btn focus outline offset must be 2px (D04 §5.2.4)");
  assert.equal(downloadFocus.outlineColor, "rgb(102, 178, 255)", "#download-json-btn focus outline must be #66B2FF");
  assert.ok(
    downloadFocus.marginTop >= 4 && downloadFocus.marginRight >= 4 && downloadFocus.marginLeft >= 4,
    `#download-json-btn 4px focus footprint must not be clipped by .is-code-panel (margins: T=${downloadFocus.marginTop}, R=${downloadFocus.marginRight}, L=${downloadFocus.marginLeft})`,
  );

  await page.keyboard.press("Shift+Tab"); // moves back to #copy-css-btn with :focus-visible
  const copyFocus = await readFocus();
  assert.equal(copyFocus.id, "copy-css-btn", "Shift+Tab from #download-json-btn must focus #copy-css-btn");
  assert.equal(copyFocus.matchesFocusVisible, true, "#copy-css-btn must match :focus-visible");
  assert.equal(copyFocus.outlineStyle, "solid", "#copy-css-btn focus outline must be solid");
  assert.equal(copyFocus.outlineWidth, "2px", "#copy-css-btn focus outline width must be 2px (D04 §5.2.4)");
  assert.equal(copyFocus.outlineOffset, "2px", "#copy-css-btn focus outline offset must be 2px (D04 §5.2.4)");
  assert.equal(copyFocus.outlineColor, "rgb(102, 178, 255)", "#copy-css-btn focus outline must be #66B2FF");
  const focusContrast = contrastRatio(copyFocus.outlineColor, barAndBtn.barBg);
  assert.ok(focusContrast >= 3.0, `Focus ring vs bar contrast must be >= 3.0:1, got ${focusContrast.toFixed(2)}`);

  await page.keyboard.press("Tab"); // #download-json-btn
  await page.keyboard.press("Tab"); // #generated-css-block
  const preFocus = await readFocus();
  assert.equal(preFocus.id, "generated-css-block", "Tab from #download-json-btn must focus #generated-css-block");
  assert.equal(preFocus.outlineStyle, "solid", "#generated-css-block focus outline must remain solid");
  assert.equal(preFocus.outlineColor, "rgb(102, 178, 255)", "#generated-css-block focus outline must remain #66B2FF");
  console.log(`PASS 3/6: Dark code bar focus rings verified (2px solid #66B2FF, 2px offset, ${focusContrast.toFixed(2)}:1 contrast, unclipped)`);

  // 4. Light-surface primary button outside .is-code-panel__bar remains unchanged
  const lightPrimary = page.locator(".is-btn--primary.demo-action").first();
  await lightPrimary.scrollIntoViewIfNeeded();
  await lightPrimary.focus();
  await page.keyboard.press("Shift+Tab");
  await page.keyboard.press("Tab");
  const lightCheck = await page.evaluate(() => {
    const el = document.querySelector(".is-btn--primary.demo-action");
    const cs = getComputedStyle(el);
    return {
      isActive: document.activeElement === el,
      matchesFocusVisible: el.matches(":focus-visible"),
      bg: cs.backgroundColor,
      color: cs.color,
      outlineColor: cs.outlineColor,
      outlineStyle: cs.outlineStyle,
    };
  });
  assert.equal(lightCheck.isActive, true, "Light-surface primary button should be focused");
  assert.equal(lightCheck.bg, "rgb(7, 76, 150)", "Light-surface primary button must keep #074C96 fill");
  assert.equal(lightCheck.color, "rgb(255, 255, 255)", "Light-surface primary button must keep #FFFFFF text");
  assert.equal(lightCheck.outlineStyle, "solid", "Light-surface focus outline must be solid");
  assert.equal(lightCheck.outlineColor, "rgb(7, 76, 150)", "Light-surface focus outline must remain #074C96");
  console.log("PASS 4/6: Light-surface primary button and focus ring unchanged");

  // 5. axe-core WCAG 2.2 AA accessibility audit
  const axePath = require.resolve("axe-core/axe.min.js");
  await page.addScriptTag({ path: axePath });
  const axeResult = await page.evaluate(async () => {
    return await window.axe.run(document, {
      runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] },
    });
  });
  if (axeResult.violations.length > 0) {
    const summary = axeResult.violations
      .map((v) => `${v.id} (${v.impact}): ${v.help} [${v.nodes.length} node(s)] ${v.nodes.slice(0, 3).map((n) => n.target.join(" ") + " " + (n.any[0]?.message || "")).join(" / ")}`)
      .join("; ");
    assert.fail(`axe-core reported ${axeResult.violations.length} WCAG 2.2 AA violation(s): ${summary}`);
  }
  console.log(`PASS 5/6: axe-core WCAG 2.2 AA passed (${axeResult.passes.length} rules passed, 0 violations)`);

  // 6. sync_pub01.py --check and zero runtime errors
  const [pyCmd, pyArgs] = findPython();
  execFileSync(pyCmd, [...pyArgs, path.join(REPO, "08_Tools/sync_pub01.py"), "--check"], { cwd: REPO, stdio: "pipe" });
  assert.deepEqual(pageErrors, [], `Unexpected page errors: ${pageErrors.join("; ")}`);
  assert.deepEqual(consoleErrors, [], `Unexpected console errors: ${consoleErrors.join("; ")}`);
  console.log("PASS 6/6: sync_pub01.py --check passed, 0 page/console errors");
} catch (err) {
  console.log(`::error::${String(err.message || err).replace(/\n/g, " | ")}`);
  throw err;
} finally {
  await browser.close();
  server.close();
}
