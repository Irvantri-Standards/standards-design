import test from 'node:test';
import assert from 'node:assert/strict';
import { classifyPath } from './paths.mjs';

const rules = [{ pattern: '08_Tools/', kind: 'code' }, { pattern: '08_Tools/tests/', kind: 'test' },
  { pattern: 'Makefile', kind: 'ci' }];

test('the longest pattern wins and unknown paths stay unclassified', () => {
  assert.equal(classifyPath('08_Tools/tests/x.py', rules).kind, 'test');
  assert.equal(classifyPath('08_Tools/x.py', rules).kind, 'code');
  assert.equal(classifyPath('Makefile', rules).kind, 'ci');
  assert.equal(classifyPath('Makefile.bak', rules), null);
  assert.equal(classifyPath('08_Tools', rules), null);
  assert.equal(classifyPath('unknown/x', rules), null);
});
