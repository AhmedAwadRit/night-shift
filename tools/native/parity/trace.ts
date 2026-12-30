// Plays the browser version's rules and writes down everything that happens, for
// native/tests/sim/parity.gd to play again in Godot and compare.
//
//   npx tsx tools/native/parity/trace.ts              every run, into native/tests/sim/traces
//   npx tsx tools/native/parity/trace.ts flailing-1   only the runs whose names start like that
//   npx tsx tools/native/parity/trace.ts --detail <run> <which night> <from step> <to step> <file>
//                                                     every number, step by step, to find a difference
//
// A trace is lines of text. Some tell the player what to do (new, set, do, night, go, tag, freeze,
// in), the rest say what should come of it:
//   is, save      what a daytime action gave back, and the save afterwards
//   plan, lay     tonight's timetable, and the building as the night sees it
//   ev, say       something happened; the coach said something
//   h             MD5 of every number the night holds, at every step since the last h, and of the floor
//   at            the same in brief, for people. Lengths are in thousandths
//   end           how the night came out
// Whole numbers and quarters are written out. Any other number is its eight bytes in hex, because
// close is not the same.
import { createHash, type Hash } from 'node:crypto';
import { mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';
import { Coach } from '../../../src/coach';
import { Bot, DECENT, dayShift, EXPERT, NOVICE, type BotSkill } from '../../../src/sim/bot';
import { FIXTURES, type FixtureKind } from '../../../src/sim/data/fixtures';
import { PRODUCT_IDS, PRODUCTS, type ProductId } from '../../../src/sim/data/products';
import { SPECIES_IDS, type Species } from '../../../src/sim/data/species';
import { UPGRADE_IDS, type UpgradeId } from '../../../src/sim/data/upgrades';
import {
  autoPlace, buyFixture, buyUpgrade, forecast, freePlace, holderFor, moveFixture, nightSeed, place, putOut, sellFixture, settle, topUp,
} from '../../../src/sim/day';
import { Night } from '../../../src/sim/night';
import { Rng } from '../../../src/sim/rng';
import {
  allSlots, assign, charm, count, deliver, deliveryCost, dims, keepsIn, missingStock, newSave, placeProblem, spotZ, trustLevel, wantedBy, type Rot, type Save, type SlotRef,
} from '../../../src/sim/shop';
import type { Ev, Guest, Input, Result, Target } from '../../../src/sim/types';
import { plain } from './export_data';
import { cruel, ending, flailing, idle, kind, tapping, working, type Player } from './players';
import { state, TALLY } from './state';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = resolve(HERE, '../../../native/tests/sim/traces');

// ------------------------------------------------------------- writing things down

const eight = new Float64Array(1);
export const hex = (v: number): string => {
  eight[0] = v;
  return Buffer.from(eight.buffer).toString('hex');
};
export const num = (v: number): string => (Number.isInteger(v * 4) && Math.abs(v) < 1e12 ? String(v) : hex(v));

/** Anything at all as one line of text, the same on both sides. */
export function text(v: unknown): string {
  if (v === null || v === undefined || v === '') return '-';
  if (typeof v === 'number') return num(v);
  if (typeof v === 'boolean') return v ? 'yes' : 'no';
  if (typeof v === 'string') return v;
  if (Array.isArray(v)) return `[${v.map(text).join(', ')}]`;
  return `{${Object.entries(v as object).map(([k, q]) => `${k}: ${text(q)}`).join(', ')}}`;
}
const spot = (r: SlotRef | null): string => (r ? `${r.uid}.${r.index}` : '-');

function event(e: Ev): string {
  let said = '';
  const parts = Object.entries(e).map(([k, v]) => {
    if (k === 'e') return v as string;
    if (k === 'ref') return `ref=${spot(v as SlotRef | null)}`;
    if (k !== 'g') return `${k}=${text(v)}`;
    const g = v as Guest;
    if (g.says) said = ` "${g.says.text}"`;
    return `g=${g.id}.${g.species}.${g.state}`;
  });
  return parts.join(' ') + said;
}

const target = (n: Night, t: Target | null): string =>
  !t ? '-' : t.kind === 'guest' ? `guest ${t.guest.id}` : t.kind === 'slot' ? `slot ${n.slots.indexOf(t.ref)}` : t.kind === 'tube' ? `tube ${t.i}` : t.kind === 'ice' ? `ice ${n.zones.indexOf(t.zone)}` : t.kind === 'board' ? `board ${num(t.x)}` : t.kind;

const mm = (v: number): number => Math.round(v * 1000) + 0;

/** What a person would want to know about this moment. */
function glance(n: Night): string {
  let dirt = 0;
  let wet = 0;
  for (let i = 0; i < n.grime.data.length; i += 2) {
    dirt += n.grime.data[i];
    wet += n.grime.data[i + 1];
  }
  const c = n.clerk;
  return [
    `clock ${mm(n.clock)}`, `money ${num(n.save.money)}`, `clerk ${mm(c.x)},${mm(c.z)}`, `hands ${c.hands.join('+') || '-'}`, `crate ${c.crate}`, `bus ${n.bus.i} ${n.bus.phase} ${mm(n.bus.left)}`, `power ${mm(n.power)}`,
    `tubes ${n.tubes.join('')}`, `zones ${n.zones.map((o) => `${o.kind}@${mm(o.x)},${mm(o.z)}`).join(' ') || '-'}`, `dirt ${dirt}`, `wet ${wet}`, `stock ${n.slots.map((s) => s.state.qty).join(' ')}`,
    ...n.guests.map((g) => `${g.id} ${g.species} ${g.state} ${mm(g.x)},${mm(g.z)}`),
  ].join(' | ');
}

const fate = (r: Result): string => text([r.night, TALLY.map((k) => r.tally[k]), r.goals.map((g) => [g.id, g.name, g.missed, g.done, g.pay]), r.clean, r.takings, r.bonus]);

// ------------------------------------------------------------- the daytime

const problemWords: Record<string, string> = { '': '.', outside: 'o', taken: 't', door: 'd', counter: 'c', blocks: 'b', buries: 'B' };
const ALL = Object.keys(FIXTURES) as FixtureKind[];
const slotAt = (s: Save, uid: number, i: number): SlotRef => allSlots(s).find((r) => r.uid === uid && r.index === i)!;

/** Everything the daytime can do or ask. native/tests/sim/replay.gd has the same list. */
const DAY = {
  day_shift: (s: Save) => dayShift(s),
  top_up: (s: Save) => topUp(s),
  deliver: (s: Save) => deliver(s),
  buy: (s: Save, k: FixtureKind) => buyFixture(s, k)?.uid ?? null,
  place: (s: Save, k: FixtureKind, x: number, z: number, rot: Rot) => place(s, k, x, z, rot)?.uid ?? null,
  move: (s: Save, uid: number, x: number, z: number, rot: Rot) => moveFixture(s, uid, x, z, rot),
  sell: (s: Save, uid: number) => sellFixture(s, uid),
  assign: (s: Save, uid: number, i: number, id: ProductId | '') => assign(s, slotAt(s, uid, i), id || null),
  put_out: (s: Save, id: ProductId) => {
    const r = putOut(s, id);
    return r ? [spot(r.ref), r.bought?.uid ?? null] : null;
  },
  upgrade: (s: Save, id: UpgradeId) => buyUpgrade(s, id),
  settle: (s: Save) => settle(s),
  auto_place: (s: Save, k: FixtureKind) => autoPlace(s, k),
  /** Every tile, all four ways round, and one step past every wall. */
  problems: (s: Save, k: FixtureKind, skip: number) => {
    const d = dims(s);
    let out = '';
    for (let rot = 0; rot < 4; rot++) for (let z = -1; z <= d.d; z++) for (let x = -1; x <= d.w; x++) out += problemWords[placeProblem(s, k, x, z, rot as Rot, skip) ?? ''];
    return out;
  },
  forecast: (s: Save) => {
    const f = forecast(s);
    return [f.people, f.who.map((w) => [w.species, w.n]), f.buses.map((b) => [b.route.id, b.dwell, b.gap, b.pax.map((p) => [p.species, p.need, p.line, p.seed, p.open])])];
  },
  questions: (s: Save) => {
    const d = dims(s);
    return [
      nightSeed(s), d.w, d.d, d.counter, Array.from({ length: d.spots }, (_, i) => spotZ(i, d)), deliveryCost(s), charm(s), missingStock(s), wantedBy(s.night), SPECIES_IDS.map((sp) => trustLevel(s, sp)),
      ALL.map((k) => count(s, k)), allSlots(s).map((r) => [spot(r), r.kind, r.x, r.z]), PRODUCT_IDS.map((id) => [spot(freePlace(s, id)), holderFor(id), ALL.filter((k) => keepsIn(k, id))]),
    ];
  },
  /** Straight into the save: money, night, trust and the rest. */
  put: (s: Save, key: string, value: unknown) => void Object.assign(s, { [key]: value }),
};
type Deed = keyof typeof DAY;

// ------------------------------------------------------------- playing

interface Plan {
  seed: number;
  patient?: boolean;
  bot?: BotSkill;
  botSeed?: number;
  hurry?: boolean;
  /** Plays when there is no bot, and always plays the last bus. */
  player?: Player;
  dt?: number;
  /** Steps of every length, from this seed. */
  jitter?: number;
  coach?: 'keys' | 'touch';
  /** Walk away after this many steps. */
  limit?: number;
}

interface Detail { night: number; from: number; to: number; lines: string[] }

class Tape {
  lines: string[] = [];
  counts = { nights: 0, steps: 0, events: 0, checks: 0, deeds: 0 };
  s: Save = newSave(1);

  constructor(readonly name: string, readonly about: string, private readonly detail: Detail | null = null) {
    this.line(`run ${name}: ${about}`);
  }

  line(t: string): void {
    this.lines.push(t);
  }

  start(seed: number): Save {
    this.line(`new ${seed}`);
    return (this.s = newSave(seed));
  }

  set(s: Save): Save {
    this.line(`set ${JSON.stringify(s)}`);
    return (this.s = s);
  }

  act(name: Deed, ...args: unknown[]): unknown {
    this.line(`do ${JSON.stringify([name, ...args])}`);
    const r = (DAY[name] as (s: Save, ...a: unknown[]) => unknown)(this.s, ...args);
    this.line(`is ${text(r)}`);
    this.counts.deeds++;
    return r;
  }

  save(): void {
    this.line(`save ${JSON.stringify(this.s)}`);
  }

  night(o: Plan): Result | null {
    const s = this.s;
    this.save();
    const dt = o.dt ?? 1 / 30;
    this.line(`night ${JSON.stringify({
      seed: o.seed, patient: !!o.patient, bot: o.bot ? [o.bot.eye, o.bot.react, o.bot.wise] : null, botSeed: o.botSeed ?? 0, hurry: o.hurry ?? true, dt: hex(dt), jitter: o.jitter ?? 0, coach: o.coach ?? '',
    })}`);
    const n = new Night(s, o.seed, !!o.patient);
    const p = n as unknown as Record<string, any>;
    const bot = o.bot ? new Bot(n, o.bot, new Rng(o.botSeed ?? 0), o.hurry ?? true) : null;
    let said = '';
    const coach = o.coach ? new Coach(n, s, { say: (t: string) => void (said = plain(t)) } as never, () => o.coach === 'touch') : null;
    if (coach) coach.onReveal = (g) => this.line(`reveal ${g.id}`);
    this.line(`plan ${text(n.plan.map((b) => [b.route.id, b.dwell, b.gap, b.pax.map((q) => [q.species, q.need, q.line, q.seed, q.open])]))}`);
    this.line(`lay ${text([
      n.dm.w, n.dm.d, n.dm.spots, n.gloss, p.mult, p.mudIn, n.carry, n.pace, n.slots.map((r) => [spot(r), r.kind, r.x, r.z]), n.tubeAt, p.fans, p.seats.map((q: any) => [q.x, q.z, q.h]), p.coins.map((q: any) => [q.x, q.z, q.p, q.pay]),
    ])}`);
    const nth = ++this.counts.nights;
    const jitter = o.jitter ? new Rng(o.jitter) : null;
    let sum: Hash = createHash('md5');
    const row = new Float64Array(8192);
    const note = (step: number) => {
      let k = 0;
      const d = this.detail;
      if (d && d.night === nth && step >= d.from && step <= d.to) {
        const l: string[] = [];
        state(n, bot, (name, v, of, part, i) => {
          row[k++] = Number(v);
          l.push(`${name}${of === undefined ? '' : ` ${of}`}${part ?? ''}${i === undefined ? '' : `[${i}]`}=${hex(Number(v))}`);
        });
        d.lines.push(`${step}\t${l.join('\t')}`);
      } else state(n, bot, (_, v) => void (row[k++] = Number(v)));
      sum.update(new Uint8Array(row.buffer, 0, k * 8));
    };
    const stamp = (step: number) => {
      this.line(`h ${step} ${sum.digest('hex').slice(0, 16)} ${createHash('md5').update(n.grime.data).digest('hex').slice(0, 16)}`);
      this.counts.checks++;
      sum = createHash('md5');
    };
    note(0);
    stamp(0);
    let keys = '0 0 no no 0 no';
    let words = '';
    let step = 0;
    while (n.phase !== 'over' && step < (o.limit ?? 60 * 900)) {
      step++;
      const bit = jitter ? jitter.range(0.004, 0.034) : dt;
      let inp: Input;
      if (bot && n.phase !== 'last') inp = bot.step(bit);
      else {
        const m = o.player!(n, bit);
        if (m.freeze !== undefined) {
          n.frozen = m.freeze;
          this.line(`freeze ${step} ${text(m.freeze)}`);
        }
        if (m.tag) {
          this.line(`tag ${step}`);
          n.interact(n.clerk.target);
        }
        if (m.go) {
          const go = `go ${step} ${num(m.go.x)} ${num(m.go.z)} ${target(n, m.go.then)}`;
          this.line(`${go} -> ${text(n.walkTo(m.go.x, m.go.z, m.go.then))}`);
        }
        inp = m.inp;
        const now = [inp.mx, inp.mz, inp.mop, inp.act, inp.cycle, inp.skip].map(text).join(' ');
        if (now !== keys) this.line(`in ${step} ${now}`);
        keys = now;
      }
      n.update(bit, inp);
      for (const e of n.events.splice(0)) {
        this.line(`ev ${step} ${event(e)}`);
        this.counts.events++;
        if (coach) hear(coach, e);
      }
      coach?.update(bit);
      if (said !== words) this.line(`say ${step} ${said || '-'}`);
      words = said;
      note(step);
      if (step % 30 === 0 || n.phase === 'over') stamp(step);
      if (step % 300 === 0) this.line(`at ${step} ${glance(n)}`);
    }
    this.counts.steps += step;
    if (n.phase !== 'over') {
      if (!o.limit) throw new Error(`${this.name}: night ${s.night} never ended`);
      this.line(`stop ${step}`);
      return null;
    }
    const r = n.finish();
    this.line(`end ${step} ${fate(r)}`);
    return r;
  }
}

/** src/game.ts tells the coach about these. The words come from the same place, by way of export_data.ts. */
const TIPS = JSON.parse(readFileSync(resolve(HERE, '../../../native/data/coach.json'), 'utf8')).TIPS;
function hear(c: Coach, e: Ev): void {
  const tip = (id: string, words: string = TIPS[id].text) => c.tip(id, words, TIPS[id].secs);
  if (e.e === 'bus-honk') tip('late');
  else if (e.e === 'empty') tip('empty', TIPS.empty[e.ref.kind === 'coffee' || e.ref.kind === 'grill' ? 'machine' : 'shelf']);
  else if (e.e === 'crate' && e.on) tip('crate');
  else if (e.e === 'refuse') tip('wrong');
  else if (e.e === 'tube' && !e.on) tip('tube');
  else if (e.e === 'power' && !e.on) tip('power');
  else if (e.e === 'strand') tip('strand');
  else if (e.e === 'incident' && e.species === 'frost') tip('ice');
  else if (e.e === 'last-bus') (c as unknown as { hud: { say(t: string): void } }).hud.say(TIPS['last-bus'].text);
}

// ------------------------------------------------------------- the runs

const SKILLS: Record<string, BotSkill> = { novice: NOVICE, decent: DECENT, expert: EXPERT };
const clone = (s: Save): Save => structuredClone(s);

/** A shop some way into the game, got to by a bot. */
const reached = new Map<string, Save>();
function shopAt(night: number, skill: BotSkill = DECENT, seed = 11): Save {
  const key = `${night}.${skill.eye}.${seed}`;
  let s = reached.get(key);
  if (!s) {
    s = newSave(seed);
    while (s.night < night) {
      topUp(s);
      dayShift(s);
      const n = new Night(s, s.night * 91 + 5);
      const b = new Bot(n, skill, new Rng(s.night + seed));
      while (n.phase !== 'over') {
        n.update(1 / 30, b.step(1 / 30));
        n.events.length = 0;
      }
      n.finish();
    }
    topUp(s);
    dayShift(s);
    reached.set(key, s);
  }
  return clone(s);
}

/** A big shop late on with a place for everything the supplier has, and as many of each as will go in. */
function emporium(): Save {
  const s = newSave(21);
  s.night = 20;
  s.money = 9000;
  for (const id of UPGRADE_IDS) while (buyUpgrade(s, id));
  for (const id of PRODUCT_IDS) if (!allSlots(s).some((r) => r.state.product === id)) putOut(s, id);
  for (const k of ['bench', 'heater', 'umbrellas', 'gumball', 'claw', 'lamp'] as FixtureKind[]) buyFixture(s, k);
  for (let i = 0; i < 9; i++) deliver(s);
  s.money = 300;
  s.taught = ['basics'];
  return s;
}

/** Found by trying four hundred. */
const LATE = [57, 86, 296];

const RUNS: Record<string, [string, (t: Tape) => void]> = {};
const run = (name: string, about: string, f: (t: Tape) => void) => void (RUNS[name] = [about, f]);

for (const skill of Object.keys(SKILLS)) for (const seed of [1, 2, 3]) {
  run(`campaign-${skill}-${seed}`, `nights 1 to 20 by a ${skill} bot, shopping by day`, (t) => {
    t.start(seed);
    for (let k = 0; k < 20; k++) {
      if (k) {
        t.act('top_up');
        t.act('day_shift');
      }
      t.act('forecast');
      t.night({ seed: seed === 3 ? nightSeed(t.s) : seed * 100 + k, bot: SKILLS[skill], botSeed: seed + k * 7, coach: seed === 3 ? 'keys' : undefined });
    }
  });
}
for (const skill of Object.keys(SKILLS)) run(`patient-${skill}`, `the patient option, nights 1 to 8 by a ${skill} bot that never calls the bus early`, (t) => {
  t.start(4);
  for (let k = 0; k < 8; k++) {
    if (k) {
      t.act('top_up');
      t.act('day_shift');
    }
    t.night({ seed: 400 + k, patient: true, bot: SKILLS[skill], botSeed: 4 + k * 7, hurry: false });
  }
});
run('endless', 'nights 21 to 24, past the written timetable', (t) => {
  t.set(shopAt(21, EXPERT));
  for (let k = 0; k < 4; k++) {
    if (k) t.act('day_shift');
    t.act('forecast');
    t.night({ seed: nightSeed(t.s), bot: EXPERT, botSeed: k });
  }
});
run('hopeless', 'nights 1 to 8 by a bot that sees nothing and learns nothing, slowly', (t) => {
  t.start(6);
  for (let k = 0; k < 8; k++) {
    if (k) {
      t.act('top_up');
      t.act('day_shift');
    }
    t.night({ seed: 600 + k, bot: { eye: 0, react: 6, wise: 0 }, botSeed: 6 + k * 7, coach: 'keys' });
  }
});
run('jitter', 'steps of every length, nights 2 to 5', (t) => {
  t.set(shopAt(2));
  for (let k = 0; k < 4; k++) {
    if (k) t.act('day_shift');
    t.night({ seed: 700 + k, bot: DECENT, botSeed: 7 + k, jitter: 70 + k });
  }
});
run('idle', 'nobody behind the counter: everyone is left behind, gives up and makes trouble', (t) => {
  for (const night of [1, 5, 9, 13]) {
    const s = shopAt(night, EXPERT, 12);
    s.money = 900;
    if (night > 5) for (const k of ['bench', 'heater'] as FixtureKind[]) buyFixture(s, k);
    t.set(s);
    t.night({ seed: night * 3, player: idle, coach: 'keys' });
  }
});
for (const [i, giveIn] of [[1, 2], [2, 1], [3, 99]] as const) run(`cruel-${i}`, `hands everybody the worst thing in the shop first${giveIn > 9 ? ', and never gives in' : ''}`, (t) => {
  for (let k = 0; k < 3; k++) {
    const s = emporium();
    s.money = 400;
    if (k === 1) s.found = ['fossil', 'statue', 'reservoir'];
    if (k === 2) s.found = ['moth', 'beetroot', 'frost'];
    t.set(s);
    t.night({ seed: i * 50 + k, player: working(new Rng(i * 9 + k), cruel(new Rng(i + k * 5), giveIn), i !== 2), coach: 'touch' });
  }
});
run('pickles', 'jars of pickles by the counter, and customers who cannot bear them', (t) => {
  for (let k = 0; k < 3; k++) {
    const s = newSave(8);
    s.night = 16;
    s.money = 2000;
    s.up = { basket: 1 };
    for (const p of PRODUCT_IDS) if (p !== 'pickles' && PRODUCTS[p].night <= 16 && k < 2) putOut(s, p);
    for (const [x, z] of [[3, 3], [3, 5]] as const) {
      const f = place(s, 'stand', x, z, 0);
      if (f) assign(s, slotAt(s, f.uid, 0), 'pickles');
    }
    deliver(s);
    t.set(s);
    t.night({ seed: 80 + k, player: working(new Rng(k), kind, k === 1) });
  }
});
for (const [i, night] of [[1, 1], [2, 4], [3, 9], [4, 15]] as const) {
  run(`keys-${i}`, `somebody careful on the keys, night ${night}`, (t) => {
    t.set(night === 1 ? newSave(30) : shopAt(night));
    t.night({ seed: 300 + i, player: working(new Rng(i), kind), dt: 1 / 60, coach: 'keys' });
  });
  run(`taps-${i}`, `somebody careful with the mouse, night ${night}`, (t) => {
    t.set(night === 1 ? newSave(31) : shopAt(night));
    t.night({ seed: 310 + i, player: working(new Rng(i), kind, true), dt: 1 / 60, coach: 'touch' });
  });
  run(`flailing-${i}`, `somebody leaning on the keys, night ${night}`, (t) => {
    t.set(night === 1 ? newSave(32) : shopAt(night));
    t.night({ seed: 320 + i, player: flailing(new Rng(i)), dt: 1 / 60, coach: 'keys' });
  });
  run(`stick-${i}`, `somebody waving a stick about, night ${night}`, (t) => {
    t.set(night === 1 ? newSave(33) : shopAt(night, EXPERT));
    t.night({ seed: 330 + i, player: flailing(new Rng(i), true), jitter: 33 + i, coach: 'keys' });
  });
  run(`tapping-${i}`, `somebody tapping everything, night ${night}`, (t) => {
    t.set(night === 1 ? newSave(34) : i === 4 ? emporium() : shopAt(night));
    t.night({ seed: 340 + i, player: tapping(new Rng(i)), dt: 1 / 60, coach: 'touch' });
  });
}
for (const [i, how] of (['walk', 'tap', 'dither', 'stay', 'stay-tap'] as const).entries()) run(`last-bus-${how}`, `everything handed back, the last bus, and the ending by ${how}`, (t) => {
  const s = shopAt(14, EXPERT);
  s.found = SPECIES_IDS.filter((q) => q !== 'person');
  for (const q of s.found) s.trust[q] = Math.max(7, s.trust[q] ?? 0);
  s.revealed = true;
  s.name = 'Sam';
  s.taught.push('basics', 'last');
  t.set(s);
  t.night({ seed: 900 + i, bot: EXPERT, botSeed: i, player: ending(how), coach: 'keys' });
  // And the night after, when it is only another night.
  t.act('top_up');
  t.act('day_shift');
  t.night({ seed: 950 + i, bot: DECENT, botSeed: i });
});
for (const i of [1, 2, 3, 4]) run(`shopkeeper-${i}`, 'a day of buying, moving, selling and changing everything, then a night in what is left', (t) => {
  const rng = new Rng(i * 77);
  t.set(i === 1 ? newSave(40) : i === 2 ? shopAt(8) : i === 3 ? emporium() : shopAt(12, EXPERT));
  for (let day = 0; day < 4; day++) {
    t.act('put', 'money', [60, 400, 3000, 900][day]);
    if (day) t.act('put', 'night', Math.min(20, t.s.night + 3));
    for (let k = 0; k < 60; k++) {
      const s = t.s;
      const d = dims(s);
      const uid = rng.chance(0.95) ? rng.pick(s.fixtures).uid : 999;
      const f = rng.pick(ALL);
      const rot = rng.int(4) as Rot;
      const x = rng.int(d.w + 1);
      const z = rng.int(d.d + 1);
      const r = rng.pick(allSlots(s));
      const deeds: [number, () => void][] = [
        [6, () => t.act('buy', f)], [8, () => t.act('place', f, x, z, rot)], [8, () => t.act('move', uid, x, z, rot)], [3, () => t.act('sell', uid)],
        [5, () => t.act('assign', r.uid, r.index, rng.chance(0.15) ? '' : rng.pick(PRODUCT_IDS.filter((p) => keepsIn(r.kind, p))))], [4, () => t.act('put_out', rng.pick(PRODUCT_IDS))],
        [5, () => t.act('upgrade', rng.pick(UPGRADE_IDS))], [1, () => t.act('settle')], [2, () => t.act('deliver')], [1, () => t.act('top_up')], [2, () => t.act('auto_place', f)], [2, () => t.act('questions')], [1, () => t.act('forecast')],
      ];
      let w = rng.next() * deeds.reduce((q, [v]) => q + v, 0);
      for (const [v, g] of deeds) if ((w -= v) <= 0) {
        g();
        break;
      }
      t.save();
    }
    for (const k of ['stand', 'rack', 'fridge', 'bench', 'photobooth'] as FixtureKind[]) t.act('problems', k, -1);
    t.act('problems', rng.pick(t.s.fixtures).kind, rng.pick(t.s.fixtures).uid);
    t.act('questions');
    t.act('day_shift');
    t.night({ seed: nightSeed(t.s), bot: [DECENT, EXPERT, NOVICE, DECENT][day], botSeed: day, jitter: day === 3 ? 5 : 0 });
  }
});

for (const i of [1, 2, 3]) run(`builders-${i}`, 'a shop so full that things have to go when the walls move, machines emptied and set again, umbrellas by the door', (t) => {
  const rng = new Rng(i * 13);
  t.start(50 + i);
  t.act('put', 'money', 90000);
  t.act('put', 'night', 20);
  for (const [k, x, z] of [['umbrellas', 6, 0], ['umbrellas', 5, 1], ['coffee', 3, 2], ['grill', 7, 5], ['coffee', 7, 6]] as const) t.act('place', k, x, z, 0);
  t.save();
  for (let k = 0; k < 60 * i; k++) t.act('place', rng.pick(ALL), rng.int(9), rng.int(8), rng.int(4));
  t.save();
  for (const r of allSlots(t.s)) if (r.kind === 'coffee' || r.kind === 'grill') {
    const id = r.state.product;
    t.act('assign', r.uid, r.index, '');
    t.act('assign', r.uid, r.index, r.kind === 'coffee' ? 'coffee' : 'hotdog');
    t.act('assign', r.uid, r.index, id ?? '');
  }
  t.save();
  const work: UpgradeId[] = [...rng.shuffle(['flap', 'room'] as UpgradeId[]), 'room', 'mat', 'brew'];
  for (const id of work) {
    t.act('upgrade', id);
    t.act('questions');
    t.save();
    for (let k = 0; k < 25; k++) t.act('place', rng.pick(ALL), rng.int(12), rng.int(11), rng.int(4));
  }
  t.act('settle');
  t.act('put', 'money', 700);
  t.act('day_shift');
  t.night({ seed: 60 + i, bot: [EXPERT, DECENT, NOVICE][i - 1], botSeed: i });
});
run('bare', 'nothing in the shop at all, then only a kettle', (t) => {
  t.start(9);
  t.act('put', 'night', 13);
  t.act('put', 'money', 500);
  for (const f of [...t.s.fixtures]) t.act('sell', f.uid);
  t.night({ seed: 70, player: idle, coach: 'keys' });
  t.act('place', 'coffee', 4, 4, 0);
  t.night({ seed: 71, bot: DECENT, botSeed: 2 });
});
run('too-late', 'people who upset themselves just as the bus gives up on them', (t) => {
  for (const seed of LATE) {
    const s = newSave(8);
    s.night = 16;
    s.money = 2000;
    const f = place(s, 'stand', 6, 5, 0)!;
    assign(s, slotAt(s, f.uid, 0), 'pickles');
    for (const p of PRODUCT_IDS) if (p !== 'pickles' && PRODUCTS[p].night <= 16) putOut(s, p);
    deliver(s);
    t.set(s);
    t.night({ seed, player: idle });
  }
});

// ------------------------------------------------------------- sums

/** The functions both sides have to agree on to the last bit, over a million numbers each. */
const next = (x: number, by: number): number => {
  const f = new Float64Array([x]);
  new BigInt64Array(f.buffer)[0] += BigInt(by);
  return f[0];
};
const SUMS: Record<string, [number, (r: Rng) => number]> = {
  rng: [1, (r) => r.next()], rng_below_zero: [-123456789, (r) => r.next()], rng_int: [3, (r) => r.int(100000)],
  sin: [1, (r) => Math.sin(r.range(-7, 7))], sin_far: [1, (r) => Math.sin(r.range(-9000, 9000))], cos: [1, (r) => Math.cos(r.range(-7, 7))], cos_far: [1, (r) => Math.cos(r.range(-9000, 9000))],
  exp: [1, (r) => Math.exp(r.range(-4, 1))], atan2: [1, (r) => Math.atan2(r.range(-9, 9), r.range(-9, 9))], hypot: [1, (r) => Math.hypot(r.range(-9, 9), r.range(-9, 9))], round: [1, (r) => Math.round(r.range(-9, 9) * 8) / 8],
};
/** fdlibm's constants as Sun published them, in bits. Reading them wrong is the easiest mistake to make. */
const BITS: Record<string, string> = {
  _S1: 'BFC5555555555549', _S2: '3F8111111110F8A6', _S3: 'BF2A01A019C161D5', _S4: '3EC71DE357B1FE7D', _S5: 'BE5AE5E68A2B9CEB', _S6: '3DE5D93A5ACFD57C',
  _C1: '3FA555555555554C', _C2: 'BF56C16C16C15177', _C3: '3EFA01A019CB1590', _C4: 'BE927E4F809C52AD', _C5: '3E21EE9EBDB4B1C4', _C6: 'BDA8FAE9BE8838D4',
  _H1: '3FF921FB54400000', _H1_TAIL: '3DD0B4611A626331', _H2: '3DD0B4611A600000', _H2_TAIL: '3BA3198A2E037073', _H3: '3BA3198A2E000000', _H3_TAIL: '397B839A252049C1', _TWO_OVER_PI: '3FE45F306DC9C883',
};
function sums(): string {
  const md5 = (a: Float64Array) => createHash('md5').update(new Uint8Array(a.buffer, a.byteOffset, a.byteLength)).digest('hex');
  const out: Record<string, unknown> = { bits: BITS, million: {}, first: {} };
  for (const [k, [seed, f]] of Object.entries(SUMS)) {
    const r = new Rng(seed);
    const a = Float64Array.from({ length: 1_000_000 }, () => f(r));
    (out.first as Record<string, string>)[k] = md5(a.subarray(0, 50_000));
    (out.million as Record<string, string>)[k] = md5(a);
  }
  // Awkward places: whole quarter turns and their neighbours, noughts of both kinds, ones, halves.
  const e: number[] = [];
  for (let q = -70; q <= 70; q++) for (let by = -3; by <= 3; by++) {
    const x = next((q * Math.PI) / 2, q ? by : 0);
    e.push(Math.sin(x), Math.cos(x));
  }
  for (const y of [0, -0, 1, -1, 1e-19, -1e-19, 1e-300, 3]) for (const x of [0, -0, 1, -1, 1e-19, -1e-19, 1e-300, -3]) e.push(Math.atan2(y, x), Math.hypot(y, x));
  for (const x of [0, -0, 1, -1, 1e-10, -1e-10, 0.5, -0.5, 1.0397, -1.0398, 0.34657, -0.34658]) e.push(Math.exp(x));
  for (const x of [0.5, -0.5, 1.5, -1.5, 2.5, -2.5, next(0.5, -1), -0.2]) e.push(Math.round(x));
  out.edges = e.map(hex);
  return JSON.stringify(out, null, '\t');
}

// ------------------------------------------------------------- and off it goes

const args = process.argv.slice(2);
if (args[0] === '--detail') {
  const [, name, night, from, to, file] = args;
  const d: Detail = { night: Number(night), from: Number(from), to: Number(to), lines: [] };
  RUNS[name][1](new Tape(name, '', d));
  writeFileSync(file, d.lines.join('\n'));
  console.log(`${d.lines.length} steps of ${name}, night ${night}, written to ${file}`);
} else {
  const pick = Object.keys(RUNS).filter((k) => !args.length || args.some((a) => k.startsWith(a)));
  mkdirSync(OUT, { recursive: true });
  if (!args.length) for (const f of readdirSync(OUT)) rmSync(join(OUT, f));
  if (!args.length || args.includes('sums')) writeFileSync(join(OUT, 'sums.json'), sums());
  const all = { runs: 0, nights: 0, steps: 0, events: 0, checks: 0, deeds: 0, bytes: 0 };
  for (const k of pick) {
    const t = new Tape(k, RUNS[k][0]);
    RUNS[k][1](t);
    const z = gzipSync(`${t.lines.join('\n')}\n`, { level: 9 });
    writeFileSync(join(OUT, `${k}.txt.gz`), z);
    all.runs++;
    all.bytes += z.length;
    for (const [q, v] of Object.entries(t.counts)) all[q as keyof typeof t.counts] += v;
    console.log(`${k.padEnd(20)} ${t.counts.nights} nights, ${t.counts.steps} steps, ${t.counts.events} events, ${t.counts.deeds} daytime actions, ${(z.length / 1024).toFixed(0)} KB`);
  }
  console.log(`${all.runs} runs: ${all.nights} nights, ${all.steps} steps, ${all.events} events, ${all.checks} checks of everything, ${all.deeds} daytime actions, ${(all.bytes / 1048576).toFixed(1)} MB`);
}
