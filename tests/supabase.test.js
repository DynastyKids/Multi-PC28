import test from 'node:test';
import assert from 'node:assert/strict';
import { createSupabaseReader } from '../server/supabase.js';
import { getGameData } from '../server/db.js';

test('queries the selected game without placing credentials in the URL', async () => {
  let request;
  const read = createSupabaseReader('https://project.supabase.co/rest/v1/', 'sb_secret_example', async (url, options) => {
    request = { url, options };
    return { ok: true, json: async () => [{ game: 'ca', draw: 123, time: 1796541990 }] };
  });
  const data = await read('ca');
  assert.equal(data.results[0].draw, 123);
  assert.equal(request.url.origin, 'https://project.supabase.co');
  assert.equal(request.url.pathname, '/rest/v1/results');
  assert.equal(request.url.searchParams.get('game'), 'eq.ca');
  assert.equal(request.url.searchParams.get('order'), 'draw.desc');
  assert.equal(request.url.searchParams.get('limit'), '50');
  assert.equal(request.options.headers.apikey, 'sb_secret_example');
  assert.equal(request.options.headers.Authorization, undefined);
  assert.equal(request.options.redirect, 'error');
  assert.ok(!request.url.href.includes('sb_secret_example'));
});
test('supports legacy service-role JWTs and rejects unsafe project URLs', async () => {
  let headers;
  const read = createSupabaseReader('https://project.supabase.co', 'legacy.jwt.token', async (_, options) => {
    headers = options.headers;
    return { ok: true, json: async () => [] };
  });
  assert.deepEqual(await read('btc'), { results: [] });
  assert.equal(headers.Authorization, 'Bearer legacy.jwt.token');
  for (const url of ['http://project.supabase.co', 'https://user:pass@project.supabase.co', 'https://project.supabase.co/elsewhere']) {
    assert.throws(() => createSupabaseReader(url, 'secret'));
  }
});
test('reports upstream HTTP failures without exposing the response or key', async () => {
  const read = createSupabaseReader('https://project.supabase.co', 'sb_secret_private', async () => ({ ok: false, status: 403 }));
  await assert.rejects(read('ca'), error => error.message === 'Supabase Data API returned HTTP 403');
});

test('supabase provider uses configured Data API credentials before DATABASE_URL', async () => {
  const keys = ['DB_PROVIDER', 'SUPABASE_URL', 'SUPABASE_SECRET_KEY', 'DATABASE_URL'];
  const original = Object.fromEntries(keys.map(key => [key, process.env[key]]));
  const originalFetch = globalThis.fetch;
  try {
    Object.assign(process.env, { DB_PROVIDER: 'supabase', SUPABASE_URL: 'https://project.supabase.co', SUPABASE_SECRET_KEY: 'sb_secret_example', DATABASE_URL: 'postgres://unused' });
    globalThis.fetch = async (url, options) => {
      assert.equal(url.searchParams.get('game'), 'eq.ca');
      assert.equal(options.headers.apikey, 'sb_secret_example');
      return { ok: true, json: async () => [{ game: 'ca', draw: 123 }] };
    };
    assert.deepEqual(await getGameData('ca'), { results: [{ game: 'ca', draw: 123 }] });
    delete process.env.SUPABASE_SECRET_KEY;
    await assert.rejects(getGameData('ca'), /Missing SUPABASE_URL or SUPABASE_SECRET_KEY/);
  } finally {
    globalThis.fetch = originalFetch;
    for (const key of keys) {
      if (original[key] === undefined) delete process.env[key];
      else process.env[key] = original[key];
    }
  }
});
