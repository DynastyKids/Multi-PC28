import test from 'node:test';
import assert from 'node:assert/strict';
import { generatePredictions } from '../server/predictions.js';

test('predictions are deterministic and unchanged after the next result arrives', () => {
  const previous = {draw: 10, calc: '1 + 2 + 3', result: 6};
  const before = generatePredictions('ca', [previous]);
  assert.deepEqual(before, generatePredictions('ca', [previous]));
  assert.equal(before[0].draw, 11);
  assert.ok([0, 1].includes(before[0].size));
  assert.ok([0, 1].includes(before[0].odd));
  const after = generatePredictions('ca', [{draw: 11, calc: '2 + 3 + 4', result: 9}, previous]);
  assert.deepEqual(after.find(row => row.draw === 11), before[0]);
});
test('no historical prediction is invented across missing draws', () => {
  const rows = [{draw: 10, calc: '1 + 2 + 3', result: 6}, {draw: 8, calc: '1 + 1 + 1', result: 3}];
  assert.deepEqual(generatePredictions('ca', rows).map(row => row.draw), [11]);
  assert.deepEqual(generatePredictions('ca', []), []);
});
