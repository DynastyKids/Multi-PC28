import React from 'react';
import { Box, Tab, Tabs } from '@mui/material';
import Game from './games/Game';
import canada from '../../img/canada.png';
import china from '../../img/china.png';
import btc from '../../img/ctc.png';

const games = [
  { id: 'ca', label: '加拿大28', logo: canada },
  { id: 'bg', label: '北京28', logo: china },
  { id: 'btc', label: '比特币28', logo: btc }
];
export default function BodyTab() {
  const [selected, setSelected] = React.useState(0);
  return <Box sx={{ width: '100%' }}>
    <Tabs value={selected} onChange={(_, value) => setSelected(value)} textColor="secondary" indicatorColor="secondary" variant="fullWidth" aria-label="彩种">
      {games.map(game => <Tab key={game.id} label={game.label} />)}
    </Tabs>
    <Box sx={{ p: 3 }}><Game key={games[selected].id} game={games[selected]} /></Box>
  </Box>;
}
