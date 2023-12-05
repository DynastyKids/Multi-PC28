// Unix seconds identify an instant; these zones control display only.
const GAME_ZONES = Object.freeze({
  ca: 'America/Vancouver',
  bg: 'Asia/Shanghai',
  aus10: 'Australia/Sydney', aus5: 'Australia/Sydney',
  mo6: 'Asia/Macau', newmo6: 'Asia/Macau', hk6: 'Asia/Hong_Kong',
  eu28: 'UTC', eu10: 'UTC', eu5: 'UTC', btc: 'UTC', ff28: 'UTC'
});

export function localTime(game, timestamp) {
  const zone = GAME_ZONES[game] || 'UTC';
  if (timestamp === null || timestamp === undefined) return { timeZone: zone, timeLocal: null };
  const seconds = Number(timestamp);
  if (!Number.isSafeInteger(seconds)) return { timeZone: zone, timeLocal: null };
  const date = new Date(seconds * 1000);
  if (Number.isNaN(date.getTime())) return { timeZone: zone, timeLocal: null };
  const formatter = new Intl.DateTimeFormat('en-GB', {timeZone: zone, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23', timeZoneName: 'shortOffset'});
  const parts = Object.fromEntries(formatter.formatToParts(date).map(part => [part.type, part.value]));
  const offset = zone === 'UTC' ? 'UTC' : parts.timeZoneName;
  return { timeZone: zone, timeLocal: `${parts.year}-${parts.month}-${parts.day} ${parts.hour}:${parts.minute}:${parts.second} ${offset}` };
}
