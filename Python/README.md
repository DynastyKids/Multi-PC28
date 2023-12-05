# 开奖结果同步 / Draw result synchronization

## 中文

这三个脚本各自包含完整采集逻辑，可单独复制运行；它们使用无头 Chromium 读取 [pc28998.com](https://pc28998.com/) 页面可见的开奖结果；页面变更或不可用时可能需要调整。每次按页面当前显示的历史记录同步（本次实测通常为 60 条，比特 28 为 16 条），不会自动回填更多历史。数据来自该第三方网站，未经官方核验；某些彩种可能已停止更新，不能将本次成功解析视作数据实时性保证。

采集 11 个彩种：加拿大28 `ca`、欧洲28 `eu28`、比特28 `btc`、分分28 `ff28`；澳洲幸运10 `aus10`、欧洲幸运10 `eu10`；澳洲幸运5 `aus5`、欧洲幸运5 `eu5`；澳门六合彩 `mo6`、香港六合彩 `hk6`、新澳门六合彩 `newmo6`。每条记录以 `(game, draw)` 幂等更新：新期号新增，同期号更新采集到的字段，未出现在本次抓取中的历史记录不受影响。若本次没有完整开奖时间或和值，不会用空值覆盖数据库中的已有值；其他非空字段可以被更新。各类别保存完整 `numbers`，只有 28 类提供 `result` 和加法 `calc`。脚本不生成真实开奖，也不写预测表；Node API 从 28 结果生成固定种子随机预测，仅供娱乐。现有前端仍显示原有三个 28 页面，其他彩种可通过 API 读取（MySQL 不接入当前 Node API）。

**时间：**数据库 `time` 和 `next_draw_at` / `nextDrawAt` 保存 Unix 秒数，表示 UTC 时刻，而不是当地墙上时钟。来源网站的完整时间按脚本设置的 `PC28_SOURCE_TIMEZONE` 解释（该站 2026-12-06 测得为 `Asia/Shanghai`）；仅显示时分的最新期次使用脚本运行时的上海日期补齐，较早期次跨午夜时按期号顺序往前推一天。浏览器时区固定为上海，以避免来源站按运行主机时区显示不一致。该日期是推断值，停更的网站可能产生错误，请核对 `source_time` / `sourceTime` 保存的页面原文。`next_draw_at` 不会被推测或覆盖。

接口返回 Unix 秒数及按彩种转换的 `timeLocal` / `timeZone`：加拿大为温哥华、澳洲为悉尼（自动应用适用时区规则和夏令时）、香港和澳门为各自当地时区；欧洲、比特和分分的数据来源时区尚未确认，暂以 UTC 显示。

1. 安装 Python 3.9+，在仓库根目录建立并激活虚拟环境：`python3 -m venv .venv`，`source .venv/bin/activate`。
2. 选择一个数据库：`pip install -r Python/pgsql/requirements.txt`、`Python/mongodb/requirements.txt` 或 `Python/mysql/requirements.txt`；然后 `python -m playwright install chromium`。Linux 可能还需安装 Playwright 的系统依赖。
3. 打开所选数据库目录的 `sync.py`，在文件开头填写连接信息和 `PC28_SOURCE_TIMEZONE`。脚本不读取环境变量或 `.env`。数据库账号需有创建索引和读写权限；Supabase 使用受 RLS 限制的账号时还需要对应策略。脚本内的密码和密钥会随文件一起保存，请勿提交或分享包含真实凭据的文件。
4. PostgreSQL / Supabase 先执行 [database/schema.sql](../database/schema.sql)，包括从旧版表结构的迁移；Supabase 可使用 PostgreSQL 连接串或 [Data API](pgsql/README.md)；MongoDB 会为 `results` 创建 `(game, draw)` 唯一索引（若已有重复数据，需先处理）；MySQL 5.6 新库执行 [mysql/schema.sql](mysql/schema.sql)。已有自定义表请先备份并自行迁移，本建表脚本不会改造已有表。
5. 运行 `python Python/pgsql/sync.py --once`、`python Python/mongodb/sync.py --once` 或 `python Python/mysql/sync.py --once`，首次检查输出。去掉 `--once` 使用持续循环，可加 `--interval 60` 设置每轮结束后等待秒数。失败会停止本轮、保留已提交记录；下一轮重试。`--once` 失败返回非零退出码。

可由 cron 定时调用 `--once` 或通过进程管理器运行循环；Vercel 普通 Node Function 不会自动常驻运行 Python。不要同时运行多个采集器访问同一数据源而不考虑请求频率。日志不输出数据库密码，但数据库及网站的连接、访问权限由你配置。MySQL 可通过 `MYSQL_SSL_CA` 指定 CA 证书验证 TLS。

测试：`python -m unittest discover -s Python/pgsql/tests -v` 和 `npm test`。真实数据库配置与迁移尚需在你的环境中验证。

## English

Each script contains its own collection logic and can run independently. They use headless Chromium to read visible results from [pc28998.com](https://pc28998.com/). The site may change, become unavailable, or display stale results; these third-party results are not independently verified. Only the history currently displayed on the page is imported, without automatic deep backfill. All 11 visible games across 28, PK10, SSC and Mark Six are supported. Records are upserted by `(game, draw)`: unseen records are inserted, matching records are updated, and records absent from the latest fetch are retained. Missing full timestamps and results do not replace existing values with null. All numbers are preserved. Node produces reproducible random 28 predictions from previous results for entertainment; no predictions table is written. The current Node API supports MongoDB and PostgreSQL, not MySQL.

Database `time` and `next_draw_at` / `nextDrawAt` are Unix epoch seconds representing instants. Full timestamps on the source page are parsed in the configured `PC28_SOURCE_TIMEZONE` (observed as `Asia/Shanghai` on 2026-12-06). Time-only latest rows use the script's current Shanghai date; earlier rows are inferred backwards across midnight. The browser timezone is fixed to Shanghai. Dates inferred this way can be wrong if the source is stale; `source_time` / `sourceTime` retains the displayed source text for audit. Next-draw instants are not inferred or overwritten.

The API returns epoch seconds and `timeLocal` / `timeZone` for display: Vancouver for Canada, Sydney for Australia with applicable DST rules, local Hong Kong and Macau zones, and UTC for Europe, Bitcoin and minute games pending source verification.

Create a Python 3.9+ virtual environment; install the `requirements.txt` for the chosen database and run `python -m playwright install chromium`. Fill in the connection settings and `PC28_SOURCE_TIMEZONE` at the top of the chosen `sync.py`. The scripts do not read environment variables or `.env` files. Credentials entered in the script become part of that file: do not commit or share it with real credentials. Apply `database/schema.sql` for PostgreSQL / Supabase (see [PostgreSQL / Supabase](pgsql/README.md) for connection-string and Data API options), or `Python/mysql/schema.sql` for a new MySQL 5.6 database. MongoDB creates a unique `(game, draw)` index and will fail if duplicates already exist. Existing custom schemas need an explicit migration. Configure suitable database and RLS permissions.

Run `python Python/pgsql/sync.py --once`, `python Python/mongodb/sync.py --once`, or `python Python/mysql/sync.py --once`. Omit `--once` for a persistent loop and use `--interval` to set the delay between cycles. Failures stop the current cycle; committed rows remain, and the next cycle retries. Schedule one-shot runs externally or use a process manager: ordinary Vercel Node Functions do not run this worker continuously. Set `MYSQL_SSL_CA` to verify a MySQL TLS connection. The current database integration still needs validation against your actual database.

### 排除数据库故障 / Database troubleshooting

脚本会分别提示页面采集失败和数据库写入失败；缺少配置时会指出应填写的设置名称。已知数据库错误会显示 SQLSTATE、数据库错误码或 Supabase HTTP 状态码，并给出认证、权限、表结构、网络或 TLS 的检查方向。出于保密考虑，不输出数据库驱动的原始异常文本；无法识别的错误请检查数据库服务端日志。PostgreSQL、MySQL 和 Supabase Data API 的连接可能在首次写入时才建立，因此连接错误可能出现在“数据库写入失败”阶段。不要公开脚本中的密码或密钥。

The scripts distinguish page collection failures from database write failures and identify missing configuration fields. Recognized failures show a safe SQLSTATE, database code, or HTTP status with troubleshooting guidance. Raw driver messages are not printed because they can contain credentials. PostgreSQL, MySQL, and Supabase Data API connections may be established only on the first write, so connection problems may appear at that stage. For unrecognized failures, inspect the database server logs without sharing credentials.


### 现有数据库迁移 / Migrating existing data

运行新同步脚本之前，PostgreSQL / Supabase 的旧 `timestamptz` 表需先执行 [database/migrate_epoch_seconds.sql](../database/migrate_epoch_seconds.sql)。它在事务中转换 `time` 和 `next_draw_at`，保留原有绝对时刻和空值；若发现亚秒精度则中止而不丢失数据。MySQL 5.6 已有旧表需先备份，并审阅 [mysql/migrate_epoch_seconds.sql](mysql/migrate_epoch_seconds.sql)；其 DDL 不能事务回滚，会保留旧列供核对。MongoDB 旧 BSON 日期可先运行 [mongodb/migrate_epoch_seconds.py](mongodb/migrate_epoch_seconds.py) 预检，确认后加 `--apply`；修改前应备份。旧记录不会自动被删除。

Before using these writers, migrate existing data: [PostgreSQL / Supabase SQL](../database/migrate_epoch_seconds.sql) converts both timestamp fields transactionally and rejects subsecond values; [MySQL 5.6 SQL](mysql/migrate_epoch_seconds.sql) is non-transactional and retains its original UTC column; [MongoDB migration](mongodb/migrate_epoch_seconds.py) defaults to dry-run and uses `--apply` to convert BSON dates. Back up and review the appropriate migration first.
