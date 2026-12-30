// Stand-ins for a person at the controls. Whatever they press goes into the trace, so the native
// side only has to press the same things: none of this is ported.
import { PRODUCTS, PRODUCT_IDS, type ProductId } from '../../../src/sim/data/products';
import { SPECIES } from '../../../src/sim/data/species';
import type { Night } from '../../../src/sim/night';
import type { Rng } from '../../../src/sim/rng';
import { STOCK_DOOR, type SlotRef } from '../../../src/sim/shop';
import type { Guest, Input, Target } from '../../../src/sim/types';

export interface Move {
  inp: Input;
  /** A tap: walk there, and perhaps do something on arrival. */
  go?: { x: number; z: number; then: Target | null };
  /** Pressed the label over the thing itself, which acts at once. */
  tag?: boolean;
  /** Opened or closed a menu. */
  freeze?: boolean;
}
export type Player = (n: Night, dt: number) => Move;

const still = (): Input => ({ mx: 0, mz: 0, mop: false, act: false, cycle: 0, skip: false });

/** The camera looks along this, and "up" on the keys means away from it. */
const YAW = (28 * Math.PI) / 180;

/** What the browser makes of the arrow keys: eight directions, none of them along a shelf. */
function keyed(x: number, z: number): [number, number] {
  const L = Math.hypot(x, z);
  if (L > 1) {
    x /= L;
    z /= L;
  }
  return [x * Math.cos(YAW) - z * Math.sin(YAW), -x * Math.sin(YAW) - z * Math.cos(YAW)];
}
const KEYS: [number, number][] = [[0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1], [-1, 0], [-1, 1]].map(([x, z]) => keyed(x, z));

/** The arrow keys that lead most nearly the right way. */
function towards(dx: number, dz: number): [number, number] {
  let best = KEYS[0];
  for (const k of KEYS) if ((k[0] * dx + k[1] * dz) / Math.hypot(...k) > (best[0] * dx + best[1] * dz) / Math.hypot(...best)) best = k;
  return best;
}

/** Does nothing at all. */
export const idle: Player = () => ({ inp: still() });

/** Somebody who has never seen a shop: leans on the keys, walks into things, tries every button. */
export function flailing(rng: Rng, stick = false): Player {
  let left = 0;
  let dir: [number, number] = [0, 0];
  let aim: [number, number] | null = null;
  let mop = false;
  let frozen = 0;
  return (n, dt) => {
    const inp = still();
    const c = n.clerk;
    if (frozen > 0) {
      frozen -= dt;
      return frozen > 0 ? { inp } : { inp, freeze: false };
    }
    left -= dt;
    if (left <= 0) {
      left = rng.range(0.1, 1.6);
      mop = rng.chance(0.4);
      aim = null;
      if (stick) {
        const a = rng.range(-Math.PI, Math.PI);
        const r = rng.chance(0.15) ? rng.range(0, 0.2) : rng.range(0.2, 1);
        dir = [Math.sin(a) * r, Math.cos(a) * r];
      } else if (rng.chance(0.2)) dir = [0, 0];
      else if (rng.chance(0.6)) {
        const near = [...n.slots.map((s) => [s.x, s.z]), ...n.guests.filter((g) => g.z > 0).map((g) => [g.x, g.z]), [0.5, rng.range(1, 6)], [0.4, STOCK_DOOR(n.dm.d).z]] as [number, number][];
        aim = rng.pick(near);
        left = rng.range(0.6, 3);
      } else dir = rng.pick(KEYS);
    }
    if (aim) dir = towards(aim[0] - c.x, aim[1] - c.z);
    if (stick && rng.chance(dt * 6)) dir = [dir[0] * 0.9 + rng.range(-0.1, 0.1), dir[1] * 0.9 + rng.range(-0.1, 0.1)];
    [inp.mx, inp.mz] = dir;
    inp.mop = mop;
    inp.act = rng.chance(dt * (c.target ? 1.6 : 0.3));
    inp.cycle = rng.chance(dt * 0.6) ? (rng.chance(0.7) ? 1 : -1) : 0;
    inp.skip = rng.chance(dt * 0.25);
    if (rng.chance(dt * 0.02)) {
      frozen = rng.range(0.1, 0.6);
      return { inp, freeze: true };
    }
    return { inp, tag: rng.chance(dt * 0.1) };
  };
}

/** Plays with the mouse alone: taps the floor, shelves, people, lamps and ice, or drags. */
export function tapping(rng: Rng): Player {
  let left = 0;
  let drag: [number, number] | null = null;
  let mop = false;
  return (n, dt) => {
    const inp = still();
    const c = n.clerk;
    inp.mop = mop;
    left -= dt;
    if (drag) {
      const dx = drag[0] - c.x;
      const dz = drag[1] - c.z;
      const d = Math.hypot(dx, dz);
      if (d >= 0.22) {
        const k = Math.min(1, d * 1.6);
        inp.mx = (dx / d) * k;
        inp.mz = (dz / d) * k;
      }
    }
    if (left > 0) return { inp };
    left = rng.range(0.2, 2.6);
    mop = rng.chance(0.3);
    drag = rng.chance(0.2) ? [rng.range(-0.5, n.dm.w + 0.5), rng.range(-0.5, n.dm.d + 0.5)] : null;
    if (drag) return { inp };
    const on = n.guests.filter((g) => g.state === 'waiting' || g.state === 'stranded');
    const all: Target[] = [
      ...on.map((guest) => ({ kind: 'guest', guest }) as const), ...on.map((guest) => ({ kind: 'guest', guest }) as const), ...n.slots.map((ref) => ({ kind: 'slot', ref }) as const),
      { kind: 'stock' }, ...n.tubes.map((_, i) => ({ kind: 'tube', i }) as const), ...n.zones.filter((o) => o.kind === 'ice').map((zone) => ({ kind: 'ice', zone }) as const),
    ];
    const then = rng.chance(0.75) ? rng.pick(all) : null;
    // Lamps and ice are walked to by where they are, not by what they are.
    const at = then?.kind === 'tube' || then?.kind === 'ice' ? n.where(then) : [rng.range(-1, n.dm.w + 1), rng.range(-1, n.dm.d + 1)];
    return { inp, go: { x: at[0], z: at[1], then } };
  };
}

const wanted = (g: Guest): ProductId => SPECIES[g.species].wants[g.need]!.item;
const harms = (id: ProductId, g: Guest): boolean => PRODUCTS[id].tags.some((t) => SPECIES[g.species].harm.includes(t));

/** What to fetch somebody. */
type Choice = (g: Guest, n: Night) => ProductId;

/** Always right, or as near as the shelves allow. */
export const kind: Choice = (g) => wanted(g);

/** Tries the worst thing in the shop first, then something merely wrong, then gives in. */
export function cruel(rng: Rng, giveIn = 2): Choice {
  const mind = new Map<string, ProductId>();
  return (g, n) => {
    const key = `${g.id}.${g.tries}`;
    let id = mind.get(key);
    if (!id) {
      const out = PRODUCT_IDS.filter((p) => p !== wanted(g) && n.slots.some((s) => s.state.product === p && s.state.qty > 0));
      const bad = out.filter((p) => harms(p, g));
      const wrong = out.filter((p) => !harms(p, g));
      id = g.tries >= giveIn ? wanted(g) : g.tries === 0 && bad.length ? rng.pick(bad) : wrong.length ? rng.pick(wrong) : wanted(g);
      mind.set(key, id);
    }
    return id;
  };
}

/** Runs the shop properly, on the keys or by tapping: fetch, serve, fill, fix, mop. */
export function working(rng: Rng, choose: Choice, tap = false): Player {
  let wait = 0;
  let tidy = 0;
  let spot: [number, number] | null = null;
  let last = '';
  const what = (n: Night): Target | null => {
    const c = n.clerk;
    const dark = n.tubes.findIndex((v) => v < 0.5);
    if (dark >= 0 && c.hands.includes('bulb')) return { kind: 'tube', i: dark };
    const ice = n.zones.find((o) => o.kind === 'ice');
    if (ice && c.hands.includes('salt')) return { kind: 'ice', zone: ice };
    for (const g of n.guests) {
      if (g.state !== 'waiting' && g.state !== 'stranded') continue;
      const id = choose(g, n);
      if (c.hands.includes(id)) return { kind: 'guest', guest: g };
      const full = n.slots.find((s) => s.state.product === id && s.state.qty > 0);
      if (full) return { kind: 'slot', ref: full };
      const empty = n.slots.find((s) => s.state.product === id && s.kind !== 'coffee' && s.kind !== 'grill');
      if (empty && n.save.money >= PRODUCTS[id].cost) return c.crate ? { kind: 'slot', ref: empty } : { kind: 'stock' };
    }
    const spare = (id: ProductId) => n.slots.find((s) => s.state.product === id && s.state.qty > 0);
    if (dark >= 0 && spare('bulb')) return { kind: 'slot', ref: spare('bulb') as SlotRef };
    if (ice && spare('salt')) return { kind: 'slot', ref: spare('salt') as SlotRef };
    return null;
  };
  return (n, dt) => {
    const inp = still();
    const c = n.clerk;
    wait -= dt;
    if (wait > 0) return { inp };
    const t = what(n);
    if (!t) {
      // Nobody to see to. Wander about with the mop, and call for the next bus now and then.
      tidy -= dt;
      if (!spot || tidy <= 0) {
        spot = [rng.range(1.8, 5), rng.range(1, n.dm.d - 0.6)];
        tidy = 1.4;
      }
      [inp.mx, inp.mz] = towards(spot[0] - c.x, spot[1] - c.z);
      inp.mop = true;
      inp.skip = rng.chance(dt * 0.2);
      return { inp };
    }
    // The right thing has to be on top before it can be handed over.
    if (t.kind === 'guest' && c.hands[c.hands.length - 1] !== choose(t.guest, n)) {
      wait = 0.1;
      inp.cycle = 1;
      return { inp };
    }
    const key = `${t.kind}.${t.kind === 'guest' ? t.guest.id : t.kind === 'slot' ? n.slots.indexOf(t.ref) : ''}.${c.hands.join()}.${c.crate}`;
    if (tap) {
      if (c.path.length && key === last) return { inp };
      last = key;
      wait = 0.12;
      const at = n.where(t);
      return { inp, go: { x: at[0], z: at[1], then: t } };
    }
    const same = c.target && c.target.kind === t.kind && (t.kind !== 'guest' || (c.target as typeof t).guest === t.guest) && (t.kind !== 'slot' || (c.target as typeof t).ref === t.ref);
    if (same) {
      wait = rng.range(0.1, 0.35);
      inp.act = true;
      return { inp };
    }
    const to = t.kind === 'guest' ? (t.guest.state === 'waiting' ? [0.52, t.guest.z] : [t.guest.x + 0.6, t.guest.z + 0.2]) : t.kind === 'slot' ? (n.frontage(t.ref, c.x, c.z) ?? [c.x, c.z]) : n.where(t);
    const path = n.nav.find(c.x, c.z, to[0], to[1], true);
    const next = path?.find((p) => Math.hypot(p[0] - c.x, p[1] - c.z) > 0.2) ?? n.where(t);
    [inp.mx, inp.mz] = towards(next[0] - c.x, next[1] - c.z);
    return { inp };
  };
}

/** After the last night: out of the door and onto the bus, or back behind the counter. */
export function ending(how: 'walk' | 'tap' | 'dither' | 'stay' | 'stay-tap'): Player {
  let step = 0;
  let t = 0;
  return (n, dt) => {
    const inp = still();
    const c = n.clerk;
    t += dt;
    const go = (x: number, z: number, then: Target | null = null): Move => ({ inp, go: { x, z, then } });
    const walk = (x: number, z: number): Move => {
      [inp.mx, inp.mz] = towards(x - c.x, z - c.z);
      return { inp };
    };
    const near = (x: number, z: number, r = 0.3) => Math.hypot(c.x - x, c.z - z) < r;
    if (how === 'walk') {
      const path = c.z > 0.6 ? n.nav.find(c.x, c.z, 4.2, 0.45, true) : null;
      if (path?.length && !near(4.2, 0.45, 0.35)) return walk(path[0][0], path[0][1]);
      if (c.target?.kind === 'board') {
        inp.act = true;
        return { inp };
      }
      return walk(c.z > -1 ? 4.2 : 5, c.z > -1 ? -1.4 : -2.9);
    }
    if (how === 'tap') {
      if (n.bus.phase !== 'open' || c.path.length) return { inp };
      return go(0, 0, { kind: 'board', x: 7.85 });
    }
    if (how === 'dither') {
      // Out, along the pavement, back in, out again by the other door.
      if (c.path.length || t < 0.2) return { inp };
      t = 0;
      step++;
      if (step === 1) return go(6, -1.5);
      if (step === 2) return go(2, -2.5);
      if (step === 3) return go(5, 3.5);
      if (step === 4) return go(9, -1);
      if (step === 5) return go(20, -9);
      return n.bus.phase === 'open' ? go(0, 0, { kind: 'board', x: 4.4 }) : { inp };
    }
    if (how === 'stay-tap') {
      if (n.bus.phase !== 'open' || c.path.length) return { inp };
      return go(0, 0, { kind: 'stay' });
    }
    const path = n.nav.find(c.x, c.z, 0.55, 1.5, true);
    if (c.target?.kind === 'stay') {
      inp.act = true;
      return { inp };
    }
    return path?.length ? walk(path[0][0], path[0][1]) : { inp };
  };
}
