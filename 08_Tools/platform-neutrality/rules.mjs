// Deterministic line rules (H01 §5.10.3). A platform name alone never matches.
const RULES = [
  ['mandatory-host', /\b(?:add|install|create) \.[a-z]+\.json in every (?:consumer|repository)\b/i],
  ['shell-command', /^\s*sha256sum -c /, 'quotable'],
  ['fixed-path', /(?<![\w.-])(?:\/home\/|\/Users\/)[\w.-]+|\b[A-Za-z]:\\{1,2}Users\\{1,2}|^(?!.*\$\(VENV\)\/Scripts\/python).*\$\(VENV\)\/bin\/python/, 'quotable'],
  ['native-import', /^\s*(?:import|from)\s+(?:winreg|msvcrt|winsound|win32\w*|fcntl|termios)\b/, 'quotable'],
];
// Node's process module works on every host; what it starts needs judgement. Adapters and CI may.
const SPAWN = /(?:^\s*import\b.*\bfrom\s+|^\s*import\s+|\brequire\(\s*)['"](?:node:)?child_process['"]/;
// Often portable, sometimes not: a reviewer decides.
const REVIEW = [
  ['native-import', /^\s*(?:import|from)\s+subprocess\b/],
  ['review', /tee \/tmp\/|tool call in Gemini/],
];

export function* classify(line, kind) {
  if (kind !== 'adapter' && kind !== 'ci') {
    for (const [rule, pattern, quotable] of RULES) {
      if (!pattern.test(line)) continue;
      // Tests hold deliberate counter-examples; prose and records quote them.
      const quoted = kind === 'test' || kind === 'history' || (kind === 'content' && quotable);
      yield { rule, severity: quoted ? 'review' : 'blocking' };
    }
    if (SPAWN.test(line)) yield { rule: 'native-import', severity: 'review' };
  }
  for (const [rule, pattern] of REVIEW) if (pattern.test(line)) yield { rule, severity: 'review' };
}
