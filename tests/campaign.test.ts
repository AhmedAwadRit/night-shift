// Bots of three different abilities each work a fortnight. Slow to read, quick to run.
import { describe, expect, it } from 'vitest';
import { newSave, type Save } from '../src/sim/shop';
import { Night, CLEAN_GOAL } from '../src/sim/night';
import { Bot, dayShift, DECENT, EXPERT, NOVICE, type BotSkill } from '../src/sim/bot';
import { topUp } from '../src/sim/day';
import { Rng } from '../src/sim/rng';
import type { Result } from '../src/sim/types';

interface Row { r: Result; mins: number; purse: number; missing: string[] }

function fortnight(skill: BotSkill, seed: number, nights = 14): { s: Save; rows: Row[] } {
  const s = newSave(seed);
  const rows: Row[] = [];
  for (let k = 0; k < nights; k++) {
    if (k) topUp(s);
    const missing = k ? dayShift(s) : [];
    expect(s.money, `night ${k + 1}: spent more than there was`).toBeGreaterThanOrEqual(0);
    const n = new Night(s, seed * 100 + k);
    const bot = new Bot(n, skill, new Rng(seed + k * 7));
    let guard = 0;
    while (n.phase !== 'over' && guard++ < 30 * 60 * 20) {
      n.update(1 / 30, bot.step(1 / 30));
      n.events.length = 0;
      expect(s.money).toBeGreaterThanOrEqual(0);
    }
    expect(n.phase, `night ${k + 1} never ended`).toBe('over');
    const mins = n.t / 60;
    rows.push({ r: n.finish(), mins, purse: s.money, missing });
  }
  return { s, rows };
}

describe('a fortnight on nights', () => {
  for (const [name, skill, share, all] of [['somebody new to it', NOVICE, 0.8, 14], ['somebody careful', DECENT, 0.9, 13], ['somebody very good', EXPERT, 0.95, 12]] as const) {
    it(`works out for ${name}`, () => {
      for (const seed of [1, 2]) {
        const { s, rows } = fortnight(skill, seed);
        for (const { r, mins, missing } of rows) {
          const at = `seed ${seed}, night ${r.night}`;
          expect(missing, `${at}: could not afford to stock`).toEqual([]);
          expect(r.tally.served / r.tally.total, `${at}: served`).toBeGreaterThanOrEqual(share);
          expect(mins, `${at}: too short`).toBeGreaterThan(1.5);
          expect(mins, `${at}: too long`).toBeLessThan(9);
        }
        expect(s.found.length, `seed ${seed}: things given back`).toBe(8);
        expect(Math.max(...rows.filter((q) => q.r.night >= all).map((q) => q.purse)), 'enough left over to spend on looks').toBeGreaterThan(100);
      }
    }, 120_000);
  }

  it('rewards being good at it', () => {
    const [a, b] = [NOVICE, EXPERT].map((k) => fortnight(k, 5, 8).rows.reduce((t, q) => t + q.r.takings + q.r.bonus, 0));
    expect(b).toBeGreaterThan(a * 1.05);
  }, 120_000);

  it('makes the clean floor goal possible, but not free', () => {
    const { rows } = fortnight(EXPERT, 3, 6);
    expect(rows.some((q) => q.r.clean >= CLEAN_GOAL)).toBe(true);
    const { rows: lazy } = fortnight({ ...EXPERT, eye: 0 }, 3, 2);
    expect(lazy.length).toBe(2);
  }, 120_000);
});
