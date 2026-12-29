// Plays the campaign with bots of different skill and prints how it goes.
//   npx tsx tests/balance.ts [nights] [seed]        one run each, night by night
//   npx tsx tests/balance.ts [nights] all           many seeds, only the trouble spots
import { newSave, type Save } from '../src/sim/shop';
import { Night } from '../src/sim/night';
import { Bot, dayShift, DECENT, EXPERT, NOVICE, type BotSkill } from '../src/sim/bot';
import { Rng } from '../src/sim/rng';
import type { Result } from '../src/sim/types';

const NIGHTS = Number(process.argv[2] ?? 14);

export function play(skill: BotSkill, seed: number, nights: number, each: (r: Result, n: Night, s: Save, before: number, missing: string[]) => void): Save {
  const s = newSave(seed);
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
    const r = n.finish();
    each(r, n, s, before, missing);
  }
  return s;
}

const skills = [['NOVICE', NOVICE], ['DECENT', DECENT], ['EXPERT', EXPERT]] as const;
if (process.argv[3] === 'all') {
  for (const [name, sk] of skills) {
    const found: number[] = [];
    const cash: number[][] = [];
    let bad = 0;
    for (let seed = 1; seed <= 10; seed++) {
      let done = 0;
      play(sk, seed, NIGHTS, (r, n, s, _b, missing) => {
        const t = r.tally;
        (cash[r.night] ??= []).push(s.money);
        if (!done && s.found.length >= 8) done = r.night;
        if (t.served < t.total * 0.9 || missing.length) {
          bad++;
          console.log(`  ${name} seed ${seed} N${r.night}: served ${t.served}/${t.total}, stranded ${t.stranded}, ${(n.t / 60).toFixed(1)}m, purse ${s.money.toFixed(0)}, missing [${missing}]`);
        }
      });
      found.push(done);
    }
    console.log(`${name}: ${bad} rough nights of ${NIGHTS * 10}. Everything found by night ${found.map((f) => f || '-').join(', ')}. Purse after each night: ${cash.slice(1).map((c, i) => `${i + 1}:${Math.round(c.reduce((a, b) => a + b, 0) / c.length)}`).join(' ')}`);
  }
} else {
  for (const [name, sk] of skills) {
    console.log(`\n${name}`);
    play(sk, Number(process.argv[3] ?? 5), NIGHTS, (r, n, s, before, missing) => {
      const t = r.tally;
      console.log(
        `N${String(r.night).padStart(2)} ${(n.t / 60).toFixed(1)}m  served ${t.served}/${t.total}  first-try ${t.perfect}  stranded ${t.stranded}  refused ${t.refused} harm ${t.harmed}  best ${t.best}  sales ${t.sales.toFixed(0)} tips ${t.tips.toFixed(0)} imp ${t.impulse.toFixed(0)} bonus ${r.bonus}  stock -${t.stock.toFixed(0)}  net ${(s.money - before).toFixed(0)}  purse ${s.money.toFixed(0)}  clean ${(r.clean * 100).toFixed(0)}%  found ${s.found.length}  ${missing.length ? 'NO STOCK: ' + missing.join(',') : ''} ${JSON.stringify(s.up).replace(/["{}]/g, '')}`,
      );
    });
  }
}
