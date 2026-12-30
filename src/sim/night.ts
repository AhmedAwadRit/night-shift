// One night, from the first bus to dawn. No drawing in here: the view and the
// sound read this, and so does the bot that checks whether the money works.
import { FIXTURES } from './data/fixtures';
import { IMPULSE, PRODUCTS, type ProductId } from './data/products';
import { planNight, type BusPlan } from './data/routes';
import { SHRUGS, SPECIES, type Species } from './data/species';
import { FLOOR_GLOSS, MOP } from './data/upgrades';
import { GAIT, Grime } from './grime';
import { Nav, type Pt } from './nav';
import { Rng } from './rng';
import {
  allSlots, buildGrid, capOf, charm, count, dims, DOOR, footprint, has, learnedKey, spotZ, SPOT_X, STOCK_DOOR, trustLevel, tubeSpots,
  type Dims, type Save, type SlotRef,
} from './shop';
import type { Ev, Goal, Guest, Input, Result, Tally, Target, Zone } from './types';

export const BUS = { off: 4.4, on: 7.85, side: -3.15, coming: 3.4, leaving: 3.2 };
const DAWN = 16;

const damp = (a: number, b: number, k: number, dt: number) => a + (b - a) * (1 - Math.exp(-k * dt));
const half = (v: number) => Math.round(v * 2) / 2;
const turn = (a: number, b: number, max: number) => {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return a + Math.max(-max, Math.min(max, d));
};

export interface Clerk {
  x: number;
  z: number;
  vx: number;
  vz: number;
  heading: number;
  speed: number;
  dist: number;
  mopping: boolean;
  /** What is in your hands. The last one is offered first. */
  hands: ProductId[];
  /** Shelves a carried crate can still fill, 0 when not carrying one. */
  crate: number;
  shoes: number;
  stepAt: number;
  foot: boolean;
  path: Pt[];
  then: Target | null;
  target: Target | null;
  slide: number;
  outside: boolean;
  /** Seconds spent pushing against something without getting anywhere. */
  stall: number;
}

export class Night {
  readonly rng: Rng;
  readonly dm: Dims;
  readonly nav: Nav;
  readonly grime: Grime;
  readonly plan: BusPlan[];
  readonly slots: SlotRef[];
  readonly guests: Guest[] = [];
  readonly spots: (Guest | null)[];
  readonly tubes: number[];
  readonly tubeAt: [number, number][];
  readonly zones: Zone[] = [];
  readonly events: Ev[] = [];
  readonly clerk: Clerk;
  readonly gloss: number;
  readonly tally: Tally = { sales: 0, tips: 0, impulse: 0, coins: 0, stock: 0, served: 0, total: 0, perfect: 0, refused: 0, harmed: 0, stranded: 0, helped: 0, walkouts: 0, best: 0, mopped: 0 };

  bus = { i: 0, phase: 'away' as 'away' | 'coming' | 'open' | 'shut' | 'leaving' | 'done', t: 0, left: 0, dwell: 1, honked: false, wait: 0 };
  phase: 'shift' | 'dawn' | 'last' | 'over' = 'shift';
  t = 0;
  /** Minutes since midnight, running from 22:00 to 06:00. */
  clock = 22 * 60;
  power = 1;
  private dark = 0;
  dawn = DAWN;
  streak = 0;
  private seq = 1;
  private readonly brew = new Map<SlotRef, number>();
  private readonly rolled = new Map<number, Set<string>>();
  private readonly mult: number;
  private readonly fans: [number, number][];
  private readonly seats: { x: number; z: number; h: number; by: Guest | null }[] = [];
  private readonly coins: { key: string; x: number; z: number; p: number; pay: number }[] = [];
  private readonly mudIn: number;
  /** True while a cut-scene or menu wants the world to hold still. */
  frozen = false;

  constructor(readonly save: Save, seed = Date.now() & 0xffffff, patient = false) {
    this.rng = new Rng(seed);
    this.dm = dims(save);
    this.nav = new Nav(buildGrid(save));
    this.grime = new Grime(this.dm.w, this.dm.d);
    this.plan = planNight(save.night, this.rng, (s) => trustLevel(save, s));
    if (patient) for (const b of this.plan) b.dwell = Math.round(b.dwell * 1.5);
    this.slots = allSlots(save);
    this.spots = Array.from({ length: this.dm.spots }, () => null);
    this.tubeAt = tubeSpots(this.dm.w, this.dm.d);
    this.tubes = this.tubeAt.map(() => 1);
    this.gloss = FLOOR_GLOSS[save.up.floor ?? 0];
    this.mult = (1 + Math.min(70, charm(save)) * 0.012) * (has(save, 'moth') ? 1.3 : 1);
    this.fans = save.fixtures.filter((f) => f.kind === 'heater').map((f) => [f.x + 0.5, f.z + 0.5]);
    const byDoor = save.fixtures.some((f) => f.kind === 'umbrellas' && Math.hypot(f.x + 0.5 - DOOR.x, f.z + 0.5) < 3);
    this.mudIn = [1, 0.55, 0.28][save.up.mat ?? 0] * (byDoor ? 0.75 : 1) * (has(save, 'reservoir') ? 0.65 : 1);
    for (const f of save.fixtures) {
      const fp = footprint(f.kind, f.rot);
      const cx = f.x + fp.w / 2;
      const cz = f.z + fp.d / 2;
      if (f.kind === 'bench') for (const o of [-0.45, 0.45]) this.seats.push({ x: cx + (f.rot % 2 ? 0 : o), z: cz + (f.rot % 2 ? o : 0), h: (f.rot * Math.PI) / 2, by: null });
      const pay = f.kind === 'gumball' ? [0.3, 1] : f.kind === 'claw' ? [0.26, 2] : f.kind === 'photobooth' ? [0.22, 3.5] : null;
      if (pay) this.coins.push({ key: `c${f.uid}`, x: cx, z: cz, p: pay[0], pay: pay[1] });
    }
    for (const b of this.plan) this.tally.total += b.pax.length;
    this.bus.wait = this.plan[0].gap;

    const fronts: [number, number][] = this.slots.filter((s) => s.uid >= 0).map((s) => [s.x, s.z]);
    for (let i = 0; i < this.dm.spots; i++) fronts.push([SPOT_X, spotZ(i, this.dm)], [SPOT_X, spotZ(i, this.dm)]);
    this.grime.dayTraffic(this.rng, save.night === 1 ? 1 : 0.62 * (has(save, 'reservoir') ? 0.8 : 1), fronts, [DOOR.x, 0.2]);

    // Start in the middle of the floor, or wherever is nearest to it with room to stand.
    const [sx, sz] = this.nav.nearest(3.1, this.dm.d - 1.5, true);
    const clear = sx === 3 && sz === this.dm.d - 2;
    this.clerk = {
      x: clear ? 3.1 : sx + 0.5, z: clear ? this.dm.d - 1.5 : sz + 0.5, vx: 0, vz: 0, heading: 0.5, speed: 0, dist: 0, mopping: false, hands: [], crate: 0, shoes: 0.1, stepAt: 0, foot: false,
      path: [], then: null, target: null, slide: 0, outside: false, stall: 0,
    };
  }

  private emit(e: Ev): void {
    this.events.push(e);
  }

  // ------------------------------------------------------------- helpers

  get carry(): number {
    return 1 + (this.save.up.basket ?? 0) + (has(this.save, 'frost') ? 1 : 0);
  }

  get pace(): number {
    return 4.2 * (has(this.save, 'beetroot') ? 1.14 : 1);
  }

  get plannedBus(): BusPlan | null {
    return this.plan[this.bus.i] ?? null;
  }

  /** Light on the floor here, 0..1. No light, no reflection. */
  lightAt(x: number, z: number): number {
    let s = 0;
    let n = 0;
    this.tubeAt.forEach(([tx, tz], i) => {
      const k = Math.max(0, 1 - Math.hypot(x - tx, z - tz) / 4.4);
      s += k * this.tubes[i];
      n += k;
    });
    return (n ? s / n : 1) * this.power;
  }

  /** How plainly the floor shows what a guest really is, 0..1. */
  sight(g: Guest): number {
    let s = 0;
    // The reflection runs from the feet towards the viewer, who looks from the south-south-east.
    for (const d of [0.5, 0.9, 1.3, 1.7]) s += this.grime.clarityAt(g.x + 0.47 * d, g.z + 0.88 * d, this.gloss) * this.lightAt(g.x, g.z + d);
    return s / 4;
  }

  private staffSide(): boolean {
    return this.clerk.x < 1.2 && this.clerk.z > 0.6 && this.clerk.z < 1 + this.dm.counter + 0.4;
  }

  private slippery(x: number, z: number): Zone | null {
    for (const o of this.zones) if (Math.hypot(x - o.x, z - o.z) < o.r) return o;
    return null;
  }

  // ------------------------------------------------------------- the night

  update(dt: number, inp: Input): void {
    if (this.phase === 'over' || this.frozen) return;
    this.t += dt;
    this.dark = Math.max(0, this.dark - dt);
    const was = this.power;
    this.power = damp(this.power, this.dark > 0 ? 0 : 1, this.dark > 0 ? 14 : 5, dt);
    if (was < 0.5 && this.power >= 0.5) this.emit({ e: 'power', on: true });
    for (let i = this.zones.length - 1; i >= 0; i--) {
      const o = this.zones[i];
      o.t -= dt;
      if (this.fans.some(([x, z]) => Math.hypot(x - o.x, z - o.z) < 2.4)) o.t -= dt * 2;
      if (o.t <= 0) this.zones.splice(i, 1);
    }
    this.grime.dry(dt, MOP[this.save.up.mop ?? 0].shine);
    if (this.fans.length && Math.floor(this.t * 2) !== Math.floor((this.t - dt) * 2)) for (const [x, z] of this.fans) this.grime.fade(x, z, 1.9, 0.012);

    this.machines(dt);
    this.runBus(dt, inp.skip);
    for (const g of this.guests) this.guest(g, dt);
    this.shuffle(dt);
    this.moveClerk(dt, inp);
    this.clerk.target = this.pickTarget();
    if (inp.cycle && this.clerk.hands.length > 1) {
      const h = this.clerk.hands;
      if (inp.cycle > 0) h.unshift(h.pop()!);
      else h.push(h.shift()!);
    }
    if (inp.act) this.interact(this.clerk.target);
    for (let i = this.guests.length - 1; i >= 0; i--) if (this.guests[i].state === 'gone') this.guests.splice(i, 1);
    this.tick(dt);
  }

  private tick(dt: number): void {
    const n = this.plan.length + 0.3;
    const b = this.bus;
    let f = b.i;
    if (b.phase === 'away') f += 0.3 * (1 - b.wait / Math.max(1, this.plannedBus?.gap ?? 1));
    else if (b.phase === 'coming') f += 0.3;
    else if (b.phase === 'open') f += 0.35 + 0.55 * (1 - Math.max(0, b.left) / b.dwell);
    else if (b.phase === 'shut' || b.phase === 'leaving') f += 0.95;
    if (this.phase !== 'shift') f = this.plan.length + 0.3 * (1 - this.dawn / DAWN);
    const goal = 22 * 60 + (Math.min(f, n) / n) * 480;
    if (goal > this.clock) this.clock = Math.min(goal, this.clock + Math.max(0.4, (goal - this.clock) * 1.2) * dt * 3);
  }

  private machines(dt: number): void {
    const twin = !!this.save.up.brew;
    for (const s of this.slots) {
      if (s.kind !== 'coffee' && s.kind !== 'grill') continue;
      if (s.state.qty >= capOf(this.save, s.kind)) continue;
      const need = s.kind === 'coffee' ? (twin ? 2.8 : 4.2) : 7;
      const v = (this.brew.get(s) ?? 0) + dt * this.power;
      if (v >= need) {
        s.state.qty++;
        this.brew.set(s, 0);
        this.emit({ e: 'ready', ref: s });
      } else this.brew.set(s, v);
    }
  }

  brewing(s: SlotRef): number {
    return (this.brew.get(s) ?? 0) / (s.kind === 'coffee' ? (this.save.up.brew ? 2.8 : 4.2) : 7);
  }

  private runBus(dt: number, skip: boolean): void {
    const b = this.bus;
    const p = this.plannedBus;
    b.t += dt;
    if (this.phase === 'dawn') {
      this.dawn -= dt;
      if (skip) this.dawn = Math.min(this.dawn, 0);
      if (this.dawn <= 0) {
        if (this.save.found.length >= 8 && !this.save.ended && this.save.taught.includes('last')) this.lastBus();
        else {
          this.phase = 'over';
          this.emit({ e: 'over' });
        }
      }
      return;
    }
    if (this.phase === 'last') {
      if (b.phase === 'coming' && b.t > BUS.coming) {
        b.phase = 'open';
        b.t = 0;
        this.emit({ e: 'bus-stop' });
      }
      return;
    }
    switch (b.phase) {
      case 'away':
        b.wait -= dt;
        if (skip && b.wait > 1.2) b.wait = 1.2;
        if (b.wait <= 0) {
          b.phase = 'coming';
          b.t = 0;
          this.emit({ e: 'bus-coming', i: b.i });
        }
        break;
      case 'coming':
        if (b.t >= BUS.coming) {
          b.phase = 'open';
          b.t = 0;
          b.dwell = p!.dwell + (has(this.save, 'statue') ? 12 : 0);
          b.left = b.dwell;
          b.honked = false;
          this.emit({ e: 'bus-stop' });
          p!.pax.forEach((q, k) => {
            const g: Guest = {
              id: this.seq++, species: q.species, need: q.need, line: q.line, seed: q.seed, open: q.open, state: 'riding', t: 0, x: BUS.off, z: BUS.side, heading: 0, face: 0, speed: 0, dist: 0,
              path: [], spot: -1, says: null, tries: 0, harmed: false, mud: 1, stepAt: 0, foot: false, got: null, mood: 'neutral', bus: b.i, delay: 0.7 + k * 1.05,
              patience: 0, look: 0, seat: false, act: null, chore: null, bought: 0, flinched: false,
            };
            this.guests.push(g);
          });
        }
        break;
      case 'open': {
        b.left -= dt;
        const mine = this.guests.filter((g) => g.bus === b.i);
        const pending = mine.filter((g) => g.state !== 'leaving' && g.state !== 'helping' && g.state !== 'stranded' && !(g.state === 'acting' && g.act?.then === 'leave'));
        const running = mine.some((g) => g.state === 'leaving' || g.state === 'thanking');
        if (!b.honked && b.left < 10 && pending.some((g) => g.state !== 'thanking')) {
          b.honked = true;
          this.emit({ e: 'bus-honk' });
        }
        if (b.t > 1 && !pending.length && !running) this.shut();
        else if (b.left <= 0) {
          for (const g of pending) if (g.state !== 'thanking' && g.state !== 'acting') this.strand(g);
          // The driver waits for anyone he can see running, but not for ever.
          if (!running || b.left < -14) this.shut();
        }
        break;
      }
      case 'shut':
        if (b.t > 1) {
          b.phase = 'leaving';
          b.t = 0;
          this.emit({ e: 'bus-gone' });
          for (const g of this.guests) if (g.bus === b.i && g.state === 'acting' && g.act) g.act.then = 'leave';
        }
        break;
      case 'leaving':
        if (b.t > BUS.leaving) {
          b.i++;
          b.t = 0;
          if (b.i >= this.plan.length) {
            b.phase = 'done';
            this.phase = 'dawn';
            this.emit({ e: 'dawn' });
            for (const g of this.guests) if (g.state === 'helping' || g.state === 'stranded') this.goHome(g, g.state === 'helping' ? 'It\'s getting light. I\'ll walk from here.' : 'I\'ll walk.');
          } else {
            b.phase = 'away';
            b.wait = this.plan[b.i].gap;
          }
        }
        break;
    }
  }

  private shut(): void {
    this.bus.phase = 'shut';
    this.bus.t = 0;
    this.emit({ e: 'bus-shut' });
  }

  private lastBus(): void {
    this.phase = 'last';
    this.dawn = 0;
    this.bus.phase = 'coming';
    this.bus.t = 0;
    this.clerk.outside = true;
    this.emit({ e: 'last-bus' });
  }

  // ------------------------------------------------------------- guests

  private guest(g: Guest, dt: number): void {
    g.t += dt;
    if (g.says) g.says.t += dt;
    const sp = SPECIES[g.species];
    switch (g.state) {
      case 'riding':
        if (g.t > g.delay) {
          g.state = 'entering';
          g.t = 0;
          const ox = this.rng.range(-0.3, 0.05);
          g.path = [[DOOR.x + ox, -0.9], [DOOR.x + ox, 0.45]];
          this.emit({ e: 'alight', g });
        }
        break;
      case 'entering':
        this.browseBuys(g);
        if (this.walk(g, dt, sp.pace)) {
          if (g.spot < 0) {
            if (!this.claim(g)) this.browse(g);
          } else if (Math.hypot(g.x - SPOT_X, g.z - spotZ(g.spot, this.dm)) < 0.12) this.arrive(g);
          else this.sendToSpot(g);
        }
        break;
      case 'browsing':
        this.browseBuys(g);
        if (this.claim(g)) break;
        if (this.walk(g, dt, sp.pace * 0.8)) {
          g.heading = turn(g.heading, g.face, dt * 6);
          if (g.t > 5.5) this.browse(g);
        }
        break;
      case 'waiting': {
        this.walk(g, dt, sp.pace);
        g.heading = turn(g.heading, -0.78, dt * 5);
        const c = this.clerk;
        const at = this.staffSide() && Math.abs(c.z - g.z) < 1.4;
        g.look = damp(g.look, at ? Math.max(-0.9, Math.min(0.2, Math.atan2(c.x - g.x, c.z - g.z) - g.heading)) : -0.25, 5, dt);
        if (!g.flinched) this.flinch(g, 2.5);
        break;
      }
      case 'thanking':
        if (g.t > 1.15) this.depart(g);
        break;
      case 'leaving':
        this.browseBuys(g);
        if (this.walk(g, dt, sp.pace * (this.bus.left < 6 && g.bus === this.bus.i ? 1.7 : 1.15))) g.state = 'gone';
        break;
      case 'stranded':
        if (this.walk(g, dt, sp.pace)) {
          g.heading = turn(g.heading, g.face, dt * 5);
          g.patience -= dt * (g.seat ? 0.5 : 1);
          if (g.patience <= 0) {
            this.tally.walkouts++;
            this.trust(g, -1);
            this.emit({ e: 'walkout', g });
            if (g.species === 'person') this.goHome(g, 'Forget it. I\'ll walk.');
            else this.act(g, 'leave', null);
          }
        }
        break;
      case 'helping':
        this.help(g, dt);
        break;
      case 'acting':
        this.scene(g, dt);
        break;
      case 'gone':
        break;
    }
  }

  /** Follow the path. True once there is nowhere left to go. */
  private walk(g: Guest, dt: number, pace: number): boolean {
    if (!g.path.length) {
      g.speed = Math.max(0, g.speed - dt * 12);
      return true;
    }
    const [tx, tz] = g.path[0];
    const dx = tx - g.x;
    const dz = tz - g.z;
    const d = Math.hypot(dx, dz);
    g.speed = Math.min(pace, g.speed + dt * 9);
    const m = Math.min(d, g.speed * dt);
    if (d > 0.001) {
      const zWas = g.z;
      g.x += (dx / d) * m;
      g.z += (dz / d) * m;
      g.heading = turn(g.heading, Math.atan2(dx, dz), dt * 11);
      if (zWas <= 0.5 && g.z > 0.5 && g.state === 'entering') g.mud *= this.mudIn;
    }
    g.dist += m;
    if (d - m < 0.03) g.path.shift();
    this.tread(g);
    return !g.path.length;
  }

  private tread(g: Guest): void {
    if (g.dist < g.stepAt) return;
    const kind = SPECIES[g.species].print;
    const gait = GAIT[kind];
    g.stepAt = g.dist + gait.step;
    g.foot = !g.foot;
    if (g.z < 0.05) return;
    const own = kind === 'wet' || kind === 'frost' ? 1 : kind === 'dust' ? 0.35 + g.mud * 0.6 : kind === 'soil' ? 0.45 + g.mud * 0.6 : g.mud;
    this.grime.stamp(kind, g.x, g.z, g.heading, g.foot, own);
    if (kind === 'birds') this.grime.stamp(kind, g.x + this.rng.range(-0.25, 0.25), g.z + this.rng.range(-0.25, 0.25), g.heading + this.rng.range(-0.5, 0.5), !g.foot, own);
    g.mud = Math.max(0.1, g.mud * 0.962);
    // Boots pick up what is already on the floor.
    g.mud = Math.min(1, g.mud + this.grime.dirtAt(g.x, g.z) * 0.02);
  }

  private spotOrder(): number[] {
    const o = this.dm.spots === 4 ? [1, 2, 0, 3] : [1, 0, 2];
    return this.rng.chance(0.55) ? o : this.rng.shuffle([...o]);
  }

  private claim(g: Guest): boolean {
    // First come, first served.
    if (this.guests.some((o) => o.state === 'browsing' && o !== g && o.id < g.id)) return false;
    for (const i of this.spotOrder()) {
      if (this.spots[i]) continue;
      this.spots[i] = g;
      g.spot = i;
      g.state = 'entering';
      g.t = 0;
      this.sendToSpot(g);
      return true;
    }
    return false;
  }

  private sendToSpot(g: Guest): void {
    const z = spotZ(g.spot, this.dm);
    g.path = this.nav.find(g.x, g.z, SPOT_X, z) ?? [[SPOT_X, z]];
  }

  private arrive(g: Guest): void {
    g.state = 'waiting';
    g.t = 0;
    g.x = SPOT_X;
    g.z = spotZ(g.spot, this.dm);
    if (!g.says || g.says.tone !== 'hint') g.says = { text: g.line, tone: 'ask', t: 0 };
    this.emit({ e: 'ask', g });
  }

  private browse(g: Guest): void {
    g.state = 'browsing';
    g.t = 0;
    const cands: { x: number; z: number; f: number }[] = [];
    for (const s of this.slots) {
      if (s.uid < 0 || !s.state.product) continue;
      const tx = Math.floor(s.x);
      const tz = Math.floor(s.z);
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        if (!this.nav.open(tx + dx, tz + dz, false)) continue;
        const x = tx + dx + 0.5;
        const z = tz + dz + 0.5;
        if (this.guests.some((o) => o !== g && Math.hypot((o.path.at(-1)?.[0] ?? o.x) - x, (o.path.at(-1)?.[1] ?? o.z) - z) < 0.8)) continue;
        cands.push({ x: x + dx * -0.12, z: z + dz * -0.12, f: Math.atan2(-dx, -dz) });
      }
    }
    if (!cands.length) return;
    const c = this.rng.pick(cands);
    g.path = this.nav.find(g.x, g.z, c.x, c.z) ?? [];
    g.face = c.f;
  }

  /** Small things people pick up because they are standing next to them. */
  private browseBuys(g: Guest): void {
    if (g.z < 0.2) return;
    let seen = this.rolled.get(g.id);
    if (!seen) this.rolled.set(g.id, (seen = new Set()));
    const def = SPECIES[g.species];
    if (!g.flinched) this.flinch(g, 1.4);
    if (g.state === 'acting') return;
    for (const s of this.slots) {
      const p = s.state.product;
      if (!p || !s.state.qty || !IMPULSE.includes(p) || g.bought >= 2) continue;
      if (Math.hypot(s.x - g.x, s.z - g.z) > 1.55) continue;
      const k = `s${s.uid}.${s.index}`;
      if (seen.has(k)) continue;
      seen.add(k);
      if (PRODUCTS[p].tags.some((t) => def.harm.includes(t))) continue;
      if (!this.rng.chance(has(this.save, 'fossil') ? 0.62 : 0.4)) continue;
      s.state.qty--;
      g.bought++;
      const price = PRODUCTS[p].price;
      this.save.money += price;
      this.tally.impulse += price;
      this.emit({ e: 'impulse', g, id: p, ref: s, price });
    }
    for (const c of this.coins) {
      if (seen.has(c.key) || Math.hypot(c.x - g.x, c.z - g.z) > 1.9) continue;
      seen.add(c.key);
      if (!this.rng.chance(c.p)) continue;
      this.save.money += c.pay;
      this.tally.coins += c.pay;
      this.emit({ e: 'coin', g, x: c.x, z: c.z, amount: c.pay });
    }
  }

  /** Beetroots and marble both know what vinegar is for. */
  private flinch(g: Guest, r: number): void {
    if (!SPECIES[g.species].harm.includes('sour')) return;
    for (const s of this.slots) {
      if (s.state.product !== 'pickles' || !s.state.qty || Math.hypot(s.x - g.x, s.z - g.z) > r) continue;
      g.flinched = true;
      this.harm(g, 'pickles', false);
      return;
    }
  }

  private depart(g: Guest): void {
    if (g.spot >= 0) this.spots[g.spot] = null;
    g.spot = -1;
    g.says = null;
    g.mood = 'neutral';
    if (g.bus !== this.bus.i || (this.bus.phase !== 'open' && this.bus.phase !== 'coming')) {
      this.startHelping(g);
      return;
    }
    g.state = 'leaving';
    g.t = 0;
    const inside = this.nav.find(g.x, g.z, DOOR.x + 0.32, 0.4) ?? [];
    g.path = [...inside, [DOOR.x + 0.34, -0.9], [BUS.on, -2.85], [BUS.on, BUS.side]];
  }

  private goHome(g: Guest, text: string): void {
    if (g.spot >= 0) this.spots[g.spot] = null;
    g.spot = -1;
    for (const s of this.seats) if (s.by === g) s.by = null;
    g.seat = false;
    g.says = { text, tone: 'note', t: 0 };
    g.state = 'leaving';
    g.t = 0;
    g.bus = -1;
    const inside = this.nav.find(g.x, g.z, DOOR.x + 0.3, 0.4) ?? [];
    const way = this.rng.chance(0.5) ? -5 : 14;
    g.path = [...inside, [DOOR.x + 0.3, -0.9], [way, -1.6]];
  }

  private strand(g: Guest): void {
    if (g.spot >= 0) this.spots[g.spot] = null;
    g.spot = -1;
    g.state = 'stranded';
    g.t = 0;
    g.mood = 'upset';
    g.patience = 48;
    this.tally.stranded++;
    if (this.streak >= 3) this.emit({ e: 'streak-lost', was: this.streak });
    this.streak = 0;
    if (!g.says || g.says.tone === 'thanks') g.says = { text: g.line, tone: 'ask', t: 0 };
    const seat = this.seats.find((s) => !s.by);
    if (seat) {
      seat.by = g;
      g.seat = true;
      g.path = [...(this.nav.find(g.x, g.z, seat.x, seat.z) ?? []), [seat.x, seat.z]];
      g.face = seat.h;
    } else {
      const spots: Pt[] = [[2.5, 0.55], [5.5, 0.55], [6.5, 1.5], [3.4, this.dm.d - 0.6], [4.5, this.dm.d - 0.6], [2.4, this.dm.d - 0.6]];
      const free = spots.filter(([x, z]) => this.nav.open(Math.floor(x), Math.floor(z), false) && !this.guests.some((o) => o !== g && Math.hypot((o.path.at(-1)?.[0] ?? o.x) - x, (o.path.at(-1)?.[1] ?? o.z) - z) < 0.7));
      const [x, z] = free[0] ?? [3.5, 1.5];
      g.path = this.nav.find(g.x, g.z, x, z) ?? [];
      g.face = z < 2 ? 0.3 : -0.4;
    }
    this.emit({ e: 'strand', g });
  }

  // ------------------------------------------------------------- helping out

  private startHelping(g: Guest): void {
    for (const s of this.seats) if (s.by === g) s.by = null;
    g.seat = false;
    g.state = 'helping';
    g.t = 0;
    g.got = null;
    g.mood = 'neutral';
    g.says = { text: SPECIES[g.species].jobLine, tone: 'note', t: 0 };
    g.chore = { step: 'idle', t: 1.6, ref: null };
    this.tally.helped++;
    this.emit({ e: 'help', g });
  }

  private help(g: Guest, dt: number): void {
    const c = g.chore!;
    if (g.says && g.says.t > 5) g.says = null;
    const pace = SPECIES[g.species].pace * 1.1;
    c.t -= dt;
    if (c.step === 'idle') {
      this.walk(g, dt, pace);
      if (c.t > 0) return;
      const low = SPECIES[g.species].job === 'stock' ? this.lowest(0.65) : null;
      if (low) {
        c.ref = low;
        c.step = 'fetch';
        const s = STOCK_DOOR(this.dm.d);
        g.path = this.nav.find(g.x, g.z, 0.8, s.z, true) ?? [];
      } else {
        c.ref = null;
        const p = this.dirtiest();
        if (!p) {
          c.t = 1.5;
          return;
        }
        g.path = this.nav.find(g.x, g.z, p[0], p[1]) ?? [];
        c.step = 'go';
      }
    } else if (c.step === 'fetch') {
      if (!this.walk(g, dt, pace)) return;
      g.got = c.ref!.state.product;
      const at = this.frontage(c.ref!, g.x, g.z, c.ref!.uid < 0);
      g.path = at ? (this.nav.find(g.x, g.z, at[0], at[1], true) ?? []) : [];
      c.step = 'go';
    } else if (c.step === 'go') {
      if (!this.walk(g, dt, pace)) return;
      c.step = 'do';
      c.t = c.ref ? 0.5 : 2.4;
    } else {
      if (!c.ref) {
        const a = g.t * 4.5;
        this.grime.mop(Math.max(0.3, g.x + Math.sin(a) * 0.4), Math.max(0.3, g.z + Math.cos(a * 0.7) * 0.4), 0.46, dt, 0.8);
        g.speed = 0;
      }
      if (c.t > 0) return;
      if (c.ref) {
        this.fill(c.ref);
        g.got = null;
      }
      c.ref = null;
      c.step = 'idle';
      c.t = 0.5;
    }
  }

  private lowest(under: number): SlotRef | null {
    let best: SlotRef | null = null;
    let v = under;
    for (const s of this.slots) {
      if (!s.state.product || s.kind === 'coffee' || s.kind === 'grill') continue;
      const f = s.state.qty / capOf(this.save, s.kind);
      if (f < v) [v, best] = [f, s];
    }
    return best;
  }

  private dirtiest(): Pt | null {
    let best: Pt | null = null;
    let v = 0.1;
    for (let i = 0; i < 22; i++) {
      // Half the guesses go where the clerk needs to see.
      const near = this.rng.chance(0.5);
      const x = near ? this.rng.range(2.2, 4.3) : this.rng.range(2, this.dm.w - 0.4);
      const z = near ? this.rng.range(1.4, Math.min(7, this.dm.d - 0.5)) : this.rng.range(0.4, this.dm.d - 0.4);
      if (!this.nav.open(Math.floor(x), Math.floor(z), false)) continue;
      const d = this.grime.dirtNear(x, z, 0.5) * (near ? 1.3 : 1);
      if (d > v) [v, best] = [d, [x, z]];
    }
    return best;
  }

  /** Where to stand to use a product place, nearest to (x,z). */
  frontage(s: SlotRef, x: number, z: number, staff = true): Pt | null {
    if (s.uid < 0) return [0.62, s.z];
    const tx = Math.floor(s.x);
    const tz = Math.floor(s.z);
    let best: Pt | null = null;
    let bd = 1e9;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      if (!this.nav.open(tx + dx, tz + dz, staff)) continue;
      const p: Pt = [tx + dx + 0.5 - dx * 0.1, tz + dz + 0.5 - dz * 0.1];
      const path = this.nav.find(x, z, p[0], p[1], staff);
      if (!path) continue;
      let L = 0;
      let [ax, az] = [x, z];
      for (const [bx, bz] of path) {
        L += Math.hypot(bx - ax, bz - az);
        [ax, az] = [bx, bz];
      }
      if (L < bd) [bd, best] = [L, p];
    }
    return best;
  }

  private fill(s: SlotRef): number {
    const p = PRODUCTS[s.state.product!];
    const cap = capOf(this.save, s.kind);
    let n = 0;
    while (s.state.qty < cap && this.save.money >= p.cost) {
      s.state.qty++;
      this.save.money -= p.cost;
      n++;
    }
    if (!n) {
      this.emit({ e: 'broke' });
      return 0;
    }
    this.tally.stock += n * p.cost;
    this.emit({ e: 'restock', ref: s, cost: n * p.cost });
    return n;
  }

  // ------------------------------------------------------------- when it goes wrong

  private harm(g: Guest, id: ProductId | null, handed: boolean): void {
    g.harmed = true;
    g.tries++;
    this.tally.harmed++;
    if (this.streak >= 3) this.emit({ e: 'streak-lost', was: this.streak });
    this.streak = 0;
    if (!this.save.burned.includes(g.species)) this.save.burned.push(g.species);
    this.trust(g, handed ? -0.5 : 0);
    this.emit({ e: 'harm', g, id });
    this.act(g, 'back', id);
  }

  private act(g: Guest, then: 'back' | 'leave', id: ProductId | null): void {
    const D: Record<Species, number> = { person: 1, moth: 3.6, reservoir: 4.6, beetroot: 5.2, pigeons: 6.4, frost: 3.2, statue: 15, fossil: 2.6, signal: 3 };
    let tube = -1;
    if (g.species === 'moth') {
      let bd = 1e9;
      this.tubeAt.forEach(([x, z], i) => {
        const d = Math.hypot(x - g.x, z - g.z);
        if (this.tubes[i] > 0.5 && d < bd) [bd, tube] = [d, i];
      });
    }
    g.state = 'acting';
    g.t = 0;
    g.path = [];
    g.act = { t: 0, dur: D[g.species], x: g.x, z: g.z, tube, then, fired: false };
    g.mood = 'worried';
    if (id) g.says = { text: SPECIES[g.species].harmLine, tone: 'upset', t: 0 };
    this.emit({ e: 'incident', g, species: g.species, x: g.x, z: g.z });
  }

  private scene(g: Guest, dt: number): void {
    const a = g.act!;
    a.t += dt;
    const at = (t: number) => {
      if (a.fired || a.t < t) return false;
      a.fired = true;
      return true;
    };
    switch (g.species) {
      case 'moth':
        if (at(1.2) && a.tube >= 0) {
          this.tubes[a.tube] = 0;
          this.grime.splash(this.tubeAt[a.tube][0], this.tubeAt[a.tube][1], 0.6, 0.35, 0, this.rng);
          this.emit({ e: 'tube', i: a.tube, on: false });
        }
        break;
      case 'reservoir':
        if (at(0.5)) {
          // Ruins the visit, and leaves the best floor you have ever seen.
          this.grime.splash(g.x, g.z, 2.3, -0.9, 1, this.rng);
          this.zones.push({ kind: 'puddle', x: g.x, z: g.z, r: 1.7, t: 15 });
        }
        break;
      case 'beetroot':
        if (!g.path.length) {
          const x = this.rng.range(2.2, this.dm.w - 0.5);
          const z = this.rng.range(0.6, this.dm.d - 0.5);
          if (this.nav.open(Math.floor(x), Math.floor(z), false)) g.path = this.nav.find(g.x, g.z, x, z) ?? [];
        }
        g.mud = 1;
        this.walk(g, dt, 4.4);
        if (this.rng.chance(dt * 7)) this.grime.splash(g.x, g.z, 0.42, 0.5, 0, this.rng);
        break;
      case 'pigeons':
        if (at(0.1)) {
          this.knock(4);
          for (let i = 0; i < 9; i++) this.grime.splash(this.rng.range(2, this.dm.w), this.rng.range(0.3, this.dm.d), 0.35, 0.3, 0, this.rng);
        }
        break;
      case 'frost':
        if (at(0.6)) {
          this.zones.push({ kind: 'ice', x: g.x + 0.4, z: g.z + 0.3, r: 1.7, t: 34 });
          this.grime.splash(g.x + 0.4, g.z + 0.3, 1.7, -0.5, 1, this.rng);
        }
        break;
      case 'fossil':
        if (at(0.5)) {
          this.knock(3);
          // The driver heard that.
          if (this.bus.phase === 'open' && this.bus.left > 14) this.bus.left -= 8;
          for (const o of this.guests) if (o !== g && o.state === 'waiting') o.mood = 'worried';
        }
        break;
      case 'signal':
        if (at(0.4)) {
          this.dark = 9;
          this.emit({ e: 'power', on: false });
        }
        break;
      default:
        break;
    }
    if (a.t < a.dur) return;
    g.act = null;
    if (a.then === 'leave' || (g.bus !== this.bus.i && g.tries > 0 && g.spot < 0)) {
      this.goHome(g, 'I\'ll walk.');
      return;
    }
    g.mood = 'neutral';
    const w = SPECIES[g.species].wants[g.need]!;
    g.says = { text: w.hint, tone: 'hint', t: 0 };
    g.state = 'entering';
    g.t = 0;
    if (g.spot >= 0) this.sendToSpot(g);
    else if (this.bus.left <= 0 && g.bus === this.bus.i) this.strand(g);
  }

  private knock(n: number): void {
    const full = this.slots.filter((s) => s.uid >= 0 && s.state.qty > 0 && s.kind !== 'coffee' && s.kind !== 'grill' && s.kind !== 'fridge');
    for (let i = 0; i < n && full.length; i++) {
      const s = this.rng.pick(full);
      if (!s.state.qty) continue;
      s.state.qty--;
      this.grime.splash(s.x + this.rng.range(-0.6, 0.6), s.z + this.rng.range(0.4, 0.8), 0.3, 0.35, 0, this.rng);
      this.emit({ e: 'knock', id: s.state.product!, ref: s });
    }
  }

  // ------------------------------------------------------------- serving

  /** The hand-over. Everything in the game comes down to this. */
  offer(g: Guest): void {
    const c = this.clerk;
    const id = c.hands[c.hands.length - 1];
    if (!id) {
      this.emit({ e: 'talk', g });
      return;
    }
    if (g.state !== 'waiting' && g.state !== 'stranded') return;
    const sp = SPECIES[g.species];
    const want = sp.wants[g.need]!;
    if (id !== want.item) {
      const bad = PRODUCTS[id].tags.some((t) => sp.harm.includes(t));
      if (bad) {
        this.harm(g, id, true);
        return;
      }
      g.tries++;
      g.t = 0;
      this.tally.refused++;
      if (this.streak >= 3) this.emit({ e: 'streak-lost', was: this.streak });
      this.streak = 0;
      const shrug = SHRUGS[g.species]?.[id];
      g.says = { text: shrug && g.tries === 1 ? `${shrug} ${want.hint}` : want.hint, tone: 'hint', t: 0 };
      this.emit({ e: 'refuse', g, id });
      return;
    }
    c.hands.pop();
    const late = g.state === 'stranded';
    const perfect = g.tries === 0 && !late;
    const price = PRODUCTS[id].price;
    const hurry = late ? 0 : Math.max(0, this.bus.left / this.bus.dwell);
    this.streak = perfect ? this.streak + 1 : g.tries ? 0 : this.streak;
    this.tally.best = Math.max(this.tally.best, this.streak);
    const lamp = g.species === 'moth' && count(this.save, 'lamp') ? 1 : 0;
    const tip = late ? 0 : half((price * 0.32 * hurry + (perfect ? 0.6 : 0) + lamp) * this.mult + (perfect ? Math.min(6, this.streak - 1) * 0.5 : 0));
    this.save.money += price + tip;
    this.tally.sales += price;
    this.tally.tips += tip;
    this.tally.served++;
    if (perfect) this.tally.perfect++;
    g.got = id;
    g.mood = 'happy';
    g.state = 'thanking';
    g.t = 0;
    g.says = { text: want.thanks, tone: 'thanks', t: 0 };
    this.emit({ e: 'serve', g, id, price, tip, streak: this.streak, perfect });
    if (!this.save.met.includes(g.species)) {
      this.save.met.push(g.species);
      this.emit({ e: 'met', species: g.species });
    }
    const k = learnedKey(g.species, g.need);
    if (!this.save.learned.includes(k)) {
      this.save.learned.push(k);
      this.emit({ e: 'learned', species: g.species, need: g.need });
    }
    this.trust(g, perfect ? 1 : 0.5);
  }

  private trust(g: Guest, d: number): void {
    const s = this.save;
    if (g.species === 'person' || !d) return;
    const was = trustLevel(s, g.species);
    s.trust[g.species] = Math.max(0, (s.trust[g.species] ?? 0) + d);
    const now = trustLevel(s, g.species);
    if (now <= was) return;
    this.emit({ e: 'trust', species: g.species, level: now, g });
    if (now === 3 && !has(s, g.species)) {
      s.found.push(g.species);
      g.open = true;
      g.says = null;
      this.emit({ e: 'keepsake', species: g.species, g });
    }
  }

  // ------------------------------------------------------------- the clerk

  private shuffle(dt: number): void {
    for (let i = 0; i < this.guests.length; i++) {
      for (let j = i + 1; j < this.guests.length; j++) {
        const a = this.guests[i];
        const b = this.guests[j];
        if (a.state === 'riding' || b.state === 'riding' || a.z < 0.2 || b.z < 0.2) continue;
        const dx = b.x - a.x;
        const dz = b.z - a.z;
        const d = Math.hypot(dx, dz);
        if (d > 0.5 || d < 1e-4) continue;
        const k = ((0.5 - d) / d) * Math.min(1, dt * 8) * 0.5;
        for (const [g, s] of [[a, -1], [b, 1]] as const) {
          if (!g.path.length) continue;
          const x = g.x + dx * k * s;
          const z = g.z + dz * k * s;
          if (this.nav.open(Math.floor(x), Math.floor(z), g.state === 'helping')) {
            g.x = x;
            g.z = z;
          }
        }
      }
    }
  }

  private moveClerk(dt: number, inp: Input): void {
    const c = this.clerk;
    let mx = inp.mx;
    let mz = inp.mz;
    if (Math.hypot(mx, mz) > 0.15) {
      c.path = [];
      c.then = null;
    } else if (c.path.length) {
      const [tx, tz] = c.path[0];
      const dx = tx - c.x;
      const dz = tz - c.z;
      const d = Math.hypot(dx, dz);
      c.stall = c.speed < 0.25 ? c.stall + dt : 0;
      if (d < 0.09 || c.stall > 0.4) {
        c.path.shift();
        c.stall = 0;
      } else {
        const slow = c.path.length === 1 ? Math.min(1, 0.35 + d * 1.8) : 1;
        mx = (dx / d) * slow;
        mz = (dz / d) * slow;
      }
      if (!c.path.length) {
        mx = mz = 0;
        if (c.then) this.face(c.then);
        const then = c.then;
        c.then = null;
        if (then) this.interact(then);
      }
    }
    const mop = MOP[this.save.up.mop ?? 0];
    c.mopping = inp.mop && !c.crate && c.z > 0;
    const zone = this.slippery(c.x, c.z);
    const slip = zone && !has(this.save, 'beetroot') ? (zone.kind === 'ice' ? 2.2 : 5) : 34;
    const top = this.pace * (c.mopping ? mop.pace : 1) * (c.crate ? 0.86 : 1) * (zone?.kind === 'puddle' && slip < 30 ? 0.8 : 1);
    c.vx = damp(c.vx, mx * top, slip, dt);
    c.vz = damp(c.vz, mz * top, slip, dt);
    c.slide = slip < 30 && c.speed > 2 ? 1 : 0;
    const px = c.x;
    const pz = c.z;
    this.collide(c.vx * dt, c.vz * dt);
    const moved = Math.hypot(c.x - px, c.z - pz);
    c.speed = damp(c.speed, moved / Math.max(dt, 1e-4), 18, dt);
    c.dist += moved;
    if (Math.hypot(mx, mz) > 0.15) c.heading = turn(c.heading, Math.atan2(mx, mz), dt * 15);

    if (c.mopping) {
      const s = Math.sin(this.t * 9) * 0.22;
      const x = c.x + Math.sin(c.heading) * 0.42 + Math.cos(c.heading) * s;
      const z = c.z + Math.cos(c.heading) * 0.42 - Math.sin(c.heading) * s;
      this.tally.mopped += this.grime.mop(x, z, mop.r, dt);
      const o = this.slippery(x, z);
      if (o) o.t -= dt * (o.kind === 'puddle' ? 6 : 3);
    }
    if (c.dist > c.stepAt) {
      c.stepAt = c.dist + 0.5;
      c.foot = !c.foot;
      if (c.z > 0) {
        c.shoes = Math.max(0, Math.min(0.5, c.shoes * 0.9 + this.grime.dirtAt(c.x, c.z) * 0.12));
        if (c.shoes > 0.06 && !c.mopping) this.grime.stamp('shoe', c.x, c.z, c.heading, c.foot, c.shoes * 0.55);
      } else c.shoes = 0.4;
    }
  }

  private collide(dx: number, dz: number): void {
    const c = this.clerk;
    const r = 0.25;
    const solid = (x: number, z: number): boolean => {
      if (z < 0.24) {
        // Through the door, once there is a bus to catch.
        if (!c.outside) return true;
        if (z > -0.5) return Math.abs(x - DOOR.x) > DOOR.half - 0.2;
        return z < -3 || x < -3 || x > 13;
      }
      if (x < 0.24 || x > this.dm.w - 0.2 || z > this.dm.d - 0.2) return true;
      for (const [ox, oz] of [[r, r], [-r, r], [r, -r], [-r, -r]] as const) {
        const tx = Math.floor(x + ox * 0.9);
        const tz = Math.floor(z + oz * 0.9);
        if (tx < 0 || tz < 0 || tx >= this.dm.w || tz >= this.dm.d) continue;
        if (!this.nav.open(tx, tz, true)) return true;
      }
      return false;
    };
    if (!solid(c.x + dx, c.z)) c.x += dx;
    else c.vx = 0;
    if (!solid(c.x, c.z + dz)) c.z += dz;
    else c.vz = 0;
    // Corner help: brushing the end of a shelf slides you round it.
    if (dx && !c.vx && Math.abs(dz) < Math.abs(dx) * 0.4) {
      for (const s of [1, -1]) if (!solid(c.x + dx, c.z + s * 0.3) && !solid(c.x, c.z + s * Math.abs(dx) * 0.8)) {
        c.z += s * Math.abs(dx) * 0.8;
        break;
      }
    } else if (dz && !c.vz && Math.abs(dx) < Math.abs(dz) * 0.4) {
      for (const s of [1, -1]) if (!solid(c.x + s * 0.3, c.z + dz) && !solid(c.x + s * Math.abs(dz) * 0.8, c.z)) {
        c.x += s * Math.abs(dz) * 0.8;
        break;
      }
    }
  }

  private face(t: Target): void {
    const p = this.where(t);
    if (p) this.clerk.heading = Math.atan2(p[0] - this.clerk.x, p[1] - this.clerk.z);
  }

  where(t: Target): Pt {
    switch (t.kind) {
      case 'guest': return [t.guest.x, t.guest.z];
      case 'slot': return [t.ref.x, t.ref.z];
      case 'stock': return [STOCK_DOOR(this.dm.d).x, STOCK_DOOR(this.dm.d).z];
      case 'tube': return this.tubeAt[t.i];
      case 'ice': return [t.zone.x, t.zone.z];
      case 'board': return [t.x, BUS.side];
      case 'stay': return [1.4, 1.42];
    }
  }

  /** What pressing the button would do right now. */
  private pickTarget(): Target | null {
    const c = this.clerk;
    const fx = Math.sin(c.heading);
    const fz = Math.cos(c.heading);
    const hands = c.hands.length;
    let best: Target | null = null;
    let bs = 1e9;
    const consider = (t: Target, x: number, z: number, reach: number, bias = 0) => {
      const dx = x - c.x;
      const dz = z - c.z;
      const d = Math.hypot(dx, dz);
      if (d > reach) return;
      const s = d - ((dx * fx + dz * fz) / Math.max(0.05, d)) * 0.5 + bias;
      if (s < bs) [bs, best] = [s, t];
    };
    const staff = this.staffSide();
    if (!c.crate) for (const g of this.guests) {
      if (g.state === 'waiting' && staff) consider({ kind: 'guest', guest: g }, 1.35, g.z, 1.25, hands ? -0.9 : 0.75);
      else if (g.state === 'stranded') consider({ kind: 'guest', guest: g }, g.x, g.z, 1.3, hands ? -0.6 : 0.9);
    }
    for (const s of this.slots) {
      if (s.uid < 0) {
        if (staff) consider({ kind: 'slot', ref: s }, 0.1, s.z, 0.95, c.crate ? -0.4 : 0.1);
      } else consider({ kind: 'slot', ref: s }, s.x, s.z, 1.28);
    }
    const st = STOCK_DOOR(this.dm.d);
    consider({ kind: 'stock' }, st.x - 0.2, st.z, 1.05, 0.1);
    if (c.hands.includes('bulb')) this.tubes.forEach((v, i) => v < 0.5 && consider({ kind: 'tube', i }, this.tubeAt[i][0], this.tubeAt[i][1], 1.5, -1.1));
    if (c.hands.includes('salt')) for (const o of this.zones) if (o.kind === 'ice') consider({ kind: 'ice', zone: o }, o.x, o.z, o.r + 0.4, -0.9);
    if (this.phase === 'last' && this.bus.phase === 'open') {
      // Either door will do. Nobody is counting.
      if (c.z < -1.4) for (const x of [BUS.off, BUS.on]) consider({ kind: 'board', x }, x, BUS.side, 1.9, -2);
      if (staff) consider({ kind: 'stay' }, 1.4, 1.42, 1.2, -2);
    }
    return best;
  }

  interact(t: Target | null): void {
    if (!t) return;
    const c = this.clerk;
    switch (t.kind) {
      case 'guest':
        if (c.crate) {
          c.crate = 0;
          this.emit({ e: 'crate', on: false });
        }
        this.offer(t.guest);
        break;
      case 'slot':
        this.useSlot(t.ref);
        break;
      case 'stock':
        if (c.crate) c.crate = 0;
        else {
          for (const id of c.hands.splice(0)) this.reshelve(id);
          c.crate = this.save.up.trolley ? 2 : 1;
        }
        this.emit({ e: 'crate', on: c.crate > 0 });
        break;
      case 'tube':
        c.hands.splice(c.hands.indexOf('bulb'), 1);
        this.tubes[t.i] = 1;
        this.emit({ e: 'tube', i: t.i, on: true });
        break;
      case 'ice':
        c.hands.splice(c.hands.indexOf('salt'), 1);
        t.zone.t = 0;
        this.emit({ e: 'salted' });
        break;
      case 'board':
        this.save.ended = 'left';
        this.phase = 'over';
        this.emit({ e: 'board' });
        break;
      case 'stay':
        this.save.ended = 'stayed';
        this.phase = 'over';
        this.emit({ e: 'stay' });
        break;
    }
  }

  private useSlot(s: SlotRef): void {
    const c = this.clerk;
    if (c.crate) {
      if (!s.state.product) return;
      if (s.kind !== 'coffee' && s.kind !== 'grill' && s.state.qty < capOf(this.save, s.kind)) {
        if (this.fill(s)) c.crate--;
        if (!c.crate) this.emit({ e: 'crate', on: false });
        return;
      }
      // Nothing to fill here, so the crate folds up and you take one instead.
      c.crate = 0;
      this.emit({ e: 'crate', on: false });
    }
    const p = s.state.product;
    if (!p) return;
    if (c.hands.length >= this.carry) {
      const last = c.hands[c.hands.length - 1];
      if (last === p) {
        c.hands.pop();
        this.reshelve(p, s);
        return;
      }
      if (!s.state.qty) {
        this.emit({ e: 'empty', ref: s });
        return;
      }
      // No fuss: what you were holding goes back where it lives.
      this.reshelve(c.hands.pop()!);
    }
    if (!s.state.qty) {
      this.emit({ e: 'empty', ref: s });
      return;
    }
    s.state.qty--;
    if (s.kind === 'coffee' || s.kind === 'grill') {
      this.save.money = Math.max(0, this.save.money - PRODUCTS[p].cost);
      this.tally.stock += PRODUCTS[p].cost;
    }
    c.hands.push(p);
    this.emit({ e: 'take', id: p, ref: s });
  }

  private reshelve(id: ProductId, at: SlotRef | null = null): void {
    const s = at ?? this.slots.filter((q) => q.state.product === id).sort((a, b) => a.state.qty - b.state.qty)[0] ?? null;
    if (s && s.state.qty < FIXTURES_CAP(s)) s.state.qty++;
    this.emit({ e: 'putback', id, ref: s });
  }

  // ------------------------------------------------------------- walking by pointer

  /** Send the clerk somewhere, optionally to do something on arrival. */
  walkTo(x: number, z: number, then: Target | null = null): boolean {
    const c = this.clerk;
    let p: Pt | null = [x, z];
    if (then) {
      if (then.kind === 'guest') p = then.guest.state === 'waiting' ? [0.52, then.guest.z] : this.beside(then.guest.x, then.guest.z);
      else if (then.kind === 'slot') p = this.frontage(then.ref, c.x, c.z);
      else if (then.kind === 'stock') p = [0.6, STOCK_DOOR(this.dm.d).z];
      else if (then.kind === 'stay') p = [0.55, 1.5];
      else if (then.kind === 'board') p = [then.x, -2.4];
    }
    if (!p) return false;
    p = this.roomFor(p[0], p[1]);
    if (p[1] < 0.2 || c.z < 0.2) {
      if (!c.outside) p[1] = Math.max(0.4, p[1]);
      else {
        const out: Pt = [DOOR.x, -0.8];
        const inn: Pt = [DOOR.x, 0.5];
        const pre = c.z < 0.2 ? [] : [...(this.nav.find(c.x, c.z, inn[0], inn[1], true) ?? []), out];
        c.path = p[1] < 0.2 ? [...pre, p] : [out, inn, ...(this.nav.find(inn[0], inn[1], p[0], p[1], true) ?? [])];
        c.then = then;
        return true;
      }
    }
    const path = this.nav.find(c.x, c.z, p[0], p[1], true);
    if (!path) return false;
    c.path = path;
    c.then = then;
    if (!path.length && then) {
      this.face(then);
      this.interact(then);
      c.then = null;
    }
    return true;
  }

  /** Nudge a point away from walls and shelves until a person fits there. */
  private roomFor(x: number, z: number): Pt {
    if (z < 0.2 && this.clerk.outside) return [x, z];
    const [tx, tz] = this.nav.nearest(x, z, true);
    const r = 0.29;
    const fit = (v: number, t: number, lo: boolean, hi: boolean) => Math.max(t + (lo ? 0.02 : r), Math.min(t + 1 - (hi ? 0.02 : r), v));
    return [fit(x, tx, this.nav.open(tx - 1, tz, true), this.nav.open(tx + 1, tz, true)), fit(z, tz, this.nav.open(tx, tz - 1, true), this.nav.open(tx, tz + 1, true))];
  }

  private beside(x: number, z: number): Pt {
    const n = this.nav.nearest(x + 0.8, z + 0.2, true);
    return [n[0] + 0.5, n[1] + 0.5];
  }

  // ------------------------------------------------------------- the reckoning

  goals(): Goal[] {
    const t = this.tally;
    const pay = goalPay(this.save.night);
    const slips = allowedSlips(t.total);
    const wrong = t.refused + t.harmed;
    const clean = this.cleanShare();
    // Never being wrong is easy if you never serve anybody.
    const tried = t.served * 2 >= t.total;
    return [
      { id: 'nobody-left', name: 'Nobody missed the bus', missed: t.stranded ? `${t.stranded} did` : `${t.total - t.served} left`, done: t.stranded === 0 && t.served === t.total, pay },
      { id: 'first-time', name: `At most ${slips} wrong item${slips === 1 ? '' : 's'}`, missed: wrong > slips ? `${wrong} wrong` : `${t.served} served`, done: wrong <= slips && tried, pay },
      { id: 'clean-floor', name: `Floor ${CLEAN_GOAL * 100}% clean`, missed: `${Math.floor(clean * 100)}%`, done: clean >= CLEAN_GOAL, pay },
    ];
  }

  cleanShare(): number {
    return this.grime.cleanShare((x, z) => this.nav.open(x, z, true));
  }

  /** Close up: pay the bonuses, write the record, move to the next night. */
  finish(): Result {
    const goals = this.goals();
    const bonus = goals.filter((g) => g.done).reduce((s, g) => s + g.pay, 0);
    const t = this.tally;
    const s = this.save;
    for (const id of this.clerk.hands.splice(0)) this.reshelve(id);
    s.money += bonus;
    const takings = t.sales + t.tips + t.impulse + t.coins;
    const r: Result = { night: s.night, tally: t, goals, clean: this.cleanShare(), takings, bonus };
    s.history.push({ night: s.night, served: t.served, total: t.total, takings: takings + bonus, goals: goals.filter((g) => g.done).length });
    s.night++;
    return r;
  }
}

/** How much of the floor has to shine by morning. */
export const CLEAN_GOAL = 0.75;
export const goalPay = (night: number): number => half(Math.min(30, 8 + night * 1.5));
export const allowedSlips = (people: number): number => Math.max(1, Math.floor(people * 0.12));

const FIXTURES_CAP = (s: SlotRef): number => (s.kind === 'backbar' ? 8 : Math.max(1, FIXTURES[s.kind].cap));
