import React from 'react';
import logo from './img/logo.png';
import banner from './img/pic_pc.jpg';
import mobileBanner from './img/pic_wap.jpg';
import './App.css';
import { groups, allGames } from './games.js';


function Balls({ row, group, compact = false }) {
  const numbers = Array.isArray(row.numbers) ? row.numbers : [];
  if (!numbers.length) return <span className="number-fallback">{row.calc || '号码暂未提供'}</span>;
  return <div className={`balls ${compact ? 'balls-compact' : ''}`} aria-label={`开奖号码 ${numbers.join(' ')}`}>
    {numbers.map((number, index) => <React.Fragment key={index}>
      {group === '六合彩' && index === 6 && <span className="ball-separator" aria-hidden="true">+</span>}
      <span className={`ball ${group === '六合彩' && index === 6 ? 'ball-special' : ''}`}>{number}</span>
    </React.Fragment>)}
    {group === '28类' && row.result != null && <><span className="ball-separator" aria-hidden="true">=</span><span className="ball ball-result">{row.result}</span></>}
  </div>;
}
function classification(result) {
  if (result === null || result === undefined || result === '' || !Number.isFinite(Number(result))) return null;
  const value = Number(result);
  return [value >= 14 ? '大' : '小', value % 2 ? '单' : '双'];
}
function Countdown({ nextDrawAt }) {
  const [now, setNow] = React.useState(Date.now());
  React.useEffect(() => { const timer = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(timer); }, []);
  const target = Number(nextDrawAt) * 1000;
  if (!nextDrawAt || !Number.isFinite(target)) return '时间待定';
  const seconds = Math.max(0, Math.ceil((target - now) / 1000));
  if (!seconds) return '等待更新';
  return `${String(Math.floor(seconds / 3600)).padStart(2, '0')}:${String(Math.floor(seconds % 3600 / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
}
function History({ results, group }) {
  return <div className="table-scroll"><table><thead><tr><th scope="col">期号</th><th scope="col">开奖时间 · 当地</th><th scope="col">开奖号码</th>{group === '28类' && <th scope="col">形态</th>}</tr></thead>
    <tbody>{results.map(row => <tr key={row.draw}><th scope="row">{row.draw}</th><td className="time-cell">{row.timeLocal || '时间待定'}</td><td><Balls row={row} group={group} compact /></td>{group === '28类' && <td><div className="tags">{classification(row.result)?.map(label => <span key={label}>{label}</span>) || '—'}</div></td>}</tr>)}</tbody></table></div>;
}
function Trend({ results }) {
  return <div className="table-scroll"><table className="trend-table"><thead><tr>{['期号', '和值', '大', '小', '单', '双', '组合'].map(x => <th scope="col" key={x}>{x}</th>)}</tr></thead><tbody>{results.map(row => {
    const labels = classification(row.result);
    return <tr key={row.draw}><th scope="row">{row.draw}</th><td>{row.result ?? '—'}</td>{['大', '小', '单', '双'].map(label => <td key={label}>{labels?.includes(label) ? <span className="trend-dot">{label}</span> : <span className="muted">·</span>}</td>)}<td>{labels ? <span className="trend-combination">{labels.join('')}</span> : '—'}</td></tr>;
  })}</tbody></table></div>;
}
function Predictions({ predictions, results }) {
  const byDraw = new Map(results.map(row => [row.draw, row]));
  if (!predictions.length) return <p className="empty-small">暂无足够的连续开奖记录生成随机结果。</p>;
  return <><p className="prediction-note">由上一期开奖结果的固定种子生成，仅供娱乐，不代表预测能力。</p><div className="table-scroll"><table><thead><tr>{['期号', '随机结果', '实际开奖', '对照'].map(x => <th scope="col" key={x}>{x}</th>)}</tr></thead><tbody>{predictions.map(prediction => {
    const result = byDraw.get(prediction.draw);
    const labels = result && classification(result.result);
    const selected = [prediction.size ? '大' : '小', prediction.odd ? '单' : '双'];
    return <tr key={prediction.draw}><th scope="row">{prediction.draw}</th><td>{selected.join(' · ')}</td><td>{result?.result ?? '待开奖'}</td><td>{labels ? (labels.join('') === selected.join('') ? '一致' : '不一致') : '—'}</td></tr>;
  })}</tbody></table></div></>;
}
function GamePanel({ game }) {
  const [data, setData] = React.useState(null);
  const [error, setError] = React.useState('');
  const [view, setView] = React.useState('开奖记录');
  const [attempt, setAttempt] = React.useState(0);
  React.useEffect(() => {
    let active = true; let controller; let timer;
    async function load() {
      controller = new AbortController();
      try {
        const response = await fetch(`/api/${game.id}`, { signal: controller.signal });
        if (!response.ok) throw new Error('request failed');
        const result = await response.json();
        if (active) { setData(result); setError(''); }
      } catch (err) { if (active && err.name !== 'AbortError') setError('数据暂时无法加载，请稍后重试。'); }
      if (active) timer = setTimeout(load, 10000);
    }
    load();
    return () => { active = false; controller?.abort(); clearTimeout(timer); };
  }, [game.id, attempt]);
  const latest = data?.latest;
  const results = Array.isArray(data?.results) ? data.results : [];
  const predictions = Array.isArray(data?.predictions) ? data.predictions : [];
  const views = game.group === '28类' ? ['开奖记录', '号码走势', '随机预测'] : ['开奖记录'];
  return <section className="game-panel" aria-label={`${game.name}开奖结果`}>
    <div className="section-heading"><div><span className="eyebrow">LIVE RESULTS</span><h2>{game.name} <span>开奖结果</span></h2></div><span className="category-chip">{game.group}</span></div>
    {!latest ? <div className="empty-state" role="status"><span className="empty-icon">{error ? '!' : '···'}</span><h3>{error ? '暂时无法获取数据' : data ? '暂无开奖记录' : '正在加载开奖结果'}</h3><p>{error || (game.id === 'bg' && data ? '当前数据源未提供北京28，请选择其他彩种。' : data ? '该彩种尚无记录，请稍后再来查看。' : '正在连接数据源，请稍候。')}</p>{error && <button type="button" className="retry" onClick={() => setAttempt(value => value + 1)}>重新加载</button>}</div> : <>
      {error && <div className="warning" role="alert">{error} 当前显示上次成功获取的数据。</div>}
      <div className="latest-card"><div className="latest-top"><div><span className="latest-label"><span className="live-dot" /> 最新一期</span><div className="draw-number">第 <strong>{latest.draw}</strong> 期</div></div><div className="next-draw"><span>距离下期开奖</span><strong><Countdown nextDrawAt={latest.nextDrawAt} /></strong></div></div><div className="latest-numbers"><Balls row={latest} group={game.group}/>{game.group === '28类' && <div className="tags latest-tags">{classification(latest.result)?.map(label => <span key={label}>{label}</span>)}</div>}</div><div className="latest-bottom"><span>开奖时间：{latest.timeLocal || '时间待定'}</span><span>{latest.timeZone || ''}</span></div></div>
      <div className="history-heading"><div><span className="eyebrow">DRAW HISTORY</span><h3>开奖记录 <small>最近 {results.length} 期</small></h3></div><span className="refresh-hint">自动刷新</span></div>
      <nav className="view-tabs" aria-label="数据视图">{views.map(item => <button type="button" key={item} aria-pressed={view === item} className={view === item ? 'active' : ''} onClick={() => setView(item)}>{item}</button>)}</nav>
      <div className="view-content" role="region" aria-label={`${view}内容`} tabIndex={0} key={view}>
        {view === '开奖记录' ? <History results={results} group={game.group} /> : view === '号码走势' ? <Trend results={results} /> : <Predictions predictions={predictions} results={results} />}
      </div>
    </>}
  </section>;
}
export default function App() {
  const [selected, setSelected] = React.useState('ca');
  const game = allGames.find(item => item.id === selected) || allGames[0];
  return <div className="site"><div className="container"><header className="site-header"><a href="/" aria-label="PC28 首页"><img src={logo} alt="PC28" className="logo" /></a><div className="header-copy"><strong>开奖数据，一目了然</strong><span>RESULTS &amp; TRENDS</span></div></header>
    <div className="banner"><picture><source media="(max-width: 600px)" srcSet={mobileBanner}/><img src={banner} alt="" /></picture></div>
    <main className="workspace"><aside className="game-nav" aria-label="选择彩种"><div className="nav-heading"><div><span className="eyebrow">GAME CENTER</span><h1>彩种中心</h1></div><span className="game-count">{allGames.length} 彩种</span></div><p className="nav-intro">选择彩种，查看最新开奖</p><div className="mobile-groups" aria-label="彩种分类">{groups.map(group => <button key={group.name} type="button" aria-pressed={game.group === group.name} className={game.group === group.name ? 'selected' : ''} onClick={() => setSelected(group.games[0].id)}>{group.name}</button>)}</div>{groups.map(group => <section className={`nav-group ${game.group === group.name ? 'current-group' : ''}`} key={group.name}><div className="group-title"><span>{group.name}</span><small>{group.description}</small></div><div className="game-links">{group.games.map(item => <button type="button" key={item.id} className={selected === item.id ? 'selected' : ''} aria-pressed={selected === item.id} onClick={() => setSelected(item.id)}><span>{item.name}</span><span className="arrow" aria-hidden="true">›</span></button>)}</div></section>)}</aside><GamePanel key={game.id} game={game} /></main>
    <div className="disclaimer">开奖数据由第三方提供，仅供参考；随机预测仅供娱乐，请理性看待。</div><footer>PC28 · 开奖信息与历史走势</footer></div></div>;
}
