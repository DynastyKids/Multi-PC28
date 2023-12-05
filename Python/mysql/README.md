# MySQL 5.6

请参阅 / See [Python/README.md](../README.md). Create a new table with [schema.sql](schema.sql), set these values at the top of `sync.py`: `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`, and `PC28_SOURCE_TIMEZONE`, install this directory's requirements, install Playwright Chromium, and run `python Python/mysql/sync.py --once` from the repository root. Set `MYSQL_SSL_CA` to a trusted CA file for TLS verification. Existing tables require a separate migration. The current Node.js API does not support MySQL.
