// Browser check from a relocated checkout, with and without Playwright (G01 §5.12.4–5.12.5, H01 §5.10.6).
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const SCRIPT = path.join("08_Tools", "e2e", "verify_component_gallery.mjs");

function relocate(t) {
  const base = fs.mkdtempSync(path.join(os.tmpdir(), "standards design "));
  t.after(() => fs.rmSync(base, { recursive: true, force: true }));
  const checkout = path.join(base, "relocated checkout");
  for (const dir of ["02_Assets", "06_Dependencies", path.dirname(SCRIPT)]) {
    fs.cpSync(path.join(REPO, dir), path.join(checkout, dir), { recursive: true });
  }
  // Started outside the checkout: the script must find its files from its own location.
  return { checkout, run: () => spawnSync(process.execPath, [path.join(checkout, SCRIPT)], { cwd: base, encoding: "utf8" }) };
}

test("without Playwright the check stops, names the missing package and reports no pass", (t) => {
  const done = relocate(t).run();
  assert.notEqual(done.status, 0);
  assert.match(done.stderr, /Cannot find package 'playwright'/);
  assert.equal(done.stdout, "");
});

test("a relocated checkout passes, and a broken gallery fails", (t) => {
  const { checkout, run } = relocate(t);
  fs.symlinkSync(path.join(REPO, "node_modules"), path.join(checkout, "node_modules"), "dir");
  const good = run();
  assert.equal(good.status, 0, good.stderr);
  const css = path.join(checkout, "02_Assets", "AST-D03-01_Component-Kit.css");
  fs.writeFileSync(css, "");
  assert.notEqual(run().status, 0);
});
