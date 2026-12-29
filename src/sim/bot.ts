// A stand-in player. Reads the floor the way a person would, walks at the same
// speed, and makes mistakes. Used to check the money and the timing.
import { FIXTURES, type FixtureKind } from './data/fixtures';
import { PRODUCTS, type ProductId } from './data/products';
import { SPECIES, SPECIES_IDS, type Species } from './data/species';
import { UPGRADES, type UpgradeId } from './data/upgrades';
import type { Night } from './night';
import type { Pt } from './nav';
import type { Rng } from './rng';
import {
  allSlots, assign, capOf, count, deliver, dims, isStocked, keepsIn, missingStock, placeProblem, spotZ, STOCK_DOOR,
  type Rot, type Save, type SlotState,
} from './shop';
import type { Guest, Input } from './types';

export interface BotSkill {
  /** Chance of reading a clear reflection correctly. */
  eye: number;
  /** Seconds to make up its mind. */
  react: number;
  /** Knows the answers already, rather than learning them from hints. */
  wise: number;
}

export const NOVICE: BotSkill = { eye: 0.7, react: 1.5, wise: 0.35 };
export const DECENT: BotSkill = { eye: 0.88, react: 0.9, wise: 0.7 };
export const EXPERT: BotSkill = { eye: 0.98, react: 0.4, wise: 1 };

export class Bot {
  private think = 1;
  private sees = new Map<number, Species>();
  private picks = new Map<number, ProductId>();
  private route: Pt[] = [];
  private stuck = 0;
  private readonly inp: Input = { mx: 0, mz: 0, mop: false, act: false, cycle: 0, skip: false };

  constructor(private n: Night, private s: BotSkill, private rng: Rng, private hurry = true) {}

  step(dt: number): Input {
    const i = this.inp;
    i.mop = false;
    i.skip = false;
    const c = this.n.clerk;
    // Following a mopping route.
    if (this.route.length) {
      i.mop = true;
      if (!c.path.length && !this.n.walkTo(this.route[0][0], this.route[0][1])) this.route.shift();
      if (Math.hypot(c.x - this.route[0]?.[0], c.z - this.route[0]?.[1]) < 0.3) this.route.shift();
      if (this.urgent() && this.route.length > 6) this.route.length = 0;
      return i;
    }
    if (c.path.length) {
      this.stuck += dt;
      if (this.stuck > 6) {
        c.path = [];
        this.stuck = 0;
      }
      return i;
    }
    this.stuck = 0;
    this.think -= dt;
    if (this.think > 0) return i;
    this.think = this.s.react * this.rng.range(0.5, 1.1);
    this.decide(i);
    return i;
  }

  private urgent(): boolean {
    return this.n.guests.some((g) => g.state === 'waiting' || g.state === 'stranded');
  }

  private target(g: Guest): ProductId {
    const known = this.picks.get(g.id);
    if (known) return known;
    const seen = this.sees.get(g.id) ?? 'person';
    const want = SPECIES[seen].wants[g.need];
    let id: ProductId = want?.item ?? 'sandwich';
    if (want && !this.n.save.learned.includes(`${seen}.${g.need}`) && !this.rng.chance(this.s.wise)) {
      const stock = [...new Set(this.n.slots.map((s) => s.state.product).filter(Boolean))] as ProductId[];
      id = this.rng.pick(stock);
    }
    this.picks.set(g.id, id);
    return id;
  }

  private decide(i: Input): void {
    const n = this.n;
    const c = n.clerk;
    const live = n.guests.filter((g) => g.state === 'waiting' || g.state === 'stranded');
    for (const g of live) {
      // A refusal comes with a hint, and the hint is as good as an answer.
      if (g.says?.tone === 'hint') {
        this.sees.set(g.id, g.species);
        this.picks.set(g.id, SPECIES[g.species].wants[g.need]!.item);
      } else if (!this.sees.has(g.id) && (g.open || n.sight(g) > 0.3)) this.sees.set(g.id, g.open || this.rng.chance(this.s.eye) ? g.species : 'person');
    }
    // Hand over anything already carried.
    if (c.hands.length) {
      for (const g of live) {
        const id = this.picks.get(g.id);
        const k = id ? c.hands.indexOf(id) : -1;
        if (k < 0) continue;
        c.hands.push(c.hands.splice(k, 1)[0]);
        n.walkTo(0, 0, { kind: 'guest', guest: g });
        return;
      }
    }
    const todo = live.filter((g) => !c.hands.includes(this.picks.get(g.id)!));
    // Holding something nobody wants is as good as empty hands: it goes back by itself.
    const spare = c.hands.some((id) => !live.some((g) => this.picks.get(g.id) === id));
    if (todo.length && (c.hands.length < n.carry || spare)) {
      const g = todo[0];
      if (!this.sees.has(g.id) && !this.picks.has(g.id)) {
        // Can't tell. Clean the floor in front of them, unless the bus is about to go.
        if (n.bus.left > 16) {
          this.route = [[g.x + 0.45, g.z + 0.3], [g.x + 0.9, g.z + 1.5], [g.x + 0.3, g.z + 1.4], [g.x + 0.5, g.z + 0.4]].map(([x, z]) => [Math.max(2.3, x), Math.min(n.dm.d - 0.4, z)] as Pt);
          return;
        }
        this.sees.set(g.id, 'person');
      }
      const id = this.target(g);
      const refs = n.slots.filter((s) => s.state.product === id && s.state.qty > 0);
      if (refs.length) {
        refs.sort((a, b) => Math.hypot(a.x - c.x, a.z - c.z) - Math.hypot(b.x - c.x, b.z - c.z));
        n.walkTo(0, 0, { kind: 'slot', ref: refs[0] });
        return;
      }
      const empty = n.slots.find((s) => s.state.product === id);
      if (!empty) {
        this.picks.set(g.id, 'sandwich');
        return;
      }
      if (empty.kind === 'coffee' || empty.kind === 'grill') return;
      if (n.save.money < PRODUCTS[id].cost) {
        this.picks.set(g.id, 'sandwich');
        return;
      }
      if (c.crate) n.walkTo(0, 0, { kind: 'slot', ref: empty });
      else n.walkTo(0, 0, { kind: 'stock' });
      return;
    }
    if (live.length) return;
    // Quiet. Tidy up, then stand at the till.
    if (c.crate) {
      const low = this.low(0.99);
      if (low && n.save.money >= PRODUCTS[low.state.product!].cost) n.walkTo(0, 0, { kind: 'slot', ref: low });
      else n.walkTo(0, 0, { kind: 'stock' });
      return;
    }
    if (n.phase === 'dawn' || this.zoneDirt() > 0.09) {
      this.route = this.lanes(n.phase === 'dawn');
      if (this.route.length) return;
    }
    if (this.low(0.45) && n.save.money > 4) {
      n.walkTo(0, 0, { kind: 'stock' });
      return;
    }
    if (Math.hypot(c.x - 0.5, c.z - 3.3) > 0.6) n.walkTo(0.5, 3.3);
    else if (this.hurry && n.bus.phase === 'away') i.skip = true;
  }

  private low(under: number) {
    return this.n.slots.filter((s) => s.state.product && s.kind !== 'coffee' && s.kind !== 'grill' && s.state.qty / capOf(this.n.save, s.kind) < under).sort((a, b) => a.state.qty - b.state.qty)[0] ?? null;
  }

  private zoneDirt(): number {
    let s = 0;
    let k = 0;
    for (let z = 1.6; z < 6.8; z += 0.4) for (let x = 2.4; x < 4.2; x += 0.4) {
      s += this.n.grime.dirtAt(x, z);
      k++;
    }
    return s / k;
  }

  private lanes(all: boolean): Pt[] {
    const out: Pt[] = [];
    const x1 = all ? this.n.dm.w - 0.5 : 4.3;
    const z1 = Math.min(all ? this.n.dm.d - 0.5 : 7, this.n.dm.d - 0.4);
    let down = true;
    for (let x = 2.45; x <= x1; x += 0.8) {
      const col: Pt[] = [];
      for (let z = 0.7; z <= z1; z += 0.8) if (this.n.nav.open(Math.floor(x), Math.floor(z), true) && this.n.grime.dirtNear(x, z, 0.4) > 0.07) col.push([x, z]);
      out.push(...(down ? col : col.reverse()));
      down = !down;
    }
    return out;
  }
}

// ------------------------------------------------------------- daytime

const WISH: UpgradeId[] = ['mop', 'basket', 'mat', 'floor', 'backbar', 'flap', 'deep', 'brew', 'floor', 'backbar', 'room', 'basket', 'mop', 'mat', 'backbar', 'trolley', 'floor', 'room'];

/** First free position for something, trying the east side first. */
export function autoPlace(s: Save, kind: FixtureKind): { x: number; z: number; rot: Rot } | null {
  const { w, d } = dims(s);
  const cols = [5, 7, 6, 8, 9, 10, 4, 3, 2];
  const rows = kind === 'fridge' ? [0, 1, 2, 3, 4, 5, 6, 7] : [6, 4, 2, 7, 5, 3, 1, 0, 8, 9];
  for (const x of cols) for (const z of rows) if (x < w && z < d && !placeProblem(s, kind, x, z, 0)) return { x, z, rot: 0 };
  return null;
}

export function buyFixture(s: Save, kind: FixtureKind): boolean {
  const f = FIXTURES[kind];
  if (s.money < f.price) return false;
  const at = autoPlace(s, kind);
  if (!at) return false;
  s.money -= f.price;
  s.fixtures.push({ uid: s.nextUid++, kind, ...at, slots: Array.from({ length: f.slots }, (): SlotState => ({ product: null, qty: 0 })) });
  return true;
}

export function buyUpgrade(s: Save, id: UpgradeId): boolean {
  const lv = s.up[id] ?? 0;
  const step = UPGRADES[id].steps[lv];
  if (!step || s.money < step.price || step.night > s.night) return false;
  s.money -= step.price;
  s.up[id] = lv + 1;
  if (id === 'backbar') s.backbar.push({ product: null, qty: 0 });
  return true;
}

/** Spend the day the way a sensible person might. Returns what it could not stock. */
export function dayShift(s: Save, keep = 12): ProductId[] {
  for (let guard = 0; guard < 30; guard++) {
    const need = missingStock(s);
    if (!need.length) break;
    const id = need[0];
    const free = allSlots(s).find((r) => !r.state.product && keepsIn(r.kind, id));
    if (free) {
      assign(s, free, id);
      continue;
    }
    const k = PRODUCTS[id].keep;
    const kind: FixtureKind = k === 'shelf' ? (need.filter((p) => PRODUCTS[p].keep === 'shelf').length > 1 && s.money > 62 ? 'rack' : 'stand') : k;
    if (!buyFixture(s, kind)) break;
  }
  const extra = (['crisps', 'chocolate', 'fizz'] as ProductId[]).filter((p) => PRODUCTS[p].night <= s.night && !isStocked(s, p));
  for (const p of extra) {
    const free = allSlots(s).find((r) => !r.state.product && keepsIn(r.kind, p));
    if (free) assign(s, free, p);
  }
  for (const u of WISH) {
    const lv = s.up[u] ?? 0;
    if (WISH.slice(0, WISH.indexOf(u)).length > 99) break;
    const step = UPGRADES[u].steps[lv];
    if (step && s.money - keep >= step.price) buyUpgrade(s, u);
  }
  if (s.night >= 3 && s.money > 260 && !count(s, 'plant')) buyFixture(s, 'plant');
  deliver(s);
  return missingStock(s);
}
void STOCK_DOOR;
void spotZ;
void SPECIES_IDS;
