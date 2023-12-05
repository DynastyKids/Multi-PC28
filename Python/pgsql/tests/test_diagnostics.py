import importlib.util
from pathlib import Path
import socket
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

root=Path(__file__).resolve().parents[2]
def load(name):
    spec=importlib.util.spec_from_file_location('diag_'+name,root/name/'sync.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class DiagnosticTests(unittest.TestCase):
    def test_missing_settings_are_specific(self):
        for name,settings,expected in [('pgsql',{'PGSQL_MODE':'postgres','DATABASE_URL':''},'DATABASE_URL'),('mongodb',{'MONGODB_URI':'','MONGODB_DATABASE':''},'MONGODB_URI'),('mysql',{'MYSQL_HOST':'','MYSQL_USER':'','MYSQL_DATABASE':''},'MYSQL_HOST')]:
            module=load(name)
            with patch.multiple(module,**settings):
                with self.assertRaises(module.ConfigurationError) as error:module.create_writer()
            self.assertIn(expected,module.describe_database_error(error.exception))
    def test_error_code_hints_and_secret_redaction(self):
        module=load('pgsql')
        class PgError(Exception): sqlstate='28P01'
        class MongoError(Exception): code=11000
        class MysqlError(Exception): __module__='pymysql.err'
        class OperationalError(Exception): pass
        samples=[(OperationalError('password authentication failed for secret-password'),'认证'),(PgError('secret-password'),'认证'),(MongoError('secret-password'),'唯一索引'),(MysqlError(1045,'secret-password'),'认证'),(HTTPError('https://secret-password',401,'secret-password',None,None),'401'),(socket.gaierror('secret-password'),'域名'),(Exception('secret-password'),'数据库操作失败')]
        for exc,hint in samples:
            text=module.describe_database_error(exc)
            self.assertIn(hint,text)
            self.assertNotIn('secret-password',text)
    def test_fetch_and_database_failures_are_distinct(self):
        module=load('mysql')
        class Page:
            def goto(self,*a,**kw):pass
        with patch.object(module,'GAMES',(('28类','test','ca',3),)),patch.object(module,'collect_game',return_value=([('row',)],'signature')),self.assertLogs(level='ERROR') as logs:
            self.assertFalse(module.cycle(Page(),lambda rows:(_ for _ in ()).throw(Exception('secret-password')),None))
        self.assertIn('数据库写入失败',logs.output[0]);self.assertNotIn('secret-password',logs.output[0])
        with patch.object(module,'GAMES',(('28类','test','ca',3),)),patch.object(module,'collect_game',side_effect=ValueError('secret-password')),self.assertLogs(level='ERROR') as logs:
            self.assertFalse(module.cycle(Page(),lambda rows:None,None))
        self.assertIn('采集失败',logs.output[0]);self.assertNotIn('数据库写入失败',logs.output[0])

if __name__=='__main__':unittest.main()
