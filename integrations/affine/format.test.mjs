import { test } from 'node:test';
import assert from 'node:assert/strict';
import { assertAccountPrivileges, decodeTable, meetingDate, mergeTables } from './format.mjs';

test('admin and unverifiable accounts cannot be used by the shared bot', () => {
  assert.doesNotThrow(() => assertAccountPrivileges([]));
  assert.doesNotThrow(() => assertAccountPrivileges(['SomeOtherFeature']));
  assert.throws(() => assertAccountPrivileges(['Admin']));
  assert.throws(() => assertAccountPrivileges(['administrator']));
  assert.throws(() => assertAccountPrivileges(undefined));
  assert.doesNotThrow(() => assertAccountPrivileges(['Admin'], true));
  assert.throws(() => assertAccountPrivileges(undefined, true));
});

test('decode uses stored row and column order, not object insertion order', () => {
  const data = {
    'prop:rows.r2.rowId': 'r2', 'prop:rows.r2.order': 'b',
    'prop:rows.r1.rowId': 'r1', 'prop:rows.r1.order': 'a',
    'prop:columns.c2.columnId': 'c2', 'prop:columns.c2.order': 'b',
    'prop:columns.c1.columnId': 'c1', 'prop:columns.c1.order': 'a',
    'prop:cells.r1:c1.text': '上周关键进展：', 'prop:cells.r1:c2.text': 'Completed a test task',
  };
  assert.deepEqual(decodeTable(data), [['上周关键进展：', 'Completed a test task'], ['', '']]);
});
test('empty template is distinguished from actual updates', () => {
  const body = '<!-- unsupported: flavour=affine:table blockId=table1 -->';
  assert.equal(mergeTables(body, new Map([['table1', [['本周重点：', '']]]])).hasUpdates, false);
  const filled = mergeTables(body, new Map([['table1', [['本周重点：', 'Ship a test release']]]]));
  assert.equal(filled.hasUpdates, true);
  assert.match(filled.markdown, /Ship a test release/);
});
test('invisible tables cannot make a visible template count as filled', () => {
  assert.equal(mergeTables('Template', new Map([['hidden', [['本周重点：', 'Hidden']]]])).hasUpdates, null);
});
test('missing table fails instead of claiming it is blank', () => {
  assert.throws(() => mergeTables('<!-- unsupported: flavour=affine:table blockId=missing -->', new Map()));
});
test('declared meeting date takes precedence over title and rejects impossible dates', () => {
  assert.equal(meetingDate('20261208', '会议日期：2026.12.01 20:00'), '2026-12-01');
  assert.equal(meetingDate('20261208', ''), '2026-12-08');
  assert.throws(() => meetingDate('20260231', ''));
  assert.throws(() => meetingDate('Not a dated meeting', ''));
});
