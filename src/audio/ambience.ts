// Everything that is always there: strip lights, rain, the fridge, a bus with
// its engine running, birds. Also whoever is walking about.
import type { Species } from '../sim/data/species';
import type { Night } from '../sim/night';
import type { Guest } from '../sim/types';
import { up, type Synth } from './synth';

export interface Air {
  /** 0 in the middle of the night, 1 in the morning. */
  dawn: number;
  /** How far open the doors are. */
  door: number;
}

/** A noise that never stops, only gets louder and quieter. */
class Layer {
  readonly g: GainNode;
  private was = 0;

  constructor(private readonly ctx: BaseAudioContext, out: AudioNode, pan = 0) {
    this.g = ctx.createGain();
    this.g.gain.value = 0;
    if (pan && ctx.createStereoPanner) {
      const p = ctx.createStereoPanner();
      p.pan.value = pan;
      this.g.connect(p);
      p.connect(out);
    } else this.g.connect(out);
  }

  to(v: number, tau = 0.25): void {
    if (Math.abs(v - this.was) < 0.0015 && !(v === 0 && this.was !== 0)) return;
    this.was = v;
    this.g.gain.setTargetAtTime(v, this.ctx.currentTime, tau);
  }
}

export class Ambience {
  private readonly tubes: Layer;
  private readonly fridge: Layer;
  private readonly rainFar: Layer;
  private readonly rainNear: Layer;
  private readonly glass: BiquadFilterNode;
  private readonly idle: Layer;
  private readonly town: Layer;
  private readonly mop: Layer;
  private readonly mopTone: BiquadFilterNode;
  private readonly motor: Layer;
  private bird = 2;
  private car = 14;
  private drip = 0;
  private squeak = 0;

  constructor(private readonly s: Synth, out: AudioNode, shop: AudioNode) {
    const c = s.ctx;
    const noise = (pink: boolean) => {
      const n = c.createBufferSource();
      n.buffer = pink ? s.pink : s.white;
      n.loop = true;
      n.start(0, Math.random() * 2);
      return n;
    };
    const osc = (type: OscillatorType, f: number) => {
      const o = c.createOscillator();
      o.type = type;
      o.frequency.value = f;
      o.start();
      return o;
    };
    const filt = (type: BiquadFilterType, f: number, q = 0.7) => {
      const b = c.createBiquadFilter();
      b.type = type;
      b.frequency.value = f;
      b.Q.value = q;
      return b;
    };
    const amp = (v: number) => {
      const g = c.createGain();
      g.gain.value = v;
      return g;
    };
    const wobble = (p: AudioParam, rate: number, depth: number) => {
      const g = amp(depth);
      osc('sine', rate).connect(g);
      g.connect(p);
    };

    // Mains hum, twice for each cycle, and the thin buzz on top of it.
    this.tubes = new Layer(c, out);
    osc('sine', 100).connect(amp(0.5)).connect(this.tubes.g);
    osc('sawtooth', 100).connect(filt('bandpass', 1900, 0.9)).connect(amp(0.42)).connect(this.tubes.g);
    osc('sawtooth', 100.4).connect(filt('bandpass', 3400, 2)).connect(amp(0.2)).connect(this.tubes.g);

    this.fridge = new Layer(c, out, -0.35);
    osc('triangle', 50).connect(amp(0.8)).connect(this.fridge.g);
    osc('sine', 148).connect(amp(0.22)).connect(this.fridge.g);
    noise(true).connect(filt('lowpass', 340)).connect(amp(0.5)).connect(this.fridge.g);

    // Rain on the street, through plate glass. The door lets the top end in.
    this.glass = filt('lowpass', 620, 0.4);
    this.rainFar = new Layer(c, out);
    noise(true).connect(this.glass).connect(this.rainFar.g);
    this.rainNear = new Layer(c, out);
    noise(false).connect(filt('highpass', 2300)).connect(filt('lowpass', 8200)).connect(this.rainNear.g);

    // A diesel ticking over.
    this.idle = new Layer(c, out, 0.5);
    const shake = amp(0.7);
    wobble(shake.gain, 9.4, 0.28);
    shake.connect(this.idle.g);
    osc('sawtooth', 37.5).connect(filt('lowpass', 190, 1.4)).connect(shake);
    osc('square', 56.6).connect(filt('lowpass', 240)).connect(amp(0.35)).connect(shake);
    noise(true).connect(filt('bandpass', 420, 0.8)).connect(amp(0.3)).connect(shake);

    // The town with the lights on: tyres, a long way off.
    this.town = new Layer(c, out);
    const slow = amp(0.8);
    wobble(slow.gain, 0.07, 0.2);
    noise(true).connect(filt('lowpass', 300)).connect(slow).connect(this.town.g);

    this.mop = new Layer(c, shop);
    this.mopTone = filt('bandpass', 900, 0.8);
    const swish = amp(0.6);
    wobble(swish.gain, 2.3, 0.4);
    noise(true).connect(this.mopTone).connect(swish).connect(this.mop.g);
    this.motor = new Layer(c, shop);
    const wind = filt('lowpass', 900, 1);
    wobble(wind.frequency, 1.7, 160);
    osc('sawtooth', 118).connect(wind);
    osc('sawtooth', 177.5).connect(amp(0.5)).connect(wind);
    wind.connect(this.motor.g);
  }

  /** `n` is null between nights and while the shop is paused. */
  update(dt: number, n: Night | null, air: Air, scene: string): void {
    const day = scene === 'day';
    const out = scene === 'title' || scene === 'ending';
    const morning = day ? 1 : Math.max(0, Math.min(1, (air.dawn - 0.15) / 0.7));
    const power = n ? n.power : 1;
    const outside = n?.clerk.outside ? 1 : 0;
    const open = Math.max(air.door * 0.55, outside, out ? 0.75 : 0);

    const lit = n ? n.tubes.reduce((a, v) => a + (v > 0.5 ? 1 : 0), 0) / Math.max(1, n.tubes.length) : day ? 0.35 : scene === 'dawn' ? 0 : 0.7;
    this.tubes.to(0.034 * lit * power * (outside ? 0.35 : 1) * (out ? 0.55 : 1), 0.08);
    const cold = n ? n.save.fixtures.filter((f) => f.kind === 'fridge' || f.kind === 'freezer').length : 1;
    this.fridge.to(power && cold ? 0.022 + 0.008 * Math.min(3, cold) : 0, 0.5);

    const wet = Math.max(0, 1 - morning * 1.25);
    this.glass.frequency.setTargetAtTime(620 + open * 2600, this.s.now, 0.12);
    this.rainFar.to(wet * (0.15 + open * 0.13) * (power < 0.5 ? 1.35 : 1), 0.15);
    this.rainNear.to(wet * (0.004 + open * 0.03), 0.12);
    this.town.to(morning * 0.12, 1.2);

    const b = n?.bus.phase;
    this.idle.to(b === 'open' || b === 'shut' ? 0.13 + open * 0.07 : 0, b === 'leaving' ? 0.5 : 0.35);

    // Whatever is in the clerk's hands.
    const c = n?.clerk;
    const going = c?.mopping ? Math.min(1, c.speed / 2) : 0;
    const buffer = (n?.save.up.mop ?? 0) >= 2;
    this.mop.to(going * (buffer ? 0.05 : 0.2), 0.06);
    this.mopTone.frequency.setTargetAtTime(620 + going * 700, this.s.now, 0.09);
    this.motor.to(c?.mopping && buffer ? 0.018 + going * 0.014 : 0, 0.1);
    this.squeak -= dt;
    if (going > 0.4 && !buffer && this.squeak <= 0) {
      this.squeak = 0.7 + Math.random() * 1.4;
      const f = 640 * (0.9 + Math.random() * 0.5);
      this.s.tone({ f, to: f * (Math.random() < 0.5 ? 1.35 : 0.8), glide: 0.09, type: 'triangle', a: 0.02, d: 0.09, g: 0.022, vib: [34, 50], wet: 0.4 });
    }

    if (scene === 'title' || n) this.passing(dt, morning, open);
    if (wet > 0.3 && (n || out)) this.dripping(dt, open);
    if (morning > 0.3) this.birds(dt, morning * (day ? 0.55 : 1));
  }

  /** Water finding its way off the awning. */
  private dripping(dt: number, open: number): void {
    this.drip -= dt;
    if (this.drip > 0) return;
    this.drip = 0.09 + Math.random() * 0.5;
    const f = 900 + Math.random() * 1700;
    this.s.tone({ f, to: f * 1.5, glide: 0.03, d: 0.04, g: 0.004 + Math.random() * 0.008 * (0.4 + open), pan: Math.random() * 1.4 - 0.7, wet: 0.4 });
  }

  /** A car going through the wet, once in a while. */
  private passing(dt: number, morning: number, open: number): void {
    this.car -= dt;
    if (this.car > 0) return;
    this.car = (22 + Math.random() * 40) * (1 - morning * 0.6);
    const c = this.s.ctx;
    const t = c.currentTime;
    const way = Math.random() < 0.5 ? 1 : -1;
    const p = c.createStereoPanner?.();
    if (!p) return;
    p.pan.setValueAtTime(-0.85 * way, t);
    p.pan.linearRampToValueAtTime(0.85 * way, t + 4.4);
    p.connect(this.s.out);
    const g = 0.05 + open * 0.06;
    this.s.hiss({ t, f: 520, to: 380, q: 0.5, pink: true, a: 2.1, d: 2.3, g, out: p });
    this.s.hiss({ t, f: 1500 + open * 1200, q: 0.6, a: 2.1, d: 2.1, g: g * 0.3, out: p });
    this.s.tone({ t, f: 74, to: 62, glide: 4, type: 'sawtooth', a: 2, d: 2.2, g: g * 0.5, lp: 170, out: p, also: [p] });
  }

  private birds(dt: number, k: number): void {
    this.bird -= dt;
    if (this.bird > 0) return;
    this.bird = (0.5 + Math.random() * 2.6) / k;
    const s = this.s;
    const pan = Math.random() * 1.6 - 0.8;
    const g = (0.012 + Math.random() * 0.018) * Math.min(1, k + 0.2);
    const t = s.now + 0.02;
    const r = Math.random();
    if (r < 0.45) {
      // A robin, running through all of it at once.
      let at = 0;
      let f = 3300 + Math.random() * 1400;
      for (let i = 0, n = 4 + Math.floor(Math.random() * 6); i < n; i++) {
        const len = 0.035 + Math.random() * 0.07;
        s.tone({ t: t + at, f, to: f * (0.75 + Math.random() * 0.6), glide: len, a: 0.008, d: len, g: g * (0.6 + Math.random() * 0.5), pan, far: 0.35 });
        at += len + 0.012 + Math.random() * 0.05;
        f = Math.max(2600, Math.min(5600, f * (0.8 + Math.random() * 0.45)));
      }
    } else if (r < 0.75) {
      // A blackbird, taking its time.
      const base = 1750 + Math.random() * 500;
      let at = 0;
      for (let i = 0, n = 3 + Math.floor(Math.random() * 3); i < n; i++) {
        const f = up(base, [0, 2, 4, 7, 9][Math.floor(Math.random() * 5)]);
        const len = 0.11 + Math.random() * 0.16;
        s.tone({ t: t + at, f, to: up(f, Math.random() * 3 - 1.5), a: 0.02, hold: len * 0.5, d: len * 0.6, g: g * 1.1, pan, vib: [18, 20], far: 0.45 });
        at += len + 0.05;
      }
      s.tone({ t: t + at + 0.03, f: 5200, to: 4300, glide: 0.1, a: 0.01, d: 0.12, g: g * 0.4, pan, vib: [42, 190], far: 0.4 });
    } else {
      // Sparrows in the gutter.
      for (let i = 0, n = 2 + Math.floor(Math.random() * 4); i < n; i++) s.tone({ t: t + i * (0.17 + Math.random() * 0.05), f: 3900, to: 3100, glide: 0.04, a: 0.005, d: 0.05, g: g * 0.7, pan, vib: [60, 120], far: 0.25 });
    }
  }
}

/** They all look ordinary coming in. None of them walk like it. */
export function tread(s: Synth, sp: Species, g: number, pan: number): void {
  const k = 0.93 + Math.random() * 0.14;
  switch (sp) {
    case 'person':
      s.hiss({ f: 430 * k, q: 0.9, d: 0.034, g: 0.11 * g, pan });
      s.tone({ f: 96 * k, d: 0.045, g: 0.08 * g, pan });
      break;
    case 'moth':
      s.hiss({ f: 2100 * k, q: 0.7, a: 0.012, d: 0.09, g: 0.11 * g, trem: [44, 0.9], pan });
      break;
    case 'reservoir':
      s.hiss({ f: 1250 * k, to: 520, q: 1.4, d: 0.06, g: 0.12 * g, pan, wet: 0.3 });
      s.tone({ t: s.now + 0.03, f: 330 * k, to: 760 * k, glide: 0.04, d: 0.05, g: 0.045 * g, pan, wet: 0.4 });
      break;
    case 'beetroot':
      // Wellingtons.
      s.tone({ f: 690 * k, to: 1010 * k, glide: 0.05, type: 'triangle', a: 0.008, d: 0.06, g: 0.028 * g, vib: [36, 60], pan });
      s.tone({ f: 128 * k, d: 0.05, g: 0.09 * g, pan });
      break;
    case 'pigeons':
      for (let i = 0; i < 3; i++) s.hiss({ t: s.now + i * 0.021 + Math.random() * 0.01, f: 3300 * k, q: 1.8, d: 0.016, g: 0.18 * g, pan: pan + (i - 1) * 0.12 });
      break;
    case 'frost':
      s.fm({ f: 2350 * k, ratio: 2.76, index: 0.4, d: 0.09, dull: 0.4, g: 0.03 * g, pan, wet: 0.5 });
      s.hiss({ f: 5200, q: 1.8, d: 0.03, g: 0.05 * g, pan });
      break;
    case 'statue':
      s.tone({ f: 128 * k, to: 82 * k, glide: 0.03, d: 0.09, g: 0.2 * g, pan, wet: 0.2 });
      s.hiss({ f: 620 * k, to: 380, q: 1.2, a: 0.01, d: 0.09, g: 0.13 * g, pan });
      break;
    case 'fossil':
      s.tone({ f: 74 * k, to: 41 * k, glide: 0.05, d: 0.2, g: 0.27 * g, pan, wet: 0.15 });
      s.hiss({ f: 240, q: 0.8, d: 0.05, g: 0.12 * g, pan });
      break;
    case 'signal':
      s.hiss({ f: 700 * k, q: 0.8, d: 0.035, g: 0.11 * g, pan });
      s.tone({ f: Math.random() < 0.5 ? 1175 : 1568, type: 'square', d: 0.02, g: 0.016 * g, lp: 3000, pan });
      break;
  }
}

/** Listens for feet. */
export class Feet {
  private readonly seen = new WeakMap<Guest, number>();
  private clerk = -1;
  private slid = 0;

  update(s: Synth, n: Night, where: (x: number, z: number) => number, slip: () => void): void {
    let room = 3;
    for (const g of n.guests) {
      const was = this.seen.get(g);
      this.seen.set(g, g.stepAt);
      if (was === undefined || was === g.stepAt || g.state === 'riding' || room-- <= 0) continue;
      tread(s, g.species, g.z < -0.1 ? 0.3 : g.z < 0.6 ? 0.7 : 1, where(g.x, g.z));
    }
    const c = n.clerk;
    if (this.clerk !== c.stepAt && !c.mopping && this.clerk >= 0 && c.stepAt > 0) tread(s, 'person', c.crate ? 0.72 : 0.5, where(c.x, c.z));
    this.clerk = c.stepAt;
    if (c.slide && !this.slid) slip();
    this.slid = c.slide;
  }
}
