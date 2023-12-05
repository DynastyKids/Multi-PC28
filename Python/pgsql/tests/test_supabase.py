import csv
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('worker', root / 'sync.py')
worker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(worker)

class Tests(unittest.TestCase):
    def test_supabase_upsert_payload_and_secret_header(self):
        captured=[]
        class Response:
            status=201
            def __enter__(self): return self
            def __exit__(self,*args): pass
        class Opener:
            def open(self, req, timeout): captured.append((req, timeout)); return Response()
        env={'PGSQL_MODE':'supabase','SUPABASE_URL':'https://project.supabase.co/','SUPABASE_SECRET_KEY':'sb_secret_example'}
        with patch.multiple(worker, **env), patch.object(worker,'build_opener',return_value=Opener()):
            write,_=worker.create_writer()
            write([('ca',42,1767225600,'1 + 2 + 3',6,['1','2','3'],'2026-01-01 08:00:00')])
        req,timeout=captured[0]
        self.assertEqual(req.method,'POST')
        self.assertEqual(req.get_header('Apikey'),'sb_secret_example')
        self.assertIsNone(req.get_header('Authorization'))
        self.assertEqual(timeout,20)
        query=parse_qs(urlsplit(req.full_url).query)
        self.assertEqual(query['on_conflict'],['game,draw'])
        self.assertNotIn('next_draw_at',query['columns'][0])
        row=json.loads(req.data)[0]
        self.assertEqual(row['numbers'],['1','2','3'])
        self.assertEqual(row['time'],1767225600)
        self.assertNotIn('next_draw_at',row)
    def test_legacy_key_and_empty_batch(self):
        captured=[]
        class Response:
            status=204
            def __enter__(self):return self
            def __exit__(self,*args):pass
        class Opener:
            def open(self, req, timeout):captured.append(req);return Response()
        env={'PGSQL_MODE':'supabase','SUPABASE_URL':'https://project.supabase.co','SUPABASE_SECRET_KEY':'old.jwt.key'}
        with patch.multiple(worker, **env),patch.object(worker,'build_opener',return_value=Opener()):
            write,_=worker.create_writer();write([])
            write([('aus5',10,None,'1,2,3,4,5',None,['1','2','3','4','5'],'12:34')])
        self.assertEqual(len(captured),1)
        self.assertEqual(captured[0].get_header('Authorization'),'Bearer old.jwt.key')
        self.assertNotIn('time', json.loads(captured[0].data)[0])
        self.assertNotIn('time', parse_qs(urlsplit(captured[0].full_url).query)['columns'][0].split(','))
    def test_invalid_configuration_and_redirect(self):
        env={'PGSQL_MODE':'supabase','SUPABASE_URL':'http://example.com','SUPABASE_SECRET_KEY':'secret'}
        with patch.multiple(worker, **env):
            with self.assertRaises(ValueError):worker.create_writer()
        self.assertIsNone(worker.NoRedirect().redirect_request(None,None,302,None,None,'https://other.example'))
    def test_csv_header_only(self):
        with open(root / 'results-empty.csv',newline='',encoding='utf8') as f:
            self.assertEqual(list(csv.reader(f)),[['game','draw','time','calc','result','next_draw_at','numbers','source_time']])

if __name__ == '__main__':unittest.main()
