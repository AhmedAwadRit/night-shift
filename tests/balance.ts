// Plays the campaign with bots of different skill and prints how it goes.
//   npx tsx tests/balance.ts
import { newSave, dims } from '../src/sim/shop';
import { Night } from '../src/sim/night';
import { Bot, dayShift, DECENT, EXPERT, NOVICE, type BotSkill } from '../src/sim/bot';
import { Rng } from '../src/sim/rng';

const NIGHTS = Number(process.argv[2] ?? 14);
export function play(skill: BotSkill, seed: number, nights: number, log = false): string[] {
  const s = newSave(seed);
  const rows: string[] = [];
  for (let k = 0; k < nights; k++) {
    const missing = k ? dayShift(s) : [];
    const before = s.money;
    const n = new Night(s, seed * 100 + k);
    const bot = new Bot(n, skill, new Rng(seed + k * 7));
    let guard = 0;
    while (n.phase !== 'over' && guard++ < 60 * 60 * 20) {
      n.update(1 / 30, bot.step(1 / 30));
      n.events.length = 0;
      if (n.phase === 'last') {
        s.ended = 'stayed';
        n.phase = 'over';
      }
    }
    const t = n.tally;
    const r = n.finish();
    rows.push(
      `N${String(r.night).padStart(2)} ${(n.t / 60).toFixed(1)}m  served ${String(t.served).padStart(2)}/${String(t.total).padStart(2)}  first-try ${String(t.perfect).padStart(2)}  stranded ${t.stranded}  refused ${t.refused} harm ${t.harmed}  best ${t.best}  sales ${t.sales.toFixed(1)} tips ${t.tips.toFixed(1)} imp ${t.impulse.toFixed(1)} bonus ${r.bonus}  stock -${t.stock.toFixed(1)}  net ${(s.money - before).toFixed(1).padStart(6)}  purse ${s.money.toFixed(1).padStart(6)}  clean ${(r.clean * 100).toFixed(0)}%  found ${s.found.length}  ${missing.length ? 'NO STOCK: ' + missing.join(',') : ''} ${JSON.stringify(s.up).replace(/["{}]/g, '')}`,
    );
  }
  if (log) console.log(rows.join('\n'));
  return rows;
}
for (const [name, sk] of [['NOVICE', NOVICE], ['DECENT', DECENT], ['EXPERT', EXPERT]] as const) {
  console.log(`\n${name}`);
  play(sk, 5, NIGHTS, true);
}
void dims;
