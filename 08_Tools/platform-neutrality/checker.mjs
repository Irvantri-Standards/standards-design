import { checkerDigest, digest, requireThat as guard, unique, validDate, validate } from './contracts.mjs';
import { classifyPath } from './paths.mjs';

function authority({ binding: b, policy, run }) {
  validate('binding', b);
  guard(b.repository === run.repository && ['pass', 'fail'].includes(run.prior), 'context');
  guard(checkerDigest === b.checkerDigest && digest(policy) === b.policyDigest, 'integrity');
  validate('policy', policy);
  guard(policy.repository === b.repository && policy.mode === b.mode, 'policy');
}

function mappings({ binding: b, profile, policy, run }) {
  validate('profile', profile);
  guard(profile.expectedMode === b.mode
    && profile.repository === b.repository && profile.policyVersion === policy.policyVersion
    && profile.policyRevision === b.policyRevision && profile.checkerRevision === b.checkerRevision, 'profile');
  const envs = unique(profile.environments, 'id');
  const ops = unique(profile.operations, 'id');
  const decisions = unique(profile.decisions, 'id');
  const paths = unique(profile.paths, 'pattern');
  const adapters = unique(profile.adapters, 'path');
  const here = [...ops.values()].filter(op => op.environment === run.environment).map(op => op.id);
  guard(envs.has(run.environment) && here.length > 0
    && digest([...run.operations].sort()) === digest(here.sort()), 'context');
  for (const op of ops.values()) guard(envs.has(op.environment), 'environment');
  for (const d of decisions.values()) guard(ops.has(d.operation), 'decision');
  for (const p of paths.values()) {
    guard(ops.has(p.operation) && decisions.get(p.decision)?.operation === p.operation, 'decision');
    // Shared code is the only kind a profile may claim by itself.
    guard(p.kind === 'code' || policy.scopes.some(s => s.pattern === p.pattern && s.kind === p.kind), 'scope');
    guard((p.kind === 'adapter') === adapters.has(p.pattern), 'adapter');
  }
  for (const pattern of adapters.keys()) guard(paths.has(pattern), 'adapter');
  return { rules: profile.paths, adapters, decisions };
}

// Both the engine and the supervisor derive exclusions from trusted inputs.
function exclusions({ policy, run, unreadable }, rules) {
  unique(policy.exclusions, 'pattern');
  const unread = unique(unreadable, 'path');
  const inventory = unique(run.inventory, 'path');
  for (const path of unread.keys()) guard(inventory.has(path), 'inventory');
  const excluded = [];
  for (const path of inventory.keys()) {
    const approved = classifyPath(path, policy.exclusions);
    if (approved) {
      guard(['vendor', 'generated', 'history'].includes(classifyPath(path, rules)?.kind), 'exclusion');
      excluded.push({ path, reason: approved.reason });
    } else if (unread.has(path)) {
      guard(policy.excludeUnreadable.includes(unread.get(path).reason), 'coverage');
      excluded.push({ path, reason: unread.get(path).reason });
    }
  }
  return excluded;
}

// Narrow, contextual fixture rules. No inferred finding from a platform token alone.
function* classify(line, kind) {
  const shared = kind !== 'adapter' && kind !== 'ci';
  if (shared && /Add \.mcp\.json in every consumer/.test(line)) yield 'mandatory-host';
  if (shared && /^\s*sha256sum -c /.test(line)) yield 'shell-command';
  if (shared && /\$\(VENV\)\/bin\/python|REPO\s*=\s*['"]\/home\//.test(line)) yield 'fixed-path';
  if (shared && /^\s*import .*from ['"]node:child_process['"]/.test(line)) yield 'native-import';
  if (/tee \/tmp\/|tool call in Gemini/.test(line)) yield 'review';
}

function inspect(text, path, kind, operation, adapter, evidence, run) {
  const findings = [];
  function add(rule, line) {
    const review = rule === 'review';
    findings.push({ rule, path, operation, line, evidence: digest(text),
      severity: review ? 'review' : 'blocking', disposition: review ? 'review' : 'open', waiver: 'none' });
  }
  text.split(/\r?\n/).forEach((line, i) => {
    for (const rule of classify(line, kind)) add(rule, i + 1);
  });
  if (adapter && !adapter.tests.length) add('missing-contract', 1);
  for (const id of (evidence && adapter?.tests) || []) {
    const ev = evidence.get(id);
    guard(ev?.subject === run.subject && ev.environment === run.environment
      && ev.result === 'pass', 'contract-evidence');
  }
  return findings;
}

function applyWaivers({ profile, policy, run }, findings) {
  const waivers = unique(policy.waivers, 'id');
  for (const id of profile.waiverRefs) {
    const w = waivers.get(id);
    guard(w && w.repository === run.repository && validDate(run.date) && validDate(w.from)
      && validDate(w.through) && w.from <= run.date && run.date <= w.through, 'waiver');
    const matches = findings.filter(f => f.path === w.path && f.rule === w.rule
      && f.operation === w.operation && f.disposition === 'open');
    guard(matches.length > 0, 'waiver');
    for (const f of matches) {
      f.disposition = 'waived';
      f.waiver = id;
    }
  }
}

function header({ binding: b, run, policy, profile }) {
  return { schemaVersion: 1, prototype: true, repository: run.repository,
    subject: run.subject, tree: run.tree, operations: run.operations, policyVersion: policy?.policyVersion,
    environment: run.environment, prior: run.prior,
    mode: b.mode, checkerRevision: b.checkerRevision, policyRevision: b.policyRevision,
    checkerDigest: b.checkerDigest, policyDigest: b.policyDigest, profileDigest: digest(profile ?? null),
    inventoryDigest: digest(run.inventory), tracked: run.inventory.length };
}

function decision(mode, prior, blocked) {
  if (mode === 'report-only') return { outcome: prior, decision: 'preserve' };
  return { outcome: blocked ? 'fail' : prior, decision: blocked ? 'would-fail' : 'would-allow' };
}

export function check(input) {
  authority(input);
  const { rules, adapters, decisions } = mappings(input);
  const { run, files, policy } = input;
  const inventory = unique(run.inventory, 'path');
  const blobs = unique(files, 'path');
  const excluded = exclusions(input, rules);
  const skipped = new Set(excluded.map(e => e.path));
  const evidence = unique(run.evidence, 'id');
  const findings = [], scanned = [];
  for (const p of blobs.keys()) guard(inventory.has(p), 'inventory');
  for (const [path, { hash }] of inventory) {
    if (skipped.has(path)) {
      guard(!blobs.has(path), 'exclusion');
      continue;
    }
    const mapping = classifyPath(path, rules);
    const text = blobs.get(path)?.text;
    guard(typeof text === 'string' && digest(text) === hash, 'coverage');
    const operation = mapping?.operation ?? 'unmapped';
    const adapter = mapping && adapters.get(mapping.pattern);
    scanned.push(path);
    findings.push(...inspect(text, path, mapping?.kind ?? 'code', operation, adapter,
      run.operations.includes(operation) ? evidence : null, run));
    if (mapping && decisions.get(mapping.decision).disposition === 'unresolved') {
      findings.push({ path, operation, rule: 'dependency', line: 1,
        severity: 'review', disposition: 'review', waiver: 'none', evidence: hash });
    }
  }
  applyWaivers(input, findings);
  const report = { ...header(input), completion: 'complete', stage: 'done',
    scanned, excluded, missing: [], findings,
    scannedCount: scanned.length, excludedCount: excluded.length, missingCount: 0,
    ...decision(policy.mode, run.prior, findings.some(f => f.disposition === 'open')) };
  validate('report', report);
  return report;
}

// Simulate the independent caller. It owns prior outcome and the trusted binding.
export function supervise(input, engine = check) {
  const { binding, run } = input;
  let validBinding = false;
  try { validate('binding', binding); validBinding = true; } catch { /* No trusted mode. */ }
  const trusted = validBinding && run != null
    && binding?.repository === run?.repository && ['pass','fail'].includes(run?.prior);
  if (!trusted) return { prototype: true, completion: 'incomplete', stage: 'trust', outcome: 'fail' };
  let stage = 'trust';
  try {
    authority(input);
    stage = 'profile';
    const { rules } = mappings(input);
    stage = 'execution';
    const r = engine(structuredClone(input));
    stage = 'report';
    validate('report', r);
    const expected = header(input);
    guard(Object.keys(expected).every(k => digest(expected[k] ?? null) === digest(r[k] ?? null)), 'report');
    const covered = new Set([...r.scanned, ...r.excluded.map(e => e.path)]);
    guard(r.completion === 'complete' && r.stage === 'done' && !r.missing.length
      && digest(r.excluded) === digest(exclusions(input, rules))
      && r.scannedCount === r.scanned.length && r.excludedCount === r.excluded.length
      && r.missingCount === 0 && covered.size === r.tracked && r.scanned.length + r.excluded.length === r.tracked
      && run.inventory.every(e => covered.has(e.path)), 'report');
    guard(r.findings.every(f => r.scanned.includes(f.path)
      && f.operation === (classifyPath(f.path, rules)?.operation ?? 'unmapped')
      && f.line > 0 && f.evidence === run.inventory.find(e => e.path === f.path)?.hash
      && (f.severity === 'review') === (f.disposition === 'review')
      && (f.disposition === 'waived') === (f.waiver !== 'none')), 'report');
    // Rebuild waiver disposition from the trusted catalog instead of trusting report labels.
    const findings = r.findings.map(f => ({ ...f, waiver: 'none',
      disposition: f.severity === 'review' ? 'review' : 'open' }));
    applyWaivers(input, findings);
    guard(digest(findings) === digest(r.findings), 'report');
    const result = decision(binding.mode, run.prior, r.findings.some(f => f.disposition === 'open'));
    guard(r.outcome === result.outcome && r.decision === result.decision, 'report');
    return r;
  } catch (error) {
    const allowed = ['profile','policy','inventory','coverage','waiver','contract-evidence','adapter',
      'decision','context','operation','scope','environment','integrity','duplicate','exclusion','report'];
    if (engine === check && allowed.includes(error?.message)) stage = error.message;
    const receipt = { prototype: true, mode: binding.mode, prior: run.prior, completion: 'incomplete',
      stage, ...decision(binding.mode, run.prior, true) };
    // No scan credit from a failed engine. Never echo malformed inventory or raw errors.
    try {
      const report = { ...header(input), ...receipt, scanned: [], excluded: [], findings: [],
        scannedCount: 0, excludedCount: 0, missingCount: run.inventory.length,
        missing: run.inventory.map(e => e.path) };
      validate('report', report);
      return report;
    } catch {
      return receipt;
    }
  }
}
