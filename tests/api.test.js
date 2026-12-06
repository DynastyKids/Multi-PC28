import test from 'node:test';
import assert from 'node:assert/strict';
import { createHandler } from '../server/handler.js';
import { allGames } from '../src/games.js';

function response() {
  return { headers: {}, setHeader(k, v) { this.headers[k] = v; }, status(v) { this.statusCode = v; return this; }, json(v) { this.body = v; return this; } };
}
test('returns the latest result and both collections for the requested game', async () => {
  const results = [{ draw: 42 }, { draw: 41 }];
  const handler = createHandler(async game => { assert.equal(game, 'ca'); return { results };  });
  const res = response();
  await handler({ method: 'GET', query: { game: 'ca' } }, res);
  assert.equal(res.statusCode, 200);
  assert.equal(res.body.latest.draw, results[0].draw);
  assert.deepEqual(res.body.results.map(row => row.draw), results.map(row => row.draw));
  assert.equal(res.body.latest.timeZone, 'America/Vancouver');
  assert.equal(res.body.predictions[0].draw, 43);
  assert.equal(res.headers['Cache-Control'], 'no-store');
});
test('returns an empty latest result when there are no draws', async () => {
  const res = response();
  await createHandler(async () => ({ results: [], predictions: [] }))({ method: 'GET', query: { game: 'btc' } }, res);
  assert.equal(res.body.latest, null);
});
test('rejects invalid methods and games before querying', async () => {
  const handler = createHandler(() => { throw new Error('must not query'); });
  const method = response();
  await handler({ method: 'POST', query: { game: 'ca' } }, method);
  assert.equal(method.statusCode, 405);
  assert.equal(method.headers.Allow, 'GET');
  const game = response();
  await handler({ method: 'GET', query: { game: { $ne: 'ca' } } }, game);
  assert.equal(game.statusCode, 404);
});
test('returns a generic error if the database fails', async () => {
  const res = response();
  const original = console.error; console.error = () => {};
  try { await createHandler(async () => { throw new Error('secret'); })({ method: 'GET', query: { game: 'bg' } }, res); }
  finally { console.error = original; }
  assert.equal(res.statusCode, 503);
  assert.deepEqual(res.body, { error: '数据源暂时不可用' });
});

test('every game shown in the single-page interface is supported by the API', async () => {
  assert.equal(allGames.length, 12);
  assert.equal(new Set(allGames.map(game => game.id)).size, allGames.length);
  for (const game of allGames) {
    const res = response();
    await createHandler(async id => { assert.equal(id, game.id); return { results: [] }; })({ method: 'GET', query: { game: game.id } }, res);
    assert.equal(res.statusCode, 200, game.id);
  }
});
