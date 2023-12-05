# Multi-PC28 — Node.js

[中文](#中文) | [English](#english)

## 中文

React 前端与 Node.js 只读 API，支持 MongoDB 和 PostgreSQL / Supabase。开奖数据由第三方网站提供，项目不会生成真实开奖记录；28 类预测由上一期开奖结果生成固定种子随机数，仅供娱乐，不代表预测能力。数据库只需要 `results` 表 / 集合；旧 `predictions` 表不会被自动删除。

使用 Node.js 20+，复制 `.env.example` 为 `.env`。MongoDB 配置 `DB_PROVIDER=mongodb`、`mongouri` 和 `mongodatabase`；PostgreSQL / Supabase 配置 `DB_PROVIDER=supabase`（或 `postgres`）及 `DATABASE_URL`，并执行 [database/schema.sql](database/schema.sql)。运行 `npm install` 和 `npm run dev`；生产环境运行 `npm run build` 后 `npm start`；测试使用 `npm test`。

`GET /api/:game` 返回最新 50 条结果，`time` 和 `nextDrawAt` 为 Unix 秒数，`timeLocal` 和 `timeZone` 提供当地时间和时区；28 类还包含固定种子随机预测。`results` 以 `(game, draw)` 唯一标识，完整号码保存在 `numbers`。现有前端仍展示加拿大、北京和比特币三个 28 页面；页面采集器另覆盖 11 个网站上可见彩种，包含 28、PK10、时时彩和六合彩。网站未提供的北京 28 不会被采集。

[Python/README.md](Python/README.md) 说明 PostgreSQL、MongoDB 和 MySQL 5.6 同步脚本、数据库准备及运行。MySQL 暂不用于 Node API。采集器需要独立定时任务或常驻进程，Vercel 普通 Node Function 不会自动运行它。项目包含 Vercel 构建配置；部署时需配置所选 Node 数据源的环境变量。

旧项目曾提交第三方密钥，如仍有效请联系服务商撤销或轮换。PHP 和原 React 版本分别位于 `Master-PHP` 和 `Master-react` 分支。

## English

React frontend and read-only Node.js API using MongoDB or PostgreSQL / Supabase. Draw records come from a third-party website; the application does not generate real results. PC28 predictions are deterministic random values seeded from the preceding draw, for entertainment only. Only a `results` table / collection is required; existing `predictions` tables are left untouched.

Use Node.js 20+, copy `.env.example` to `.env`, and configure MongoDB with `DB_PROVIDER=mongodb`, `mongouri`, `mongodatabase`, or PostgreSQL / Supabase with `DB_PROVIDER=supabase` (or `postgres`) and `DATABASE_URL`, after executing [database/schema.sql](database/schema.sql). Run `npm install` and `npm run dev`; production uses `npm run build` and `npm start`. Run `npm test` for tests.

`GET /api/:game` returns up to 50 results with Unix-second `time` / `nextDrawAt` plus local-display `timeLocal` / `timeZone`, and deterministic random predictions for PC28 games. Results are unique by `(game, draw)` and preserve complete numbers in `numbers`. The existing frontend still displays the original three 28 pages. The importer covers 11 games visible on the source site across 28, PK10, SSC and Mark Six; Beijing 28 is not present there and is not imported.

See [Python/README.md](Python/README.md) for the PostgreSQL, MongoDB and MySQL 5.6 importers and configuration. MySQL is not currently a Node API data source. Run synchronization separately on a schedule or as a persistent process; Vercel Functions do not automatically run it. The repository includes Vercel build configuration; set the chosen Node database environment variables in the deployment.

A third-party key was committed in the legacy React repository; revoke or rotate it if still valid. The legacy implementations are in the `Master-PHP` and `Master-react` branches.

已有数据库运行新同步器前必须先迁移时间列；参见 [时间迁移说明](Python/README.md#现有数据库迁移--migrating-existing-data)。Existing databases must be migrated before running the updated worker; see [migration instructions](Python/README.md#现有数据库迁移--migrating-existing-data).
