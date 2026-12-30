// Runs the browser version's own sound code in an offline audio context, so what comes
// out is the same sound and not a copy of it. Nothing in src/ is changed: where a render
// needs one part of the band on its own, the others are told to keep quiet from outside.
import { Ambience, Feet, tread } from '../../src/audio/ambience';
import { Band, SHOP, SONGS, type Setting, type SongId } from '../../src/audio/music';
import { SFX } from '../../src/audio/sfx';
import { Sound, type Mood, type Scene } from '../../src/audio/sound';
import { Synth } from '../../src/audio/synth';
import * as voices from '../../src/audio/voices';
import { Bot, dayShift, DECENT, EXPERT, NOVICE } from '../../src/sim/bot';
import { SPECIES, SPECIES_IDS, LINES, SHRUGS, type Species } from '../../src/sim/data/species';
import { Night } from '../../src/sim/night';
import { Rng } from '../../src/sim/rng';
import { newSave } from '../../src/sim/shop';

const SR = 44100;

// ------------------------------------------------------------- repeatable chance

const mulberry = (a: number) => () => {
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
let dice = mulberry(1);
Math.random = () => dice();
const seed = (n: number) => (dice = mulberry(n));

interface Job {
  id: string;
  kind: string;
  secs: number;
  seed?: number;
  /** Through the room and the hall behind it, as the game had it, or bone dry. */
  room?: boolean;
  [k: string]: unknown;
}

const make = (secs: number) => new OfflineAudioContext(2, Math.ceil(secs * SR), SR);

/** The desk's two rooms, without the desk. */
function rooms(ctx: OfflineAudioContext, s: Synth, out: AudioNode): void {
  const space = (secs: number, dark: number, pre: number, level: number) => {
    const c = ctx.createConvolver();
    c.buffer = s.impulse(secs, dark, pre);
    const g = ctx.createGain();
    g.gain.value = level;
    c.connect(g);
    g.connect(out);
    return c;
  };
  s.room = space(0.55, 0.5, 0.004, 0.55);
  s.hall = space(2.8, 0.82, 0.02, 0.7);
}

/** Do something every so often while it renders, as the game loop would. */
function every(ctx: OfflineAudioContext, step: number, secs: number, f: (t: number) => void): void {
  const q = 128 / SR;
  const go = (k: number) => {
    const t = Math.max(1, Math.round((k * step) / q)) * q;
    if (t >= secs - 0.01) return;
    void ctx.suspend(t).then(() => {
      f(t);
      go(k + 1);
      void ctx.resume();
    });
  };
  go(1);
}

/**
 * Offline, notes are reported finished late, and the limit on voices would drop some.
 *
 * The other half mends a fault. A note may begin a fraction of a sample before its volume
 * curve does, and until then its volume is 1: one sample of tick at the front of some hits,
 * louder than the hit. Its volume starts at nothing here.
 */
function steady(s: Synth): void {
  const open = s as unknown as { busy: () => boolean; env: (p: AudioParam, ...rest: unknown[]) => number };
  open.busy = () => false;
  const env = open.env.bind(s);
  open.env = (p, ...rest) => {
    p.value = 0;
    return env(p, ...rest);
  };
}

// ------------------------------------------------------------- the band, one part at a time

export const PARTS = ['bass', 'comp', 'lead', 'under', 'fills', 'pad', 'drums', 'warm', 'tamb', 'hurry'] as const;

/** Lets one part through. Every part still rolls the same dice, so they are all the same take. */
function solo(band: Band, s: Synth, parts: string[] | null): void {
  const b = band as unknown as Record<string, (...a: never[]) => unknown>;
  const on = (p: string) => !parts || parts.includes(p);
  steady(s);
  // The slow waves behind vibrato are shared, and a browser only runs what is plugged in.
  // Keep them all plugged in at nothing, so that every part shivers in step with the others.
  const nil = s.ctx.createGain();
  nil.gain.value = 0;
  nil.connect(s.ctx.destination);
  const lfos = (s as unknown as { lfos: Map<number, OscillatorNode> }).lfos;
  for (const rate of [5.2, 6.1, 5.4, 4.9, 4.4, 58]) {
    const l = s.ctx.createOscillator();
    l.frequency.value = rate;
    l.connect(nil);
    l.start();
    lfos.set(rate, l);
  }
  // A player's choices come from one pile of numbers, the noise inside a note from another.
  let n = 0;
  let quiet = false;
  for (const k of ['tone', 'fm', 'hiss', 'pluck'] as const) {
    const was = (s as unknown as Record<string, (...a: unknown[]) => unknown>)[k].bind(s);
    (s as unknown as Record<string, unknown>)[k] = (...a: unknown[]) => {
      n++;
      if (quiet) return;
      const o = a[0] as { f?: number; pan?: number };
      if (k === 'hiss' && o.pan === -0.3 && (o.f === 5200 || o.f === 7400) && !on('tamb')) return;
      const keep = dice;
      dice = mulberry(k === 'pluck' ? 9000 + Math.round(a[0] as number) : 100000 + n);
      was(...a);
      dice = keep;
    };
  }
  const wrap = (name: string, part: (a: number[]) => string) => {
    const was = b[name].bind(band);
    b[name] = ((...a: number[]) => {
      quiet = !on(part(a));
      (was as (...a: number[]) => void)(...a);
      quiet = false;
    }) as never;
  };
  wrap('bass', () => 'bass');
  wrap('pad', () => 'pad');
  for (const d of ['kick', 'stick', 'brush', 'scrape', 'bell', 'conga']) wrap(d, () => 'drums');
  // The last bus shaker is the only one that ever hits this hard.
  wrap('shaker', (a) => (Math.abs(a[1] - 0.075) < 1e-9 || Math.abs(a[1] - 0.045) < 1e-9 ? 'hurry' : 'drums'));
  // Who is playing is told by where they sit.
  wrap('sound', (a) => ({ '0.4': 'warm', '0.35': 'fills', '0.16': 'lead', '-0.1': 'under' })[String(a[5])] ?? 'comp');
}

function bandJob(j: Job): { ctx: OfflineAudioContext } {
  const set = j.set as Setting;
  const ctx = make(j.secs);
  const full = !!j.full;
  const out = ctx.createGain();
  out.connect(ctx.destination);
  seed(j.seed ?? 1);
  const s = new Synth(ctx, out);
  if (full || j.room) rooms(ctx, s, out);
  const band = new Band(s, out);
  solo(band, s, (j.parts as string[]) ?? null);
  if (!full) {
    // Straight off the players' bus: no speaker, no tape, no level.
    band.bus.disconnect();
    band.bus.connect(ctx.destination);
  }
  band.warm = (j.warm as number) ?? 1;
  band.hurry = (j.hurry as number) ?? 1;
  seed((j.seed ?? 1) * 77);
  band.play(set, (j.from as number) ?? 0);
  band.update();
  const cues = (j.cues as [number, string, ...number[]][]) ?? [];
  every(ctx, 0.05, j.secs, (t) => {
    while (cues.length && cues[0][0] <= t) {
      const [, what, a, b2] = cues.shift()!;
      if (what === 'drag') band.drag(a, b2);
      if (what === 'power') band.power(!!a);
    }
    band.update();
  });
  return { ctx };
}

// ------------------------------------------------------------- everything else

function sfxJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const s = new Synth(ctx, ctx.destination);
  steady(s);
  if (j.room) rooms(ctx, s, ctx.destination);
  seed((j.seed ?? 1) * 31 + 7);
  const o = { pan: 0, pitch: 1, gain: 1, step: 0, ...((j.o as object) ?? {}) };
  SFX[j.name as string](s, (j.at as number) ?? 0.02, o);
  return { ctx };
}

function treadJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const s = new Synth(ctx, ctx.destination);
  steady(s);
  if (j.room) rooms(ctx, s, ctx.destination);
  seed((j.seed ?? 1) * 31 + 7);
  tread(s, j.sp as Species, (j.g as number) ?? 1, 0);
  return { ctx };
}

function speakJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(1);
  const s = new Synth(ctx, ctx.destination);
  steady(s);
  if (j.room) rooms(ctx, s, ctx.destination);
  seed((j.seed ?? 1) * 31 + 7);
  speak(s, ctx.destination, j.sp as Species, j.text as string, { mood: (j.mood as Mood) ?? 'plain', seed: (j.voice as number) ?? 1 });
  return { ctx };
}

const { speak } = voices;

/**
 * One kind's syllables, one after another in slots of equal length, each at a pitch and length
 * that was asked for. `speak` works those out from a seed; here the throat is set so that
 * whatever it works out comes to what is wanted. `v` may be a vowel, or `s` or `t` for the two
 * ways a syllable can start, or `end` for the hiss a signal leaves behind.
 */
function bankJob(j: Job): { ctx: OfflineAudioContext } {
  const list = j.list as { v: string; f: number; len: number; mood?: Mood; seed: number }[];
  const slot = j.slot as number;
  const sp = j.sp as Species;
  const ctx = make(slot * list.length);
  seed(1);
  const s = new Synth(ctx, ctx.destination);
  steady(s);
  seed((j.seed ?? 1) * 31 + 7);
  const k = (voices as unknown as { THROAT: Record<Species, { f: number; range: number; pace: number; size: number; level: number }> }).THROAT[sp];
  const was = { ...k };
  const frac = (a: number, i: number) => {
    const v = Math.sin(a * 12.9898 + i * 78.233) * 43758.5453;
    return v - Math.floor(v);
  };
  list.forEach((e, i) => {
    const t = i * slot + 0.02;
    Object.assign(k, was);
    if (e.v === 's') return s.hiss({ t, f: 4200 * Math.min(1.3, k.size), q: 1.4, d: 0.035, g: k.level * 0.1, out: ctx.destination });
    if (e.v === 't') return s.hiss({ t, f: 1300 * k.size, q: 1.2, d: 0.014, g: k.level * 0.16, out: ctx.destination });
    if (e.v === 'end') return s.hiss({ t, f: 3200, q: 0.8, d: 0.14, g: k.level * 0.13, out: ctx.destination });
    const mood = e.mood ?? 'plain';
    const jump = (frac(e.seed + 1, 0) - 0.5) * (mood === 'upset' ? 9 : 3.4);
    k.range = 0;
    k.f = sp === 'signal' ? e.f : e.f / 2 ** ((1.5 + jump + (mood === 'upset' ? 1.5 : 0)) / 12);
    k.pace = e.len / ((0.82 + frac(e.seed, 40) * 0.4) * 1.5) / (mood === 'upset' ? 0.8 : 1);
    k.level = was.level / (mood === 'upset' ? 1.3 : 1);
    speak(s, ctx.destination, sp, e.v, { mood, seed: e.seed, delay: i * slot });
  });
  Object.assign(k, was);
  return { ctx };
}

/** One noise that never stops, at full strength. */
function layerJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const quiet = ctx.createGain();
  quiet.gain.value = 0;
  quiet.connect(ctx.destination);
  const s = new Synth(ctx, quiet);
  const a = new Ambience(s, quiet, quiet) as unknown as Record<string, { g: GainNode } & BiquadFilterNode>;
  const l = a[j.layer as string];
  l.g.disconnect();
  l.g.gain.value = 1;
  l.g.connect(ctx.destination);
  if (j.glass) a.glass.frequency.value = j.glass as number;
  if (j.mopTone) a.mopTone.frequency.value = j.mopTone as number;
  return { ctx };
}

/** The little things the ambience does now and then, with nothing under them. */
function nowAndThenJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const s = new Synth(ctx, ctx.destination);
  steady(s);
  if (j.room) rooms(ctx, s, ctx.destination);
  const none = ctx.createGain();
  none.gain.value = 0;
  none.connect(ctx.destination);
  const a = new Ambience(s, none, none) as unknown as Record<string, (...a: number[]) => void>;
  seed((j.seed ?? 1) * 13);
  every(ctx, 1 / 30, j.secs, () => a[j.what as string](1 / 30, ...((j.args as number[]) ?? [])));
  return { ctx };
}

// ------------------------------------------------------------- a whole night, as it was

/** The game's own Sound class, told that an offline context is a real one. */
function realSound(ctx: OfflineAudioContext, settings: Record<string, number>): Sound {
  Object.defineProperty(ctx, 'state', { get: () => 'running' });
  const suspend = ctx.suspend.bind(ctx);
  const resume = ctx.resume.bind(ctx);
  (window as unknown as { AudioContext: unknown }).AudioContext = function () {
    return ctx;
  };
  const snd = new Sound({ master: 0.8, music: 0.7, sfx: 0.9, ambience: 0.7, voices: 0.8, ...settings } as never);
  Object.assign(ctx, { resume: () => Promise.resolve() });
  snd.unlock();
  Object.assign(ctx, { suspend, resume });
  return snd;
}

/** Where on the screen a spot is, left to right, through the game's own camera. */
function eye(): (x: number, z: number) => number {
  const yaw = (28 * Math.PI) / 180;
  const pitch = (35 * Math.PI) / 180;
  const D = 8.3 / 2 / Math.tan((12 * Math.PI) / 180);
  const T = [4.25, 0.6, 3.45];
  const f = [-Math.sin(yaw) * Math.cos(pitch), -Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];
  const r = [Math.cos(yaw), 0, -Math.sin(yaw)];
  return (x, z) => {
    const v = [x - T[0], 1 - T[1], z - T[2]];
    const depth = D + v[0] * f[0] + v[1] * f[1] + v[2] * f[2];
    const sx = (v[0] * r[0] + v[2] * r[2]) / (depth * Math.tan((12 * Math.PI) / 180) * (16 / 9));
    return Math.max(-0.8, Math.min(0.8, sx)) * 0.7;
  };
}

const logs: Record<string, unknown> = {};

function nightJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const snd = realSound(ctx, (j.settings as Record<string, number>) ?? {});
  const where = eye();
  snd.where = where;
  const skill = { novice: NOVICE, decent: DECENT, expert: EXPERT }[(j.skill as string) ?? 'decent']!;
  const save = newSave(7);
  const rng = new Rng(11);
  while (save.night < (j.night as number)) {
    dayShift(save);
    const n = new Night(save, save.night * 91 + 5);
    const b = new Bot(n, skill, rng);
    for (let i = 0; i < 60 * 900 && n.phase !== 'over'; i++) {
      n.update(1 / 30, b.step(1 / 30));
      n.events.length = 0;
    }
    n.finish();
  }
  dayShift(save);
  const n = new Night(save, 1234);
  const bot = new Bot(n, skill, new Rng(5));
  snd.scene('night', save.night, save.fixtures.some((f) => f.kind === 'jukebox'));
  let door = 0;
  let dawn = 0;
  const frames: unknown[] = [];
  const events: unknown[] = [];
  const damp = (a: number, b: number, k: number, dt: number) => a + (b - a) * (1 - Math.exp(-k * dt));
  let was = 0;
  const g3 = (v: number) => Math.round(v * 1000) / 1000;
  every(ctx, 1 / 30, j.secs, (t) => {
    const dt = t - was;
    was = t;
    if (n.phase === 'over') return;
    n.update(dt, bot.step(dt));
    for (const e of n.events.splice(0)) {
      hear(snd, n, e as never, where);
      events.push({ t: g3(t), ...flat(e as never) });
    }
    let near = 0;
    for (const g of n.guests) if (g.state !== 'riding' && Math.abs(g.x - 4.2) < 1.2 && Math.abs(g.z) < 1.25) near = 1;
    door = damp(door, near, near ? 11 : 5, dt);
    dawn = damp(dawn, Math.max(0, Math.min(1, (n.clock - 1715) / 85)), 1.5, dt);
    snd.update(dt, n, { dawn, door });
    frames.push([g3(t), g3(n.clerk.x), g3(n.clerk.z), g3(n.clerk.speed), n.clerk.mopping ? 1 : 0, g3(door), g3(dawn), g3(n.power), n.bus.phase, g3(n.bus.left), n.streak,
      n.guests.map((g) => [g.id, g.species, g.state, g3(g.x), g3(g.z), g3(g.stepAt), g.seed])]);
  });
  logs[j.id] = { night: save.night, events, frames, up: save.up, fixtures: save.fixtures, dims: n.dm, floor: save.up.floor ?? 0 };
  return { ctx };
}

/** Events with the living objects written out as plain facts. */
function flat(e: Record<string, unknown>): Record<string, unknown> {
  const o: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(e)) {
    if (k === 'g') {
      const g = v as { id: number; species: string; x: number; z: number; seed: number; says: { text: string; tone: string } | null; spot: number };
      o.g = { id: g.id, species: g.species, x: g.x, z: g.z, seed: g.seed, says: g.says && { text: g.says.text, tone: g.says.tone }, spot: g.spot };
    } else if (k === 'ref' && v) {
      const r = v as { uid: number; index: number; kind: string; x: number; z: number; state: { product: string; qty: number } };
      o.ref = { uid: r.uid, index: r.index, kind: r.kind, x: r.x, z: r.z, state: { product: r.state.product, qty: r.state.qty } };
    } else o[k] = v;
  }
  return o;
}

/** What game.ts does with each event, for the ears only. */
function hear(S: Sound, n: Night, e: Record<string, never> & { e: string }, pan: (x: number, z: number) => number): void {
  const a = e as unknown as { g: { species: Species; says: { text: string } | null; x: number; z: number; seed: number }; ref: { x: number; z: number }; on: boolean; streak: number; perfect: boolean; x: number; z: number; level: number };
  const say = (mood?: Mood, wait = 0) => S.voice(a.g.species, a.g.says?.text ?? '', pan(a.g.x, a.g.z), mood, wait, a.g.seed);
  switch (e.e) {
    case 'bus-coming': return S.sfx('bus-in');
    case 'bus-stop': return S.sfx('bus-stop');
    case 'bus-honk': return S.sfx('honk');
    case 'bus-shut': return S.sfx('bus-shut');
    case 'bus-gone': return S.sfx('bus-out');
    case 'alight': return S.sfx('chime', { gain: 0.8 });
    case 'ask': case 'talk': return say();
    case 'take': return S.sfx('take', { pan: pan(a.ref.x, a.ref.z) });
    case 'putback': return S.sfx('putback');
    case 'empty': case 'full': case 'broke': case 'walkout': return S.sfx('no');
    case 'crate': return S.sfx(a.on ? 'crate' : 'drop');
    case 'restock': return S.sfx('restock');
    case 'ready': return S.sfx('ready', { pan: pan(a.ref.x, a.ref.z) });
    case 'refuse': S.sfx('refuse'); return say('upset');
    case 'serve':
      S.sfx('till', { pitch: 1 + Math.min(8, a.streak) * 0.04 });
      if (a.perfect) S.sfx('perfect', { step: Math.min(12, a.streak) });
      say('happy', 0.18);
      if (a.perfect && a.streak % 5 === 0) S.sfx('streak');
      return;
    case 'impulse': return S.sfx('coin', { pan: pan(a.ref.x, a.ref.z) });
    case 'coin': return S.sfx('coin', { pan: pan(a.x, a.z) });
    case 'harm': S.sfx('harm'); return say('upset');
    case 'incident': return S.sfx(`incident-${a.g.species}`, { pan: pan(a.g.x, a.g.z) });
    case 'tube': return S.sfx(a.on ? 'tube-on' : 'tube-off');
    case 'knock': return S.sfx('drop', { gain: 0.6 });
    case 'power': return S.sfx(a.on ? 'power-on' : 'power-off');
    case 'strand': return S.sfx('strand');
    case 'help': return S.sfx('help');
    case 'streak-lost': return S.sfx('streak-lost');
    case 'learned': return S.sfx('learned');
    case 'trust': return a.level > 2 ? undefined : S.sfx('trust');
    case 'keepsake': return S.sfx('keepsake');
    case 'salted': return S.sfx('salt');
    case 'dawn': S.sfx('dawn'); return S.scene('dawn');
    case 'last-bus': return S.sfx('bus-in');
  }
  void n;
}

/** The game's Sound class sitting in one scene, for as long as asked. */
function sceneJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const snd = realSound(ctx, (j.settings as Record<string, number>) ?? {});
  snd.scene(j.scene as Scene, (j.night as number) ?? 1, !!j.jukebox);
  let was = 0;
  every(ctx, 1 / 30, j.secs, (t) => {
    snd.update(t - was, null, { dawn: (j.dawn as number) ?? 0, door: (j.door as number) ?? 0 });
    was = t;
  });
  return { ctx };
}

function roomJob(j: Job): { ctx: OfflineAudioContext } {
  const ctx = make(j.secs);
  seed(j.seed ?? 1);
  const s = new Synth(ctx, ctx.destination);
  const src = ctx.createBufferSource();
  src.buffer = s.impulse(...(j.shape as [number, number, number]));
  src.connect(ctx.destination);
  src.start(0);
  return { ctx };
}

const KINDS: Record<string, (j: Job) => { ctx: OfflineAudioContext }> = {
  band: bandJob, sfx: sfxJob, tread: treadJob, speak: speakJob, bank: bankJob, layer: layerJob, now: nowAndThenJob, night: nightJob, scene: sceneJob, room: roomJob,
};

/** Everything there is to render, so the list never has to be typed out twice. */
const facts = {
  sfx: Object.keys(SFX), songs: SONGS, shop: SHOP, species: SPECIES, ids: SPECIES_IDS, lines: LINES, shrugs: SHRUGS, parts: PARTS,
};

async function main(): Promise<void> {
  await fetch('/facts', { method: 'POST', body: JSON.stringify(facts) });
  for (;;) {
    const j = (await (await fetch('/next')).json()) as Job | null;
    if (!j) break;
    try {
      const { ctx } = KINDS[j.kind](j);
      const b = await ctx.startRendering();
      const n = b.length;
      const l = b.getChannelData(0);
      const r = b.getChannelData(1);
      const out = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) {
        out[i * 2] = l[i];
        out[i * 2 + 1] = r[i];
      }
      if (logs[j.id]) {
        await fetch(`/log?id=${encodeURIComponent(j.id)}`, { method: 'POST', body: JSON.stringify(logs[j.id]) });
        delete logs[j.id];
      }
      await fetch(`/done?id=${encodeURIComponent(j.id)}`, { method: 'POST', body: out });
    } catch (e) {
      await fetch(`/fail?id=${encodeURIComponent(j.id)}`, { method: 'POST', body: String((e as Error)?.stack ?? e) });
    }
  }
  document.title = 'finished';
}
void Feet;
void (0 as unknown as SongId);
void main();
