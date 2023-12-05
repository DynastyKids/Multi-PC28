import test from 'node:test';
import assert from 'node:assert/strict';
import { localTime } from '../server/time.js';

test('same UTC instant is displayed in the specified local zone', () => {
  const t = Date.parse('2026-12-06T07:19:30Z') / 1000;
  assert.equal(localTime('ca',t).timeLocal, '2026-12-06 00:19:30 GMT-7');
  assert.equal(localTime('aus10',t).timeLocal, '2026-12-06 18:19:30 GMT+11');
  assert.equal(localTime('hk6',t).timeLocal, '2026-12-06 15:19:30 GMT+8');
  assert.equal(localTime('eu28',t).timeLocal, '2026-12-06 07:19:30 UTC');
});
test('Sydney and Vancouver offsets track daylight saving', () => {
  const t = Date.parse('2026-06-01T00:00:00Z') / 1000;
  assert.match(localTime('aus5',t).timeLocal, /GMT\+10$/);
  assert.match(localTime('ca',t).timeLocal, /GMT-7$/);
  assert.match(localTime('ca',Date.parse('2025-12-01T00:00:00Z') / 1000).timeLocal, /GMT-8$/);
});
test('missing and unsafe values are not converted into dates', () => {
  assert.equal(localTime('aus5',null).timeLocal,null);
  assert.equal(localTime('ca','bad').timeLocal,null);
});
