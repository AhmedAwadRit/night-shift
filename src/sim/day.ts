// What happens between six in the morning and ten at night: buying, moving, choosing.
import { FIXTURES, type FixtureKind } from './data/fixtures';
import { PRODUCTS, type ProductId } from './data/products';
import { planNight, type BusPlan } from './data/routes';
import type { Species } from './data/species';
import { FLOORS } from './data/style';
import { UPGRADES, type UpgradeId } from './data/upgrades';
import { Rng } from './rng';
import {
  allSlots, assign, dims, footprint, keepsIn, placeProblem, trustLevel, type Placed, type Rot, type Save, type SlotRef, type SlotState,
} from './shop';

/** Same number, same buses: the board outside is printed before the doors open. */
export const nightSeed = (s: Save): number => s.seed * 31 + s.night * 977;

export interface Forecast {
  buses: BusPlan[];
  who: { species: Species; n: number }[];
  people: number;
}

export function forecast(s: Save, seed = nightSeed(s)): Forecast {
  const buses = planNight(s.night, new Rng(seed), (sp) => trustLevel(s, sp));
  const n = new Map<Species, number>();
  let people = 0;
  for (const b of buses) for (const p of b.pax) {
    n.set(p.species, (n.get(p.species) ?? 0) + 1);
    people++;
  }
  return { buses, who: [...n].map(([species, k]) => ({ species, n: k })).sort((a, b) => b.n - a.n), people };
}

const empty = (n: number): SlotState[] => Array.from({ length: n }, () => ({ product: null, qty: 0 }));

/** First free position for something, trying the east side first. */
export function autoPlace(s: Save, kind: FixtureKind): { x: number; z: number; rot: Rot } | null {
  const { w, d } = dims(s);
  const cols = [5, 7, 6, 8, 9, 10, 4, 3, 2];
  const rows = kind === 'fridge' ? [0, 1, 2, 3, 4, 5, 6, 7] : [6, 4, 2, 7, 5, 3, 1, 0, 8, 9];
  for (const x of cols) for (const z of rows) if (x < w && z < d && !placeProblem(s, kind, x, z, 0)) return { x, z, rot: 0 };
  return null;
}

/** Pay for something and stand it there. */
export function place(s: Save, kind: FixtureKind, x: number, z: number, rot: Rot): Placed | null {
  const f = FIXTURES[kind];
  if (s.money < f.price || placeProblem(s, kind, x, z, rot)) return null;
  s.money -= f.price;
  const p: Placed = { uid: s.nextUid++, kind, x, z, rot, slots: empty(f.slots) };
  // Machines only make the one thing.
  if (kind === 'coffee') p.slots[0] = { product: 'coffee', qty: 1 };
  if (kind === 'grill') p.slots[0] = { product: 'hotdog', qty: 3 };
  s.fixtures.push(p);
  return p;
}

export function buyFixture(s: Save, kind: FixtureKind): Placed | null {
  if (s.money < FIXTURES[kind].price) return null;
  const at = autoPlace(s, kind);
  return at ? place(s, kind, at.x, at.z, at.rot) : null;
}

/** Everything goes back for what it cost. Changing your mind should be free. */
export function sellFixture(s: Save, uid: number): number {
  const i = s.fixtures.findIndex((f) => f.uid === uid);
  if (i < 0) return 0;
  const f = s.fixtures[i];
  let back = FIXTURES[f.kind].price;
  if (f.kind !== 'coffee' && f.kind !== 'grill') for (const q of f.slots) if (q.product) back += q.qty * PRODUCTS[q.product].cost;
  s.fixtures.splice(i, 1);
  s.money += back;
  return back;
}

export function moveFixture(s: Save, uid: number, x: number, z: number, rot: Rot): boolean {
  const f = s.fixtures.find((q) => q.uid === uid);
  if (!f || placeProblem(s, f.kind, x, z, rot, uid)) return false;
  Object.assign(f, { x, z, rot });
  return true;
}

/** After the walls move, shift anything left standing in the way. */
export function settle(s: Save): void {
  for (const f of [...s.fixtures]) {
    if (!placeProblem(s, f.kind, f.x, f.z, f.rot, f.uid)) continue;
    const { w, d } = dims(s);
    let best: { x: number; z: number; rot: Rot } | null = null;
    let bd = 1e9;
    for (const rot of [f.rot, ((f.rot + 1) % 4) as Rot]) for (let z = 0; z < d; z++) for (let x = 0; x < w; x++) {
      const q = Math.hypot(x - f.x, z - f.z) + (rot === f.rot ? 0 : 1.5);
      if (q < bd && !placeProblem(s, f.kind, x, z, rot, f.uid)) [bd, best] = [q, { x, z, rot }];
    }
    if (best) Object.assign(f, best);
    else sellFixture(s, f.uid);
  }
}

export function buyUpgrade(s: Save, id: UpgradeId): boolean {
  const lv = s.up[id] ?? 0;
  const step = UPGRADES[id].steps[lv];
  if (!step || s.money < step.price || step.night > s.night) return false;
  s.money -= step.price;
  s.up[id] = lv + 1;
  if (id === 'backbar') s.backbar.push({ product: null, qty: 0 });
  if (id === 'floor') {
    // Lay it straight away. It can be changed for another of the same quality.
    const f = FLOORS.find((q) => q.tier === lv + 1);
    if (f) Object.assign(s.style, { floor: f.kind, floorPal: 0 });
  }
  if (id === 'room' || id === 'flap') settle(s);
  return true;
}

/** An empty place where this could go. */
export function freePlace(s: Save, id: ProductId): SlotRef | null {
  return allSlots(s).find((r) => !r.state.product && keepsIn(r.kind, id)) ?? null;
}

/** The cheapest thing that would hold it. */
export const holderFor = (id: ProductId): FixtureKind => (PRODUCTS[id].keep === 'shelf' ? 'stand' : (PRODUCTS[id].keep as FixtureKind));

/** Put a product out, buying somewhere to keep it if there is nowhere. */
export function putOut(s: Save, id: ProductId): { ref: SlotRef; bought: Placed | null } | null {
  let ref = freePlace(s, id);
  let bought: Placed | null = null;
  if (!ref) {
    bought = buyFixture(s, holderFor(id));
    if (!bought) return null;
    ref = freePlace(s, id) ?? allSlots(s).find((r) => r.uid === bought!.uid)!;
  }
  assign(s, ref, id);
  return { ref, bought };
}

/** Nobody is left without change in the till. */
export const FLOAT = 20;
export function topUp(s: Save): boolean {
  if (s.money >= 12) return false;
  s.money = FLOAT;
  return true;
}
export { footprint };
