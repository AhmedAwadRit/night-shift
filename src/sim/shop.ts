// Everything that survives until tomorrow: the building, its contents, and who trusts you.
import { FIXTURES, type FixtureKind } from './data/fixtures';
import { PRODUCTS, type ProductId } from './data/products';
import { SPECIES, SPECIES_IDS, type Need, type Species } from './data/species';
import { needsOf } from './data/routes';
import type { UpgradeId } from './data/upgrades';
import type { FloorKind, WallKind } from './data/style';

export type Rot = 0 | 1 | 2 | 3;

export interface SlotState {
  product: ProductId | null;
  qty: number;
}

export interface Placed {
  uid: number;
  kind: FixtureKind;
  /** North-west tile of the footprint. */
  x: number;
  z: number;
  /** Quarter turns. 0 faces the camera side (south). */
  rot: Rot;
  slots: SlotState[];
}

export interface Style {
  floor: FloorKind;
  floorPal: number;
  wall: WallKind;
  wallPal: number;
  counter: string;
  apron: string;
  sign: string;
  signColor: string;
}

export interface NightRecord {
  night: number;
  served: number;
  total: number;
  takings: number;
  goals: number;
}

export interface Save {
  v: 1;
  /** The night about to be worked. */
  night: number;
  money: number;
  fixtures: Placed[];
  backbar: SlotState[];
  up: Partial<Record<UpgradeId, number>>;
  style: Style;
  trust: Partial<Record<Species, number>>;
  /** Answers worked out so far, as "species.need". */
  learned: string[];
  /** Species whose bad reaction has been seen. */
  burned: Species[];
  /** Species that have been served at least once. */
  met: Species[];
  /** Things handed back, in order. */
  found: Species[];
  name: string;
  /** How it ended, if it has. */
  ended: '' | 'stayed' | 'left';
  revealed: boolean;
  history: NightRecord[];
  nextUid: number;
  seed: number;
  /** One-off prompts already shown. */
  taught: string[];
}

export const START_MONEY = 40;

export function newSave(seed = 1): Save {
  const fixtures: Placed[] = [
    { uid: 1, kind: 'coffee', x: 0, z: 0, rot: 0, slots: [{ product: 'coffee', qty: 1 }] },
    { uid: 2, kind: 'fridge', x: 7, z: 0, rot: 0, slots: [{ product: 'sandwich', qty: 5 }] },
    { uid: 3, kind: 'fridge', x: 8, z: 0, rot: 0, slots: [{ product: 'water', qty: 5 }] },
    { uid: 4, kind: 'rack', x: 5, z: 2, rot: 0, slots: [{ product: 'socks', qty: 5 }, { product: 'bulb', qty: 5 }] },
    { uid: 5, kind: 'rack', x: 5, z: 4, rot: 0, slots: [{ product: 'newspaper', qty: 5 }, { product: 'painkillers', qty: 5 }] },
  ];
  return {
    v: 1, night: 1, money: START_MONEY, fixtures, backbar: [], up: {},
    style: { floor: 'lino', floorPal: 0, wall: 'dado', wallPal: 0, counter: '#c8553d', apron: '#e4572e', sign: 'BAY 4', signColor: '#e4572e' },
    trust: {}, learned: [], burned: [], met: [], found: [], name: '', ended: '', revealed: false, history: [], nextUid: 6, seed, taught: [],
  };
}

// ------------------------------------------------------------- building

export interface Dims {
  w: number;
  d: number;
  /** Counter length in tiles, starting at z=1. */
  counter: number;
  spots: number;
}

export function dims(s: Save): Dims {
  const r = s.up.room ?? 0;
  const w = r >= 1 ? 11 : 9;
  const d = r >= 2 ? 10 : 8;
  return { w, d, counter: d - 3, spots: d >= 10 ? 4 : 3 };
}

export const SPOT_X = 2.55;
export const spotZ = (i: number, dm: Dims): number => 1.8 + (i * (dm.counter - 2)) / Math.max(1, dm.spots - 1);
export const DOOR = { x: 4.2, half: 0.8 };
export const STOCK_DOOR = (d: number) => ({ x: 0.35, z: d - 0.85 });

export const footprint = (kind: FixtureKind, rot: Rot): { w: number; d: number } => {
  const f = FIXTURES[kind];
  return rot % 2 ? { w: f.d, d: f.w } : { w: f.w, d: f.d };
};

/** Tile that each product place opens onto, in the same order as its slots. */
export function slotTiles(p: Placed): [number, number][] {
  const f = FIXTURES[p.kind];
  const out: [number, number][] = [];
  for (let i = 0; i < f.slots; i++) {
    if (f.w === 1) out.push([p.x, p.z]);
    else if (p.rot === 0) out.push([p.x + i, p.z]);
    else if (p.rot === 2) out.push([p.x + f.w - 1 - i, p.z]);
    else if (p.rot === 1) out.push([p.x, p.z + f.w - 1 - i]);
    else out.push([p.x, p.z + i]);
  }
  return out;
}

export interface SlotRef {
  /** Fixture uid, or -1 for the shelves behind the till. */
  uid: number;
  index: number;
  state: SlotState;
  kind: FixtureKind | 'backbar';
  /** Centre of the place on the floor plan. */
  x: number;
  z: number;
}

export const BACKBAR_Z = (i: number) => 1.6 + i * 1.12;

export function allSlots(s: Save): SlotRef[] {
  const out: SlotRef[] = [];
  for (const f of s.fixtures) slotTiles(f).forEach(([x, z], i) => out.push({ uid: f.uid, index: i, state: f.slots[i], kind: f.kind, x: x + 0.5, z: z + 0.5 }));
  s.backbar.forEach((b, i) => out.push({ uid: -1, index: i, state: b, kind: 'backbar', x: 0.12, z: BACKBAR_Z(i) }));
  return out;
}

/** 1 = blocked for everyone, 2 = staff only. */
export function buildGrid(s: Save, skip = -1): { w: number; d: number; cells: Uint8Array } {
  const { w, d, counter } = dims(s);
  const cells = new Uint8Array(w * d);
  const set = (x: number, z: number, v: number) => {
    if (x >= 0 && z >= 0 && x < w && z < d) cells[z * w + x] = v;
  };
  for (let z = 0; z < d; z++) set(0, z, 2);
  for (let i = 0; i < counter; i++) set(1, 1 + i, 1);
  set(1, d - 2, 2);
  set(1, d - 1, 2);
  if (s.up.flap) set(1, 1, 2);
  for (const f of s.fixtures) {
    if (f.uid === skip) continue;
    const fp = footprint(f.kind, f.rot);
    for (let z = 0; z < fp.d; z++) for (let x = 0; x < fp.w; x++) set(f.x + x, f.z + z, 1);
  }
  return { w, d, cells };
}

export type PlaceProblem = 'outside' | 'taken' | 'door' | 'counter' | 'blocks' | 'buries';

/** Why a fixture cannot go somewhere, or null if it can. */
export function placeProblem(s: Save, kind: FixtureKind, x: number, z: number, rot: Rot, skip = -1): PlaceProblem | null {
  const { w, d, spots } = dims(s);
  const fp = footprint(kind, rot);
  if (x < 0 || z < 0 || x + fp.w > w || z + fp.d > d) return 'outside';
  const g = buildGrid(s, skip);
  const tiles: [number, number][] = [];
  for (let j = 0; j < fp.d; j++) for (let i = 0; i < fp.w; i++) tiles.push([x + i, z + j]);
  for (const [tx, tz] of tiles) {
    if (g.cells[tz * w + tx] === 1) return 'taken';
    // Keep the doorway and the places people stand to be served clear.
    if (tz === 0 && tx >= 3 && tx <= 4) return 'door';
    if (tz === 1 && tx === 4) return 'door';
    if (tx === 0 && tz > 0) return 'counter';
    if (tx === 1 && (tz >= d - 2 || (tz === 1 && s.up.flap))) return 'counter';
    if (tx === 2) for (let i = 0; i < spots; i++) if (Math.floor(spotZ(i, dims(s))) === tz) return 'counter';
  }
  for (const [tx, tz] of tiles) g.cells[tz * w + tx] = 1;
  // Everything still has to be reachable.
  const seen = flood(g, 4, 0);
  const ok = (tx: number, tz: number) => tx >= 0 && tz >= 0 && tx < w && tz < d && seen[tz * w + tx] === 1;
  for (let i = 0; i < spots; i++) if (!ok(2, Math.floor(spotZ(i, dims(s))))) return 'blocks';
  if (!ok(0, 2) || !ok(0, d - 1)) return 'blocks';
  const test: Placed[] = [...s.fixtures.filter((f) => f.uid !== skip), { uid: -2, kind, x, z, rot, slots: [] }];
  for (const f of test) {
    if (!FIXTURES[f.kind].slots) continue;
    for (const [tx, tz] of slotTiles(f)) if (!ok(tx - 1, tz) && !ok(tx + 1, tz) && !ok(tx, tz - 1) && !ok(tx, tz + 1)) return 'buries';
  }
  return null;
}

/** Tiles you can walk to from a start, ignoring who is allowed where. */
export function flood(g: { w: number; d: number; cells: Uint8Array }, sx: number, sz: number): Uint8Array {
  const seen = new Uint8Array(g.cells.length);
  const q: [number, number][] = [[sx, sz]];
  seen[sz * g.w + sx] = 1;
  while (q.length) {
    const [x, z] = q.pop()!;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx;
      const nz = z + dz;
      if (nx < 0 || nz < 0 || nx >= g.w || nz >= g.d) continue;
      const i = nz * g.w + nx;
      if (seen[i] || g.cells[i] === 1) continue;
      seen[i] = 1;
      q.push([nx, nz]);
    }
  }
  return seen;
}

// ------------------------------------------------------------- stock

export const capOf = (s: Save, kind: FixtureKind | 'backbar'): number => {
  if (kind === 'coffee') return s.up.brew ? 2 : 1;
  if (kind === 'grill') return 3;
  if (kind === 'backbar') return s.up.deep ? 6 : 5;
  return s.up.deep ? FIXTURES[kind].cap : Math.min(5, FIXTURES[kind].cap);
};

export const keepsIn = (kind: FixtureKind | 'backbar', id: ProductId): boolean =>
  kind === 'backbar' ? PRODUCTS[id].keep === 'shelf' : FIXTURES[kind].keep.includes(PRODUCTS[id].keep);

export const isStocked = (s: Save, id: ProductId): boolean => allSlots(s).some((r) => r.state.product === id);

/** What a full delivery would cost right now. */
export function deliveryCost(s: Save): number {
  let c = 0;
  for (const r of allSlots(s)) {
    if (!r.state.product || r.kind === 'coffee' || r.kind === 'grill') continue;
    c += Math.max(0, capOf(s, r.kind) - r.state.qty) * PRODUCTS[r.state.product].cost;
  }
  return c;
}

/** Fill the shelves, as far as the money goes. Returns what was spent. */
export function deliver(s: Save): number {
  let spent = 0;
  const all = allSlots(s).filter((r) => r.state.product);
  for (const r of all) if (r.kind === 'coffee' || r.kind === 'grill') r.state.qty = capOf(s, r.kind);
  // One of everything before two of anything.
  for (let q = 1; q <= 8; q++) for (const r of all) {
    if (r.kind === 'coffee' || r.kind === 'grill' || r.state.qty >= q || capOf(s, r.kind) < q) continue;
    const c = PRODUCTS[r.state.product!].cost;
    if (s.money - spent < c) continue;
    r.state.qty++;
    spent += c;
  }
  s.money -= spent;
  return spent;
}

/** Put a product in a place. What was there goes back at cost. */
export function assign(s: Save, r: SlotRef, id: ProductId | null): void {
  if (r.state.product === id) return;
  if (r.state.product && r.kind !== 'coffee' && r.kind !== 'grill') s.money += r.state.qty * PRODUCTS[r.state.product].cost;
  r.state.product = id;
  r.state.qty = id && (r.kind === 'coffee' || r.kind === 'grill') ? capOf(s, r.kind) : 0;
}

export function charm(s: Save): number {
  const n: Partial<Record<FixtureKind, number>> = {};
  let c = 0;
  for (const f of s.fixtures) {
    const v = FIXTURES[f.kind].charm;
    if (!v) continue;
    const k = (n[f.kind] = (n[f.kind] ?? 0) + 1);
    // A second rubber plant is not twice as charming.
    c += v / k;
  }
  return c;
}

export const count = (s: Save, kind: FixtureKind): number => s.fixtures.filter((f) => f.kind === kind).length;

// ------------------------------------------------------------- people

export const TRUST_STEPS = [2, 4, 7] as const;
export const trustLevel = (s: Save, sp: Species): number => {
  const t = s.trust[sp] ?? 0;
  return t >= TRUST_STEPS[2] ? 3 : t >= TRUST_STEPS[1] ? 2 : t >= TRUST_STEPS[0] ? 1 : 0;
};
export const has = (s: Save, sp: Species): boolean => s.found.includes(sp);
export const learnedKey = (sp: Species, n: Need): string => `${sp}.${n}`;

/** Products the timetable will call for tonight, and that the supplier has. */
export function wantedBy(night: number): ProductId[] {
  const out = new Set<ProductId>();
  for (const sp of SPECIES_IDS) {
    if (SPECIES[sp].night > night) continue;
    for (const n of needsOf(sp, night)) out.add(SPECIES[sp].wants[n]!.item);
  }
  return [...out];
}

export const missingStock = (s: Save): ProductId[] => wantedBy(s.night).filter((p) => !isStocked(s, p));

// ------------------------------------------------------------- saving

const KEY = 'night-shift.save';

export function load(): Save | null {
  try {
    const t = localStorage.getItem(KEY);
    if (!t) return null;
    const s = JSON.parse(t) as Save;
    if (s.v !== 1 || !Array.isArray(s.fixtures)) return null;
    // Anything added since the save was written gets its starting value.
    return { ...newSave(s.seed), ...s, style: { ...newSave().style, ...s.style } };
  } catch {
    return null;
  }
}

export function store(s: Save): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    // Private windows may refuse. The game still plays, it just won't remember.
  }
}

export function wipe(): void {
  try {
    localStorage.removeItem(KEY);
  } catch {
    // Nothing to remove.
  }
}

/** Ceiling tube positions for a shop of this size. The near column stands off from
 *  the counter so its own reflection never lands on the people being served. */
export function tubeSpots(w: number, d: number): [number, number][] {
  const xs = w > 10 ? [3, 6.1, 9.2] : [3, 7.1];
  const out: [number, number][] = [];
  for (const j of [0, 1]) for (const x of xs) out.push([x, ((j + 0.5) / 2) * d]);
  return out;
}
