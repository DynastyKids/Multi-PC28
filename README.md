# Multi-PC28 — Node.js

[中文](#中文) | [English](#english)

## 中文

React 前端与 Node.js 只读 API，支持 MongoDB 和 PostgreSQL / Supabase。开奖数据由第三方网站提供，项目不会生成真实开奖记录；28 类预测由上一期开奖结果生成固定种子随机数，仅供娱乐，不代表预测能力。数据库只需要 `results` 表 / 集合；旧 `predictions` 表不会被自动删除。

使用 Node.js 24，复制 `.env.example` 为 `.env`。MongoDB 配置 `DB_PROVIDER=mongodb`、`mongouri` 和 `mongodatabase`；PostgreSQL 配置 `DB_PROVIDER=postgres` 及 `DATABASE_URL`；Supabase 可配置 `DB_PROVIDER=supabase` 和 `SUPABASE_URL`、`SUPABASE_SECRET_KEY`，或使用 `DATABASE_URL`。数据库初始化请执行 [database/schema.sql](database/schema.sql)。运行 `npm install` 和 `npm run dev`；生产环境运行 `npm run build` 后 `npm start`；测试使用 `npm test`。

`GET /api/:game` 返回最新 50 条结果，`time` 和 `nextDrawAt` 为 Unix 秒数，`timeLocal` 和 `timeZone` 提供当地时间和时区；28 类还包含固定种子随机预测。`results` 以 `(game, draw)` 唯一标识，完整号码保存在 `numbers`。现有前端仍展示加拿大、北京和比特币三个 28 页面；页面采集器另覆盖 11 个网站上可见彩种，包含 28、PK10、时时彩和六合彩。网站未提供的北京 28 不会被采集。

[Python/README.md](Python/README.md) 说明 PostgreSQL、MongoDB 和 MySQL 5.6 同步脚本、数据库准备及运行。MySQL 暂不用于 Node API。采集器需要独立定时任务或常驻进程，Vercel 普通 Node Function 不会自动运行它。项目包含 Vercel 构建配置；部署时需配置所选 Node 数据源的环境变量。

旧项目曾提交第三方密钥，如仍有效请联系服务商撤销或轮换。PHP 和原 React 版本分别位于 `Master-PHP` 和 `Master-react` 分支。

## English

React frontend and read-only Node.js API using MongoDB or PostgreSQL / Supabase. Draw records come from a third-party website; the application does not generate real results. PC28 predictions are deterministic random values seeded from the preceding draw, for entertainment only. Only a `results` table / collection is required; existing `predictions` tables are left untouched.

Use Node.js 24, copy `.env.example` to `.env`, and configure MongoDB with `DB_PROVIDER=mongodb`, `mongouri`, `mongodatabase`, PostgreSQL with `DB_PROVIDER=postgres` and `DATABASE_URL`, or Supabase with `DB_PROVIDER=supabase` and either `SUPABASE_URL` plus `SUPABASE_SECRET_KEY` or `DATABASE_URL`. Initialize PostgreSQL using [database/schema.sql](database/schema.sql). Run `npm install` and `npm run dev`; production uses `npm run build` and `npm start`. Run `npm test` for tests.

`GET /api/:game` returns up to 50 results with Unix-second `time` / `nextDrawAt` plus local-display `timeLocal` / `timeZone`, and deterministic random predictions for PC28 games. Results are unique by `(game, draw)` and preserve complete numbers in `numbers`. The existing frontend still displays the original three 28 pages. The importer covers 11 games visible on the source site across 28, PK10, SSC and Mark Six; Beijing 28 is not present there and is not imported.

See [Python/README.md](Python/README.md) for the PostgreSQL, MongoDB and MySQL 5.6 importers and configuration. MySQL is not currently a Node API data source. Run synchronization separately on a schedule or as a persistent process; Vercel Functions do not automatically run it. The repository includes Vercel build configuration; set the chosen Node database environment variables in the deployment.

A third-party key was committed in the legacy React repository; revoke or rotate it if still valid. The legacy implementations are in the `Master-PHP` and `Master-react` branches.

已有数据库运行新同步器前必须先迁移时间列；参见 [时间迁移说明](Python/README.md#现有数据库迁移--migrating-existing-data)。Existing databases must be migrated before running the updated worker; see [migration instructions](Python/README.md#现有数据库迁移--migrating-existing-data).


## Render 部署 / Render deployment

选择 `master-node` 分支并创建 **Web Service**（需要 Node API，不能只部署静态站点）。Root Directory 留空；Build Command 使用 `npm ci --include=dev && npm run build`，Start Command 使用 `npm start`。构建命令显式安装 Vite 等开发依赖；如果 Render 服务设置中定义了 `NODE_VERSION`，请设为 24，避免覆盖项目版本。服务监听 Render 提供的 `PORT`。

Supabase 可设置 `DB_PROVIDER=supabase` 与 `SUPABASE_URL`、`SUPABASE_SECRET_KEY`，使用服务端 Data API；或者设置 `DB_PROVIDER=supabase` 与 PostgreSQL `DATABASE_URL`，使用数据库连接串。前者任一项设置后两项都必须填写，并优先于连接串。数据库连接串请使用 Supabase transaction pooler 和 TLS，不能用项目 URL 或 API key 替代。MongoDB 则设置 `DB_PROVIDER=mongodb`、`mongouri` 和 `mongodatabase`；不要把 `127.0.0.1` 当作远端数据库地址。构建成功后访问 `/api/ca` 检查数据连接；Python 同步器仍需在独立主机运行。

Create a Render **Web Service** from `master-node` with an empty Root Directory, Build Command `npm ci --include=dev && npm run build`, and Start Command `npm start`. If `NODE_VERSION` is explicitly set in Render, set it to 24. The service listens on Render's `PORT`. Set `DB_PROVIDER=supabase` plus `SUPABASE_URL` and `SUPABASE_SECRET_KEY` for the Supabase Data API, or use a PostgreSQL `DATABASE_URL` instead. Data API settings, when present, take precedence and both are required. Use server-only credentials. Alternatively, set `DB_PROVIDER=mongodb`, `mongouri`, and `mongodatabase` for MongoDB. Check `/api/ca` after deployment. The Python worker runs separately.

## Vercel 部署 / Vercel deployment

选择 `master-node` 分支，项目会安装开发依赖并构建到 `dist`，`api/[game].js` 提供 Vercel Function。Vercel 的环境变量需要单独设置；Render 中的配置不会自动同步。Supabase 使用 `DB_PROVIDER=supabase`，再设置 `SUPABASE_URL` 和 `SUPABASE_SECRET_KEY`，或 PostgreSQL `DATABASE_URL`。部署后访问 `/api/ca` 检查。Vercel Functions 不会持续运行 Python 采集器。

Import `master-node` into Vercel. The project installs build dependencies, outputs `dist`, and deploys `api/[game].js` as a Function. Set database environment variables in Vercel separately; Render's settings are not copied. Verify `/api/ca` after deployment. Run the Python collector separately.
