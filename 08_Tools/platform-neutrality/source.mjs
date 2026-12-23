// Read a committed Git tree as data. The working copy is never opened.
import { spawnSync } from 'node:child_process';
import { digest, requireThat } from './contracts.mjs';

function git(repoDir, args, input) {
  const r = spawnSync('git', ['-C', repoDir, ...args], { input, maxBuffer: 1024 ** 3 });
  requireThat(!r.error && r.status === 0, 'subject');
  return r.stdout;
}

const utf8 = bytes => new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);

export function readBlob(repoDir, commit, path) {
  requireThat(/^[0-9a-f]{40}$/.test(commit), 'subject');
  requireThat(typeof path === 'string' && path.length > 0 && !path.startsWith('/') && !path.startsWith(':')
    && !path.includes('\0') && !path.split('/').some(seg => seg === '.' || seg === '..'), 'subject');
  return utf8(git(repoDir, ['show', `${commit}:${path}`]));
}

export function readTree(repoDir, commit) {
  requireThat(/^[0-9a-f]{40}$/.test(commit), 'subject');
  const tree = utf8(git(repoDir, ['rev-parse', '--verify', commit + '^{tree}'])).trim();
  const entries = utf8(git(repoDir, ['ls-tree', '-r', '-z', '--full-tree', commit]))
    .split('\0').filter(Boolean).map(row => {
      const tab = row.indexOf('\t');
      const [mode, , oid] = row.slice(0, tab).split(' ');
      return { mode, oid, path: row.slice(tab + 1) };
    });
  const regular = entries.filter(e => e.mode === '100644' || e.mode === '100755');
  const out = git(repoDir, ['cat-file', '--batch'], regular.map(e => e.oid + '\n').join(''));
  const blobs = new Map();
  let at = 0;
  for (const e of regular) {
    const end = out.indexOf(10, at);
    const [oid, type, size] = out.subarray(at, end).toString().split(' ');
    requireThat(oid === e.oid && type === 'blob', 'subject');
    blobs.set(e.path, out.subarray(end + 1, end + 1 + Number(size)));
    at = end + Number(size) + 2;
  }
  const inventory = [], files = [], unreadable = [];
  for (const { mode, oid, path } of entries) {
    let text, reason = { '120000': 'symlink', '160000': 'submodule' }[mode];
    if (!reason) {
      const bytes = blobs.get(path);
      if (bytes.includes(0)) reason = 'binary';
      else try { text = utf8(bytes); } catch { reason = 'encoding'; }
    }
    inventory.push({ path, hash: digest(text ?? oid) });
    if (reason) unreadable.push({ path, reason });
    else files.push({ path, text });
  }
  return { tree, inventory, files, unreadable };
}

// JSON.parse keeps the last of two equal keys. Refuse the document instead.
export function parseStrict(json) {
  const value = JSON.parse(json); // Syntax is checked first, so the scan below can be simple.
  const stack = [];
  for (const [token, string, colon] of json.matchAll(/("(?:[^"\\]|\\.)*")(\s*:)?|[{}[\]]/g)) {
    if (token === '{' || token === '[') stack.push(new Set());
    else if (token === '}' || token === ']') stack.pop();
    else if (colon) {
      const key = JSON.parse(string);
      requireThat(!stack.at(-1).has(key), 'duplicate');
      stack.at(-1).add(key);
    }
  }
  return value;
}
