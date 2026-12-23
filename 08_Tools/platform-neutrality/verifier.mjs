// Pure Tier A2 invocation verifier (H01 §5.10.1–§5.10.5, REC-A04-094).
import { validate } from './contracts.mjs';

function result(verdict, conclusion, mode, failedStage, subject, repository, openBlockingCount = 0) {
  return { schemaVersion: 1, verdict, conclusion, mode, failedStage, subject, repository, openBlockingCount };
}

export function verifyInvocation({ binding, invocation, report } = {}) {
  const subject = invocation?.subject ?? 'unknown';
  try {
    validate('binding', binding);
  } catch {
    return result('untrusted', 'failure', 'unknown', 'trust', subject, 'unknown', 0);
  }

  const mode = binding.mode;
  const repo = binding.repository;
  const failStage = (stage, openBlockingCount = 0) => (
    mode === 'report-only'
      ? result('incomplete', 'neutral', mode, stage, subject, repo, openBlockingCount)
      : result('rejected', 'failure', mode, stage, subject, repo, openBlockingCount)
  );

  try {
    validate('verifier-input', invocation);
  } catch {
    return failStage('invocation');
  }

  if (invocation.workflowRun.repository.toLowerCase() !== repo
    || invocation.workflowRun.headSha !== invocation.subject) {
    return failStage('subject');
  }

  const expected = invocation.expectedWorkflow;
  const trustedWorkflow = invocation.workflowRun.referencedWorkflows.some(w =>
    w.repository.toLowerCase() === expected.repository
    && w.path === expected.path
    && w.sha === expected.revision);
  if (!trustedWorkflow) {
    return failStage('provenance');
  }

  if (invocation.workflowRun.status !== 'completed'
    || invocation.checkJob.status !== 'completed'
    || invocation.checkJob.name !== expected.jobName) {
    return failStage('execution');
  }
  if (mode === 'enforcing'
    && (invocation.checkJob.conclusion !== 'success' || invocation.workflowRun.conclusion !== 'success')) {
    return failStage('execution');
  }

  if (report == null) return failStage('report');
  try {
    validate('report', report);
  } catch {
    return failStage('report');
  }

  const aligned = report.repository === repo
    && report.subject === invocation.subject
    && report.mode === mode
    && report.checkerRevision === binding.checkerRevision
    && report.policyRevision === binding.policyRevision
    && report.checkerDigest === binding.checkerDigest
    && report.policyDigest === binding.policyDigest;
  if (!aligned) return failStage('report');

  const completeCoverage = report.completion === 'complete'
    && report.stage === 'done'
    && report.missingCount === 0
    && report.scannedCount === report.scanned.length
    && report.excludedCount === report.excluded.length
    && report.scannedCount + report.excludedCount === report.tracked;
  if (!completeCoverage) return failStage('coverage');

  const openBlocking = report.findings.filter(f => f.severity === 'blocking' && f.disposition === 'open');
  if (mode === 'enforcing') {
    if (openBlocking.length > 0 || report.decision !== 'would-allow') {
      return failStage('findings', openBlocking.length);
    }
  } else if (report.decision !== 'preserve') {
    return failStage('report');
  }

  return result('verified', 'success', mode, 'none', invocation.subject, repo, openBlocking.length);
}
