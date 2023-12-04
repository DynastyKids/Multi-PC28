-- Run in the Supabase SQL editor, or in another PostgreSQL database.
CREATE TABLE IF NOT EXISTS public.results (
  game text NOT NULL CHECK (game IN ('ca', 'bg', 'btc')),
  draw integer NOT NULL,
  time timestamptz NOT NULL,
  calc text NOT NULL,
  result integer NOT NULL CHECK (result BETWEEN 0 AND 27),
  next_draw_at timestamptz,
  PRIMARY KEY (game, draw)
);
CREATE TABLE IF NOT EXISTS public.predictions (
  game text NOT NULL CHECK (game IN ('ca', 'bg', 'btc')),
  draw integer NOT NULL,
  size integer NOT NULL CHECK (size IN (0, 1)),
  odd integer NOT NULL CHECK (odd IN (0, 1)),
  PRIMARY KEY (game, draw)
);
-- The server connects directly using DATABASE_URL; no public Data API access is needed.
ALTER TABLE public.results ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.predictions ENABLE ROW LEVEL SECURITY;
