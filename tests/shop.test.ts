import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { allSlots, assign, buildGrid, deliver, deliveryCost, dims, DOOR, flood, footprint, load, newSave, placeProblem, slotTiles, spotZ, store, wipe, type Rot } from '../src/sim/shop';
import { buyFixture, buyUpgrade, FLOAT, moveFixture, place, putOut, sellFixture, topUp } from '../src/sim/day';
import { FIXTURES, type FixtureKind } from '../src/sim/data/fixtures';
import { UPGRADES, UPGRADE_IDS } from '../src/sim/data/upgrades';
import { PRODUCTS, PRODUCT_IDS } from '../src/sim/data/products';
import { Rng } from '../src/sim/rng';

describe('arranging the shop', () => {
  it('opens with a layout that follows its own rules', () => {
    const s = newSave();
    for (const f of s.fixtures) expect(placeProblem(s, f.kind, f.x, f.z, f.rot, f.uid), f.kind).toBeNull();
  });

  it('says why something cannot go there', () => {
    const s = newSave();
    expect(placeProblem(s, 'stand', -1, 3, 0)).toBe('outside');
    expect(placeProblem(s, 'rack', 8, 5, 0)).toBe('outside');
    expect(placeProblem(s, 'stand', 5, 2, 0)).toBe('taken');
    expect(placeProblem(s, 'stand', Math.floor(DOOR.x), 0, 0)).toBe('door');
    expect(placeProblem(s, 'stand', 2, Math.floor(spotZ(0, dims(s))), 0)).toBe('counter');
    expect(placeProblem(s, 'stand', 7, 5, 0)).toBeNull();
  });

  it('never lets a shelf be walled in, or the counter be cut off, however hard you try', () => {
    const kinds = Object.keys(FIXTURES) as FixtureKind[];
    for (let seed = 1; seed <= 12; seed++) {
      const r = new Rng(seed);
      const s = newSave(seed);
      s.money = 1e6;
      if (seed % 3 === 0) s.up.room = 2;
      const { w, d, spots } = dims(s);
      for (let i = 0; i < 260; i++) place(s, r.pick(kinds), r.int(w), r.int(d), r.int(4) as Rot);
      expect(s.fixtures.length, 'some of them should have fitted').toBeGreaterThan(8);

      const seen = flood(buildGrid(s), 4, 0);
      const walk = (x: number, z: number) => x >= 0 && z >= 0 && x < w && z < d && seen[z * w + x] === 1;
      for (let i = 0; i < spots; i++) expect(walk(2, Math.floor(spotZ(i, dims(s)))), `seed ${seed}: place ${i} at the counter`).toBe(true);
      expect(walk(0, 2), `seed ${seed}: behind the counter`).toBe(true);
      for (const f of s.fixtures) for (const [x, z] of slotTiles(f)) {
        expect(walk(x - 1, z) || walk(x + 1, z) || walk(x, z - 1) || walk(x, z + 1), `seed ${seed}: ${f.kind} at ${x},${z}`).toBe(true);
      }
      // And nothing overlaps.
      const used = new Set<string>();
      for (const f of s.fixtures) {
        const fp = footprint(f.kind, f.rot);
        for (let z = 0; z < fp.d; z++) for (let x = 0; x < fp.w; x++) {
          const k = `${f.x + x},${f.z + z}`;
          expect(used.has(k), `seed ${seed}: two things on ${k}`).toBe(false);
          used.add(k);
        }
      }
    }
  });

  it('moves things only where they fit', () => {
    const s = newSave();
    expect(moveFixture(s, 5, 5, 2, 0)).toBe(false);
    expect(moveFixture(s, 5, 5, 6, 0)).toBe(true);
    expect(s.fixtures.find((f) => f.uid === 5)).toMatchObject({ x: 5, z: 6 });
  });

  it('makes room when the walls move', () => {
    for (const first of [['flap', 'room', 'room'], ['room', 'flap', 'room']] as const) {
      const s = newSave();
      s.night = 30;
      s.money = 1e6;
      for (let i = 0; i < 6; i++) buyFixture(s, 'stand');
      for (const id of first) expect(buyUpgrade(s, id)).toBe(true);
      for (const f of s.fixtures) expect(placeProblem(s, f.kind, f.x, f.z, f.rot, f.uid), `${f.kind} after ${first}`).toBeNull();
    }
  });
});

describe('money', () => {
  it('takes fittings back for what they cost', () => {
    const s = newSave();
    s.money = 100;
    const f = buyFixture(s, 'stand')!;
    expect(s.money).toBe(100 - FIXTURES.stand.price);
    assign(s, allSlots(s).find((r) => r.uid === f.uid)!, 'crisps');
    deliver(s);
    sellFixture(s, f.uid);
    // The other shelves were topped up by the same delivery, so only the stand and its crisps come back.
    const spentOnRest = deliveryCost(newSave());
    expect(s.money).toBeCloseTo(100 - spentOnRest);
  });

  it('will not sell you what you cannot pay for', () => {
    const s = newSave();
    s.money = 3;
    expect(buyFixture(s, 'freezer')).toBeNull();
    expect(buyUpgrade(s, 'mop')).toBe(false);
    expect(putOut(s, 'ice')).toBeNull();
    expect(s.money).toBe(3);
  });

  it('spreads a thin delivery across every shelf', () => {
    const s = newSave();
    for (const r of allSlots(s)) r.state.qty = 0;
    s.money = 7;
    deliver(s);
    expect(s.money).toBeGreaterThanOrEqual(0);
    expect(allSlots(s).filter((r) => r.state.qty > 0).length).toBe(allSlots(s).length);
  });

  it('leaves a float when the till is empty', () => {
    const s = newSave();
    s.money = 4;
    expect(topUp(s)).toBe(true);
    expect(s.money).toBe(FLOAT);
    expect(topUp(s)).toBe(false);
  });

  it('sells everything for more than it costs, and has somewhere to keep it', () => {
    for (const id of PRODUCT_IDS) {
      expect(PRODUCTS[id].price, id).toBeGreaterThan(PRODUCTS[id].cost);
      expect(Object.values(FIXTURES).some((f) => f.keep.includes(PRODUCTS[id].keep)), id).toBe(true);
    }
  });

  it('lets every improvement be bought, in order, once', () => {
    for (const id of UPGRADE_IDS) {
      const s = newSave();
      s.night = 99;
      s.money = 1e6;
      for (const step of UPGRADES[id].steps) {
        const had = s.money;
        expect(buyUpgrade(s, id), id).toBe(true);
        expect(had - s.money, id).toBe(step.price);
      }
      expect(buyUpgrade(s, id), `${id} again`).toBe(false);
    }
  });
});

describe('saving', () => {
  const box = new Map<string, string>();
  beforeEach(() => {
    box.clear();
    (globalThis as { localStorage?: unknown }).localStorage = { getItem: (k: string) => box.get(k) ?? null, setItem: (k: string, v: string) => box.set(k, v), removeItem: (k: string) => box.delete(k) };
  });
  afterEach(() => delete (globalThis as { localStorage?: unknown }).localStorage);

  it('comes back exactly as it was left', () => {
    const s = newSave(8);
    s.night = 5;
    s.found.push('moth');
    s.style.sign = 'LAMPLIT';
    store(s);
    expect(load()).toEqual(s);
    wipe();
    expect(load()).toBeNull();
  });

  it('fills in what an older save did not have', () => {
    const { taught: _t, revealed: _r, ...old } = newSave(8);
    box.set('night-shift.save', JSON.stringify({ ...old, style: { floor: 'checker' } }));
    const s = load()!;
    expect(s.taught).toEqual([]);
    expect(s.revealed).toBe(false);
    expect(s.style.floor).toBe('checker');
    expect(s.style.sign).toBe('BAY 4');
  });

  it('starts over rather than falling over when the save is rubbish', () => {
    for (const t of ['', 'nonsense', '{}', '{"v":2,"fixtures":[]}', 'null', '[]']) {
      box.set('night-shift.save', t);
      expect(load(), JSON.stringify(t)).toBeNull();
    }
  });

  it('still plays when the browser refuses to store anything', () => {
    delete (globalThis as { localStorage?: unknown }).localStorage;
    expect(() => store(newSave())).not.toThrow();
    expect(load()).toBeNull();
    expect(() => wipe()).not.toThrow();
  });
});
