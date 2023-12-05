-- MySQL 5.6: no JSON type, CHECK constraints, or MySQL 8 syntax.
CREATE TABLE IF NOT EXISTS results (
  game VARCHAR(32) NOT NULL,
  draw BIGINT NOT NULL,
  time BIGINT NULL COMMENT 'Unix epoch seconds UTC',
  next_draw_at BIGINT NULL COMMENT 'Unix epoch seconds UTC',
  calc VARCHAR(255) NOT NULL,
  result INT NULL,
  numbers TEXT NOT NULL COMMENT 'JSON array encoded as text',
  source_time VARCHAR(32) NOT NULL,
  PRIMARY KEY (game, draw)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
