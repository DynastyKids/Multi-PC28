import React from 'react';
import { Box, Tab, Tabs } from '@mui/material';
import ResultTable from '../ResultTable';
import TrendTable from '../TrendTable';
import PredictTable from '../PredictTable';

function Countdown({ nextDrawAt }) {
  const [now, setNow] = React.useState(Date.now());
  React.useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);
  const target = typeof nextDrawAt === 'number' ? nextDrawAt * 1000 : NaN;
  if (!nextDrawAt || !Number.isFinite(target)) return <span>时间待定</span>;
  const seconds = Math.max(0, Math.ceil((target - now) / 1000));
  if (!seconds) return <span>开奖中…</span>;
  const text = `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
  return <span>{text}</span>;
}

export default function Game({ game }) {
  const [payload, setPayload] = React.useState(null);
  const [error, setError] = React.useState('');
  const [tab, setTab] = React.useState(0);
  React.useEffect(() => {
    let active = true;
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch(`/api/${game.id}`, { signal: controller.signal });
        if (!response.ok) throw new Error('数据源暂时不可用，请稍后重试。');
        const data = await response.json();
        if (active) { setPayload(data); setError(''); }
      } catch (err) {
        if (active && err.name !== 'AbortError') setError('数据源暂时不可用，请稍后重试。');
      }
    }
    load();
    const timer = setInterval(load, 5000);
    return () => { active = false; controller.abort(); clearInterval(timer); };
  }, [game.id]);
  if (!payload) return <p role="status">{error || '正在加载数据…'}</p>;
  const { latest, results, predictions } = payload;
  if (!latest) return <p role="status">{error || '暂无开奖记录。'}</p>;
  const history = { Data: results };
  return <>
    {error && <p role="alert">{error}</p>}
    <div className="flex_main">
      <div className="info"><div className="left"><img src={game.logo} alt={game.label} /></div><div className="right"><div className="bt">最新：<span>{latest.draw}</span>期</div></div></div>
      <div className="line" />
      <div className="date">下一期：<Countdown nextDrawAt={latest.nextDrawAt} /></div>
      <div className="line" />
      <dl className="kai"><dt>{latest.calc} = {latest.result}（{latest.result >= 14 ? '大' : '小'}，{latest.result % 2 ? '单' : '双'}）</dt></dl>
    </div>
    <Box sx={{ width: '100%' }}><Tabs value={tab} onChange={(_, value) => setTab(value)} textColor="secondary" indicatorColor="secondary" variant="fullWidth" aria-label="数据类型"><Tab label="结果" /><Tab label="走势" /><Tab label="随机预测" /></Tabs>
      <Box sx={{ p: 3 }}>{tab === 0 ? <ResultTable data={history} /> : tab === 1 ? <TrendTable data={history} /> : <><p>基于上一期开奖结果的固定种子生成，仅供娱乐，不代表实际预测能力。</p><PredictTable preddata={{ Data: predictions }} histdata={history} /></>}</Box>
    </Box>
  </>;
}
