-- New PostgreSQL / Supabase installations use Unix epoch seconds.
-- Existing timestamptz installations must first run migrate_epoch_seconds.sql.
CREATE TABLE IF NOT EXISTS public.results (
  game text NOT NULL,
  draw bigint NOT NULL,
  time bigint, -- Unix epoch seconds
  calc text NOT NULL,
  result integer,
  next_draw_at bigint, -- Unix epoch seconds
  numbers text[],
  source_time text,
  PRIMARY KEY (game, draw)
);
-- Original schema restricted game and result to three PC28 games. Other games
-- have different number counts and may not have a meaningful 0–27 sum.
ALTER TABLE public.results DROP CONSTRAINT IF EXISTS results_game_check;
ALTER TABLE public.results DROP CONSTRAINT IF EXISTS results_result_check;
ALTER TABLE public.results ALTER COLUMN result DROP NOT NULL;
ALTER TABLE public.results ALTER COLUMN time DROP NOT NULL;
ALTER TABLE public.results ALTER COLUMN draw TYPE bigint;
ALTER TABLE public.results ADD COLUMN IF NOT EXISTS numbers text[];
ALTER TABLE public.results ADD COLUMN IF NOT EXISTS source_time text;
ALTER TABLE public.results ENABLE ROW LEVEL SECURITY;
-- Existing predictions tables are deliberately left untouched.
