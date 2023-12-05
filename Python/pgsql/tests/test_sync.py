import importlib.util
from pathlib import Path
import unittest
from zoneinfo import ZoneInfo
from datetime import datetime, timezone
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('sync', Path(__file__).resolve().parents[1] / 'sync.py')
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

class Tests(unittest.TestCase):
    zone = ZoneInfo('Asia/Shanghai')
    def test_28_numbers_are_checked_against_sum(self):
        row = {'cells':['3515130','2026-12-06 09:50:30','8,6,0','14']}
        result = sync.parse_rows('ca', 3, [row], self.zone)[0]
        self.assertEqual(result[:2], ('ca',3515130))
        self.assertEqual(result[3:6], ('8 + 6 + 0',14,['8','6','0']))
        self.assertEqual(result[2], int(datetime(2026,12,6,1,50,30,tzinfo=timezone.utc).timestamp()))
        row['cells'][3] = '15'
        with self.assertRaises(ValueError): sync.parse_rows('ca', 3, [row], self.zone)
    def test_other_categories_keep_full_numbers(self):
        text='期号：2026339\n开奖时间：2026-12-05 21:35:30'
        for game, nums in [('aus10',list(map(str,[9,2,1,7,5,3,6,4,8,10]))),('aus5',['1','6','7','3','1']),('mo6',['27','24','11','31','25','19','44'])]:
            result=sync.parse_rows(game,len(nums),[{'text':text,'numbers':nums}],self.zone)[0]
            self.assertEqual(result[0], game)
            self.assertIsNone(result[4])
            self.assertEqual(result[5], nums)
    def test_ssc_uses_shanghai_run_date_and_rolls_back_over_midnight(self):
        rows = [
            {'cells':['51374401','00:04','9\n4\n6\n2\n0'], 'numbers':['9','4','6','2','0']},
            {'cells':['51374400','23:59','1\n2\n3\n4\n5'], 'numbers':['1','2','3','4','5']},
        ]
        now = datetime(2026,12,6,0,7,tzinfo=self.zone)
        values = sync.parse_rows('aus5',5,rows,self.zone,now=now)
        self.assertEqual(values[0][2],int(datetime(2026,12,6,0,4,tzinfo=self.zone).timestamp()))
        self.assertEqual(values[1][2],int(datetime(2026,12,5,23,59,tzinfo=self.zone).timestamp()))
        self.assertEqual(values[0][6], '00:04')

    def test_large_draw_number(self):
        row = {'cells':['2607040158','2026-07-04 02:38:06','0,5,1','6']}
        self.assertEqual(sync.parse_rows('btc',3,[row],self.zone)[0][1],2607040158)

    def test_rejects_invalid_draw_rows(self):
        text='期号：2026339 开奖时间：2026-12-05 21:35:30'
        with self.assertRaises(ValueError): sync.parse_rows('mo6',7,[{'text':text,'numbers':['1']*7}],self.zone)
        with self.assertRaises(ValueError): sync.parse_rows('ca',3,[],self.zone)
    def test_failure_stops_instead_of_importing_stale_game(self):
        class Page:
            def goto(self,*a,**kw): pass
        with patch.object(sync,'collect_game',side_effect=ValueError), self.assertLogs(level='ERROR'):
            self.assertFalse(sync.cycle(Page(),None,self.zone))

if __name__ == '__main__': unittest.main()
