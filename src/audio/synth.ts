// The small pieces every sound is made of: a tone, some noise, a struck bar, a
// plucked string. Nothing here knows about the shop.

export const hz = (midi: number): number => 440 * 2 ** ((midi - 69) / 12);
export const up = (f: number, semitones: number): number => f * 2 ** (semitones / 12);

export interface Common {
  /** When, on the audio clock. */
  t?: number;
  /** Attack, how long it is held, and how long it takes to die away. */
  a?: number;
  hold?: number;
  d: number;
  g?: number;
  pan?: number;
  out?: AudioNode;
  /** How much goes to the room, and to the big empty space behind it. */
  wet?: number;
  far?: number;
  /** Nodes to unplug once this has finished. */
  also?: AudioNode[];
}

export interface Tone extends Common {
  f: number;
  /** Strengths of the first few harmonics, for a tone made to order. */
  bars?: readonly number[];
  to?: number;
  glide?: number;
  type?: OscillatorType;
  cents?: number;
  lp?: number;
  lpTo?: number;
  hp?: number;
  q?: number;
  /** Vibrato: rate in Hz, depth in cents. */
  vib?: [number, number];
  /** Tremolo: rate in Hz, depth 0..1. */
  trem?: [number, number];
}

export interface Hiss extends Common {
  type?: BiquadFilterType;
  f: number;
  to?: number;
  glide?: number;
  q?: number;
  pink?: boolean;
  trem?: [number, number];
}

export interface Fm extends Tone {
  ratio: number;
  index: number;
  /** How fast the brightness goes, compared with the note. */
  dull?: number;
}

export class Synth {
  readonly white: AudioBuffer;
  readonly pink: AudioBuffer;
  /** Sounds playing now. Anything over the limit is dropped rather than crackling. */
  live = 0;
  private readonly strings = new Map<string, { buf: AudioBuffer; f: number }>();
  private readonly strips = new Map<AudioNode, Map<string, AudioNode>>();
  private readonly lfos = new Map<number, OscillatorNode>();
  private readonly waves = new Map<string, PeriodicWave>();
  /** Keep one slow wave per speed running for everyone, instead of one per note. */
  band = false;
  room: AudioNode | null = null;
  hall: AudioNode | null = null;

  /** Pass another synth to borrow its noise instead of making more. */
  constructor(readonly ctx: BaseAudioContext, readonly out: AudioNode, from?: Synth) {
    if (from) {
      this.white = from.white;
      this.pink = from.pink;
      return;
    }
    const n = Math.floor(ctx.sampleRate * 2.5);
    this.white = ctx.createBuffer(1, n, ctx.sampleRate);
    this.pink = ctx.createBuffer(1, n, ctx.sampleRate);
    const w = this.white.getChannelData(0);
    const p = this.pink.getChannelData(0);
    let a = 0;
    let b = 0;
    let c = 0;
    for (let i = 0; i < n; i++) {
      const v = Math.random() * 2 - 1;
      w[i] = v;
      a = 0.997 * a + v * 0.029;
      b = 0.963 * b + v * 0.095;
      c = 0.57 * c + v * 0.3;
      p[i] = (a + b + c + v * 0.06) * 0.62;
    }
  }

  get now(): number {
    return this.ctx.currentTime;
  }

  private busy(): boolean {
    return this.live > 90;
  }

  private env(p: AudioParam, t: number, o: Common): number {
    const v = o.g ?? 0.25;
    const a = t + (o.a ?? 0.003);
    const h = a + (o.hold ?? 0);
    p.setValueAtTime(0, t);
    p.linearRampToValueAtTime(v, a);
    if (o.hold) p.setValueAtTime(v, h);
    p.exponentialRampToValueAtTime(Math.max(1e-5, v * 0.0012), h + o.d);
    p.linearRampToValueAtTime(0, h + o.d + 0.012);
    return h + o.d + 0.02;
  }

  /**
   * Where a note comes out: a place left to right, and how much room is on it.
   * Notes that agree share one, since building these is most of the work.
   */
  private strip(o: Common): AudioNode {
    const out = o.out ?? this.out;
    const pan = Math.round(Math.max(-1, Math.min(1, o.pan ?? 0)) * 10) / 10;
    const wet = o.wet && this.room ? o.wet : 0;
    const far = o.far && this.hall ? o.far : 0;
    if (!pan && !wet && !far) return out;
    // Something put together for a single note takes its strip with it when it goes.
    const own = !!o.also;
    let strips = this.strips.get(out);
    if (!strips) {
      strips = new Map();
      if (!own) this.strips.set(out, strips);
    }
    const key = `${pan}/${wet}/${far}`;
    let head = strips.get(key);
    if (head) return head;
    const p = pan ? this.ctx.createStereoPanner() : this.ctx.createGain();
    if (pan) (p as StereoPannerNode).pan.value = pan;
    p.connect(out);
    for (const [k, to] of [[wet, this.room], [far, this.hall]] as const) if (k && to) {
      const g = this.ctx.createGain();
      g.gain.value = k;
      p.connect(g);
      g.connect(to);
      if (own) o.also!.push(g);
    }
    if (own) o.also!.push(p);
    else strips.set(key, p);
    head = p;
    return head;
  }

  private filter(type: BiquadFilterType, f: number, q = 0.7): BiquadFilterNode {
    const b = this.ctx.createBiquadFilter();
    b.type = type;
    b.frequency.value = f;
    b.Q.value = q;
    return b;
  }

  private wobble(p: AudioParam, rate: number, depth: number, t: number, end: number, keep: AudioNode[]): void {
    const g = this.ctx.createGain();
    g.gain.value = depth;
    g.connect(p);
    keep.push(g);
    let l = this.lfos.get(rate);
    if (!l) {
      l = this.ctx.createOscillator();
      l.frequency.value = rate;
      if (this.band) {
        this.lfos.set(rate, l);
        l.start();
      } else {
        l.start(t);
        l.stop(end);
        keep.push(l);
      }
    }
    l.connect(g);
    if (this.band) keep.push({ disconnect: () => l!.disconnect(g) } as unknown as AudioNode);
  }

  private done(s: AudioScheduledSourceNode, keep: AudioNode[]): void {
    this.live++;
    s.onended = () => {
      this.live--;
      s.disconnect();
      for (const k of keep) k.disconnect();
    };
  }

  private wave(bars: readonly number[]): PeriodicWave {
    const k = bars.join();
    let w = this.waves.get(k);
    if (!w) this.waves.set(k, (w = this.ctx.createPeriodicWave(new Float32Array(bars.length + 1), new Float32Array([0, ...bars]), { disableNormalization: true })));
    return w;
  }

  tone(o: Tone): void {
    if (this.busy()) return;
    const c = this.ctx;
    const t = Math.max(o.t ?? 0, c.currentTime);
    const osc = c.createOscillator();
    if (o.bars) osc.setPeriodicWave(this.wave(o.bars));
    else osc.type = o.type ?? 'sine';
    osc.frequency.setValueAtTime(o.f, t);
    if (o.to) osc.frequency.exponentialRampToValueAtTime(Math.max(1, o.to), t + (o.glide ?? o.d + (o.hold ?? 0)));
    if (o.cents) osc.detune.value = o.cents;
    this.voice(osc, o, t);
  }

  /** One wave bending another. Bells, glass, electric pianos, bad radios. */
  fm(o: Fm): void {
    if (this.busy()) return;
    const c = this.ctx;
    const t = Math.max(o.t ?? 0, c.currentTime);
    const car = c.createOscillator();
    const mod = c.createOscillator();
    const depth = c.createGain();
    car.type = o.type ?? 'sine';
    car.frequency.setValueAtTime(o.f, t);
    mod.frequency.setValueAtTime(o.f * o.ratio, t);
    if (o.to) {
      car.frequency.exponentialRampToValueAtTime(o.to, t + (o.glide ?? o.d));
      mod.frequency.exponentialRampToValueAtTime(o.to * o.ratio, t + (o.glide ?? o.d));
    }
    const top = o.f * o.index;
    depth.gain.setValueAtTime(top, t);
    depth.gain.exponentialRampToValueAtTime(Math.max(0.01, top * 0.02), t + (o.a ?? 0) + (o.hold ?? 0) + o.d * (o.dull ?? 0.5));
    mod.connect(depth);
    depth.connect(car.frequency);
    const end = this.voice(car, o, t, [mod, depth]);
    mod.start(t);
    mod.stop(end);
  }

  private voice(osc: OscillatorNode, o: Tone, t: number, keep: AudioNode[] = []): number {
    const g = this.ctx.createGain();
    const end = this.env(g.gain, t, o);
    let last: AudioNode = osc;
    if (o.hp) {
      const f = this.filter('highpass', o.hp);
      last.connect(f);
      keep.push(f);
      last = f;
    }
    if (o.lp) {
      const f = this.filter('lowpass', o.lp, o.q);
      if (o.lpTo) {
        f.frequency.setValueAtTime(o.lp, t);
        f.frequency.exponentialRampToValueAtTime(o.lpTo, end);
      }
      last.connect(f);
      keep.push(f);
      last = f;
    }
    if (o.vib) this.wobble(osc.detune, o.vib[0], o.vib[1], t, end, keep);
    if (o.trem) {
      const m = this.ctx.createGain();
      m.gain.value = 1 - o.trem[1] / 2;
      this.wobble(m.gain, o.trem[0], o.trem[1] / 2, t, end, keep);
      last.connect(m);
      keep.push(m);
      last = m;
    }
    last.connect(g);
    keep.push(g);
    g.connect(this.strip(o));
    if (o.also) keep.push(...o.also);
    osc.start(t);
    osc.stop(end);
    this.done(osc, keep);
    return end;
  }

  hiss(o: Hiss): void {
    if (this.busy()) return;
    const c = this.ctx;
    const t = Math.max(o.t ?? 0, c.currentTime);
    const s = c.createBufferSource();
    s.buffer = o.pink ? this.pink : this.white;
    s.loop = true;
    const f = this.filter(o.type ?? 'bandpass', o.f, o.q ?? 1);
    f.frequency.setValueAtTime(o.f, t);
    if (o.to) f.frequency.exponentialRampToValueAtTime(o.to, t + (o.glide ?? o.d + (o.hold ?? 0) + (o.a ?? 0)));
    const g = c.createGain();
    const end = this.env(g.gain, t, o);
    const keep: AudioNode[] = [f, g];
    s.connect(f);
    let last: AudioNode = f;
    if (o.trem) {
      const m = c.createGain();
      m.gain.value = 1 - o.trem[1] / 2;
      this.wobble(m.gain, o.trem[0], o.trem[1] / 2, t, end, keep);
      last.connect(m);
      keep.push(m);
      last = m;
    }
    last.connect(g);
    g.connect(this.strip(o));
    s.start(t, Math.random() * 2);
    s.stop(end);
    this.done(s, keep);
  }

  /** A nylon string, worked out sample by sample the first time each note is asked for. */
  pluck(n: number, o: Common & { bright?: number }): void {
    if (this.busy()) return;
    const c = this.ctx;
    const t = Math.max(o.t ?? 0, c.currentTime);
    const br = o.bright ?? 0.5;
    const k = `${Math.round(n)}.${br}`;
    let e = this.strings.get(k);
    if (!e) {
      const f = hz(Math.round(n));
      const N = Math.max(2, Math.round(c.sampleRate / f - 0.5));
      const len = Math.floor(c.sampleRate * 1.6);
      const buf = c.createBuffer(1, len, c.sampleRate);
      const y = buf.getChannelData(0);
      let lo = 0;
      for (let i = 0; i < N; i++) {
        lo += (Math.random() * 2 - 1 - lo) * br;
        y[i] = lo;
      }
      // Pluck it a fifth of the way along, which hollows the tone out.
      const back = Math.floor(N / 5);
      for (let i = N - 1; i >= back; i--) y[i] -= y[i - back] * 0.6;
      const loss = 0.9965 - Math.min(0.012, f / 60000);
      for (let i = N; i < len; i++) y[i] = loss * 0.5 * (y[i - N] + y[Math.max(0, i - N - 1)]);
      let top = 0;
      for (let i = 0; i < len; i++) top = Math.max(top, Math.abs(y[i]));
      for (let i = 0; i < len; i++) y[i] /= top || 1;
      e = { buf, f: c.sampleRate / (N + 0.5) };
      this.strings.set(k, e);
    }
    const s = c.createBufferSource();
    s.buffer = e.buf;
    s.playbackRate.value = hz(n) / e.f;
    const g = c.createGain();
    const end = this.env(g.gain, t, o);
    const keep: AudioNode[] = [g];
    s.connect(g);
    g.connect(this.strip(o));
    s.start(t);
    s.stop(end);
    this.done(s, keep);
  }

  /** The sound of a room: noise dying away, duller as it goes. */
  impulse(secs: number, dark: number, pre = 0): AudioBuffer {
    const r = this.ctx.sampleRate;
    const n = Math.floor(r * (secs + pre));
    const b = this.ctx.createBuffer(2, n, r);
    for (let ch = 0; ch < 2; ch++) {
      const y = b.getChannelData(ch);
      let lo = 0;
      for (let i = Math.floor(pre * r); i < n; i++) {
        const q = (i - pre * r) / (secs * r);
        lo += (Math.random() * 2 - 1 - lo) * (1 - dark * (0.4 + 0.6 * q));
        y[i] = lo * (1 - q) ** 2.6;
      }
      // A few early slaps off hard walls.
      for (const [ms, k] of [[7, 0.7], [13, 0.5], [19, 0.42], [31, 0.3]] as const) {
        const i = Math.floor((pre + (ms + ch * 1.7) / 1000) * r);
        if (i < n) y[i] += k * (ch ? 1 : -1);
      }
    }
    return b;
  }
}
