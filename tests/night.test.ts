import { describe, expect, it } from 'vitest';
import { BUS, Night } from '../src/sim/night';
import { newSave, trustLevel } from '../src/sim/shop';
import { SPECIES, SPECIES_IDS, type Need, type Species } from '../src/sim/data/species';
import { PRODUCTS, PRODUCT_IDS } from '../src/sim/data/products';
import { hand, STILL, until, visit } from './helpers';

const wants = (sp: Species) => Object.entries(SPECIES[sp].wants) as [Need, { item: (typeof PRODUCT_IDS)[number] }][];

describe('serving people', () => {
  it('pays, thanks and learns when it is the right thing', () => {
    for (const sp of SPECIES_IDS) for (const [need, w] of wants(sp)) {
      const { n, g, s } = visit(sp, need);
      const had = s.money;
      const ev = hand(n, g, w.item);
      expect(ev.map((e) => e.e), `${sp} ${need}`).toContain('serve');
      expect(s.money, `${sp} ${need}`).toBeGreaterThanOrEqual(had + PRODUCTS[w.item].price);
      expect(g.says?.tone).toBe('thanks');
      expect(n.clerk.hands).toEqual([]);
      expect(s.learned).toContain(`${sp}.${need}`);
      expect(s.met).toContain(sp);
      expect(n.tally).toMatchObject({ served: 1, perfect: 1, harmed: 0, refused: 0 });
    }
  });

  it('gives a hint, not a sale, when it is the wrong thing', () => {
    const { n, g, s } = visit('reservoir', 'hungry');
    const had = s.money;
    const ev = hand(n, g, 'sandwich');
    expect(ev.map((e) => e.e)).toContain('refuse');
    expect(s.money).toBe(had);
    expect(n.clerk.hands).toEqual(['sandwich']);
    expect(g.state).toBe('waiting');
    // A second try still works.
    until(n, () => g.says?.tone === 'hint', 6);
    expect(hand(n, g, 'fishflakes').map((e) => e.e)).toContain('serve');
    expect(n.tally.perfect).toBe(0);
  });

  it('upsets exactly the people it should', () => {
    for (const sp of SPECIES_IDS) for (const [need, w] of wants(sp)) for (const id of PRODUCT_IDS) {
      if (id === w.item) continue;
      const bad = PRODUCTS[id].tags.some((t) => SPECIES[sp].harm.includes(t));
      const { n, g } = visit(sp, need);
      const got = hand(n, g, id).map((e) => e.e);
      expect(got.includes('harm'), `${id} to a ${sp} who is ${need}`).toBe(bad);
      expect(got.includes('refuse'), `${id} to a ${sp} who is ${need}`).toBe(!bad);
    }
  }, 60_000);

  it('only counts from behind the counter', () => {
    const { n, g } = visit('person', 'hungry');
    Object.assign(n.clerk, { x: 3.4, z: g.z, heading: -Math.PI / 2, hands: ['sandwich'] });
    n.update(1 / 30, STILL);
    expect(n.clerk.target?.kind).not.toBe('guest');
  });

  it('knocks a lamp out when a moth sees a light, and a bulb puts it back', () => {
    const { n, g } = visit('moth', 'hungry');
    hand(n, g, 'candles');
    until(n, () => n.tubes.some((t) => t < 0.5), 20);
    const i = n.tubes.findIndex((t) => t < 0.5);
    const [x, z] = n.tubeAt[i];
    expect(n.lightAt(x, z)).toBeLessThan(0.7);
    Object.assign(n.clerk, { x, z, hands: ['bulb'], path: [], then: null });
    n.update(1 / 30, STILL);
    expect(n.clerk.target).toEqual({ kind: 'tube', i });
    n.update(1 / 30, { ...STILL, act: true });
    expect(n.tubes[i]).toBe(1);
    expect(n.clerk.hands).toEqual([]);
  });

  it('takes the power out when the signal gets wet, and it comes back by itself', () => {
    const { n, g } = visit('signal', 'hungry');
    hand(n, g, 'water');
    until(n, () => n.power < 0.1, 20);
    until(n, () => n.power > 0.95, 60);
  });
});

describe('the floor', () => {
  it('shows people for what they are only where it is clean and lit', () => {
    const { n, g } = visit('beetroot', 'hungry');
    n.grime.splash(g.x + 0.5, g.z + 1, 4, 1, 0, n.rng);
    const dirty = n.sight(g);
    n.grime.splash(g.x + 0.5, g.z + 1, 4, -1, 1, n.rng);
    const clean = n.sight(g);
    expect(clean).toBeGreaterThan(dirty + 0.3);
    n.power = 0;
    expect(n.sight(g)).toBeLessThan(0.05);
  });

  it('gets cleaner where you mop', () => {
    const s = newSave(2);
    const n = new Night(s, 5);
    Object.assign(n.clerk, { x: 4, z: 6 });
    const was = n.grime.clarityAt(4.5, 6, n.gloss);
    for (let i = 0; i < 150; i++) n.update(1 / 30, { ...STILL, mop: true, mx: Math.sin(i / 8), mz: Math.cos(i / 8) });
    expect(n.tally.mopped).toBeGreaterThan(0);
    expect(n.grime.clarityAt(n.clerk.x, n.clerk.z, n.gloss)).toBeGreaterThan(was);
  });
});

describe('buses', () => {
  it('leaves people behind when nobody serves them, and still gets to morning', () => {
    const s = newSave(4);
    s.night = 6;
    const n = new Night(s, 9);
    let guard = 0;
    const seen = new Set<string>();
    while (n.phase !== 'over' && guard++ < 30 * 60 * 25) {
      n.update(1 / 30, STILL);
      for (const e of n.events.splice(0)) seen.add(e.e);
      for (const g of n.guests) if (!Number.isFinite(g.x + g.z)) throw new Error(`${g.species} walked off the map`);
    }
    expect(n.phase).toBe('over');
    expect(n.guests.length).toBe(0);
    expect(n.tally.stranded).toBe(n.tally.total);
    expect([...seen]).toEqual(expect.arrayContaining(['bus-honk', 'strand', 'walkout', 'dawn', 'over']));
  });

  it('lets a stranded customer help out once they are looked after', () => {
    const { n, g } = visit('statue', 'sore');
    until(n, () => g.state === 'stranded', 90);
    Object.assign(n.clerk, { x: g.x + 0.6, z: g.z, hands: ['glue'], path: [], then: null });
    until(n, () => g.path.length === 0, 30);
    Object.assign(n.clerk, { x: g.x + 0.6, z: g.z, heading: -Math.PI / 2, vx: 0, vz: 0 });
    n.update(1 / 30, STILL);
    n.update(1 / 30, { ...STILL, act: true });
    until(n, () => g.state === 'helping' || g.state === 'leaving', 20);
    expect(n.tally.helped).toBe(1);
  });

  it('comes sooner when asked', () => {
    const early = new Night(newSave(4), 9);
    until(early, () => early.bus.phase === 'open', 40, () => ({ skip: true }));
    const late = new Night(newSave(4), 9);
    until(late, () => late.bus.phase === 'open', 40);
    expect(early.t).toBeLessThan(late.t - 10);
  });

  it('waits half as long again for patient players', () => {
    const a = new Night(newSave(4), 9).plan[0].dwell;
    const b = new Night(newSave(4), 9, true).plan[0].dwell;
    expect(b).toBe(Math.round(a * 1.5));
  });
});

describe('the bonuses', () => {
  const few = (served: number, refused = 0) => {
    const { n } = visit('person', 'hungry');
    Object.assign(n.tally, { total: 10, served, refused });
    return n.goals().find((g) => g.id === 'first-time')!;
  };

  it('does not reward getting nothing wrong by doing nothing', () => {
    expect(few(0)).toMatchObject({ done: false, missed: '0 served' });
    expect(few(4)).toMatchObject({ done: false, missed: '4 served' });
    expect(few(5).done).toBe(true);
    expect(few(9, 1).done).toBe(true);
    expect(few(9, 2)).toMatchObject({ done: false, missed: '2 wrong' });
  });
});

describe('the last bus', () => {
  const ready = () => {
    const s = newSave(4);
    s.night = 12;
    for (const sp of SPECIES_IDS) if (sp !== 'person') {
      s.found.push(sp);
      s.trust[sp] = 9;
    }
    return s;
  };
  const toDawn = (n: Night) => {
    n.plan.length = 1;
    n.plan[0].pax = [];
    n.bus.wait = 0.1;
    return until(n, () => n.phase === 'last' || n.phase === 'over', 60);
  };

  it('does not come until everything is found and Odete has said so', () => {
    const early = ready();
    const n = new Night(early, 3);
    toDawn(n);
    expect(n.phase).toBe('over');
    const told = ready();
    told.taught.push('last');
    const m = new Night(told, 3);
    toDawn(m);
    expect(m.phase).toBe('last');
  });

  it('can be boarded, or not', () => {
    for (const [how, ended] of [['board', 'left'], ['stay', 'stayed']] as const) {
      const s = ready();
      s.taught.push('last');
      const n = new Night(s, 3);
      toDawn(n);
      until(n, () => n.bus.phase === 'open', 20);
      expect(n.walkTo(0, 0, how === 'board' ? { kind: 'board', x: BUS.off } : { kind: 'stay' }), how).toBe(true);
      until(n, () => !!s.ended, 30);
      expect(s.ended).toBe(ended);
    }
  });

  it('only comes once', () => {
    const s = ready();
    s.taught.push('last');
    s.ended = 'stayed';
    const n = new Night(s, 3);
    toDawn(n);
    expect(n.phase).toBe('over');
  });
});

describe('getting to know people', () => {
  it('takes a few good visits before somebody gives something back', () => {
    const s = newSave(3);
    let visits = 0;
    for (; visits < 20 && !s.found.includes('moth'); visits++) {
      const v = visit('moth', 'hungry', (q) => Object.assign(q, { trust: s.trust, found: s.found, learned: s.learned }));
      hand(v.n, v.g, 'socks');
      until(v.n, () => v.g.state !== 'thanking' && v.g.state !== 'waiting', 20);
    }
    expect(s.found).toEqual(['moth']);
    expect(trustLevel(s, 'moth')).toBe(3);
    expect(visits).toBeGreaterThan(4);
    expect(visits).toBeLessThan(12);
  });
});
