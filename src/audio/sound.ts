// The mixing desk. Decides what plays where, and how loudly.
import type { Settings } from '../core/settings';
import type { Species } from '../sim/data/species';
import type { Night } from '../sim/night';
import { Ambience, Feet, type Air } from './ambience';
import { Band, SHOP, type Setting, type SongId } from './music';
import { SFX, type Play } from './sfx';
import { Synth } from './synth';
import { speak, type Mood } from './voices';

export type { Mood } from './voices';
export type Scene = 'title' | 'night' | 'dawn' | 'day' | 'ending';

/** Things wrong with the radio, for once the tunes are familiar. */
const RECEPTION: Partial<Setting>[] = [
  {},
  { lead: 'organ', comp: 'keys' },
  { speed: 0.86, shift: -2 },
  { lead: 'whistle', drums: 0.7 },
  { lead: 'celesta', comp: 'vibes', speed: 0.93, drums: 0.5 },
];

/** What makes the tape drag, how badly and for how long. */
const DRAG: Record<string, [number, number]> = { harm: [0.8, 1.6], 'streak-lost': [0.4, 0.7], strand: [0.5, 1.2] };
/** Moments the radio should keep quiet for. */
const HOLD: Record<string, number> = { reveal: 4, keepsake: 3.2, dawn: 2 };

interface Desk {
  ctx: AudioContext;
  master: GainNode;
  music: GainNode;
  /** Pulls the radio down for a moment without losing the slider. */
  hold: GainNode;
  sfx: GainNode;
  voices: GainNode;
  ambience: GainNode;
  /** Everything in the shop goes through here, so a sheet can muffle it. */
  shop: BiquadFilterNode;
  shopGain: GainNode;
  sends: { bus: 'music' | 'sfx' | 'voices' | 'ambience'; g: GainNode }[];
  fx: Synth;
  say: Synth;
  air: Ambience;
  feet: Feet;
  band: Band;
}

export class Sound {
  private d: Desk | null = null;
  private now: Scene = 'title';
  private night = 1;
  private jukebox = false;
  private power = true;
  private last = 99;
  private quiet = false;
  /** Where in the picture a spot on the floor is, -1 left to 1 right. */
  where: (x: number, z: number) => number = () => 0;

  constructor(readonly settings: Settings) {
    if (typeof window === 'undefined') return;
    // A finger only counts as permission when it is lifted.
    for (const e of ['pointerup', 'touchend', 'click']) addEventListener(e, () => this.d && this.wake(), true);
  }

  /** Browsers stay silent until somebody presses something. */
  unlock(): void {
    if (this.d) {
      this.wake();
      return;
    }
    if (typeof AudioContext === 'undefined') return;
    try {
      this.d = this.build(new AudioContext({ latencyHint: 'interactive' }));
    } catch {
      return;
    }
    this.apply();
    this.set();
    this.wake();
  }

  private wake(): void {
    const c = this.d!.ctx;
    if (c.state !== 'running' && !document.hidden) void c.resume().catch(() => {});
  }

  private build(ctx: AudioContext): Desk {
    const gain = (v = 1) => {
      const g = ctx.createGain();
      g.gain.value = v;
      return g;
    };
    const master = gain(0);
    const limit = ctx.createDynamicsCompressor();
    limit.threshold.value = -9;
    limit.knee.value = 6;
    limit.ratio.value = 14;
    limit.attack.value = 0.002;
    limit.release.value = 0.14;
    master.connect(limit);
    limit.connect(ctx.destination);

    const shop = ctx.createBiquadFilter();
    shop.type = 'lowpass';
    shop.frequency.value = 20000;
    shop.Q.value = 0.3;
    const shopGain = gain();
    shop.connect(shopGain);
    shopGain.connect(master);

    const music = gain();
    const hold = gain();
    const sfx = gain();
    const voices = gain();
    const ambience = gain();
    music.connect(hold);
    hold.connect(shop);
    ambience.connect(shop);
    voices.connect(shop);
    sfx.connect(master);

    const fx = new Synth(ctx, sfx);
    const say = new Synth(ctx, voices, fx);
    const amb = new Synth(ctx, ambience, fx);
    const mus = new Synth(ctx, music, fx);
    // Two rooms: hard tiles nearby, and somewhere much bigger behind them.
    const space = (secs: number, dark: number, pre: number, level: number) => {
      const c = ctx.createConvolver();
      c.buffer = fx.impulse(secs, dark, pre);
      const g = gain(level);
      c.connect(g);
      g.connect(shop);
      return c;
    };
    const room = space(0.55, 0.5, 0.004, 0.55);
    const hall = space(2.8, 0.82, 0.02, 0.7);
    const sends: Desk['sends'] = [];
    for (const [bus, s] of [['sfx', fx], ['voices', say], ['ambience', amb], ['music', mus]] as const) {
      const a = gain();
      const b = gain();
      a.connect(room);
      b.connect(hall);
      s.room = a;
      s.hall = b;
      sends.push({ bus, g: a }, { bus, g: b });
    }
    return { ctx, master, music, hold, sfx, voices, ambience, shop, shopGain, sends, fx, say, air: new Ambience(amb, ambience, sfx), feet: new Feet(), band: new Band(mus, music) };
  }

  /** Read the sliders again. */
  apply(): void {
    const d = this.d;
    if (!d) return;
    const s = this.settings;
    const t = d.ctx.currentTime;
    const to = (p: AudioParam, v: number) => p.setTargetAtTime(v * v, t, 0.03);
    to(d.master.gain, s.master);
    to(d.music.gain, s.music);
    to(d.sfx.gain, s.sfx);
    to(d.voices.gain, s.voices);
    to(d.ambience.gain, s.ambience);
    for (const x of d.sends) to(x.g.gain, s[x.bus]);
  }

  /** Something is open on top of the shop. */
  duck(on: boolean): void {
    const d = this.d;
    if (!d) return;
    const t = d.ctx.currentTime;
    d.shop.frequency.setTargetAtTime(on ? 620 : 20000, t, on ? 0.06 : 0.12);
    d.shopGain.gain.setTargetAtTime(on ? 0.6 : 1, t, 0.08);
  }

  /** The tab has been put away. */
  hush(on: boolean): void {
    const c = this.d?.ctx;
    if (!c) return;
    if (on) void c.suspend().catch(() => {});
    else void c.resume().catch(() => {});
  }

  scene(name: Scene, night = this.night, jukebox = this.jukebox): void {
    if (this.now === name && this.night === night && name !== 'title') return;
    this.now = name;
    this.night = night;
    this.jukebox = jukebox;
    this.set();
  }

  private set(): void {
    const d = this.d;
    if (!d) return;
    this.power = true;
    this.quiet = false;
    this.last = 99;
    d.band.hurry = d.band.warm = 0;
    this.duck(false);
    switch (this.now) {
      case 'title':
        d.band.play({ songs: ['bayFour'], groove: 'still', lead: 'celesta', comp: 'vibes', drums: 0, pad: 1, tinny: 0.2, level: 0.85, speed: 0.6, form: 'AB' });
        break;
      case 'night': {
        const at = (this.night - 1) % SHOP.length;
        const songs: SongId[] = this.jukebox ? ['reservoir', 'coldStores', 'lampWorks'] : [...SHOP.slice(at), ...SHOP.slice(0, at)];
        const odd = this.night > SHOP.length ? RECEPTION[(this.night * 3) % RECEPTION.length] : {};
        d.band.play({ songs, tinny: this.jukebox ? 0.35 : 0.92, level: this.jukebox ? 0.72 : 0.62, ...odd });
        break;
      }
      case 'dawn':
        d.band.play({ songs: ['allotments'], groove: 'still', lead: 'nylon', comp: 'nylon', drums: 0, pad: 0.7, tinny: 0.1, level: 0.75, speed: 0.68 });
        break;
      case 'day':
        d.band.play({ songs: ['allotments', 'lampWorks', 'twentyTwo'], tinny: 0.45, level: 0.5, drums: 0.8, speed: 0.95 }, this.night % 3);
        break;
      case 'ending':
        d.band.play({ songs: ['bayFour'], groove: 'slow', lead: 'vibes', comp: 'keys', drums: 0.45, pad: 1.1, tinny: 0, level: 0.95, speed: 0.6 });
        break;
    }
  }

  sfx(name: string, o: Play = {}): void {
    const d = this.d;
    if (!d || d.ctx.state !== 'running') return;
    const make = SFX[name];
    if (!make) {
      if (import.meta.env?.DEV) console.warn('no sound called', name);
      return;
    }
    make(d.fx, d.ctx.currentTime, { pan: o.pan ?? 0, pitch: o.pitch ?? 1, gain: o.gain ?? 1, step: o.step ?? 0 });
    const drag = DRAG[name] ?? (name.startsWith('incident-') ? [1, 2.4] : null);
    if (drag) d.band.drag(drag[0], drag[1]);
    if (HOLD[name]) this.dip(0.12, HOLD[name]);
  }

  private dip(to: number, secs: number): void {
    const d = this.d!;
    const g = d.hold.gain;
    const t = d.ctx.currentTime;
    g.cancelScheduledValues(t);
    g.setTargetAtTime(to, t, 0.12);
    g.setTargetAtTime(1, t + secs, 0.7);
  }

  voice(sp: Species, text: string, pan = 0, mood: Mood = 'plain', delay = 0, seed = 1): void {
    const d = this.d;
    if (!d || !text || d.ctx.state !== 'running') return;
    speak(d.say, d.voices, sp, text, { pan, mood, delay, seed });
  }

  update(dt: number, n: Night | null, air: Air): void {
    const d = this.d;
    if (!d || d.ctx.state !== 'running') return;
    d.band.update();
    d.air.update(dt, n, air, this.now);
    if (!n) return;
    d.feet.update(d.fx, n, this.where, () => this.sfx('slip'));

    const on = n.power > 0.5;
    if (on !== this.power) {
      this.power = on;
      d.band.power(on);
    }
    // The last bus comes in without the radio.
    if (n.phase === 'last' && !this.quiet) {
      this.quiet = true;
      d.band.play(null);
    }
    // The band can see the bus as well as anyone.
    const b = n.bus;
    const waiting = b.phase === 'open' && n.guests.some((g) => g.bus === b.i && (g.state === 'waiting' || g.state === 'browsing' || g.state === 'entering'));
    d.band.hurry += ((waiting ? Math.max(0, 1 - b.left / 9) : 0) - d.band.hurry) * Math.min(1, dt * 4);
    d.band.warm += (Math.min(1, Math.max(0, n.streak - 2) / 8) - d.band.warm) * Math.min(1, dt * 1.5);
    const left = Math.ceil(b.left);
    if (waiting && left < this.last && left <= 5 && left > 0) this.sfx('tick', { step: (5 - left) * 1.5 });
    this.last = waiting ? left : 99;
  }
}
