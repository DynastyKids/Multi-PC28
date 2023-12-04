import { MongoClient } from 'mongodb';
import postgres from 'postgres';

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
    const [results, predictions] = await Promise.all([
      db.collection('results').find({ game }, { projection: { _id: 0 } }).sort({ draw: -1 }).limit(50).toArray(),
      db.collection('predictions').find({ game }, { projection: { _id: 0 } }).sort({ draw: -1 }).limit(50).toArray()
    ]);
    return { results, predictions };
  }
  if (provider === 'supabase' || provider === 'postgres') {
    if (!process.env.DATABASE_URL) throw new Error('Missing PostgreSQL configuration');
    if (!sql) sql = postgres(process.env.DATABASE_URL, { max: 1, prepare: false, connect_timeout: 5, idle_timeout: 20 });
    const [results, predictions] = await Promise.all([
      sql`SELECT game, draw, time, calc, result, next_draw_at AS "nextDrawAt" FROM public.results WHERE game = ${game} ORDER BY draw DESC LIMIT 50`,
      sql`SELECT game, draw, size, odd FROM public.predictions WHERE game = ${game} ORDER BY draw DESC LIMIT 50`
    ]);
    return { results, predictions };
  }
  throw new Error('Unsupported DB_PROVIDER');
}
