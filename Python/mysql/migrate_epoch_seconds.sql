-- MySQL 5.6 migration: read and back up the table before running manually.
-- Only use if the original `time` is a UTC DATETIME, as used by this project.
-- DDL is not transactional in MySQL 5.6. Old values are retained in
-- time_legacy_utc; do not run this twice without checking the table schema.
ALTER TABLE results CHANGE COLUMN time time_legacy_utc DATETIME NULL,
  ADD COLUMN time BIGINT NULL,
  ADD COLUMN next_draw_at BIGINT NULL;
UPDATE results SET time = TIMESTAMPDIFF(SECOND, '1970-01-01 00:00:00', time_legacy_utc)
 WHERE time_legacy_utc IS NOT NULL;
-- Validate before proceeding: this query must return zero.
SELECT COUNT(*) AS mismatches FROM results
 WHERE time_legacy_utc IS NOT NULL
 AND (time IS NULL OR TIMESTAMPADD(SECOND, time, '1970-01-01 00:00:00') <> time_legacy_utc);
