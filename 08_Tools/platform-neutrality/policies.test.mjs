import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { parseStrict } from './source.mjs';
import { validate } from './contracts.mjs';

const dir = fileURLToPath(new URL('./policy/', import.meta.url));

test('each pilot policy is valid, report-only and names one repository', () => {
  const policies = readdirSync(dir).map(f => parseStrict(readFileSync(join(dir, f), 'utf8')));
  for (const p of policies) {
    validate('policy', p);
    assert.equal(p.mode, 'report-only');
    assert.deepEqual(p.waivers, []);
  }
  assert.deepEqual(policies.map(p => p.repository).sort(), ['standards-array-framework', 'standards-design',
    'standards-mcp', 'standards-pageworks'].map(r => 'irvantri-standards/' + r));
});
