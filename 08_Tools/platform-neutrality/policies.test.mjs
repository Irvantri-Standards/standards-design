import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { parseStrict } from './source.mjs';
import { validate } from './contracts.mjs';

const dir = fileURLToPath(new URL('./policy/', import.meta.url));

const load = prefix => readdirSync(dir).filter(f => f.startsWith(prefix)).map(f => parseStrict(readFileSync(join(dir, f), 'utf8')));

test('every policy file is a pilot policy or the enforcing standards-hub policy', () => {
  assert.equal(load('pilot-').length + load('enforcing-').length, readdirSync(dir).length);
  const [hub, ...others] = load('enforcing-');
  validate('policy', hub);
  assert.deepEqual([hub.repository, hub.mode, hub.waivers, hub.exclusions, others],
    ['irvantri-standards/standards-hub', 'enforcing', [], [], []]);
});

test('each pilot policy is valid, report-only and names one repository', () => {
  const policies = load('pilot-');
  for (const p of policies) {
    validate('policy', p);
    assert.equal(p.mode, 'report-only');
    assert.deepEqual(p.waivers, []);
  }
  assert.deepEqual(policies.map(p => p.repository).sort(), ['standards-array-framework', 'standards-design',
    'standards-mcp', 'standards-pageworks'].map(r => 'irvantri-standards/' + r));
});
