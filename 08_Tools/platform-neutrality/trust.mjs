// Option A external trust manifest validation and repository binding resolution.
import { requireThat as guard, unique, validate } from './contracts.mjs';
import { parseStrict, readBlob } from './source.mjs';

export function resolveTrust(manifest, repository) {
  try {
    validate('trust-manifest', manifest);
    const repos = unique(manifest.repositories, 'repository');
    const key = String(repository ?? '').toLowerCase();
    const entry = repos.get(key);
    guard(entry && entry.binding.repository === entry.repository, 'trust');
    validate('binding', entry.binding);
    return {
      binding: entry.binding,
      policySource: entry.policySource,
      governanceRevision: manifest.governanceRevision,
    };
  } catch {
    throw new Error('trust');
  }
}

export function loadTrustFromGit(repoDir, manifestRev, repository,
  manifestPath = '08_Tools/platform-neutrality/trust-manifest.json') {
  try {
    const text = readBlob(repoDir, manifestRev, manifestPath);
    return resolveTrust(parseStrict(text), repository);
  } catch {
    throw new Error('trust');
  }
}
