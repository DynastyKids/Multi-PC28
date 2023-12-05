import importlib.util
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parents[2]
def load(name):
    spec=importlib.util.spec_from_file_location('config_'+name,root/name/'sync.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class ConfigTests(unittest.TestCase):
    def test_postgres_uses_script_value_not_environment(self):
        module=load('pgsql');seen=[]
        class Cursor:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def executemany(self,sql,rows):pass
        class Connection:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def cursor(self):return Cursor()
        def connect(url,**kwargs):seen.append(url);return Connection()
        with patch.dict(sys.modules,{'psycopg':SimpleNamespace(connect=connect)}), patch.dict(os.environ,{'DATABASE_URL':'postgresql://environment'}),patch.multiple(module,PGSQL_MODE='postgres',DATABASE_URL='postgresql://script'):
            writer,_=module.create_writer();writer([])
        self.assertEqual(seen,['postgresql://script'])
    def test_mysql_uses_script_values_not_environment(self):
        module=load('mysql');seen=[]
        class Cursor:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def executemany(self,sql,rows):pass
        class Connection:
            def cursor(self):return Cursor()
            def commit(self):pass
            def close(self):pass
        def connect(**opts):seen.append(opts);return Connection()
        with patch.dict(sys.modules,{'pymysql':SimpleNamespace(connect=connect)}),patch.dict(os.environ,{'MYSQL_HOST':'environment'}),patch.multiple(module,MYSQL_HOST='script',MYSQL_USER='user',MYSQL_PASSWORD='',MYSQL_DATABASE='db'):
            writer,_=module.create_writer();writer([])
        self.assertEqual(seen[0]['host'],'script')
    def test_mongodb_requires_script_configuration(self):
        module=load('mongodb')
        with patch.dict(sys.modules,{'pymongo':SimpleNamespace(MongoClient=lambda *a,**k:None,UpdateOne=object)}),patch.dict(os.environ,{'mongouri':'mongodb://environment','mongodatabase':'db'}),patch.multiple(module,MONGODB_URI='',MONGODB_DATABASE=''):
            with self.assertRaises(ValueError):module.create_writer()

if __name__ == '__main__': unittest.main()
