import importlib.util
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from datetime import datetime, timezone, timedelta

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

class TestWriters(unittest.TestCase):
    def test_mysql_uses_utc_and_parameterized_56_upsert(self):
        module = load(root/'mysql'/'sync.py','mysql_sync')
        captured=[]
        class Cursor:
            def __enter__(self): return self
            def __exit__(self,*args): pass
            def executemany(self,sql,rows): captured.append((sql,rows))
        class Conn:
            def cursor(self): return Cursor()
            def commit(self): captured.append('commit')
            def close(self): pass
        fake=SimpleNamespace(connect=lambda **kwargs: Conn())
        env={'MYSQL_HOST':'h','MYSQL_USER':'u','MYSQL_PASSWORD':'p','MYSQL_DATABASE':'db'}
        with patch.dict(sys.modules, {'pymysql':fake}), patch.multiple(module, **env):
            writer,_=module.create_writer()
            writer([('ca',1,1767225600,'1 + 2 + 3',6,['1','2','3'],'08:00')])
        self.assertIn('ON DUPLICATE KEY UPDATE', captured[0][0])
        self.assertEqual(captured[0][1][0][2],1767225600)
        self.assertEqual(captured[1], 'commit')

    def test_mongo_upsert_preserves_full_number_list(self):
        module=load(root/'mongodb'/'sync.py','mongo_sync')
        calls=[]
        class Collection:
            def create_index(self,*args,**kw): calls.append(('index',kw))
            def bulk_write(self,ops,ordered): calls.append(('write',ops))
        collection=Collection()
        class Client:
            def __init__(self,*args,**kwargs): pass
            def __getitem__(self,key): return self if key == 'db' else collection
            def close(self): pass
        fake=SimpleNamespace(MongoClient=Client, UpdateOne=lambda filt, update, upsert: (filt,update,upsert))
        with patch.dict(sys.modules,{'pymongo':fake}), patch.multiple(module, MONGODB_URI='mongodb://example', MONGODB_DATABASE='db'):
            writer,_=module.create_writer()
            writer([('aus5',2,None,'1,2,3,4,5',None,['1','2','3','4','5'],'12:34')])
        self.assertTrue(calls[0][1]['unique'])
        operation=calls[1][1][0]
        self.assertEqual(operation[0],{'game':'aus5','draw':2})
        self.assertEqual(operation[1]['$set']['sourceTime'],'12:34')
        self.assertTrue(operation[2])

if __name__ == '__main__': unittest.main()
