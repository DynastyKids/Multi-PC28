import { createHash } from 'node:crypto';

// Each draw is seeded only from the immediately preceding result, so later
// results do not change a prediction that has already been displayed.
export function generatePredictions(game, results) {
  const ordered = [...results].sort((a, b) => b.draw - a.draw);
  const predictions = [];
  for (let index = -1; index < ordered.length - 1; index++) {
    const previous = ordered[index + 1];
    const target = index === -1 ? previous.draw + 1 : ordered[index].draw;
    if (!Number.isSafeInteger(previous.draw) || target !== previous.draw + 1 || !Number.isSafeInteger(target)) continue;
    const seed = JSON.stringify(['pc28-random-v1', game, previous.draw, previous.calc, previous.result, target]);
    const bytes = createHash('sha256').update(seed).digest();
    predictions.push({ draw: target, size: bytes[0] & 1, odd: bytes[1] & 1 });
  }
  return predictions;
}
