// publish.upload() accepts a str path as well as a pathlib.Path (a job passed a str and every upload failed with
// "'str' object has no attribute 'suffix'"). Runs upload() on a str video path: it must reach its own refusal, not crash.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const scripts = join(dirname(fileURLToPath(import.meta.url)), '..', 'skills', 'brand-deck', 'scripts');
const py = [
  'import sys, types',
  'sys.path.insert(0, sys.argv[1])',
  'import publish',
  'publish.upload("clip.mp4")',
].join('\n');

test('upload takes a str path and reaches its image-only refusal', () => {
  const r = spawnSync('python3', ['-c', py, scripts], { encoding: 'utf8' });
  const out = (r.stdout || '') + (r.stderr || '');
  assert.doesNotMatch(out, /has no attribute 'suffix'/);
  assert.match(out, /takes images only/);
});
