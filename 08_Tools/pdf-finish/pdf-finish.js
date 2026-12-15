/*
 * Client-side PDF finisher for browser-saved formal document PDFs (E05 §5.9.2).
 *
 * Appends an ISO 32000-1 §7.5.6 incremental update to a browser-saved PDF so every
 * digital export carries:
 *   - /Info /Title  = cover document title
 *   - /Info /Author = cover Owner
 *   - /Root /Lang   = en-US
 *   - /Root /ViewerPreferences /DisplayDocTitle = true
 *   - /Root /Outlines = hierarchical bookmarks for Headings 1–3, appendices, and back matter
 *
 * Works completely offline with zero third-party dependencies in browsers and Node 18+.
 * Supports both classic ASCII xref tables and PDF 1.5+ /XRef and /ObjStm streams.
 */
(function (root) {
  'use strict';

  const MAX_DECOMPRESSED_BYTES = 64 * 1024 * 1024; // 64 MiB
  const MAX_XREF_ENTRIES = 200000;
  const MAX_XREF_FIELD_WIDTH = 8;
  const MAX_OBJSTM_OBJECTS = 50000;
  const MAX_OBJECT_DEPTH = 32;

  // Latin-1 byte <-> string helpers (preserves every byte 0x00..0xFF Losslessly)
  function bytesToLatin1(u8, start, end) {
    const s = start || 0;
    const e = end == null ? u8.length : end;
    let out = '';
    const CHUNK = 32768;
    for (let i = s; i < e; i += CHUNK) {
      out += String.fromCharCode.apply(null, u8.subarray(i, Math.min(i + CHUNK, e)));
    }
    return out;
  }

  function latin1ToBytes(str) {
    const out = new Uint8Array(str.length);
    for (let i = 0; i < str.length; i++) out[i] = str.charCodeAt(i) & 0xff;
    return out;
  }

  function concatBytes(parts) {
    let total = 0;
    for (const p of parts) total += p.length;
    const out = new Uint8Array(total);
    let pos = 0;
    for (const p of parts) {
      out.set(p, pos);
      pos += p.length;
    }
    return out;
  }

  // Encode a JS string as a PDF string (ASCII literal or UTF-16BE hex with BOM)
  function encodePdfString(str) {
    let ascii = true;
    for (let i = 0; i < str.length; i++) {
      const c = str.charCodeAt(i);
      if (c < 0x20 || c > 0x7e) { ascii = false; break; }
    }
    if (ascii) {
      return '(' + str.replace(/\\/g, '\\\\').replace(/\(/g, '\\(').replace(/\)/g, '\\)') + ')';
    }
    let hex = 'FEFF';
    for (let i = 0; i < str.length; i++) {
      hex += str.charCodeAt(i).toString(16).toUpperCase().padStart(4, '0');
    }
    return '<' + hex + '>';
  }

  // Async zlib/deflate decompression (Web DecompressionStream + Node fallback)
  async function inflateZlib(raw, maxBytes = MAX_DECOMPRESSED_BYTES) {
    if (typeof DecompressionStream !== 'undefined') {
      const ds = new DecompressionStream('deflate');
      const writer = ds.writable.getWriter();
      let writeErr = null;
      const writePromise = writer.write(raw)
        .then(() => writer.close())
        .catch((e) => { writeErr = e; });
      const reader = ds.readable.getReader();
      const chunks = [];
      let total = 0;
      try {
        for (;;) {
          const res = await reader.read();
          if (res.done) break;
          total += res.value.byteLength;
          if (total > maxBytes) {
            throw new Error(`PDF stream exceeds maximum decompressed size (${maxBytes} bytes).`);
          }
          chunks.push(res.value);
        }
        await writePromise;
        if (writeErr) throw writeErr;
        return concatBytes(chunks);
      } catch (err) {
        await reader.cancel(err).catch(() => {});
        await writer.abort(err).catch(() => {});
        await writePromise;
        throw err;
      }
    }
    if (typeof process !== 'undefined' && process.versions && process.versions.node) {
      const zlib = await import('node:zlib');
      try {
        return new Uint8Array(zlib.inflateSync(raw, { maxOutputLength: maxBytes }));
      } catch (err) {
        if (err && err.code === 'ERR_BUFFER_TOO_LARGE') {
          throw new Error(`PDF stream exceeds maximum decompressed size (${maxBytes} bytes).`);
        }
        throw err;
      }
    }
    throw new Error('This browser cannot decompress PDF 1.5 cross-reference streams. Use a current browser or tools/pdf_finish.py.');
  }

  function unapplyPngPredictor(data, columns, colors, bpc) {
    if (
      !Number.isSafeInteger(columns) || columns < 1
      || !Number.isSafeInteger(colors) || colors < 1
      || !Number.isSafeInteger(bpc) || bpc < 1 || bpc > 16
    ) {
      throw new Error('Invalid PDF PNG predictor /DecodeParms.');
    }
    const rowBits = columns * colors * bpc;
    if (!Number.isSafeInteger(rowBits) || rowBits < 1) {
      throw new Error('Invalid PDF PNG predictor /DecodeParms.');
    }
    const bpp = Math.max(1, Math.ceil((colors * bpc) / 8));
    const rowLen = Math.ceil(rowBits / 8);
    if (rowLen > MAX_DECOMPRESSED_BYTES) {
      throw new Error('PDF PNG predictor row size exceeds maximum limit.');
    }
    const stride = rowLen + 1;
    const rows = Math.floor(data.length / stride);
    const out = new Uint8Array(rows * rowLen);
    for (let r = 0; r < rows; r++) {
      const filter = data[r * stride];
      const srcOff = r * stride + 1;
      const dstOff = r * rowLen;
      for (let i = 0; i < rowLen; i++) {
        const x = data[srcOff + i];
        const a = i >= bpp ? out[dstOff + i - bpp] : 0;
        const b = r > 0 ? out[dstOff - rowLen + i] : 0;
        const c = (r > 0 && i >= bpp) ? out[dstOff - rowLen + i - bpp] : 0;
        let v;
        if (filter === 0) v = x;
        else if (filter === 1) v = (x + a) & 0xff;
        else if (filter === 2) v = (x + b) & 0xff;
        else if (filter === 3) v = (x + ((a + b) >> 1)) & 0xff;
        else if (filter === 4) {
          const p = a + b - c;
          const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
          const pr = (pa <= pb && pa <= pc) ? a : (pb <= pc ? b : c);
          v = (x + pr) & 0xff;
        } else {
          v = x;
        }
        out[dstOff + i] = v;
      }
    }
    return out;
  }

  // ---- Minimal PDF lexical helpers (operating on Latin-1 text slices) ----
  const WS = new Set([0x00, 0x09, 0x0a, 0x0c, 0x0d, 0x20]);
  const DELIM = new Set([0x28, 0x29, 0x3c, 0x3e, 0x5b, 0x5d, 0x7b, 0x7d, 0x2f, 0x25]);

  function skipWs(s, i) {
    const n = s.length;
    while (i < n) {
      const c = s.charCodeAt(i);
      if (WS.has(c)) { i++; continue; }
      if (c === 0x25) { // % comment
        while (i < n && s.charCodeAt(i) !== 0x0a && s.charCodeAt(i) !== 0x0d) i++;
        continue;
      }
      break;
    }
    return i;
  }

  function readLiteralStringEnd(s, i) {
    // s[i] === '('
    let depth = 0;
    const n = s.length;
    while (i < n) {
      const c = s.charCodeAt(i);
      if (c === 0x5c) { i += 2; continue; } // backslash escape
      if (c === 0x28) depth++;
      else if (c === 0x29) { depth--; if (depth === 0) return i + 1; }
      i++;
    }
    return n;
  }

  function readTokenEnd(s, i) {
    const n = s.length;
    if (i >= n) return n;
    const c = s.charCodeAt(i);
    if (c === 0x28) return readLiteralStringEnd(s, i); // (...)
    if (c === 0x3c) {
      if (s.charCodeAt(i + 1) === 0x3c) { // << ... >>
        let depth = 0;
        let j = i;
        while (j < n) {
          j = skipWs(s, j);
          if (j >= n) break;
          const ch = s.charCodeAt(j);
          if (ch === 0x28) { j = readLiteralStringEnd(s, j); continue; }
          if (ch === 0x3c && s.charCodeAt(j + 1) === 0x3c) { depth++; j += 2; continue; }
          if (ch === 0x3e && s.charCodeAt(j + 1) === 0x3e) { depth--; j += 2; if (depth === 0) return j; continue; }
          if (ch === 0x3c) { const end = s.indexOf('>', j + 1); j = end < 0 ? n : end + 1; continue; }
          j++;
        }
        return n;
      }
      const end = s.indexOf('>', i + 1);
      return end < 0 ? n : end + 1;
    }
    if (c === 0x5b) { // [ ... ]
      let depth = 0;
      let j = i;
      while (j < n) {
        j = skipWs(s, j);
        if (j >= n) break;
        const ch = s.charCodeAt(j);
        if (ch === 0x28) { j = readLiteralStringEnd(s, j); continue; }
        if (ch === 0x5b) { depth++; j++; continue; }
        if (ch === 0x5d) { depth--; j++; if (depth === 0) return j; continue; }
        if (ch === 0x3c && s.charCodeAt(j + 1) !== 0x3c) { const end = s.indexOf('>', j + 1); j = end < 0 ? n : end + 1; continue; }
        j++;
      }
      return n;
    }
    if (c === 0x2f) { // /Name
      let j = i + 1;
      while (j < n && !WS.has(s.charCodeAt(j)) && !DELIM.has(s.charCodeAt(j))) j++;
      return j;
    }
    let j = i;
    while (j < n && !WS.has(s.charCodeAt(j)) && !DELIM.has(s.charCodeAt(j))) j++;
    return j;
  }

  // Read one PDF value starting at i (including indirect ref `N G R`)
  function readValue(s, i) {
    i = skipWs(s, i);
    const e1 = readTokenEnd(s, i);
    const t1 = s.slice(i, e1);
    if (/^\d+$/.test(t1)) {
      const i2 = skipWs(s, e1);
      const e2 = readTokenEnd(s, i2);
      const t2 = s.slice(i2, e2);
      if (/^\d+$/.test(t2)) {
        const i3 = skipWs(s, e2);
        const e3 = readTokenEnd(s, i3);
        if (s.slice(i3, e3) === 'R') {
          return { raw: `${t1} ${t2} R`, end: e3 };
        }
      }
    }
    return { raw: t1, end: e1 };
  }

  // Parse a `<< ... >>` dict string into an ordered Map<key, rawValue>
  function parseDict(dictStr) {
    const map = new Map();
    let i = skipWs(dictStr, 0);
    if (dictStr.slice(i, i + 2) !== '<<') return map;
    i += 2;
    const n = dictStr.length;
    while (i < n) {
      i = skipWs(dictStr, i);
      if (i >= n || dictStr.slice(i, i + 2) === '>>') break;
      if (dictStr.charCodeAt(i) !== 0x2f) { i++; continue; }
      const ke = readTokenEnd(dictStr, i);
      const key = dictStr.slice(i, ke);
      const val = readValue(dictStr, ke);
      map.set(key, val.raw);
      i = val.end;
    }
    return map;
  }

  function serializeDict(map) {
    const parts = [];
    for (const [k, v] of map.entries()) parts.push(`${k} ${v}`);
    return `<< ${parts.join(' ')} >>`;
  }

  function parseArrayRefs(arrStr) {
    const refs = [];
    const re = /(\d+)\s+(\d+)\s+R/g;
    let m;
    while ((m = re.exec(arrStr)) !== null) refs.push({ num: Number(m[1]), gen: Number(m[2]) });
    return refs;
  }

  function parseRef(raw) {
    const m = /^(\d+)\s+(\d+)\s+R$/.exec((raw || '').trim());
    return m ? { num: Number(m[1]), gen: Number(m[2]) } : null;
  }

  function parseIntList(arrStr) {
    const m = arrStr.match(/-?\d+/g);
    return m ? m.map(Number) : [];
  }

  function readUintBE(u8, off, width) {
    let v = 0;
    for (let i = 0; i < width; i++) v = v * 256 + u8[off + i];
    return v;
  }

  function writeUintBE(u8, off, width, value) {
    for (let i = width - 1; i >= 0; i--) {
      u8[off + i] = value & 0xff;
      value = Math.floor(value / 256);
    }
  }

  // ---- PDF reader for incremental updates ----
  class PdfInspector {
    constructor(bytes) {
      this.bytes = bytes;
      this.text = bytesToLatin1(bytes);
      this.xref = new Map(); // objNum -> { type: 'n', offset } | { type: 'c', objStm, index }
      this.trailer = new Map();
      this.startXref = -1;
      this.usesXrefStream = false;
      this.objStmCache = new Map();
      this.totalXrefEntries = 0;
      this._activeObjects = new Set();
      this._recursionDepth = 0;
    }

    async _withRecursionGuard(objNum, fn) {
      if (this._recursionDepth >= MAX_OBJECT_DEPTH) {
        throw new Error(`PDF indirect object resolution exceeded maximum depth (${MAX_OBJECT_DEPTH}).`);
      }
      const trackObj = objNum != null;
      if (trackObj && this._activeObjects.has(objNum)) {
        throw new Error(`Cyclic PDF indirect object reference detected (object ${objNum}).`);
      }
      this._recursionDepth += 1;
      if (trackObj) this._activeObjects.add(objNum);
      try {
        return await fn();
      } finally {
        if (trackObj) this._activeObjects.delete(objNum);
        this._recursionDepth -= 1;
      }
    }

    async load() {
      const hdrIdx = this.text.indexOf('%PDF-');
      if (hdrIdx < 0 || hdrIdx > 1024) {
        throw new Error('The selected file is not a valid PDF.');
      }
      const tailStart = Math.max(0, this.text.length - 4096);
      const tail = this.text.slice(tailStart);
      const sxMatches = [...tail.matchAll(/startxref\s+(\d+)/g)];
      if (!sxMatches.length) {
        throw new Error('The selected PDF is missing its cross-reference pointer (startxref).');
      }
      this.startXref = Number(sxMatches[sxMatches.length - 1][1]);
      await this._loadXrefChain(this.startXref, true);
      if (this.trailer.has('/Encrypt')) {
        throw new Error('This PDF is encrypted and cannot be finished.');
      }
    }

    async _loadXrefChain(offset, isLatest) {
      const visited = new Set();
      let cur = offset;
      let latest = isLatest;
      while (cur >= 0 && !visited.has(cur)) {
        visited.add(cur);
        const pos = skipWs(this.text, cur);
        let tr;
        if (this.text.slice(pos, pos + 4) === 'xref') {
          tr = this._parseClassicXref(pos);
          if (latest) this.usesXrefStream = false;
        } else {
          tr = await this._parseXrefStream(pos);
          if (latest) this.usesXrefStream = true;
        }
        if (latest) {
          this.trailer = tr;
        } else {
          for (const [k, v] of tr.entries()) {
            if (!this.trailer.has(k)) this.trailer.set(k, v);
          }
        }
        if (tr.has('/XRefStm')) {
          const stmOff = Number(tr.get('/XRefStm'));
          if (!Number.isNaN(stmOff) && !visited.has(stmOff)) {
            visited.add(stmOff);
            await this._parseXrefStream(skipWs(this.text, stmOff));
          }
        }
        latest = false;
        cur = tr.has('/Prev') ? Number(tr.get('/Prev')) : -1;
      }
    }

    _parseClassicXref(pos) {
      let i = pos + 4;
      const n = this.text.length;
      for (;;) {
        i = skipWs(this.text, i);
        if (i >= n || this.text.slice(i, i + 7) === 'trailer') break;
        const m = /^(\d+)\s+(\d+)/.exec(this.text.slice(i, i + 40));
        if (!m) break;
        const first = Number(m[1]), count = Number(m[2]);
        if (!Number.isSafeInteger(first) || !Number.isSafeInteger(count) || first < 0 || count < 0) {
          throw new Error('Invalid PDF cross-reference subsection.');
        }
        if (this.totalXrefEntries + count > MAX_XREF_ENTRIES) {
          throw new Error(`PDF cross-reference table exceeds maximum entry limit (${MAX_XREF_ENTRIES}).`);
        }
        this.totalXrefEntries += count;
        i += m[0].length;
        for (let k = 0; k < count; k++) {
          i = skipWs(this.text, i);
          const em = /^(\d{10})\s+(\d{5})\s+([nf])/.exec(this.text.slice(i, i + 25));
          if (!em) break;
          if (!this.xref.has(first + k)) {
            if (em[3] === 'n') {
              this.xref.set(first + k, { type: 'n', offset: Number(em[1]), gen: Number(em[2]) });
            } else {
              this.xref.set(first + k, { type: 'f' });
            }
          }
          i += em[0].length;
        }
      }
      const trIdx = this.text.indexOf('trailer', i);
      if (trIdx < 0) throw new Error('PDF trailer dictionary not found.');
      const dictStart = this.text.indexOf('<<', trIdx);
      const dictEnd = readTokenEnd(this.text, dictStart);
      return parseDict(this.text.slice(dictStart, dictEnd));
    }

    async _parseXrefStream(pos) {
      const obj = await this._readRawObjectAt(pos);
      const dict = parseDict(obj.dictStr);
      const w = parseIntList(dict.get('/W') || '');
      if (
        w.length !== 3
        || w.some((v) => !Number.isInteger(v) || v < 0 || v > MAX_XREF_FIELD_WIDTH)
      ) {
        throw new Error('Invalid PDF cross-reference stream /W entry.');
      }
      const entrySize = w[0] + w[1] + w[2];
      if (entrySize <= 0) {
        throw new Error('Invalid PDF cross-reference stream /W entry.');
      }
      let index;
      if (dict.has('/Index')) {
        index = parseIntList(dict.get('/Index'));
        if (index.length % 2 !== 0) {
          throw new Error('Invalid PDF cross-reference stream /Index entry.');
        }
      } else {
        const size = Number(dict.get('/Size') || '0');
        if (!Number.isSafeInteger(size) || size < 0) {
          throw new Error('Invalid PDF cross-reference stream /Size entry.');
        }
        index = [0, size];
      }
      for (let s = 0; s < index.length; s += 2) {
        const first = index[s], count = index[s + 1];
        if (!Number.isSafeInteger(first) || !Number.isSafeInteger(count) || first < 0 || count < 0) {
          throw new Error('Invalid PDF cross-reference stream /Index entry.');
        }
        if (this.totalXrefEntries + count > MAX_XREF_ENTRIES) {
          throw new Error(`PDF cross-reference table exceeds maximum entry limit (${MAX_XREF_ENTRIES}).`);
        }
        this.totalXrefEntries += count;
      }
      const streamData = await this._withRecursionGuard(
        obj.num,
        () => this._decodeStream(dict, obj.streamBytes)
      );
      let p = 0;
      for (let s = 0; s < index.length; s += 2) {
        const first = index[s], count = index[s + 1];
        for (let k = 0; k < count; k++) {
          if (p + entrySize > streamData.length) break;
          const t = w[0] === 0 ? 1 : readUintBE(streamData, p, w[0]);
          const f2 = readUintBE(streamData, p + w[0], w[1]);
          const f3 = w[2] === 0 ? 0 : readUintBE(streamData, p + w[0] + w[1], w[2]);
          p += entrySize;
          const num = first + k;
          if (this.xref.has(num)) continue;
          if (t === 0) this.xref.set(num, { type: 'f' });
          else if (t === 1) this.xref.set(num, { type: 'n', offset: f2, gen: f3 });
          else if (t === 2) this.xref.set(num, { type: 'c', objStm: f2, index: f3 });
        }
      }
      return dict;
    }

    async _readRawObjectAt(pos, expectedObjNum = null) {
      const m = /^(\d+)\s+(\d+)\s+obj\b/.exec(this.text.slice(pos, pos + 40));
      if (!m) throw new Error(`Expected indirect PDF object at offset ${pos}.`);
      const objNum = Number(m[1]);
      const objGen = Number(m[2]);
      const guardObjNum = expectedObjNum === objNum ? null : objNum;
      return this._withRecursionGuard(guardObjNum, async () => {
        let i = skipWs(this.text, pos + m[0].length);
        const val = readValue(this.text, i);
        const afterVal = skipWs(this.text, val.end);
        let streamBytes = null;
        if (this.text.slice(afterVal, afterVal + 6) === 'stream') {
          let sStart = afterVal + 6;
          if (this.text.charCodeAt(sStart) === 0x0d && this.text.charCodeAt(sStart + 1) === 0x0a) sStart += 2;
          else if (this.text.charCodeAt(sStart) === 0x0a) sStart += 1;
          else if (this.text.charCodeAt(sStart) === 0x0d) sStart += 1;
          const dict = parseDict(val.raw);
          const lenRaw = dict.get('/Length');
          let len = Number(lenRaw);
          if (Number.isNaN(len)) {
            const lenRef = parseRef(lenRaw);
            if (lenRef && this.xref.has(lenRef.num)) {
              const resolved = await this.readObject(lenRef.num);
              if (resolved != null) len = Number(resolved.trim());
            }
          }
          if (Number.isNaN(len) || len < 0) {
            let endStm = this.text.indexOf('endstream', sStart);
            if (endStm < 0) endStm = this.bytes.length;
            // Trim single EOL before endstream (ISO 32000-1 §7.3.8.1)
            if (endStm > sStart && this.bytes[endStm - 1] === 0x0a) endStm -= 1;
            if (endStm > sStart && this.bytes[endStm - 1] === 0x0d) endStm -= 1;
            streamBytes = this.bytes.subarray(sStart, endStm);
          } else {
            streamBytes = this.bytes.subarray(sStart, sStart + len);
          }
        }
        return { num: objNum, gen: objGen, raw: val.raw, dictStr: val.raw.startsWith('<<') ? val.raw : '', streamBytes };
      });
    }

    async _decodeStream(dict, streamBytes) {
      return this._withRecursionGuard(null, async () => {
        if (!streamBytes) return new Uint8Array(0);
        const filterRaw = (dict.get('/Filter') || '').trim();
        const filters = filterRaw ? (filterRaw.match(/\/[^\s\[\]<>()/{}%]+/g) || []) : [];
        let out = streamBytes;
        if (filters.length === 1 && filters[0] === '/FlateDecode') {
          out = await inflateZlib(streamBytes);
        } else if (filters.length > 0) {
          throw new Error(`Unsupported PDF stream filter ${filterRaw}.`);
        }
        if (dict.has('/DecodeParms')) {
          let dpRaw = (dict.get('/DecodeParms') || '').trim();
          const dpRef = parseRef(dpRaw);
          if (dpRef) dpRaw = ((await this.readObject(dpRef.num)) || '').trim();
          if (dpRaw.startsWith('[')) {
            const innerStart = dpRaw.indexOf('<<');
            if (innerStart >= 0) {
              const innerEnd = readTokenEnd(dpRaw, innerStart);
              dpRaw = dpRaw.slice(innerStart, innerEnd);
            } else {
              const innerRef = parseArrayRefs(dpRaw)[0];
              if (innerRef) dpRaw = ((await this.readObject(innerRef.num)) || '').trim();
            }
          }
          const dp = parseDict(dpRaw.startsWith('<<') ? dpRaw : '');
          const pred = Number(dp.get('/Predictor') || '1');
          if (pred >= 10 && pred <= 15) {
            const cols = dp.has('/Columns') ? Number(dp.get('/Columns')) : 1;
            const colors = dp.has('/Colors') ? Number(dp.get('/Colors')) : 1;
            const bpc = dp.has('/BitsPerComponent') ? Number(dp.get('/BitsPerComponent')) : 8;
            if (
              !Number.isSafeInteger(cols) || cols < 1
              || !Number.isSafeInteger(colors) || colors < 1
              || !Number.isSafeInteger(bpc) || bpc < 1 || bpc > 16
            ) {
              throw new Error('Invalid PDF PNG predictor /DecodeParms.');
            }
            out = unapplyPngPredictor(out, cols, colors, bpc);
          }
        }
        return out;
      });
    }

    async readObject(objNum) {
      return this._withRecursionGuard(objNum, async () => {
        const entry = this.xref.get(objNum);
        if (!entry || entry.type === 'f') return null;
        if (entry.type === 'n') {
          return (await this._readRawObjectAt(skipWs(this.text, entry.offset), objNum)).raw;
        }
        if (entry.type === 'c') {
          let stmMap = this.objStmCache.get(entry.objStm);
          if (!stmMap) {
            stmMap = await this._withRecursionGuard(entry.objStm, async () => {
              const stmEntry = this.xref.get(entry.objStm);
              if (!stmEntry || stmEntry.type !== 'n') return null;
              const rawObj = await this._readRawObjectAt(skipWs(this.text, stmEntry.offset), entry.objStm);
              const dict = parseDict(rawObj.dictStr);
              const count = Number(dict.get('/N') || '0');
              const first = Number(dict.get('/First') || '0');
              if (!Number.isSafeInteger(count) || count < 0 || count > MAX_OBJSTM_OBJECTS) {
                throw new Error(`Invalid PDF /ObjStm /N entry (max ${MAX_OBJSTM_OBJECTS}).`);
              }
              const data = await this._decodeStream(dict, rawObj.streamBytes);
              const str = bytesToLatin1(data);
              if (!Number.isSafeInteger(first) || first < 0 || first > str.length) {
                throw new Error('Invalid PDF /ObjStm /First offset.');
              }
              const headerNums = parseIntList(str.slice(0, first));
              const maxEntries = Math.min(count, Math.floor(headerNums.length / 2));
              const parsed = new Map();
              for (let k = 0; k < maxEntries; k++) {
                const oNum = headerNums[k * 2];
                const relOff = headerNums[k * 2 + 1];
                if (!Number.isSafeInteger(oNum) || oNum < 0 || !Number.isSafeInteger(relOff) || relOff < 0) {
                  throw new Error('Invalid PDF /ObjStm header entry.');
                }
                const oOff = first + relOff;
                if (oOff < first || oOff >= str.length) {
                  throw new Error('PDF /ObjStm object offset is out of bounds.');
                }
                const val = readValue(str, oOff);
                parsed.set(oNum, val.raw);
              }
              return parsed;
            });
            if (!stmMap) return null;
            this.objStmCache.set(entry.objStm, stmMap);
          }
          return stmMap.get(objNum) || null;
        }
        return null;
      });
    }

    async readDict(objNum) {
      const raw = await this.readObject(objNum);
      return raw && raw.startsWith('<<') ? parseDict(raw) : new Map();
    }

    async collectPageRefs(pagesRef) {
      const out = [];
      const visited = new Set();
      const walk = async (ref) => {
        if (!ref || visited.has(ref.num)) return;
        visited.add(ref.num);
        const d = await this.readDict(ref.num);
        const type = (d.get('/Type') || '').trim();
        if (type === '/Page') {
          out.push(`${ref.num} ${ref.gen} R`);
          return;
        }
        let kidsRaw = d.get('/Kids') || '';
        const kidsRef = parseRef(kidsRaw);
        if (kidsRef) kidsRaw = (await this.readObject(kidsRef.num)) || '';
        for (const kid of parseArrayRefs(kidsRaw)) {
          await walk(kid);
        }
      };
      await walk(pagesRef);
      return out;
    }
  }

  // ---- Build hierarchical /Outlines objects (ISO 32000-1 Table 152 & 153) ----
  function buildOutlineObjects(outlineItems, pageRefs, startObjNum) {
    if (!outlineItems || !outlineItems.length) return { rootNum: null, objects: [], nextObjNum: startObjNum };
    const rootNode = { num: startObjNum, children: [], parent: null };
    let nextNum = startObjNum + 1;
    const stack = [{ level: 0, node: rootNode }];

    for (const item of outlineItems) {
      const lvl = Math.max(1, Number(item.level) || 1);
      const pgIdx = Math.max(0, Math.min(pageRefs.length - 1, Number(item.pageIndex) || 0));
      while (stack.length > 1 && stack[stack.length - 1].level >= lvl) stack.pop();
      const parent = stack[stack.length - 1].node;
      const node = {
        num: nextNum++,
        title: String(item.title || '').trim(),
        pageRef: pageRefs[pgIdx],
        parent,
        children: [],
      };
      parent.children.push(node);
      stack.push({ level: lvl, node });
    }

    function countDescendants(node) {
      let total = 0;
      for (const ch of node.children) total += 1 + countDescendants(ch);
      node.count = total;
      return total;
    }
    countDescendants(rootNode);

    const objects = [];
    const rootBody = [
      '/Type /Outlines',
      `/First ${rootNode.children[0].num} 0 R`,
      `/Last ${rootNode.children[rootNode.children.length - 1].num} 0 R`,
      `/Count ${rootNode.count}`,
    ].join(' ');
    objects.push({ num: rootNode.num, body: `<< ${rootBody} >>` });

    function emitChildren(parent) {
      const kids = parent.children;
      for (let i = 0; i < kids.length; i++) {
        const nd = kids[i];
        const fields = [
          `/Title ${encodePdfString(nd.title)}`,
          `/Parent ${parent.num} 0 R`,
          `/Dest [${nd.pageRef} /Fit]`,
        ];
        if (i > 0) fields.push(`/Prev ${kids[i - 1].num} 0 R`);
        if (i < kids.length - 1) fields.push(`/Next ${kids[i + 1].num} 0 R`);
        if (nd.children.length) {
          fields.push(`/First ${nd.children[0].num} 0 R`);
          fields.push(`/Last ${nd.children[nd.children.length - 1].num} 0 R`);
          fields.push(`/Count ${nd.count}`);
        }
        objects.push({ num: nd.num, body: `<< ${fields.join(' ')} >>` });
        emitChildren(nd);
      }
    }
    emitChildren(rootNode);
    return { rootNum: rootNode.num, objects, nextObjNum: nextNum };
  }

  function groupSubsections(entries) {
    const sorted = [...entries].sort((a, b) => a.num - b.num);
    const groups = [];
    for (const e of sorted) {
      const last = groups[groups.length - 1];
      if (last && e.num === last.first + last.items.length) last.items.push(e);
      else groups.push({ first: e.num, items: [e] });
    }
    return groups;
  }

  /**
   * Finish a digital PDF in memory via ISO 32000-1 §7.5.6 incremental update.
   *
   * @param {Uint8Array|ArrayBuffer} input - PDF saved from browser "Save as PDF"
   * @param {object} opts
   * @param {string} opts.title - Cover document title
   * @param {string} opts.author - Cover Owner
   * @param {string} [opts.lang='en-US'] - Document language tag
   * @param {Array<{level:number,title:string,pageIndex:number}>} [opts.outline=[]] - Heading bookmarks
   * @param {number} [opts.expectedPages] - Expected page count from Paged.js preview
   * @returns {Promise<{bytes:Uint8Array, pages:number, bookmarks:number}>}
   */
  async function finishPdf(input, opts) {
    const pdfBytes = input instanceof Uint8Array ? input : new Uint8Array(input);
    const title = String((opts && opts.title) || '').trim();
    const author = String((opts && opts.author) || '').trim();
    const lang = String((opts && opts.lang) || 'en-US').trim();
    const outline = (opts && Array.isArray(opts.outline)) ? opts.outline : [];
    const expectedPages = opts && opts.expectedPages ? Number(opts.expectedPages) : 0;

    if (!title || !author) {
      throw new Error('Fill Document title and Owner before finishing the PDF.');
    }

    const inspector = new PdfInspector(pdfBytes);
    await inspector.load();

    const rootRef = parseRef(inspector.trailer.get('/Root'));
    if (!rootRef) throw new Error('The selected PDF is missing its document catalog (/Root).');
    const catalog = await inspector.readDict(rootRef.num);

    const pagesRef = parseRef(catalog.get('/Pages'));
    if (!pagesRef) throw new Error('The selected PDF is missing its page tree (/Pages).');
    const pageRefs = await inspector.collectPageRefs(pagesRef);
    if (!pageRefs.length) throw new Error('The selected PDF has zero pages.');

    if (expectedPages && pageRefs.length !== expectedPages) {
      throw new Error(
        `The selected PDF has ${pageRefs.length} ${pageRefs.length === 1 ? 'page' : 'pages'}, `
        + `but the current document has ${expectedPages}. Export A4 PDF from this document first.`
      );
    }

    let nextObj = Number(inspector.trailer.get('/Size') || '0');
    for (const num of inspector.xref.keys()) {
      if (num >= nextObj) nextObj = num + 1;
    }

    // 1. Outlines
    const validOutline = outline.filter(item => item && item.title && item.pageIndex >= 0 && item.pageIndex < pageRefs.length);
    const outRes = buildOutlineObjects(validOutline, pageRefs, nextObj);
    nextObj = outRes.nextObjNum;

    // 2. /Info dictionary
    const infoRef = parseRef(inspector.trailer.get('/Info'));
    const infoNum = infoRef ? infoRef.num : nextObj++;
    const infoGen = infoRef ? infoRef.gen : 0;
    const infoDict = infoRef ? await inspector.readDict(infoRef.num) : new Map();
    infoDict.set('/Title', encodePdfString(title));
    infoDict.set('/Author', encodePdfString(author));

    // 3. /Root Catalog dictionary
    catalog.set('/Lang', encodePdfString(lang));
    let vpDict = new Map();
    if (catalog.has('/ViewerPreferences')) {
      const rawVp = catalog.get('/ViewerPreferences');
      const vpRef = parseRef(rawVp);
      if (vpRef) vpDict = await inspector.readDict(vpRef.num);
      else if (rawVp.startsWith('<<')) vpDict = parseDict(rawVp);
    }
    vpDict.set('/DisplayDocTitle', 'true');
    catalog.set('/ViewerPreferences', serializeDict(vpDict));
    if (outRes.rootNum != null) {
      catalog.set('/Outlines', `${outRes.rootNum} 0 R`);
    } else {
      catalog.delete('/Outlines');
    }

    // 4. Assemble incremental update bytes
    const updatedObjs = [
      { num: rootRef.num, gen: rootRef.gen, body: serializeDict(catalog) },
      { num: infoNum, gen: infoGen, body: serializeDict(infoDict) },
      ...outRes.objects.map(o => ({ num: o.num, gen: 0, body: o.body })),
    ];

    const parts = [pdfBytes];
    let cursor = pdfBytes.length;
    if (cursor > 0 && pdfBytes[cursor - 1] !== 0x0a) {
      parts.push(latin1ToBytes('\n'));
      cursor += 1;
    }

    const writtenEntries = [];
    for (const obj of updatedObjs) {
      const chunk = latin1ToBytes(`${obj.num} ${obj.gen} obj\n${obj.body}\nendobj\n`);
      writtenEntries.push({ num: obj.num, gen: obj.gen, offset: cursor });
      parts.push(chunk);
      cursor += chunk.length;
    }

    const idEntry = inspector.trailer.has('/ID') ? ` /ID ${inspector.trailer.get('/ID')}` : '';

    if (!inspector.usesXrefStream) {
      const xrefOffset = cursor;
      const groups = groupSubsections(writtenEntries);
      let xrefStr = 'xref\n';
      for (const g of groups) {
        xrefStr += `${g.first} ${g.items.length}\n`;
        for (const it of g.items) {
          xrefStr += `${String(it.offset).padStart(10, '0')} ${String(it.gen || 0).padStart(5, '0')} n \n`;
        }
      }
      xrefStr += `trailer\n<< /Size ${nextObj} /Root ${rootRef.num} ${rootRef.gen} R /Info ${infoNum} ${infoGen} R /Prev ${inspector.startXref}${idEntry} >>\n`;
      xrefStr += `startxref\n${xrefOffset}\n%%EOF\n`;
      parts.push(latin1ToBytes(xrefStr));
    } else {
      const xrefStmNum = nextObj++;
      const xrefOffset = cursor;
      const allEntries = [...writtenEntries, { num: xrefStmNum, gen: 0, offset: xrefOffset }];
      const groups = groupSubsections(allEntries);
      const indexArr = [];
      let totalEntries = 0;
      for (const g of groups) {
        indexArr.push(g.first, g.items.length);
        totalEntries += g.items.length;
      }
      // W = [1, 4, 2] -> 7 bytes per entry (handles files up to 4 GiB)
      const streamData = new Uint8Array(totalEntries * 7);
      let p = 0;
      for (const g of groups) {
        for (const it of g.items) {
          streamData[p] = 1; // type 1 = uncompressed object at byte offset
          writeUintBE(streamData, p + 1, 4, it.offset);
          writeUintBE(streamData, p + 5, 2, it.gen || 0);
          p += 7;
        }
      }
      const header = latin1ToBytes(
        `${xrefStmNum} 0 obj\n`
        + `<< /Type /XRef /Size ${nextObj} /W [1 4 2] /Index [${indexArr.join(' ')}] `
        + `/Root ${rootRef.num} ${rootRef.gen} R /Info ${infoNum} ${infoGen} R /Prev ${inspector.startXref}${idEntry} /Length ${streamData.length} >>\n`
        + `stream\n`
      );
      const footer = latin1ToBytes(`\nendstream\nendobj\nstartxref\n${xrefOffset}\n%%EOF\n`);
      parts.push(header, streamData, footer);
    }

    return {
      bytes: concatBytes(parts),
      pages: pageRefs.length,
      bookmarks: validOutline.length,
    };
  }

  root.PdfFinish = { finishPdf, encodePdfString };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { finishPdf, encodePdfString };
  }
})(typeof globalThis !== 'undefined' ? globalThis : window);
