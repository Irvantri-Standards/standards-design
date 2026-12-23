import test from 'node:test';
import assert from 'node:assert/strict';
import { fixture, pairs, path, repository, waiverAuthority } from './fixture.mjs';
import { check, supervise } from './checker.mjs';
import { digest, validate } from './contracts.mjs';

function bind(x) {
  x.binding.policyDigest = digest(x.policy);
  return x;
}

for (const { id, sample, control } of pairs) {
  for (const variant of [sample, control]) {
    test(id + ' ' + variant.expected, () => {
      const report = check(fixture(variant));
      validate('report', report);
      assert.equal(report.completion, 'complete');
      assert.deepEqual(report.findings.map(f => f.severity),
        variant.expected === 'allow' ? [] : [variant.expected]);
    });
  }
}

function waive(x) {
  x.profile.waiverRefs.push('W1');
  x.policy.waivers.push({ id: 'W1', approval: 'REC-A04-999', repository, path,
    operation: 'verify', rule: 'mandatory-host', from: '2026-12-22', through: '2026-12-22' });
  x.waiverRecords = [waiverAuthority()];
  return bind(x);
}

const failures = {
  deleted: x => { delete x.profile; },
  invalid: x => { x.profile.extra = true; bind(x); },
  mismatch: x => { x.profile.expectedMode = x.binding.mode === 'enforcing' ? 'report-only' : 'enforcing'; bind(x); },
  policy: x => { x.policy.policyVersion = 'unknown'; bind(x); },
  downgrade: x => { x.policy.mode = 'other'; },
  checker: x => { x.binding.checkerDigest = '0'.repeat(64); },
  coverage: x => { x.files = []; },
  changed: x => { x.files[0].text = 'changed'; },
  duplicate: x => { x.run.inventory.push(x.run.inventory[0]); },
  traversal: x => { x.run.inventory[0].path = '../escape'; },
  unsolicited: x => { x.files.push({ path: 'other', text: '' }); },
  selfExclusion: x => { x.profile.paths[0].kind = 'vendor'; },
  selfWaiver: x => { x.profile.waiverRefs = ['fake']; bind(x); },
  unknownDecision: x => { x.profile.decisions = []; bind(x); },
  expired: x => { waive(x); x.run.date = '2026-12-23'; },
  premature: x => { waive(x); x.run.date = '2026-12-21'; },
  wrongDate: x => { waive(x); x.policy.waivers[0].from = '2026-02-31'; bind(x); },
};
for (const field of ['repository','path','operation','rule']) {
  failures['waiver-' + field] = x => { waive(x); x.policy.waivers[0][field] += 'X'; bind(x); };
}
for (const mode of ['report-only', 'enforcing']) {
  for (const prior of ['pass', 'fail']) {
    const prefix = mode + '/' + prior + ' ';
    const blocked = mode === 'enforcing' ? 'fail' : prior;
    const input = () => fixture(pairs[0].sample, mode, prior);
    for (const [name, change] of Object.entries(failures)) {
      test(prefix + name, () => {
        const x = input();
        change(x);
        const r = supervise(x);
        assert.equal(r.mode, mode);
        assert.equal(r.outcome, blocked);
        assert.equal(r.completion, 'incomplete');
        assert.notEqual(r.stage, 'done');
      });
    }
    for (const [name, engine] of Object.entries({
      crash: () => { throw Error('private detail'); }, absent: () => null,
      forged: () => check(fixture()), malformed: () => ({})
    })) {
      test(prefix + name, () => {
        const receipt = supervise(input(), engine);
        assert.equal(receipt.completion, 'incomplete');
        assert.equal(receipt.outcome, blocked);
        assert.ok(!JSON.stringify(receipt).includes('private detail'));
      });
    }
    test(prefix + 'complete blocker, clean control, exact waiver and unrelated blocker', () => {
      const x = input();
      const r = supervise(x);
      assert.equal(r.completion, 'complete');
      assert.equal(r.outcome, blocked);
      assert.equal(supervise(fixture(undefined, mode, prior)).outcome, prior);
      const w = supervise(waive(x));
      assert.equal(w.completion, 'complete');
      assert.equal(w.findings[0].disposition, 'waived');
      assert.equal(w.findings[0].waiver, 'REC-A04-999');
      assert.equal(w.outcome, prior);
      x.files[0].text += '\n' + pairs[1].sample.text;
      x.run.inventory[0].hash = digest(x.files[0].text);
      assert.equal(supervise(x).outcome, blocked);
    });
  }
}

test('no authority fails closed even with an advisory profile', () => {
  for (const binding of [null, {}, { ...fixture().binding, approval: '' }]) {
    const r = supervise({ ...fixture(), binding });
    assert.equal(r.stage, 'trust');
    assert.equal(r.outcome, 'fail');
  }
});

test('advisory profile cannot downgrade enforcing mode or select a new revision', () => {
  for (const field of ['expectedMode', 'checkerRevision', 'policyRevision', 'policyVersion']) {
    const x = fixture(undefined, 'enforcing');
    x.profile[field] = field === 'expectedMode' ? 'report-only' : '0'.repeat(40);
    const r = supervise(bind(x));
    assert.equal(r.mode, 'enforcing');
    assert.equal(r.stage, 'profile');
    assert.equal(r.outcome, 'fail');
  }
});

test('unclassified files are shared and evidence never includes source excerpts', () => {
  const x = fixture({ scope: 'shared', text: 'import exec from "node:child_process" // private detail' });
  x.profile.paths = [];
  const r = supervise(bind(x));
  assert.equal(r.findings[0].rule, 'native-import');
  assert.ok(!JSON.stringify(r).includes('private detail'));
});

test('approved history exclusion reconciles and cannot cover shared code', () => {
  const x = fixture();
  x.profile.paths[0].kind = 'history';
  x.policy.exclusions = [{ pattern: path, reason: 'immutable-record' }];
  x.policy.scopes = [{ pattern: path, kind: 'history' }];
  x.files = [];
  const r = supervise(bind(x));
  assert.equal(r.completion, 'complete');
  assert.equal(r.scanned.length + r.excluded.length, r.tracked);
  x.profile.paths[0].kind = 'code';
  assert.equal(supervise(bind(x)).stage, 'exclusion');
});

test('unresolved classification goes to review', () => {
  const x = fixture(undefined, 'enforcing');
  x.profile.decisions[0].disposition = 'unresolved';
  const r = supervise(bind(x));
  assert.equal(r.findings[0].severity, 'review');
  assert.equal(r.outcome, 'pass');
});

test('all rules on a line are evaluated independently of a waiver', () => {
  const x = waive(fixture(pairs[0].sample, 'enforcing'));
  x.files[0].text += ' ' + pairs[3].sample.text;
  x.run.inventory[0].hash = digest(x.files[0].text);
  const r = supervise(x);
  assert.deepEqual(r.findings.map(f => f.disposition), ['waived', 'open']);
  assert.equal(r.outcome, 'fail');
});

for (const mode of ['report-only', 'enforcing']) {
  test(mode + ' isolated native call, missing contract and unavailable evidence', () => {
    const x = fixture({ scope: 'adapter', text: 'import exec from "node:child_process"' }, mode);
    assert.deepEqual(supervise(x).findings, []);
    for (const key of ['subject','environment','result']) {
      const copy = structuredClone(x);
      copy.run.evidence[0][key] = 'other';
      const r = supervise(copy);
      validate('report', r);
      assert.equal(r.stage, 'contract-evidence');
      assert.deepEqual(r.missing, [path]);
    }
    x.profile.adapters[0].tests = [];
    const r = supervise(bind(x));
    assert.equal(r.completion, 'complete');
    assert.equal(r.findings[0].rule, 'missing-contract');
    assert.equal(r.outcome, mode === 'enforcing' ? 'fail' : 'pass');
  });
  test(mode + ' reject tampered results', () => {
    const x = fixture(pairs[0].sample, mode);
    for (const patch of [{ scanned: [] }, { prior: 'fail' }, { subject: '0'.repeat(40) },
      { checkerRevision: '0'.repeat(40) }, { environment: 'other' },
      { outcome: mode === 'enforcing' ? 'pass' : 'fail' }]) {
      const r = supervise(x, input => ({ ...check(input), ...patch }));
      assert.equal(r.stage, 'report');
      assert.equal(r.completion, 'incomplete');
      assert.equal(r.outcome, mode === 'enforcing' ? 'fail' : 'pass');
    }
  });
}

test('waiver labels cannot be forged by a report', () => {
  const r = supervise(fixture(pairs[0].sample, 'enforcing'), input => {
    const result = check(input);
    Object.assign(result.findings[0], { disposition: 'waived', waiver: 'invented' });
    return { ...result, outcome: 'pass', decision: 'would-allow' };
  });
  assert.equal(r.stage, 'report');
  assert.equal(r.outcome, 'fail');
});

test('counts are checked and incomplete scans receive no coverage credit', () => {
  const r = supervise(fixture(), input => ({ ...check(input), scannedCount: 0 }));
  assert.equal(r.stage, 'report');
  assert.equal(r.scannedCount, 0);
  assert.equal(r.missingCount, r.tracked);
  assert.equal(r.excludedCount, 0);
});

test('historical pairs retain the expected identities and contrasting controls', () => {
  assert.deepEqual(pairs.map(p => p.id), ['PN-01','PN-02','PN-03','PN-04','PN-05','PN-06']);
  assert.deepEqual(pairs.map(p => p.sample.expected),
    ['blocking','blocking','blocking','blocking','review','review']);
  assert.ok(pairs.every(p => p.control.expected === 'allow'));
});

const extra = (x, name, text) => {
  x.run.inventory.push({ path: name, hash: digest(text) });
  x.files.push({ path: name, text });
  return x;
};

test('directory rules cover many files and several operations in one environment', () => {
  const x = extra(fixture(), 'tools/a(1).mjs', 'ok');
  x.profile.operations.push({ ...x.profile.operations[0], id: 'build' });
  x.profile.decisions.push({ ...x.profile.decisions[0], id: 'D2', operation: 'build' });
  x.profile.paths.push({ pattern: 'tools/', kind: 'code', operation: 'build', decision: 'D2' });
  x.run.operations = ['verify', 'build'];
  const r = check(bind(x));
  assert.equal(r.completion, 'complete');
  assert.deepEqual(r.scanned, [path, 'tools/a(1).mjs']);
});

test('a run cannot leave out an operation of its environment', () => {
  const x = fixture();
  x.profile.operations.push({ ...x.profile.operations[0], id: 'build' });
  assert.throws(() => check(bind(x)), /context/);
});

test('only the policy can relax a path from shared code', () => {
  for (const kind of ['adapter', 'ci', 'content', 'test', 'vendor', 'generated', 'history']) {
    const x = fixture(pairs[0].sample);
    x.profile.paths[0].kind = kind;
    assert.throws(() => check(bind(x)), /scope/, kind);
  }
});

test('a policy exclusion cannot cover a path the profile keeps shared', () => {
  const x = fixture();
  x.policy.exclusions = [{ pattern: 'demo/', reason: 'generated' }];
  x.files = [];
  assert.throws(() => check(bind(x)), /exclusion/);
});

test('unreadable entries are listed with a reason or fail coverage', () => {
  const x = fixture();
  x.run.inventory.push({ path: 'logo.png', hash: digest('oid') });
  x.unreadable = [{ path: 'logo.png', reason: 'binary' }];
  assert.throws(() => check(x), /coverage/);
  x.policy.excludeUnreadable = ['binary'];
  const r = supervise(bind(x));
  assert.equal(r.completion, 'complete');
  assert.deepEqual(r.excluded, [{ path: 'logo.png', reason: 'binary' }]);
});

test('a report cannot move a scanned path into the excluded list', () => {
  const r = supervise(fixture(), input => ({ ...check(input), scanned: [], scannedCount: 0,
    excluded: [{ path, reason: 'binary' }], excludedCount: 1 }));
  assert.equal(r.stage, 'report');
});
