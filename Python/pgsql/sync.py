#!/usr/bin/env python3
"""Synchronize pc28998.com draw results to the selected database."""

# === 请在运行前填写数据库连接信息 / Fill in connection settings ===
# "postgres": PostgreSQL or Supabase connection string; "supabase": Data API.
PGSQL_MODE = "postgres"
DATABASE_URL = ""              # postgresql://... (postgres mode)
SUPABASE_URL = ""             # https://<project>.supabase.co (supabase mode)
SUPABASE_SECRET_KEY = ""      # backend secret key (supabase mode)
PC28_SOURCE_TIMEZONE = ""     # Confirm source timezone, e.g. Asia/Shanghai

import argparse
from datetime import datetime, timedelta
import logging
import re
import sys
import time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Names and displayed result shapes observed on the site on 2026-12-06.
GAMES = (
    ('28类', '加拿大28', 'ca', 3), ('28类', '欧洲28', 'eu28', 3),
    ('28类', '比特28', 'btc', 3), ('28类', '分分28', 'ff28', 3),
    ('PK10', '澳洲幸运10', 'aus10', 10), ('PK10', '欧洲幸运10', 'eu10', 10),
    ('时时彩类', '澳洲幸运5', 'aus5', 5), ('时时彩类', '欧洲幸运5', 'eu5', 5),
    ('六合彩', '澳门六合彩', 'mo6', 7), ('六合彩', '香港六合彩', 'hk6', 7),
    ('六合彩', '新澳门六合彩', 'newmo6', 7),
)
DRAW_RE = re.compile(r'期号\s*[：:]\s*(\d+)')
TIME_RE = re.compile(r'开奖时间\s*[：:]\s*(\d{4}-\d\d-\d\d\s+\d\d:\d\d:\d\d)')


def parse_rows(game, count, rows, timezone, now=None):
    if not rows:
        raise ValueError('no result rows')
    parsed, seen = [], set()
    last_inferred = None
    last_draw = None
    shanghai = ZoneInfo('Asia/Shanghai')
    reference_now = (now or datetime.now(shanghai)).astimezone(shanghai)
    for row in rows:
        if count == 3:
            cells = row.get('cells', [])
            if len(cells) != 4 or not cells[0].isdigit() or not cells[3].isdigit():
                raise ValueError('invalid 28 row')
            draw, date, nums, result = int(cells[0]), cells[1], cells[2].split(','), int(cells[3])
            if len(nums) != 3 or any(not n.isdigit() or not 0 <= int(n) <= 9 for n in nums) or sum(map(int, nums)) != result:
                raise ValueError('invalid 28 numbers or sum')
            calc = ' + '.join(nums)
        else:
            match_draw, match_time = DRAW_RE.search(row.get('text', '')), TIME_RE.search(row.get('text', ''))
            cells = row.get('cells', [])
            if count == 5 and len(cells) == 3 and cells[0].isdigit() and re.fullmatch(r'\d{1,2}:\d{2}', cells[1]):
                draw, date = int(cells[0]), cells[1]
            elif match_draw and match_time:
                draw, date = int(match_draw.group(1)), match_time.group(1)
            else:
                raise ValueError('invalid draw or time')
            nums = row.get('numbers', [])
            if len(nums) != count or any(not n.isdigit() for n in nums):
                raise ValueError('invalid lottery row')
            values = list(map(int, nums))
            if count == 10 and sorted(values) != list(range(1, 11)):
                raise ValueError('invalid PK10 numbers')
            if count == 5 and any(n < 0 or n > 9 for n in values):
                raise ValueError('invalid SSC numbers')
            if count == 7 and (len(set(values)) != 7 or any(n < 1 or n > 49 for n in values)):
                raise ValueError('invalid Mark Six numbers')
            result, calc = None, ','.join(nums)
        if draw > 9007199254740991 or draw in seen or (last_draw is not None and draw >= last_draw):
            raise ValueError('invalid, duplicate or unordered draw')
        seen.add(draw)
        last_draw = draw
        if re.fullmatch(r'\d{1,2}:\d{2}', date):
            clock = datetime.strptime(date, '%H:%M').time()
            if last_inferred is None and not parsed:
                # The most recent time-only draw uses today's Shanghai date.
                dt = datetime.combine(reference_now.date(), clock, shanghai)
            elif last_inferred is not None:
                dt = datetime.combine(last_inferred.date(), clock, shanghai)
                if dt > last_inferred:
                    dt -= timedelta(days=1)
            else:
                dt = None
            last_inferred = dt
        else:
            dt = datetime.strptime(date, '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone)
        parsed.append((game, draw, int(dt.timestamp()) if dt else None, calc, result, nums, date))
    return parsed


def click_visible(page, text):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        locators = page.get_by_text(text, exact=True)
        for i in range(locators.count()):
            item = locators.nth(i)
            if item.is_visible():
                item.click(timeout=5000)
                return
        page.wait_for_timeout(300)
    raise ValueError('game control not visible')


def read_rows(page):
    # Only visible rows: the site's SPA keeps inactive games in hidden tables.
    return page.locator('table:visible tr:has(td)').evaluate_all('''rows => rows.map(row => ({
      cells: Array.from(row.querySelectorAll(':scope > td')).map(cell => cell.innerText.trim()),
      text: row.innerText,
      numbers: Array.from(row.querySelectorAll('.code')).map(node => node.innerText.trim())
    }))''')


def collect_game(page, category, name, game, count, timezone, previous):
    click_visible(page, category)
    click_visible(page, name)
    # The app may momentarily retain the preceding game's table during loading.
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        rows = read_rows(page)
        signature = str(rows[:1]) if rows else None
        if rows and (previous is None or signature != previous):
            try:
                return parse_rows(game, count, rows, timezone), signature
            except ValueError:
                pass
        page.wait_for_timeout(300)
    raise ValueError('results unavailable, unchanged or invalid')



class ConfigurationError(ValueError):
    """Safe, controlled configuration message that contains no credentials."""


def describe_database_error(exc):
    """Classify failures without printing driver messages or connection secrets."""
    import errno
    import socket
    import ssl
    from urllib.error import HTTPError, URLError

    if isinstance(exc, ConfigurationError):
        return str(exc)
    if isinstance(exc, ModuleNotFoundError):
        if exc.name in ('psycopg', 'pymongo', 'pymysql'):
            return f'缺少数据库依赖 {exc.name}；请安装本目录 requirements.txt。'
        return '缺少数据库驱动依赖；请重新安装本目录 requirements.txt。'
    if isinstance(exc, HTTPError):
        status = exc.code
        hints = {400:'请求格式或数据库表结构不匹配', 401:'Supabase 密钥无效或认证失败',
                 403:'Supabase 密钥或角色没有所需权限', 404:'Data API 地址或 results 表不存在',
                 409:'数据冲突；检查联合主键和唯一约束', 429:'请求过于频繁',
                 500:'Supabase 数据库或 Data API 内部错误', 502:'Supabase 网关错误',
                 503:'Supabase 服务暂不可用'}
        return f'Supabase HTTP {status}：{hints.get(status, "请求失败，请检查 Data API 配置")}。'
    if isinstance(exc, URLError):
        return 'Supabase 网络请求失败；检查域名、网络、TLS 证书及防火墙。'
    state = getattr(exc, 'sqlstate', None)
    if isinstance(state, str) and len(state) == 5 and state.isascii() and state.isalnum():
        hint = {'28P01':'认证失败，检查数据库用户名和密码', '28000':'认证失败，检查用户与访问策略',
                '3D000':'数据库不存在，检查数据库名称', '42P01':'results 表不存在，请先执行数据库建表 SQL',
                '42703':'表字段不存在，请执行最新版数据库迁移 SQL', '42501':'权限不足，检查数据库角色及 RLS 策略',
                '23505':'唯一约束冲突，检查现有数据和索引'}.get(state)
        if not hint:
            hint = '数据库连接失败' if state.startswith('08') else '数据库操作失败，请检查数据库服务端日志'
        return f'PostgreSQL SQLSTATE {state}：{hint}。'
    code = getattr(exc, 'code', None)
    args = getattr(exc, 'args', ())
    if not isinstance(code, int) and type(exc).__module__.startswith('pymysql.') and args and isinstance(args[0], int):
        code = args[0]
    if isinstance(code, int):
        hints = {13:'MongoDB 权限不足，检查数据库用户权限',18:'MongoDB 认证失败，检查用户、密码和认证数据库',
                 11000:'MongoDB 唯一索引冲突，检查重复的彩种和期号',
                 1044:'MySQL 用户没有数据库访问权限',1045:'MySQL 认证失败，检查用户名和密码',
                 1049:'MySQL 数据库不存在，检查数据库名',1142:'MySQL 表权限不足',
                 1146:'MySQL results 表不存在，请先执行建表 SQL',1054:'MySQL 表字段不存在，检查表结构',
                 2002:'无法连接 MySQL，检查主机、端口和网络',2003:'无法连接 MySQL，检查主机、端口和网络',
                 2026:'MySQL TLS 连接失败，检查证书和连接配置'}
        if code in hints:
            return f'数据库错误代码 {code}：{hints[code]}。'
    if isinstance(exc, ssl.SSLError):
        return 'TLS 连接失败；检查 CA 证书、主机名和 TLS 配置。'
    if isinstance(exc, socket.gaierror):
        return '数据库域名解析失败；检查数据库地址和 DNS。'
    if isinstance(exc, (TimeoutError, socket.timeout)):
        return '数据库连接超时；检查网络、主机、端口和访问限制。'
    if isinstance(exc, OSError) and exc.errno in (errno.ECONNREFUSED, errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ETIMEDOUT):
        return '无法连接数据库；检查主机、端口、网络、防火墙和数据库服务。'
    if type(exc).__name__ in ('InvalidURI', 'ConfigurationError') and type(exc).__module__.startswith('pymongo.'):
        return 'MongoDB URI 或配置无效；请检查连接格式和数据库名称。'
    if type(exc).__name__ in ('ServerSelectionTimeoutError', 'AutoReconnect', 'NetworkTimeout'):
        return 'MongoDB 连接或服务器选择失败；检查 URI、网络、认证信息和访问规则。'
    if type(exc).__name__ == 'OperationalError':
        # Driver connection errors sometimes have no SQLSTATE. Match known
        # patterns for a useful hint, but never print the original message.
        message = str(exc).casefold()
        if 'password authentication failed' in message or 'authentication failed' in message:
            return '数据库认证失败；检查用户名、密码和认证方式。'
        if 'does not exist' in message and 'database' in message:
            return '数据库不存在；检查数据库名称。'
        if 'could not translate host name' in message or 'name or service not known' in message:
            return '数据库域名解析失败；检查数据库地址和 DNS。'
        if 'connection refused' in message:
            return '数据库连接被拒绝；检查主机、端口和数据库服务。'
        if 'timeout' in message or 'timed out' in message:
            return '数据库连接超时；检查网络、主机、端口和访问限制。'
        if 'certificate verify failed' in message:
            return 'TLS 证书验证失败；检查 CA 证书和主机名。'
        return '数据库连接或操作失败；检查连接信息、网络和服务端日志。'
    return '数据库操作失败；检查连接设置、数据库权限和服务端日志。'

def cycle(page, write_rows, timezone):
    previous = None
    try:
        page.goto('https://pc28998.com/', wait_until='domcontentloaded', timeout=30000)
    except Exception:
        logging.error('Unable to load source page')
        return False
    for category, name, game, count in GAMES:
        try:
            rows, previous = collect_game(page, category, name, game, count, timezone, previous)
        except Exception:
            logging.error('%s (%s)：采集失败；请检查第三方页面是否可用或结构是否变化。', name, game)
            return False
        try:
            write_rows(rows)
        except Exception as exc:
            logging.error('%s (%s)：数据库写入失败。%s', name, game, describe_database_error(exc))
            return False
        logging.info('%s (%s): %d records synchronized', name, game, len(rows))
    return True


def main(create_writer):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true', help='run once and exit')
    parser.add_argument('--interval', type=int, default=60, help='seconds between cycles (default: 60)')
    args = parser.parse_args()
    if args.interval < 1:
        parser.error('--interval must be at least one second')
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('Install the dependencies listed in the chosen database folder', file=sys.stderr)
        return 2
    zone = PC28_SOURCE_TIMEZONE.strip()
    if not zone:
        print('Set PC28_SOURCE_TIMEZONE in the configuration at the top of this script', file=sys.stderr)
        return 2
    try:
        timezone = ZoneInfo(zone)
    except ZoneInfoNotFoundError:
        print('PC28_SOURCE_TIMEZONE must be a valid IANA timezone', file=sys.stderr)
        return 2
    try:
        writer, close = create_writer()
    except Exception as exc:
        print('数据库配置或连接失败：' + describe_database_error(exc), file=sys.stderr)
        return 2
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            # The website renders its time-only rows in the browser timezone.
            page = browser.new_page(timezone_id='Asia/Shanghai')
            while True:
                success = cycle(page, writer, timezone)
                if args.once:
                    browser.close()
                    return 0 if success else 1
                time.sleep(args.interval)
    finally:
        close()


def run(create_writer):
    try:
        sys.exit(main(create_writer))
    except KeyboardInterrupt:
        print('\nStopped.')


import json
import sys
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


SQL = '''INSERT INTO public.results (game, draw, time, calc, result, numbers, source_time)
VALUES (%s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (game, draw) DO UPDATE SET time = COALESCE(EXCLUDED.time, public.results.time), calc = EXCLUDED.calc,
result = COALESCE(EXCLUDED.result, public.results.result), numbers = EXCLUDED.numbers, source_time = EXCLUDED.source_time'''

COLUMNS = ('game', 'draw', 'time', 'calc', 'result', 'numbers', 'source_time')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward a secret key to a redirect destination.
        return None


def create_writer():
    mode = PGSQL_MODE.lower().strip()
    if mode == 'postgres':
        url = DATABASE_URL.strip()
        if not url: raise ConfigurationError('请在脚本开头填写 DATABASE_URL。')
        import psycopg
        def write(rows):
            with psycopg.connect(url, connect_timeout=10) as conn:
                with conn.cursor() as cursor:
                    cursor.executemany(SQL, rows)
        return write, lambda: None
    if mode != 'supabase':
        raise ConfigurationError('PGSQL_MODE 必须为 postgres 或 supabase。')
    url = SUPABASE_URL.strip().rstrip('/')
    key = SUPABASE_SECRET_KEY.strip()
    parsed = urlsplit(url)
    if not key:
        raise ConfigurationError('请在脚本开头填写 SUPABASE_SECRET_KEY。')
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
        raise ConfigurationError('SUPABASE_URL 必须是 HTTPS 项目根地址，不得包含路径、账号或查询参数。')
    opener = build_opener(NoRedirect())
    def write(rows):
        # A missing timestamp or result is not an instruction to erase one.
        # Batch rows with identical keys so PostgREST never updates omitted columns.
        batches = {}
        for game, draw, timestamp, calc, result, numbers, source_time in rows:
            payload = {'game': game, 'draw': draw, 'calc': calc, 'numbers': numbers,
                       'source_time': source_time}
            if timestamp is not None:
                payload['time'] = timestamp
            if result is not None:
                payload['result'] = result
            columns = tuple(column for column in COLUMNS if column in payload)
            batches.setdefault(columns, []).append(payload)
        for columns, payload in batches.items():
            query = urlencode({'on_conflict': 'game,draw', 'columns': ','.join(columns)})
            endpoint = f'{url}/rest/v1/results?{query}'
            headers = {'apikey': key, 'Content-Type': 'application/json',
                       'Prefer': 'resolution=merge-duplicates,return=minimal'}
            if not key.startswith('sb_secret_'):
                headers['Authorization'] = f'Bearer {key}'
            req = Request(endpoint, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'), headers=headers, method='POST')
            with opener.open(req, timeout=20) as response:
                if not 200 <= response.status < 300:
                    raise ValueError('Supabase request failed')
    return write, lambda: None

if __name__ == '__main__': run(create_writer)
