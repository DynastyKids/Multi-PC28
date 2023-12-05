-- PostgreSQL/Supabase: transactional, repeatable, preserves NULL and exact instants.
-- Requires time/next_draw_at to be timestamptz or already bigint.
-- Rejects fractional seconds rather than silently losing precision.
BEGIN;
LOCK TABLE public.results IN ACCESS EXCLUSIVE MODE;
DO $migration$
DECLARE
    col text;
    data_type text;
    has_fraction boolean;
BEGIN
    FOREACH col IN ARRAY ARRAY['time', 'next_draw_at'] LOOP
        SELECT pg_catalog.format_type(a.atttypid, a.atttypmod)
          INTO data_type
          FROM pg_catalog.pg_attribute a
         WHERE a.attrelid = 'public.results'::regclass
           AND a.attname = col AND a.attnum > 0 AND NOT a.attisdropped;
        IF data_type = 'timestamp with time zone' THEN
            EXECUTE format('SELECT EXISTS (SELECT 1 FROM public.results WHERE %1$I IS NOT NULL AND EXTRACT(EPOCH FROM %1$I) <> trunc(EXTRACT(EPOCH FROM %1$I)))', col) INTO has_fraction;
            IF has_fraction THEN
                RAISE EXCEPTION 'Column % has fractional seconds; migration aborted to avoid precision loss', col;
            END IF;
            EXECUTE format('ALTER TABLE public.results ALTER COLUMN %1$I TYPE bigint USING EXTRACT(EPOCH FROM %1$I)::bigint', col);
        ELSIF data_type IS DISTINCT FROM 'bigint' THEN
            RAISE EXCEPTION 'Column % has unsupported type %; migration aborted', col, data_type;
        END IF;
    END LOOP;
END;
$migration$;
NOTIFY pgrst, 'reload schema';
COMMIT;
