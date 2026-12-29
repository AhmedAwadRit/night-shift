import { describe, expect, it } from 'vitest';
import { LINES, REGULARS, SHRUGS, SPECIES, SPECIES_IDS, type Need } from '../src/sim/data/species';
import { FOUND_NOTES, LAST_NOTE, NOTES } from '../src/sim/data/story';
import { PRODUCTS, PRODUCT_IDS } from '../src/sim/data/products';
import { needsOf, planNight, ROUTES } from '../src/sim/data/routes';
import { wantedBy } from '../src/sim/shop';
import { Rng } from '../src/sim/rng';
import { complaints } from './tunes';

const NEEDS = Object.keys(LINES) as Need[];

describe('what people say', () => {
  it('never gives them away', () => {
    const giveaways = [...SPECIES_IDS.filter((s) => s !== 'person'), ...PRODUCT_IDS.map((id) => PRODUCTS[id].name.toLowerCase())];
    for (const n of NEEDS) {
      expect(LINES[n].length, n).toBeGreaterThanOrEqual(3);
      for (const l of LINES[n]) for (const w of giveaways) expect(l.toLowerCase(), `"${l}"`).not.toMatch(new RegExp(`\\b${w}s?\\b`));
    }
  });

  it('means different things from different people', () => {
    for (const n of NEEDS) {
      const items = SPECIES_IDS.flatMap((s) => SPECIES[s].wants[n]?.item ?? []);
      expect(new Set(items).size, n).toBeGreaterThanOrEqual(3);
    }
  });

  it('fits in a speech bubble', () => {
    const said = SPECIES_IDS.flatMap((s) => [...Object.values(SPECIES[s].wants).flatMap((w) => [w.hint, w.thanks]), SPECIES[s].harmLine, ...Object.values(SHRUGS[s] ?? {})]);
    for (const l of [...said, ...NEEDS.flatMap((n) => LINES[n])]) expect(l.length, l).toBeLessThanOrEqual(75);
  });

  it('has Odete say something about everything that comes back', () => {
    for (const s of REGULARS) if (s !== 'signal') expect(FOUND_NOTES[s], s).toBeTruthy();
    // The badge is answered by the note that uses the name on it.
    expect(LAST_NOTE).toContain('{name}');
    for (let n = 1; n <= 9; n++) expect(NOTES[n], `night ${n}`).toBeTruthy();
  });
});

describe('the timetable', () => {
  it('never brings anybody the supplier cannot help you with', () => {
    for (const s of SPECIES_IDS) expect(needsOf(s, SPECIES[s].night).length, s).toBeGreaterThan(0);
    for (let night = 1; night <= 24; night++) for (let seed = 1; seed <= 6; seed++) {
      const can = wantedBy(night);
      for (const b of planNight(night, new Rng(seed), () => 0)) for (const p of b.pax) {
        expect(SPECIES[p.species].night, `${p.species} on night ${night}`).toBeLessThanOrEqual(night);
        const w = SPECIES[p.species].wants[p.need];
        expect(w, `${p.species} ${p.need}`).toBeTruthy();
        expect(can).toContain(w!.item);
      }
    }
  });

  it('introduces somebody new nearly every night of the first week', () => {
    for (const r of Object.values(ROUTES)) {
      const plan = planNight(r.night, new Rng(2), () => 0);
      const on = new Set(plan.flatMap((b) => b.pax.map((p) => p.species)));
      for (const s of SPECIES_IDS) if (SPECIES[s].night === r.night) expect(on.has(s), `${s} on night ${r.night}`).toBe(true);
    }
  });
});

describe('the radio', () => {
  it('keeps time and stays in tune', () => expect(complaints()).toEqual([]));
});
