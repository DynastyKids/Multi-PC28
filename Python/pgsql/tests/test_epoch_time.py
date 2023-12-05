import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import unittest
from zoneinfo import ZoneInfo

root=Path(__file__).resolve().parents[2]
def load(name):
    spec=importlib.util.spec_from_file_location('epoch_'+name,root/name/'sync.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class TestEpochTime(unittest.TestCase):
    def test_all_independent_scripts_use_unix_seconds(self):
        zone=ZoneInfo('Asia/Shanghai')
        row={'cells':['3515130','2026-12-06 15:19:30','8,6,0','14']}
        expected=int(datetime(2026,12,6,7,19,30,tzinfo=timezone.utc).timestamp())
        for name in ('pgsql','mongodb','mysql'):
            with self.subTest(name=name):
                item=load(name).parse_rows('ca',3,[row],zone)[0]
                self.assertEqual(item[2],expected)
                self.assertIsInstance(item[2],int)
    def test_time_only_uses_shanghai_run_date_not_host_date(self):
        zone=ZoneInfo('Asia/Shanghai')
        rows=[{'cells':['2','00:04','1 2 3 4 5'],'numbers':['1','2','3','4','5']},
              {'cells':['1','23:59','5 4 3 2 1'],'numbers':['5','4','3','2','1']}]
        now=datetime(2026,12,5,16,7,tzinfo=timezone.utc)
        for name in ('pgsql','mongodb','mysql'):
            with self.subTest(name=name):
                result=load(name).parse_rows('aus5',5,rows,zone,now=now)
                self.assertEqual(result[0][2],int(datetime(2026,12,5,16,4,tzinfo=timezone.utc).timestamp()))
                self.assertEqual(result[1][2],int(datetime(2026,12,5,15,59,tzinfo=timezone.utc).timestamp()))

if __name__=='__main__':unittest.main()
