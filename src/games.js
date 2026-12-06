export const groups = [
  { name: '28类', description: '三球相加 · 大小单双', games: [
    { id: 'ca', name: '加拿大28' }, { id: 'eu28', name: '欧洲28' },
    { id: 'btc', name: '比特28' }, { id: 'ff28', name: '分分28' }, { id: 'bg', name: '北京28' }
  ] },
  { name: 'PK10', description: '十位开奖号码', games: [
    { id: 'aus10', name: '澳洲幸运10' }, { id: 'eu10', name: '欧洲幸运10' }
  ] },
  { name: '时时彩', description: '五位开奖号码', games: [
    { id: 'aus5', name: '澳洲幸运5' }, { id: 'eu5', name: '欧洲幸运5' }
  ] },
  { name: '六合彩', description: '七位开奖号码', games: [
    { id: 'mo6', name: '澳门六合彩' }, { id: 'hk6', name: '香港六合彩' }, { id: 'newmo6', name: '新澳门六合彩' }
  ] }
];
export const allGames = groups.flatMap(group => group.games.map(game => ({ ...game, group: group.name })));

