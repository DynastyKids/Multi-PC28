import React from 'react';
import { Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow } from '@mui/material';
import iconYes from '../../img/icon_yes.png';
import iconNo from '../../img/icon_no.png';

export default function PredictTable({ preddata, histdata }) {
  const results = new Map(histdata.Data.map(item => [item.draw, item]));
  return <TableContainer component={Paper}><Table sx={{ minWidth: 650 }} aria-label="预测">
    <TableHead><TableRow>{['期号', '开奖', '预测', '结果'].map(label => <TableCell align="center" key={label}>{label}</TableCell>)}</TableRow></TableHead>
    <TableBody>{preddata.Data.map(row => {
      const result = results.get(row.draw);
      const match = result && ((result.result >= 14 ? 1 : 0) === row.size && result.result % 2 === row.odd);
      return <TableRow key={row.draw}><TableCell align="center">{row.draw}</TableCell><TableCell align="center">{result ? `${result.calc} = ${result.result}` : ''}</TableCell><TableCell align="center">{row.size === 1 ? '大' : '小'} | {row.odd === 1 ? '奇' : '偶'}</TableCell><TableCell align="center">{result && <img src={match ? iconYes : iconNo} alt={match ? '正确' : '错误'} />}</TableCell></TableRow>;
    })}</TableBody>
  </Table></TableContainer>;
}
