// Synthetic inputs only. In production the change under test cannot issue bindings.
import { readFileSync } from 'node:fs';
import { digest, checkerDigest } from './contracts.mjs';

export const pairs = JSON.parse(readFileSync(new URL('pairs.json', import.meta.url)));
export const repository = 'example/fixture';
export const path = 'demo/tool.txt';

export function fixture(sample = pairs[0].control, mode = 'report-only', prior = 'pass') {
  const base = { schemaVersion: 1, repository };
  const pins = { checkerRevision: 'a'.repeat(40), policyRevision: 'b'.repeat(40) };
  const kind = { adapter: 'adapter', runner: 'ci', message: 'content' }[sample.scope] ?? 'code';
  const policy = { ...base, mode, policyVersion: 'pilot-v1', exclusions: [], excludeUnreadable: [], waivers: [],
    scopes: kind === 'code' ? [] : [{ pattern: path, kind }] };
  const profile = {
    ...base, ...pins, policyVersion: policy.policyVersion, expectedMode: mode,
    environments: [{ id: 'sandbox', os: 'synthetic', runtime: 'node22', host: 'text', runner: 'local' }],
    operations: [{ id: 'verify', environment: 'sandbox', capability: 'read',
      optional: false, acceptance: 'Return the same evidence after relocation.' }],
    paths: [{ pattern: path, kind, operation: 'verify', decision: 'D1' }],
    decisions: [{ id: 'D1', operation: 'verify', boundary: 'fixture', rationale: 'exercise the contract',
      alternative: 'safe stop', authority: 'example-only', disposition: 'isolated' }],
    adapters: kind === 'adapter' ? [{ path, input: 'root', output: 'status', error: 'invalid',
      unsupported: 'stop', tests: ['relocation'] }] : [],
    waiverRefs: [],
  };
  const binding = { ...base, ...pins, mode, approval: 'synthetic-only', checkerDigest,
    policyDigest: digest(policy) };
  const subject = 'c'.repeat(40);
  const run = { repository, subject, tree: 'd'.repeat(40), environment: 'sandbox',
    operations: ['verify'], prior, date: '2026-12-22', inventory: [{ path, hash: digest(sample.text) }],
    evidence: [{ id: 'relocation', environment: 'sandbox', subject, result: 'pass' }] };
  return { binding, policy, profile, run, files: [{ path, text: sample.text }], unreadable: [], waiverRecords: [] };
}

export function waiverAuthority(overrides = {}) {
  return {
    code: 'REC-A04-999',
    status: 'Approved',
    date: '2026-12-22',
    expiry: '2027-01-20',
    owner: 'Hary Irfantri',
    approver: 'Hary Irfantri',
    durationBasis: 'standard',
    renewalCount: 0,
    entries: [{
      id: 'W1',
      repository,
      path,
      operation: 'verify',
      rule: 'mandatory-host',
      from: '2026-12-22',
      through: '2026-12-22',
    }],
    ...overrides,
  };
}
