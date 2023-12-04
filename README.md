# Multi-PC28 — Node.js

[English](#english) | [中文](#中文)

## 中文

PC28 的 React 页面和 Node.js 只读 API，支持 MongoDB 和 Supabase / PostgreSQL。原项目只包含前端，直接调用旧的第三方接口，没有数据采集或预测生成程序；本项目也不会自动产生开奖或预测数据。需要由你自己的数据采集、导入或维护程序将数据写入数据库。

## 本地运行

需要 Node.js 20 或更高版本。复制 `.env.example` 为 `.env` 并填写数据库配置，然后运行：

```sh
npm install
npm run dev
```

访问 Vite 输出的本地地址。开发服务器将 `/api` 转发到本机 3001 端口。生产模式可运行 `npm run build` 和 `npm start`，后者提供构建后的静态页面与 API；`PORT` 可指定端口。运行 `npm test` 验证 API 行为。

### MongoDB

在 `.env` 中设置：

```dotenv
DB_PROVIDER=mongodb
mongouri=mongodb://127.0.0.1:27017
mongodatabase=pc28
```

`mongouri` 也可以是 MongoDB Atlas 连接字符串。数据库需要两个集合 `results` 和 `predictions`。字段名和类型如下（每个 `game` 和 `draw` 组合应唯一）：

```json
// results 示例：日期为带时区的 ISO 8601 字符串或 MongoDB Date
{"game":"ca","draw":12345,"time":"2026-12-04T00:00:00Z","calc":"1 + 2 + 3","result":6,"nextDrawAt":"2026-12-04T00:03:30Z"}
// predictions 示例
{"game":"ca","draw":12346,"size":0,"odd":1}
```

建议分别为两个集合创建唯一索引：`db.results.createIndex({game: 1, draw: -1}, {unique: true})` 和 `db.predictions.createIndex({game: 1, draw: -1}, {unique: true})`。

### Supabase / PostgreSQL

在 Supabase SQL Editor 中执行 [database/schema.sql](database/schema.sql)，或在其他 PostgreSQL 数据库执行同一脚本。设置：

```dotenv
DB_PROVIDER=supabase
DATABASE_URL=postgresql://USER:PASSWORD@HOST:6543/postgres?sslmode=require
```

Vercel 上建议在 Supabase 控制台的 Connect 中选择 **Transaction pooler** 连接字符串；应用使用单连接池并禁用预编译语句。参见 [Supabase 数据库连接文档](https://supabase.com/docs/guides/database/connecting-to-postgres)。`DB_PROVIDER=postgres` 也可使用同样的 PostgreSQL 表结构。请使用有相应读取权限的数据库账号；SQL 脚本开启了 RLS，不会开放匿名 Data API 读取。

Supabase 中使用 `results` 和 `predictions` 表，字段与 MongoDB 示例一致，但下一期开奖时间字段为 `next_draw_at`，类型为 `timestamptz`。`game` 为 `ca`（加拿大）、`bg`（北京）或 `btc`（比特币）；`draw` 是数字期号；`result` 为 0–27；预测的 `size` 为 1（大，结果 ≥14）或 0（小），`odd` 为 1（单）或 0（双）。`nextDrawAt` / `next_draw_at` 可为空，此时页面显示时间待定。预测显示正确需要大小和单双都匹配。

API `GET /api/:game` 返回最近 50 条结果和预测，按数字期号降序排列；若数据库为空，页面显示暂无记录。前端每 5 秒刷新当前彩种。

## 部署到 Vercel

导入仓库并选择 `master-node` 分支。项目包含 `vercel.json`，构建命令为 `npm run build`，输出目录为 `dist`，`api/[game].js` 作为 Node.js Function。将所选数据库的环境变量添加到 Vercel 项目设置，再部署。`.env` 仅供本地使用，不会自动上传；请不要提交连接字符串。确保云数据库允许 Vercel 连接，并按需配置数据库网络访问规则。修改 Vercel 环境变量后需要重新部署。

旧项目曾将第三方 API 密钥提交到仓库并打包到浏览器；如该密钥仍有效，应在其服务商处撤销或轮换。

---

## English

This branch contains the Node.js API and React frontend for PC28. It reads results and predictions from MongoDB or Supabase / PostgreSQL. Neither the old project nor this version collects draws or generates predictions: populate the database using your own process.

### Local setup

Use Node.js 20 or later. Copy `.env.example` to `.env`, configure one data source, then run:

```sh
npm install
npm run dev
```

Open the URL printed by Vite. The development server proxies `/api` to port 3001. For production, run `npm run build` followed by `npm start`; set `PORT` to change the server port. Run `npm test` for the API tests.

For MongoDB, set `DB_PROVIDER=mongodb`, `mongouri`, and `mongodatabase`. Create `results` and `predictions` collections and add unique indexes on `{game: 1, draw: -1}` for each. The Chinese section above shows example documents.

For Supabase or another PostgreSQL database, execute [database/schema.sql](database/schema.sql), set `DB_PROVIDER=supabase` (or `postgres`) and set `DATABASE_URL`. On Vercel use the Supabase transaction pooler connection string with SSL. The SQL enables row-level security; configure a database role with appropriate read permissions. See the [Supabase connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres).

Each result has `game` (`ca`, `bg`, or `btc`), numeric `draw`, timezone-aware `time`, `calc`, numeric `result` (0–27), and optional `nextDrawAt` (`next_draw_at` in PostgreSQL). A prediction has `game`, numeric `draw`, `size` (1 for >=14, 0 otherwise), and `odd` (1 for odd, 0 for even). Both size and parity must match for a prediction to be marked correct. The API returns the latest 50 rows per type in descending draw order; the current game refreshes every five seconds.

### Vercel

Import this repository using the `master-node` branch. The included configuration builds with `npm run build`, serves `dist`, and deploys `api/[game].js` as a Node.js Function. Add the selected database environment variables in Vercel and ensure the database allows connections. Local `.env` files are not deployed; redeploy after changing Vercel environment variables. Do not commit credentials.

The `Master-PHP` and `Master-react` branches contain the legacy implementations. A third-party key was previously committed in the original React repository; revoke or rotate it with its provider if it is still valid.
