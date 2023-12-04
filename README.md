# Multi-PC28 — React (legacy)

[English](#english) | [中文](#中文)

## 中文

这是原 React-PC28 的前端版本，使用 React 16 和 Create React App。它展示加拿大、北京和比特币 28 的结果、走势与预测，直接从浏览器调用旧的第三方接口。仓库不包含数据采集、预测生成或后端服务；原接口可能已不可用。

### 配置与运行

1. 安装与旧依赖兼容的 Node.js、npm；原项目使用 Node.js 16，较新的 Node.js 版本可能无法安装旧版 `node-sass`。
2. 检查 `src/components/datas/URL.json` 中的接口地址，并在 `src/components/datas/key.json` 中填入有效密钥。该文件现为占位符；浏览器中的任何密钥都可被用户看到，不应视为秘密。
3. 运行 `npm install`，然后执行 `npm start` 启动开发服务器，或执行 `npm run build` 构建静态站点。

这是旧版移植，未验证第三方服务仍然可用。其他实现位于 `Master-PHP` 和 `master-node` 分支。

## English

This is the original React-PC28 frontend, built with React 16 and Create React App. It displays results, trends, and predictions for Canadian, Beijing, and Bitcoin 28 by calling legacy third-party endpoints directly from the browser. It does not include a backend, data collection, or prediction generation; the old endpoints may no longer work.

### Configuration and run

1. Install Node.js and npm compatible with the legacy dependencies. The original project used Node.js 16; newer Node.js versions may not install the old `node-sass` dependency.
2. Review the endpoints in `src/components/datas/URL.json` and provide a valid key in `src/components/datas/key.json`. The file now contains a placeholder; any key included in browser code is visible to users and cannot be treated as secret.
3. Run `npm install`, then `npm start` for development or `npm run build` for a static build.

This is a legacy port; availability of the third-party services has not been verified. Other implementations are in the `Master-PHP` and `master-node` branches.
