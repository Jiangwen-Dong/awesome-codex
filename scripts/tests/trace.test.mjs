import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { changeResult, inspectResult } from '../../src/lib/trace.mjs';

const dir = 'public/labs/tool-call/';
const eventFile = dir + '01-provider-event.json';
const event = JSON.parse(readFileSync(eventFile, 'utf8'));
const original = JSON.parse(readFileSync(dir + '02-next-model-request.json', 'utf8'));

test('all 24 browser cases agree with the offline Python checker', (t) => {
  const temp = mkdtempSync(join(tmpdir(), 'trace-test-'));
  t.after(() => rmSync(temp, { recursive: true, force: true }));
  const capture = join(temp, 'request.json');
  const outcomes = new Set();
  for (const id of [event.item.call_id, 'other-call']) {
    for (const copies of [0, 1, 2]) {
      for (const exit of [0, 1]) {
        for (const text of ['tool harness', 'wrong file']) {
          const request = changeResult(original, { id, copies, exit, text });
          const valid = id === event.item.call_id && copies === 1 && exit === 0 && text === 'tool harness';
          const report = inspectResult(event, request);
          assert.equal(report.ok, valid, JSON.stringify({ id, copies, exit, text }));
          outcomes.add(report.title);
          if (valid) assert.deepEqual(original, request);
          writeFileSync(capture, JSON.stringify(request));
          const run = spawnSync('python3', [dir + 'check.py', eventFile, capture], { encoding: 'utf8' });
          assert.equal(run.status, valid ? 0 : 1, run.stderr);
          assert.match(valid ? run.stdout : run.stderr, valid ? /^PASS:/ : /^FAIL:/);
        }
      }
    }
  }
  assert.equal(outcomes.size, 5);
});
