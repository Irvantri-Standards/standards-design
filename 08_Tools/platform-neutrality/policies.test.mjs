import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { parseStrict } from './source.mjs';
import { checkerDigest, digest, validate } from './contracts.mjs';
import { resolveTrust } from './trust.mjs';

const dir = fileURLToPath(new URL('./policy/', import.meta.url));

const load = prefix => readdirSync(dir).filter(f => f.startsWith(prefix)).map(f => parseStrict(readFileSync(join(dir, f), 'utf8')));

test('every policy file is a pilot or an enforcing policy', () => {
  assert.equal(load('pilot-').length + load('enforcing-').length, readdirSync(dir).length);
});

test('each enforcing policy is valid, has no waiver and differs from its pilot policy only in the mode', () => {
  const pilots = new Map(load('pilot-').map(p => [p.repository, p]));
  const policies = load('enforcing-');
  for (const p of policies) {
    validate('policy', p);
    assert.equal(p.mode, 'enforcing');
    assert.deepEqual(p.waivers, []);
    const pilot = pilots.get(p.repository);
    if (pilot) assert.deepEqual({ ...p, mode: 'report-only' }, pilot);
    else assert.deepEqual([p.repository, p.exclusions, p.excludeUnreadable], ['irvantri-standards/standards-hub', [], []]);
  }
  assert.deepEqual(policies.map(p => p.repository).sort(), ['standards-array-framework', 'standards-design',
    'standards-hub', 'standards-pageworks'].map(r => 'irvantri-standards/' + r));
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

test('each manifest entry matches the policy file it names', () => {
  const root = fileURLToPath(new URL('../../', import.meta.url));
  const manifest = parseStrict(readFileSync(new URL('./trust-manifest.json', import.meta.url), 'utf8'));
  for (const { repository } of manifest.repositories) {
    const { binding, policySource } = resolveTrust(manifest, repository);
    const policy = parseStrict(readFileSync(join(root, policySource.path), 'utf8'));
    assert.deepEqual([policy.repository, policy.mode, digest(policy), checkerDigest],
      [repository, binding.mode, binding.policyDigest, binding.checkerDigest]);
  }
});
