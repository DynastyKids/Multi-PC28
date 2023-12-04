# Multi-PC28 — PHP / CakePHP

[English](#english) | [中文](#中文)

## 中文

这是 PC28 的旧版 PHP 实现，基于 CakePHP 3.9。页面展示加拿大、北京和比特币 28 的开奖、走势及预测；数据来自第三方服务，本仓库不采集或生成数据。该版本已归档，旧服务及依赖是否仍可用需要自行确认。

### 安装和运行

1. 准备与项目依赖兼容的 PHP（`composer.json` 要求 PHP >= 7.1）、Composer 以及 PHP 所需扩展（如 intl、mbstring、xml 和 PDO MySQL）。旧版 CakePHP 不一定兼容当前 PHP 版本。
2. 在项目目录执行 `composer install`。
3. 在 `config/bootstrap.php` 中找到 `Configure::write('DataKey', ...)`，配置有效的第三方数据源密钥。`src/Template/Pages/home.ctp` 从外部地址读取数据源列表并请求数据；这些地址和服务可能已失效。
4. 执行 `bin/cake server -p 8765`，访问 <http://localhost:8765>。生产环境还需配置 Web 服务器、密钥和安全设置。

请勿将真实密钥提交至仓库。其他实现位于 `Master-react` 和 `master-node` 分支。

## English

This is the legacy PHP implementation of PC28, built on CakePHP 3.9. It displays Canadian, Beijing, and Bitcoin 28 results, trends, and predictions from third-party services. This repository does not collect or generate that data. The version is archived; availability of its legacy dependencies and services must be checked independently.

### Setup and run

1. Install a PHP version compatible with the project dependencies (`composer.json` requires PHP >= 7.1), Composer, and the required PHP extensions, including intl, mbstring, xml, and PDO MySQL. Old CakePHP releases may not support current PHP versions.
2. Run `composer install` in the project directory.
3. Set a valid third-party data key at `Configure::write('DataKey', ...)` in `config/bootstrap.php`. `src/Template/Pages/home.ctp` loads an external data-source list and queries its endpoints; those services may no longer be available.
4. Run `bin/cake server -p 8765` and open <http://localhost:8765>. Production also requires suitable web-server, secret, and security configuration.

Do not commit real keys. The other implementations are in the `Master-react` and `master-node` branches.
