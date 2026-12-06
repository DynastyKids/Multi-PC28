import { MongoClient } from 'mongodb';
import postgres from 'postgres';
import { createSupabaseReader } from './supabase.js';

let mongoClientPromise;
let sql;
async function getMongoDatabase() {
  const { mongouri, mongodatabase } = process.env;
  if (!mongouri || !mongodatabase) throw new Error('Missing MongoDB configuration');
  if (!mongoClientPromise) {
    const client = new MongoClient(mongouri, { serverSelectionTimeoutMS: 5000, maxPoolSize: 5 });
    mongoClientPromise = client.connect().catch(async error => {
      mongoClientPromise = undefined;
      await client.close();
      throw error;
    });
  }
  return (await mongoClientPromise).db(mongodatabase);
}

export async function getGameData(game) {
  const provider = process.env.DB_PROVIDER || 'mongodb';
  if (provider === 'mongodb') {
    const db = await getMongoDatabase();
    const results = await db.collection('results').find({ game }, { projection: { _id: 0 } }).sort({ draw: -1 }).limit(50).toArray();
    return { results };
  }
  if (provider === 'supabase' && (process.env.SUPABASE_URL || process.env.SUPABASE_SECRET_KEY)) {
    return createSupabaseReader(process.env.SUPABASE_URL, process.env.SUPABASE_SECRET_KEY)(game);
  }
  if (provider === 'supabase' || provider === 'postgres') {
    if (!process.env.DATABASE_URL) throw new Error('Missing PostgreSQL configuration');
    if (!sql) sql = postgres(process.env.DATABASE_URL, { max: 1, prepare: false, connect_timeout: 5, idle_timeout: 20 });
    const results = await sql`SELECT game, draw::float8 AS draw, time::float8 AS time, calc, result, next_draw_at::float8 AS "nextDrawAt", numbers, source_time AS "sourceTime" FROM public.results WHERE game = ${game} ORDER BY draw DESC LIMIT 50`;
    return { results };
  }
  throw new Error('Unsupported DB_PROVIDER');
}
