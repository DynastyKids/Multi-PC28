import { getGameData } from './db.js';
import { generatePredictions } from './predictions.js';
import { localTime } from './time.js';

const games = new Set(['ca', 'bg', 'btc', 'eu28', 'ff28', 'aus10', 'eu10', 'aus5', 'eu5', 'mo6', 'hk6', 'newmo6']);
const pc28Games = new Set(['ca', 'bg', 'btc', 'eu28', 'ff28']);
export function createHandler(loadGameData = getGameData) {
  return async function handler(req, res) {
    if (req.method !== 'GET') {
      res.setHeader('Allow', 'GET');
      return res.status(405).json({ error: 'Method not allowed' });
    }
    const game = req.query.game;
    if (typeof game !== 'string' || !games.has(game)) return res.status(404).json({ error: 'Unknown game' });
    try {
      const data = await loadGameData(game);
      const results = data.results.map(row => ({ ...row, ...localTime(game, row.time) }));
      const predictions = pc28Games.has(game) ? generatePredictions(game, results) : [];
      res.setHeader('Cache-Control', 'no-store');
      return res.status(200).json({ latest: results[0] || null, results, predictions });
    } catch (error) {
      console.error('Database query failed:', error.message);
      return res.status(503).json({ error: '数据源暂时不可用' });
    }
  };
}
export default createHandler();
