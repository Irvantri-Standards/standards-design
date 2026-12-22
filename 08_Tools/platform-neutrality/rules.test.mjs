import test from 'node:test';
import assert from 'node:assert/strict';
import { classify } from './rules.mjs';
import { pairs } from './fixture.mjs';

const all = (line, kind) => [...classify(line, kind)];
const first = (line, kind) => all(line, kind)[0];
const kindOf = { adapter: 'adapter', runner: 'ci', message: 'content' };

test('the six recorded pairs keep their expected result', () => {
  for (const { sample, control } of pairs) {
    for (const s of [sample, control]) {
      assert.deepEqual(all(s.text, kindOf[s.scope] ?? 'code').map(f => f.severity),
        s.expected === 'allow' ? [] : [s.expected], s.text);
    }
  }
});

test('workstation paths block in shared code on every operating system', () => {
  for (const p of ['/home/u/r', '/Users/u/r', 'C:\\Users\\u\\r', 'C:\\\\Users\\\\u']) {
    assert.deepEqual(first(`ROOT='${p}'`, 'code'), { rule: 'fixed-path', severity: 'blocking' }, p);
  }
  assert.equal(first('see https://example.com/home/page', 'code'), undefined);
});

test('host-only modules block and portable process calls go to review', () => {
  for (const line of ['import winreg', 'from msvcrt import getch', 'import fcntl']) {
    assert.equal(first(line, 'code')?.severity, 'blocking', line);
    assert.equal(first(line, 'adapter'), undefined, line);
  }
  for (const line of ['import subprocess', "const x = require('node:child_process')",
    "import { spawn } from 'child_process';", "import 'node:child_process';"]) {
    assert.deepEqual(all(line, 'code'), [{ rule: 'native-import', severity: 'review' }], line);
  }
  // A declared adapter or CI file may start a process without a note.
  for (const kind of ['adapter', 'ci']) assert.equal(first("import 'node:child_process';", kind), undefined, kind);
});

test('a venv path that also handles the Windows layout is allowed', () => {
  assert.equal(first('PY := $(if $(wildcard $(VENV)/bin/python3),a,$(VENV)/Scripts/python.exe)', 'code'), undefined);
  assert.equal(first('\t$(VENV)/bin/python -m pip install x', 'code')?.severity, 'blocking');
  assert.equal(first('X=/home/u/r $(VENV)/Scripts/python.exe $(VENV)/bin/python', 'code')?.rule, 'fixed-path');
});

test('quoted examples in prose and tests go to review, platform names alone to nothing', () => {
  assert.equal(first("REPO='/home/u/r'", 'content').severity, 'review');
  assert.equal(first('    sha256sum -c sums', 'content').severity, 'review');
  assert.equal(first('import winreg', 'test').severity, 'review');
  assert.equal(first('Add .mcp.json in every consumer.', 'content').severity, 'blocking');
  assert.equal(first('Works with Claude and Gemini.', 'content'), undefined);
});

test('a new historical record that quotes a path goes to review', () => {
  assert.equal(first("REPO='/home/u/r'", 'history').severity, 'review');
});
