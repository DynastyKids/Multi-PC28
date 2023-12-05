# PostgreSQL / Supabase

## 中文

这个同步器可以使用 PostgreSQL 连接串，或直接通过 Supabase Data API 写入。旧数据库需先在 Supabase SQL Editor 执行 [时间迁移](../../database/migrate_epoch_seconds.sql)，然后执行 [database/schema.sql](../../database/schema.sql)，创建或迁移 `public.results`、其 `(game, draw)` 联合主键和字段类型。它不会删除已有 `predictions` 表。

[results-empty.csv](results-empty.csv) 只有列名，没有示例或开奖结果。它可作为 CSV 导入的列模板，但 CSV 本身不包含 PostgreSQL 字段类型、主键或 RLS 设置；仅凭它不能保证建出脚本所需的表。请先执行 SQL，再在 Supabase Table Editor 中导入你之后填好的数据。空文件可能不能被 Supabase 导入器接受，也不需要为了建表导入空文件。`numbers` 是 PostgreSQL `text[]`，手工填写时须符合 PostgreSQL 数组的 CSV 转义规则。

打开 [sync.py](sync.py)，在文件开头的配置区填写连接信息并选择一种方式；脚本不读取环境变量或 `.env`：

- **PostgreSQL 连接串（默认）**：设置 `PGSQL_MODE=postgres` 和 `DATABASE_URL`。Supabase 上建议在 Connect 中选择 transaction pooler，并使用 TLS 连接串，例如 `?sslmode=require`。数据库账号需要读取、插入、更新权限，以及适用的 RLS 策略。
- **Supabase Data API**：设置 `PGSQL_MODE=supabase`、`SUPABASE_URL=https://项目ID.supabase.co` 和 `SUPABASE_SECRET_KEY`。在 Supabase 项目的 Data API / API Keys 设置中获取项目 URL 和服务端 secret key；也支持旧版 `service_role` JWT。Data API 需要启用，并允许该角色操作 `public.results`。secret/service_role 密钥拥有高权限，请只在服务端脚本中填写，不要提交含真实密钥的文件或传给浏览器。

两种方式都要设置 `PC28_SOURCE_TIMEZONE`；示例 `Asia/Shanghai` 只是示例，请先核实数据源网站的时区。Node API 若需要读取 Supabase，仍需在 Node 的环境中设置 `DB_PROVIDER=supabase` 和 `DATABASE_URL`；Data API 配置只用于 Python 同步器。

安装依赖后运行：

```bash
pip install -r Python/pgsql/requirements.txt
python -m playwright install chromium
python Python/pgsql/sync.py --once
# 持续同步：python Python/pgsql/sync.py --interval 60
```

单次运行失败返回非零状态。请参阅 [Python/README.md](../README.md) 了解数据来源、调度、时间字段及各数据库说明。

## English

The worker supports PostgreSQL connections and the Supabase Data API. For existing installations run [the epoch migration](../../database/migrate_epoch_seconds.sql), then run [database/schema.sql](../../database/schema.sql) in the Supabase SQL Editor to create or migrate `public.results` with its field types, `(game, draw)` primary key, and RLS configuration. Existing `predictions` tables are not dropped.

[results-empty.csv](results-empty.csv) contains headers only. CSV cannot encode PostgreSQL types, the composite primary key, or RLS; a header-only import might not be accepted and is not a substitute for the SQL. Create the table with the SQL first, then use the CSV as a template for later data import. The `numbers` field is a PostgreSQL `text[]` and requires proper PostgreSQL array and CSV escaping.

Set the connection information in the configuration block at the top of [sync.py](sync.py). The script does not read environment variables or `.env` files. Choose `PGSQL_MODE=postgres` plus `DATABASE_URL` (a TLS Supabase transaction-pooler connection is recommended), or `PGSQL_MODE=supabase` plus `SUPABASE_URL` and `SUPABASE_SECRET_KEY` for the Data API. The latter accepts a backend secret key or legacy service-role JWT; never expose either in the frontend or commit a script containing real credentials. Enable the Data API and grant the chosen role permission to write `public.results`. Confirm the website timezone and set `PC28_SOURCE_TIMEZONE`. The Node API still uses `DB_PROVIDER=supabase` and `DATABASE_URL`; the Data API settings apply to the Python worker only.

Install requirements with `pip install -r Python/pgsql/requirements.txt`, install Chromium with `python -m playwright install chromium`, then run `python Python/pgsql/sync.py --once` or use `--interval 60` for a persistent loop. See [Python/README.md](../README.md) for scheduling, source data, and other database backends.
