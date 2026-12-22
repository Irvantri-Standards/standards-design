// No paths, workflow inputs or real policy bindings are accepted.
import { fixture, pairs } from './fixture.mjs';
import { supervise } from './checker.mjs';

for (const mode of ['report-only', 'enforcing']) {
  for (const prior of ['pass', 'fail']) {
    for (const { id, sample, control } of pairs) {
      for (const [variant, excerpt] of Object.entries({ sample, control })) {
        const input = fixture(excerpt, mode, prior);
        const { binding, policy, profile } = input;
        console.log(JSON.stringify({ id, variant, binding, policy, profile, report: supervise(input) }));
      }
    }
    const input = fixture(undefined, mode, prior);
    delete input.profile;
    console.log(JSON.stringify({ id: 'no-profile', report: supervise(input) }));
  }
}
