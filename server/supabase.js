/** Read results using the server-side Supabase Data API. */
export function createSupabaseReader(projectUrl, secretKey, fetchImpl = fetch) {
  if (!projectUrl || !secretKey) throw new Error('Missing SUPABASE_URL or SUPABASE_SECRET_KEY');
  let project;
  try { project = new URL(projectUrl); } catch { throw new Error('Invalid Supabase project URL'); }
  if (project.protocol !== 'https:' || project.username || project.password || !project.hostname || !['', '/', '/rest/v1', '/rest/v1/'].includes(project.pathname) || project.search || project.hash) {
    throw new Error('Invalid Supabase project URL');
  }
  const endpoint = new URL('/rest/v1/results', project);
  const headers = { apikey: secretKey, Accept: 'application/json' };
  if (!secretKey.startsWith('sb_secret_')) headers.Authorization = `Bearer ${secretKey}`;
  return async function readResults(game) {
    const url = new URL(endpoint);
    url.searchParams.set('select', 'game,draw,time,calc,result,nextDrawAt:next_draw_at,numbers,sourceTime:source_time');
    url.searchParams.set('game', `eq.${game}`);
    url.searchParams.set('order', 'draw.desc');
    url.searchParams.set('limit', '50');
    const response = await fetchImpl(url, { headers, redirect: 'error', signal: AbortSignal.timeout(8000) });
    if (!response.ok) throw new Error(`Supabase Data API returned HTTP ${response.status}`);
    const results = await response.json();
    if (!Array.isArray(results)) throw new Error('Invalid Supabase Data API response');
    return { results };
  };
}
