#!/usr/bin/env node
/**
 * Unit tests for 08_Tools/pdf-finish/pdf-finish.js (E05 §5.9.2).
 *
 * Exercises:
 *   1. Real Chromium fixture (08_Tools/fixtures/document_press-layout.pdf)
 *   2. Classic ASCII xref PDF with hierarchical H1–H3 + Appendix outlines and non-ASCII UTF-16BE title/author
 *   3. PDF 1.5+ /XRef stream with /FlateDecode + PNG Up predictor + /ObjStm compressed catalog
 *   4. Re-finishing an already incrementally updated PDF (chained /Prev)
 *   5. Rejection of encrypted PDFs, non-PDF files, and page-count mismatches
 */
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, "../..");
const require = createRequire(import.meta.url);
const { finishPdf, encodePdfString } = require(path.join(REPO, "08_Tools/pdf-finish/pdf-finish.js"));

function buildClassicPdf(pageCount, { extraCatalog = "", encrypted = false } = {}) {
  const parts = ["%PDF-1.4\n"];
  const offsets = new Map();
  let pos = parts[0].length;
  const addObj = (num, body) => {
    offsets.set(num, pos);
    const s = `${num} 0 obj\n${body}\nendobj\n`;
    parts.push(s);
    pos += s.length;
  };
  const pageNums = [];
  for (let i = 0; i < pageCount; i++) pageNums.push(3 + i);
  addObj(1, `<< /Type /Catalog /Pages 2 0 R ${extraCatalog}>>`);
  addObj(2, `<< /Type /Pages /Kids [${pageNums.map((n) => `${n} 0 R`).join(" ")}] /Count ${pageCount} >>`);
  for (const n of pageNums) {
    addObj(n, "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>");
  }
  const infoNum = 3 + pageCount;
  addObj(infoNum, "<< /Producer (TestBrowser) /Title (Browser Tab Title) >>");
  const size = infoNum + 1;
  const xrefPos = pos;
  let xref = `xref\n0 ${size}\n0000000000 65535 f \n`;
  for (let i = 1; i < size; i++) {
    xref += `${String(offsets.get(i)).padStart(10, "0")} 00000 n \n`;
  }
  const encEntry = encrypted ? " /Encrypt 99 0 R" : "";
  xref += `trailer\n<< /Size ${size} /Root 1 0 R /Info ${infoNum} 0 R${encEntry} >>\nstartxref\n${xrefPos}\n%%EOF\n`;
  parts.push(xref);
  return Buffer.from(parts.join(""), "latin1");
}

function buildXrefStreamPdf() {
  // PDF 1.5 with /ObjStm (obj 4 holding Catalog=1 and Pages=2) and compressed /XRef stream (obj 5) with PNG Up predictor
  const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
  let pos = chunks[0].length;
  const offsets = new Map();
  const push = (buf) => { chunks.push(buf); pos += buf.length; };

  // Obj 3: Page 1 (uncompressed)
  offsets.set(3, pos);
  push(Buffer.from("3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>\nendobj\n", "latin1"));

  // Obj 4: /ObjStm containing obj 1 (Catalog) and obj 2 (Pages)
  const obj1 = "<< /Type /Catalog /Pages 2 0 R >>";
  const obj2 = "<< /Type /Pages /Kids [3 0 R] /Count 1 >>";
  const header = `1 0 2 ${obj1.length + 1} `;
  const stmRaw = Buffer.from(header + obj1 + "\n" + obj2, "latin1");
  const stmDef = zlib.deflateSync(stmRaw);
  offsets.set(4, pos);
  push(Buffer.from(`4 0 obj\n<< /Type /ObjStm /N 2 /First ${header.length} /Filter /FlateDecode /Length ${stmDef.length} >>\nstream\n`, "latin1"));
  push(stmDef);
  push(Buffer.from("\nendstream\nendobj\n", "latin1"));

  // Obj 5: /XRef stream with W=[1,4,1], 6 entries (0..5), PNG Up predictor (Predictor=12, Columns=6)
  const xrefPos = pos;
  offsets.set(5, xrefPos);
  const rawRows = [
    [0, 0, 255],        // 0: free
    [2, 4, 0],          // 1: in ObjStm 4, index 0
    [2, 4, 1],          // 2: in ObjStm 4, index 1
    [1, offsets.get(3), 0], // 3: Page
    [1, offsets.get(4), 0], // 4: ObjStm
    [1, xrefPos, 0],        // 5: XRef stream itself
  ];
  const flat = Buffer.alloc(rawRows.length * 6);
  for (let i = 0; i < rawRows.length; i++) {
    const [t, f2, f3] = rawRows[i];
    flat[i * 6] = t;
    flat.writeUInt32BE(f2, i * 6 + 1);
    flat[i * 6 + 5] = f3;
  }
  // Apply PNG Up filter (filter byte 2 per row)
  const pred = Buffer.alloc(rawRows.length * 7);
  for (let r = 0; r < rawRows.length; r++) {
    pred[r * 7] = 2;
    for (let c = 0; c < 6; c++) {
      const cur = flat[r * 6 + c];
      const up = r > 0 ? flat[(r - 1) * 6 + c] : 0;
      pred[r * 7 + 1 + c] = (cur - up) & 0xff;
    }
  }
  const xrefDef = zlib.deflateSync(pred);
  push(Buffer.from(
    `5 0 obj\n<< /Type /XRef /Size 6 /W [1 4 1] /Root 1 0 R /Filter /FlateDecode `
    + `/DecodeParms << /Predictor 12 /Columns 6 >> /Length ${xrefDef.length} >>\nstream\n`,
    "latin1"
  ));
  push(xrefDef);
  push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));
  return Buffer.concat(chunks);
}

// Test 1: encodePdfString ASCII vs UTF-16BE
assert.equal(encodePdfString("Hello (World)"), "(Hello \\(World\\))");
assert.equal(encodePdfString("Appendix A — Guide"), "<FEFF0041007000700065006E0064006900780020004100202014002000470075006900640065>");
console.log("PASS 1/6: PDF string encoding (ASCII + UTF-16BE)");

// Test 2: Classic PDF with nested H1/H2/H3/Appendix outline + Unicode title/author
{
  const pdf = buildClassicPdf(5, { extraCatalog: "/MarkInfo << /Marked true >> " });
  const outline = [
    { level: 1, title: "1 Purpose", pageIndex: 1 },
    { level: 2, title: "1.1 Scope", pageIndex: 1 },
    { level: 3, title: "1.1.1 Detail", pageIndex: 2 },
    { level: 1, title: "Appendix A — Reference", pageIndex: 3 },
    { level: 1, title: "Revision History", pageIndex: 4 },
  ];
  const res = await finishPdf(pdf, {
    title: "Supplier Onboarding — Procedure",
    author: "Hary Irfantri",
    outline,
    expectedPages: 5,
  });
  assert.equal(res.pages, 5);
  assert.equal(res.bookmarks, 5);
  const tail = Buffer.from(res.bytes.subarray(pdf.length)).toString("latin1");
  assert.ok(tail.includes("/Lang (en-US)"), "Catalog must set /Lang (en-US)");
  assert.ok(tail.includes("/ViewerPreferences << /DisplayDocTitle true >>"), "Catalog must set DisplayDocTitle");
  assert.ok(tail.includes("/MarkInfo << /Marked true >>"), "Existing Catalog entries must be preserved");
  assert.ok(tail.includes("/Producer (TestBrowser)"), "Existing /Info entries must be preserved");
  assert.ok(tail.includes("/Author (Hary Irfantri)"), "/Info must set /Author");
  assert.ok(tail.includes("/Title <FEFF"), "Non-ASCII title must encode as UTF-16BE");
  assert.ok(tail.includes("/Type /Outlines /First"), "Outline root must be written");
  assert.ok(tail.includes("/Count 5"), "Outline root count must equal total bookmarks");
  assert.ok(tail.includes("/Prev "), "Incremental trailer must include /Prev");

  // Re-finish the incrementally updated PDF (chained /Prev)
  const res2 = await finishPdf(res.bytes, {
    title: "Updated Title",
    author: "Hary Irfantri",
    outline: [{ level: 1, title: "1 Only Chapter", pageIndex: 1 }],
    expectedPages: 5,
  });
  assert.equal(res2.pages, 5);
  assert.equal(res2.bookmarks, 1);
  console.log("PASS 2/6: Classic xref incremental update, nested outlines, and chained /Prev");
}

// Test 3: Real Chromium PDF fixture (08_Tools/fixtures/document_press-layout.pdf)
{
  const fixturePath = path.join(REPO, "08_Tools/fixtures/document_press-layout.pdf");
  const fixture = fs.readFileSync(fixturePath);
  const res = await finishPdf(fixture, {
    title: "Document Master Element Reference",
    author: "Hary Irfantri",
    outline: [
      { level: 1, title: "1 Purpose & Scope", pageIndex: 2 },
      { level: 2, title: "1.1 Usage", pageIndex: 2 },
      { level: 1, title: "Revision History", pageIndex: 16 },
    ],
  });
  assert.ok(res.pages >= 10, `Expected multi-page fixture, got ${res.pages}`);
  assert.equal(res.bookmarks, 3);
  assert.ok(Buffer.from(res.bytes.subarray(0, fixture.length)).equals(fixture), "Original PDF bytes must remain untouched");
  console.log(`PASS 3/6: Real Chromium PDF fixture finished (${res.pages} pages, ${res.bookmarks} bookmarks)`);
}

// Test 4: PDF 1.5+ /XRef stream + /FlateDecode + PNG Up predictor + /ObjStm
{
  const pdf15 = buildXrefStreamPdf();
  const res = await finishPdf(pdf15, {
    title: "PDF 1.5 Spec Test",
    author: "Hary Irfantri",
    outline: [{ level: 1, title: "1 Introduction", pageIndex: 0 }],
    expectedPages: 1,
  });
  assert.equal(res.pages, 1);
  assert.equal(res.bookmarks, 1);
  const tail = Buffer.from(res.bytes.subarray(pdf15.length)).toString("latin1");
  assert.ok(tail.includes("/Type /XRef"), "Incremental update on xref-stream PDF must emit /Type /XRef stream");
  assert.ok(tail.includes("/Lang (en-US)"), "Catalog updated from /ObjStm must carry /Lang (en-US)");
  console.log("PASS 4/6: PDF 1.5 /XRef stream (PNG Up predictor) + /ObjStm");
}

// Test 5: Error handling (encrypted, wrong page count, non-PDF)
{
  const encPdf = buildClassicPdf(1, { encrypted: true });
  await assert.rejects(
    finishPdf(encPdf, { title: "T", author: "A", outline: [] }),
    /encrypted/i,
  );
  const twoPage = buildClassicPdf(2);
  await assert.rejects(
    finishPdf(twoPage, { title: "T", author: "A", outline: [], expectedPages: 5 }),
    /has 2 pages, but the current document has 5/i,
  );
  await assert.rejects(
    finishPdf(Buffer.from("not a pdf"), { title: "T", author: "A", outline: [] }),
    /not a valid PDF/i,
  );
  console.log("PASS 5/6: Error guards (encrypted, page mismatch, invalid PDF)");
}

// Test 6: Regression tests for H-08 (spaced /Filter array, array /DecodeParms, indirect /Length, stale /Outlines removal, non-zero gen)
{
  // 6a: /XRef stream with spaced /Filter [ /FlateDecode ], array /DecodeParms [ << /Predictor 12 /Columns 6 >> ], indirect /Length 6 0 R
  const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
  let pos = chunks[0].length;
  const offsets = new Map();
  const push = (buf) => { chunks.push(buf); pos += buf.length; };

  offsets.set(3, pos);
  push(Buffer.from("3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>\nendobj\n", "latin1"));

  const obj1 = "<< /Type /Catalog /Pages 2 0 R /Outlines 99 0 R >>";
  const obj2 = "<< /Type /Pages /Kids [3 0 R] /Count 1 >>";
  const header = `1 0 2 ${obj1.length + 1} `;
  const stmDef = zlib.deflateSync(Buffer.from(header + obj1 + "\n" + obj2, "latin1"));
  offsets.set(4, pos);
  push(Buffer.from(`4 0 obj\n<< /Type /ObjStm /N 2 /First ${header.length} /Filter [ /FlateDecode ] /Length 7 0 R >>\nstream\n`, "latin1"));
  push(stmDef);
  push(Buffer.from("\nendstream\nendobj\n", "latin1"));

  offsets.set(7, pos);
  push(Buffer.from(`7 0 obj\n${stmDef.length}\nendobj\n`, "latin1"));

  const xrefPos = pos;
  offsets.set(5, xrefPos);
  const rawRows = [
    [0, 0, 255],
    [2, 4, 0],
    [2, 4, 1],
    [1, offsets.get(3), 0],
    [1, offsets.get(4), 0],
    [1, xrefPos, 0],
    [1, 0, 0], // placeholder for 6
    [1, offsets.get(7), 0],
  ];
  const flat = Buffer.alloc(rawRows.length * 6);
  for (let i = 0; i < rawRows.length; i++) {
    const [t, f2, f3] = rawRows[i];
    flat[i * 6] = t;
    flat.writeUInt32BE(f2, i * 6 + 1);
    flat[i * 6 + 5] = f3;
  }
  const pred = Buffer.alloc(rawRows.length * 7);
  for (let r = 0; r < rawRows.length; r++) {
    pred[r * 7] = 2;
    for (let c = 0; c < 6; c++) {
      const cur = flat[r * 6 + c];
      const up = r > 0 ? flat[(r - 1) * 6 + c] : 0;
      pred[r * 7 + 1 + c] = (cur - up) & 0xff;
    }
  }
  const xrefDef = zlib.deflateSync(pred);
  push(Buffer.from(
    `5 0 obj\n<< /Type /XRef /Size 8 /W [1 4 1] /Root 1 0 R /Filter [ /FlateDecode ] `
    + `/DecodeParms [ << /Predictor 12 /Columns 6 >> ] /Length ${xrefDef.length} >>\nstream\n`,
    "latin1"
  ));
  push(xrefDef);
  push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));

  const pdf6a = Buffer.concat(chunks);
  const res6a = await finishPdf(pdf6a, {
    title: "Regression H-08",
    author: "Tester",
    outline: [],
    expectedPages: 1,
  });
  assert.equal(res6a.pages, 1);
  assert.equal(res6a.bookmarks, 0);
  const tail6a = Buffer.from(res6a.bytes.subarray(pdf6a.length)).toString("latin1");
  assert.ok(!tail6a.includes("/Outlines"), "Empty outline must clear stale /Outlines from Catalog");

  // 6b: Non-zero generation number preservation on Catalog (1 2 obj)
  const parts = ["%PDF-1.4\n"];
  let p2 = parts[0].length;
  const o2 = new Map();
  const add2 = (num, gen, body) => {
    o2.set(num, { pos: p2, gen });
    const s = `${num} ${gen} obj\n${body}\nendobj\n`;
    parts.push(s);
    p2 += s.length;
  };
  add2(1, 2, "<< /Type /Catalog /Pages 2 0 R >>");
  add2(2, 0, "<< /Type /Pages /Kids [3 0 R] /Count 1 >>");
  add2(3, 0, "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>");
  const xp2 = p2;
  let xr2 = `xref\n0 4\n0000000000 65535 f \n`;
  for (let i = 1; i <= 3; i++) {
    xr2 += `${String(o2.get(i).pos).padStart(10, "0")} ${String(o2.get(i).gen).padStart(5, "0")} n \n`;
  }
  xr2 += `trailer\n<< /Size 4 /Root 1 2 R >>\nstartxref\n${xp2}\n%%EOF\n`;
  parts.push(xr2);
  const pdf6b = Buffer.from(parts.join(""), "latin1");
  const res6b = await finishPdf(pdf6b, { title: "Gen Test", author: "Tester", outline: [], expectedPages: 1 });
  const tail6b = Buffer.from(res6b.bytes.subarray(pdf6b.length)).toString("latin1");
  assert.ok(tail6b.includes("1 2 obj\n"), "Updated Catalog must preserve non-zero generation 2");
  assert.ok(tail6b.includes("00002 n \n"), "Incremental xref must record generation 00002");

  console.log("PASS 6/6: Regression tests (spaced /Filter array, array /DecodeParms, indirect /Length, stale /Outlines, non-zero gen)");
}

// Test 7: Resource and recursion bounds
{
  const defaultOpts = { title: "Bounds Test", author: "Tester", outline: [] };

  // 7a: /W [0 0 0] with /Index [0 500000] on a 0-byte stream must reject before the xref loop in < 10 ms
  const xrefZeroPdf = Buffer.from(
    "%PDF-1.5\n1 0 obj\n<< /Type /XRef /Size 500000 /W [0 0 0] /Index [0 500000] /Root 499999 0 R /Length 0 >>\nstream\n\nendstream\nendobj\nstartxref\n9\n%%EOF\n",
    "latin1"
  );
  const t0 = performance.now();
  await assert.rejects(
    finishPdf(xrefZeroPdf, defaultOpts),
    /invalid.*\/W/i,
  );
  const elapsedMs = performance.now() - t0;
  assert.ok(elapsedMs < 100, `Expected fast rejection for /W [0 0 0], took ${elapsedMs.toFixed(2)} ms`);

  // 7b: Negative /W width must reject
  const negativeWPdf = Buffer.from(
    "%PDF-1.5\n1 0 obj\n<< /Type /XRef /Size 2 /W [1 -1 1] /Index [0 2] /Root 1 0 R /Length 0 >>\nstream\n\nendstream\nendobj\nstartxref\n9\n%%EOF\n",
    "latin1"
  );
  await assert.rejects(
    finishPdf(negativeWPdf, defaultOpts),
    /invalid.*\/W/i,
  );

  // 7c: Valid partial-zero /W [0 4 0] (default type=1, gen=0) must still succeed
  {
    const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
    let pos = chunks[0].length;
    const offsets = new Map();
    const push = (buf) => { chunks.push(buf); pos += buf.length; };

    offsets.set(1, pos);
    push(Buffer.from("1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n", "latin1"));
    offsets.set(2, pos);
    push(Buffer.from("2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n", "latin1"));
    offsets.set(3, pos);
    push(Buffer.from("3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] >>\nendobj\n", "latin1"));

    const xrefPos = pos;
    offsets.set(4, xrefPos);
    const streamData = Buffer.alloc(4 * 4);
    for (let i = 0; i < 4; i++) {
      streamData.writeUInt32BE(offsets.get(i + 1), i * 4);
    }
    push(Buffer.from(
      `4 0 obj\n<< /Type /XRef /Size 5 /W [0 4 0] /Index [1 4] /Root 1 0 R /Length ${streamData.length} >>\nstream\n`,
      "latin1"
    ));
    push(streamData);
    push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));
    const res = await finishPdf(Buffer.concat(chunks), { ...defaultOpts, expectedPages: 1 });
    assert.equal(res.pages, 1);
  }

  // 7d: Excessive /Index count and odd-length /Index must reject
  const hugeIndexPdf = Buffer.from(
    "%PDF-1.5\n1 0 obj\n<< /Type /XRef /Size 500000 /W [1 4 1] /Index [0 500000] /Root 1 0 R /Length 0 >>\nstream\n\nendstream\nendobj\nstartxref\n9\n%%EOF\n",
    "latin1"
  );
  await assert.rejects(
    finishPdf(hugeIndexPdf, defaultOpts),
    /maximum entry limit/i,
  );

  const oddIndexPdf = Buffer.from(
    "%PDF-1.5\n1 0 obj\n<< /Type /XRef /Size 2 /W [1 4 1] /Index [0 1 2] /Root 1 0 R /Length 0 >>\nstream\n\nendstream\nendobj\nstartxref\n9\n%%EOF\n",
    "latin1"
  );
  await assert.rejects(
    finishPdf(oddIndexPdf, defaultOpts),
    /invalid.*\/Index/i,
  );

  // 7e: Self-referential /Length 1 0 R must reject with a cycle/depth Error (not RangeError)
  const cyclicPrefix = "%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Length 1 0 R >>\nstream\n\nendstream\nendobj\n";
  const cyclicXrefOffset = cyclicPrefix.length;
  const cyclicLengthPdf = Buffer.from(
    `${cyclicPrefix}xref\n0 2\n0000000000 65535 f \n0000000009 00000 n \ntrailer\n<< /Size 2 /Root 1 0 R >>\nstartxref\n${cyclicXrefOffset}\n%%EOF\n`,
    "latin1"
  );
  await assert.rejects(
    finishPdf(cyclicLengthPdf, defaultOpts),
    (err) => {
      assert.ok(err instanceof Error);
      assert.ok(!(err instanceof RangeError), `Expected non-RangeError, got ${err}`);
      assert.match(err.message, /cyclic|depth/i);
      return true;
    },
  );

  // 7f: Cyclic /DecodeParms (direct and array indirect ref) must reject with a cycle/depth Error
  for (const dpValue of ["4 0 R", "[ 4 0 R ]"]) {
    const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
    let pos = chunks[0].length;
    const offsets = new Map();
    const push = (buf) => { chunks.push(buf); pos += buf.length; };

    offsets.set(4, pos);
    const stmDef = zlib.deflateSync(Buffer.from("1 0 << /Type /Catalog >>", "latin1"));
    push(Buffer.from(
      `4 0 obj\n<< /Type /ObjStm /N 1 /First 4 /Filter /FlateDecode /DecodeParms ${dpValue} /Length ${stmDef.length} >>\nstream\n`,
      "latin1"
    ));
    push(stmDef);
    push(Buffer.from("\nendstream\nendobj\n", "latin1"));

    const xrefPos = pos;
    offsets.set(5, xrefPos);
    const rawRows = [
      [0, 0, 255],
      [2, 4, 0], // obj 1 inside ObjStm 4
      [0, 0, 0],
      [0, 0, 0],
      [1, offsets.get(4), 0],
      [1, xrefPos, 0],
    ];
    const flat = Buffer.alloc(rawRows.length * 6);
    for (let i = 0; i < rawRows.length; i++) {
      flat[i * 6] = rawRows[i][0];
      flat.writeUInt32BE(rawRows[i][1], i * 6 + 1);
      flat[i * 6 + 5] = rawRows[i][2];
    }
    push(Buffer.from(
      `5 0 obj\n<< /Type /XRef /Size 6 /W [1 4 1] /Root 1 0 R /Length ${flat.length} >>\nstream\n`,
      "latin1"
    ));
    push(flat);
    push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));

    await assert.rejects(
      finishPdf(Buffer.concat(chunks), defaultOpts),
      (err) => {
        assert.ok(err instanceof Error);
        assert.ok(!(err instanceof RangeError), `Expected non-RangeError, got ${err}`);
        assert.match(err.message, /cyclic|depth/i);
        return true;
      },
    );
  }

  // 7g: Oversized /ObjStm /N and out-of-bounds /ObjStm offset must reject
  {
    const buildBadObjStmPdf = (dictExtra, bodyText) => {
      const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
      let pos = chunks[0].length;
      const offsets = new Map();
      const push = (buf) => { chunks.push(buf); pos += buf.length; };

      offsets.set(4, pos);
      const stmDef = zlib.deflateSync(Buffer.from(bodyText, "latin1"));
      push(Buffer.from(
        `4 0 obj\n<< /Type /ObjStm ${dictExtra} /Filter /FlateDecode /Length ${stmDef.length} >>\nstream\n`,
        "latin1"
      ));
      push(stmDef);
      push(Buffer.from("\nendstream\nendobj\n", "latin1"));

      const xrefPos = pos;
      const rawRows = [
        [0, 0, 255],
        [2, 4, 0],
        [0, 0, 0],
        [0, 0, 0],
        [1, offsets.get(4), 0],
        [1, xrefPos, 0],
      ];
      const flat = Buffer.alloc(rawRows.length * 6);
      for (let i = 0; i < rawRows.length; i++) {
        flat[i * 6] = rawRows[i][0];
        flat.writeUInt32BE(rawRows[i][1], i * 6 + 1);
        flat[i * 6 + 5] = rawRows[i][2];
      }
      push(Buffer.from(
        `5 0 obj\n<< /Type /XRef /Size 6 /W [1 4 1] /Root 1 0 R /Length ${flat.length} >>\nstream\n`,
        "latin1"
      ));
      push(flat);
      push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));
      return Buffer.concat(chunks);
    };

    const oversizedNPdf = buildBadObjStmPdf("/N 100000 /First 4", "1 0 << /Type /Catalog >>");
    await assert.rejects(
      finishPdf(oversizedNPdf, defaultOpts),
      /ObjStm.*\/N/i,
    );

    const badOffsetPdf = buildBadObjStmPdf("/N 1 /First 6", "1 999 << /Type /Catalog >>");
    await assert.rejects(
      finishPdf(badOffsetPdf, defaultOpts),
      /ObjStm.*out of bounds/i,
    );
  }

  // 7h: Invalid PNG predictor /DecodeParms (/Columns 0) must reject
  {
    const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
    let pos = chunks[0].length;
    const push = (buf) => { chunks.push(buf); pos += buf.length; };
    const xrefPos = pos;
    const xrefDef = zlib.deflateSync(Buffer.alloc(14));
    push(Buffer.from(
      `1 0 obj\n<< /Type /XRef /Size 2 /W [1 4 1] /Root 1 0 R /Filter /FlateDecode `
      + `/DecodeParms << /Predictor 12 /Columns 0 >> /Length ${xrefDef.length} >>\nstream\n`,
      "latin1"
    ));
    push(xrefDef);
    push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));
    await assert.rejects(
      finishPdf(Buffer.concat(chunks), defaultOpts),
      /PNG predictor/i,
    );
  }

  // 7i: Oversized /FlateDecode stream (> 64 MiB decompressed) must reject cleanly
  // in both DecompressionStream and the node:zlib inflateSync({ maxOutputLength }) fallback.
  {
    const bombDef = zlib.deflateSync(Buffer.alloc(65 * 1024 * 1024));
    const chunks = [Buffer.from("%PDF-1.5\n", "latin1")];
    let pos = chunks[0].length;
    const push = (buf) => { chunks.push(buf); pos += buf.length; };
    const xrefPos = pos;
    push(Buffer.from(
      `1 0 obj\n<< /Type /XRef /Size 2 /W [1 4 1] /Root 1 0 R /Filter /FlateDecode /Length ${bombDef.length} >>\nstream\n`,
      "latin1"
    ));
    push(bombDef);
    push(Buffer.from(`\nendstream\nendobj\nstartxref\n${xrefPos}\n%%EOF\n`, "latin1"));
    const bombPdf = Buffer.concat(chunks);
    await assert.rejects(
      finishPdf(bombPdf, defaultOpts),
      /maximum decompressed size/i,
    );
    const origDecompressionStream = globalThis.DecompressionStream;
    globalThis.DecompressionStream = undefined;
    try {
      await assert.rejects(
        finishPdf(bombPdf, defaultOpts),
        /maximum decompressed size/i,
      );
    } finally {
      globalThis.DecompressionStream = origDecompressionStream;
    }
  }

  console.log("PASS 7/7: Resource and recursion bounds (/W, /Index, cyclic /Length & /DecodeParms, /ObjStm, PNG predictor, /FlateDecode cap)");
}
