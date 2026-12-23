import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { readTree, parseStrict } from './source.mjs';
import { digest } from './contracts.mjs';

const dir = mkdtempSync(join(tmpdir(), 'pn-'));
after(() => rmSync(dir, { recursive: true, force: true }));
const git = (args, opts = {}) => execFileSync('git', ['-C', dir, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid',
  '-c', 'commit.gpgsign=false', '-c', 'core.autocrlf=false', ...args], { encoding: 'utf8', ...opts }).trim();
const odd = 'a b\né.txt';
git(['init', '-q']);
writeFileSync(join(dir, 'a.txt'), 'committed');
writeFileSync(join(dir, 'b.bin'), Buffer.from([0, 1, 2]));
writeFileSync(join(dir, 'latin.txt'), Buffer.from([0x63, 0xe9]));
if (process.platform !== 'win32') {
  writeFileSync(join(dir, odd), 'x\r\n');
  symlinkSync('/etc/hostname', join(dir, 'link'));
}
git(['add', '-A']);
if (process.platform === 'win32') {
  // NTFS rejects control chars (LF) in filenames and symlinkSync requires elevation;
  // stage the exact same tree entries directly into the Git index so all assertions run.
  const oddOid = git(['hash-object', '-w', '--stdin'], { input: 'x\r\n' });
  const linkOid = git(['hash-object', '-w', '--stdin'], { input: '/etc/hostname' });
  git(['-c', 'core.protectNTFS=false', 'update-index', '--add', '-z', '--index-info'],
    { input: `100644 ${oddOid}\t${odd}\x00120000 ${linkOid}\tlink\x00` });
}
git(['update-index', '--add', '--cacheinfo', `160000,${'1'.repeat(40)},sub`]);
git(['commit', '-qm', 'fixture']);
const commit = git(['rev-parse', 'HEAD']);
writeFileSync(join(dir, 'a.txt'), 'edited after the commit');

test('inventory covers every tracked entry from the commit, not the working copy', () => {
  const r = readTree(dir, commit);
  assert.equal(r.tree, git(['rev-parse', commit + '^{tree}']));
  assert.deepEqual(r.inventory.map(e => e.path).sort(), [odd, 'a.txt', 'b.bin', 'latin.txt', 'link', 'sub'].sort());
  assert.deepEqual(r.unreadable.map(u => [u.path, u.reason]).sort(),
    [['b.bin', 'binary'], ['latin.txt', 'encoding'], ['link', 'symlink'], ['sub', 'submodule']]);
  assert.equal(r.files.find(f => f.path === 'a.txt').text, 'committed');
  assert.equal(r.files.find(f => f.path === odd).text, 'x\r\n');
  for (const f of r.files) assert.equal(r.inventory.find(e => e.path === f.path).hash, digest(f.text));
});

test('a missing or unsafe commit is an error', () => {
  assert.throws(() => readTree(dir, '0'.repeat(40)), /subject/);
  assert.throws(() => readTree(dir, 'HEAD'), /subject/);
  assert.throws(() => readTree(dir, '--help'), /subject/);
});

test('parseStrict rejects duplicate keys and accepts repeats across objects', () => {
  assert.throws(() => parseStrict('{"mode":"enforcing","mode":"report-only"}'), /duplicate/);
  assert.throws(() => parseStrict('{"a":{"b":1,"\\u0062":2}}'), /duplicate/);
  assert.deepEqual(parseStrict('[{"a":"{\\"a\\":1}"},{"a":"a"}]'), [{ a: '{"a":1}' }, { a: 'a' }]);
  assert.throws(() => parseStrict('{'), SyntaxError);
});
