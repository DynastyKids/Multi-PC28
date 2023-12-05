import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

root = Path(__file__).resolve().parents[2]
def load(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

class TestPreserveHistory(unittest.TestCase):
    def test_postgres_upsert_retains_other_rows_and_missing_values(self):
        module=load(root/'pgsql'/'sync.py','pgsql_preserve')
        db=sqlite3.connect(':memory:')
        db.execute('CREATE TABLE results (game TEXT, draw INTEGER, time TEXT, calc TEXT, result INTEGER, numbers TEXT, source_time TEXT, PRIMARY KEY(game,draw))')
        db.executemany('INSERT INTO results VALUES (?,?,?,?,?,?,?)', [('ca',1,'old-time','old',7,'old','old'),('ca',2,'old-time-2','old2',8,'old2','old2')])
        sql=module.SQL.replace('public.results','results').replace('%s','?')
        db.executemany(sql,[('ca',1,None,'updated',None,'new','new'),('ca',3,'new-time','new3',9,'new3','new3')])
        rows=db.execute('SELECT draw,time,calc,result FROM results ORDER BY draw').fetchall()
        self.assertEqual(rows,[(1,'old-time','updated',7),(2,'old-time-2','old2',8),(3,'new-time','new3',9)])
    def test_mongodb_updates_only_matching_documents(self):
        module=load(root/'mongodb'/'sync.py','mongodb_preserve')
        database={('ca',1):{'time':'old','result':7,'calc':'old'}, ('ca',2):{'time':'untouched'}}
        class Collection:
            def create_index(self,*args,**kwargs):pass
            def bulk_write(self,ops,ordered):
                for filt,update,upsert in ops:
                    self_key=(filt['game'],filt['draw'])
                    database.setdefault(self_key,{}).update(update['$set'])
        coll=Collection()
        class Client:
            def __init__(self,*args,**kwargs):pass
            def __getitem__(self,key):return self if key=='db' else coll
            def close(self):pass
        fake=SimpleNamespace(MongoClient=Client,UpdateOne=lambda f,u,upsert:(f,u,upsert))
        with patch.dict(sys.modules,{'pymongo':fake}),patch.multiple(module, MONGODB_URI='mongodb://example', MONGODB_DATABASE='db'):
            writer,_=module.create_writer();writer([('ca',1,None,'updated',None,['1','2','3'],'12:34'),('ca',3,None,'new',None,['1','2','3'],'12:35')])
        self.assertEqual(database[('ca',1)]['time'],'old')
        self.assertEqual(database[('ca',1)]['result'],7)
        self.assertEqual(database[('ca',1)]['calc'],'updated')
        self.assertEqual(database[('ca',2)],{'time':'untouched'})
        self.assertIn(('ca',3),database)
    def test_mysql_uses_non_destructive_upsert(self):
        module=load(root/'mysql'/'sync.py','mysql_preserve')
        self.assertIn('ON DUPLICATE KEY UPDATE',module.SQL)
        self.assertIn('COALESCE(VALUES(time), time)',module.SQL)
        self.assertIn('COALESCE(VALUES(result), result)',module.SQL)
        self.assertNotIn('DELETE',module.SQL.upper())
    def test_supabase_batches_without_unsupplied_columns(self):
        module=load(root/'pgsql'/'sync.py','supabase_preserve')
        calls=[]
        class Resp:
            status=201
            def __enter__(self):return self
            def __exit__(self,*args):pass
        class Opener:
            def open(self,req,timeout):calls.append(req);return Resp()
        env={'PGSQL_MODE':'supabase','SUPABASE_URL':'https://project.supabase.co','SUPABASE_SECRET_KEY':'sb_secret_test'}
        with patch.multiple(module, **env),patch.object(module,'build_opener',return_value=Opener()):
            writer,_=module.create_writer();writer([('ca',1,None,'update',None,['1','2','3'],'12:34')])
        query=parse_qs(urlsplit(calls[0].full_url).query)
        self.assertEqual(query['on_conflict'],['game,draw'])
        self.assertNotIn('time',query['columns'][0].split(','))
        self.assertNotIn('result',query['columns'][0].split(','))
        self.assertNotIn('time',json.loads(calls[0].data)[0])

if __name__=='__main__': unittest.main()
