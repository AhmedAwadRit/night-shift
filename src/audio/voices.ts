// Nobody says real words. Each line is read off its own vowels and spoken in
// whatever each of them has for a mouth.
import type { Species } from '../sim/data/species';
import { up, type Synth } from './synth';

export type Mood = 'plain' | 'happy' | 'upset';

/** The first two resonances of a mouth making each vowel. */
const MOUTH: Record<string, [number, number]> = { a: [760, 1180], e: [520, 1780], i: [320, 2250], o: [500, 880], u: [340, 780], y: [330, 2050] };

interface Throat {
  /** Middle of the voice, and how far apart two of the same kind can be, in semitones. */
  f: number;
  range: number;
  /** Seconds a syllable takes. */
  pace: number;
  /** Mouth size. Smaller mouth, higher number. */
  size: number;
  level: number;
  max: number;
}

const THROAT: Record<Species, Throat> = {
  person: { f: 150, range: 9, pace: 0.105, size: 1, level: 0.27, max: 11 },
  moth: { f: 392, range: 4, pace: 0.09, size: 1.3, level: 0.18, max: 11 },
  reservoir: { f: 300, range: 5, pace: 0.105, size: 0.9, level: 0.66, max: 10 },
  beetroot: { f: 440, range: 4, pace: 0.085, size: 1.55, level: 0.1, max: 13 },
  pigeons: { f: 310, range: 3, pace: 0.15, size: 0.9, level: 0.52, max: 7 },
  frost: { f: 990, range: 4, pace: 0.13, size: 1.6, level: 0.3, max: 8 },
  statue: { f: 82, range: 2, pace: 0.19, size: 0.72, level: 0.42, max: 6 },
  fossil: { f: 62, range: 2, pace: 0.21, size: 0.62, level: 0.46, max: 6 },
  signal: { f: 233, range: 0, pace: 0.095, size: 1.1, level: 0.12, max: 11 },
};

export interface Say {
  pan?: number;
  mood?: Mood;
  delay?: number;
  seed?: number;
}

const rand = (seed: number, i: number): number => {
  const v = Math.sin(seed * 12.9898 + i * 78.233) * 43758.5453;
  return v - Math.floor(v);
};

/** One syllable: a buzz through two resonances. */
function vowel(s: Synth, out: AudioNode, t: number, f: number, to: number, len: number, v: string, k: Throat, g: number, pan: number, type: OscillatorType, extra: { trem?: [number, number]; vib?: [number, number] } = {}): void {
  const c = s.ctx;
  const [a, b] = MOUTH[v] ?? MOUTH.a;
  const mix = c.createGain();
  const also: AudioNode[] = [mix];
  const f1 = c.createBiquadFilter();
  const f2 = c.createBiquadFilter();
  for (const [n, hz, q, lvl] of [[f1, a, 3.6, 1], [f2, b, 6, 0.5]] as const) {
    n.type = 'bandpass';
    n.frequency.value = hz * k.size;
    n.Q.value = q;
    const w = c.createGain();
    w.gain.value = lvl;
    mix.connect(n);
    n.connect(w);
    w.connect(out);
    also.push(n, w);
  }
  // A little straight through, so it has a chest as well as a mouth.
  const body = c.createBiquadFilter();
  body.type = 'lowpass';
  body.frequency.value = f * 2.2;
  const bw = c.createGain();
  bw.gain.value = 0.16;
  mix.connect(body);
  body.connect(bw);
  bw.connect(out);
  also.push(body, bw);
  s.tone({ t, f, to, type, a: 0.014, hold: len * 0.42, d: len * 0.5, g: g * 2.3, pan, out: mix, also, ...extra });
}

export function speak(s: Synth, out: AudioNode, sp: Species, text: string, o: Say = {}): void {
  const k = THROAT[sp];
  const mood = o.mood ?? 'plain';
  const seed = o.seed ?? 1;
  const pan = o.pan ?? 0;
  let t = s.now + 0.02 + (o.delay ?? 0);
  // Syllables are runs of vowels; what comes before each decides how it starts.
  const syl = [...text.toLowerCase().matchAll(/([^aeiouy]*)([aeiouy]+)/g)].slice(0, k.max).map((m) => ({ start: m[1].replace(/[^a-z .,?!]/g, ''), v: m[2][0] }));
  if (!syl.length) syl.push({ start: '', v: 'u' });
  const asks = text.includes('?');
  const base = up(k.f, (rand(seed, 3) - 0.5) * k.range + (mood === 'happy' ? 2.5 : mood === 'upset' ? 1.5 : 0));
  const pace = k.pace * (mood === 'happy' ? 0.88 : mood === 'upset' ? 0.8 : 1);
  const lvl = k.level * (mood === 'upset' ? 1.3 : 1);
  syl.forEach((y, i) => {
    const at = i / Math.max(1, syl.length - 1);
    // Statements drift down. Questions turn up at the end. Upset goes everywhere.
    const line = asks ? (at > 0.7 ? (at - 0.7) * 16 : -at * 1.5) : 1.5 - at * 4;
    const jump = (rand(seed + text.length, i) - 0.5) * (mood === 'upset' ? 9 : mood === 'happy' ? 6 : 3.4);
    const f = up(base, line + jump);
    const len = pace * (0.82 + rand(seed, i + 40) * 0.4) * (i === syl.length - 1 ? 1.5 : 1);
    if (/[.,?!]/.test(y.start)) t += pace * 1.1;
    else if (y.start.includes(' ')) t += pace * 0.16;
    if (/[szfhc]/.test(y.start) && sp !== 'statue' && sp !== 'fossil') s.hiss({ t: t - 0.012, f: 4200 * Math.min(1.3, k.size), q: 1.4, d: 0.035, g: lvl * 0.1, pan, out });
    else if (/[ptkbdgq]/.test(y.start)) s.hiss({ t, f: 1300 * k.size, q: 1.2, d: 0.014, g: lvl * 0.16, pan, out });
    switch (sp) {
      case 'person':
        vowel(s, out, t, f, up(f, -1.2), len, y.v, k, lvl, pan, 'sawtooth');
        break;
      case 'moth':
        // Spoken through wings.
        vowel(s, out, t, f, up(f, 1.5), len, y.v, k, lvl, pan, 'triangle', { trem: [31, 0.9] });
        s.hiss({ t, f: 5200, q: 0.8, a: 0.01, hold: len * 0.4, d: len * 0.4, g: lvl * 0.055, trem: [31, 0.95], pan, out });
        break;
      case 'reservoir':
        for (let b = 0; b < 2; b++) s.tone({ t: t + b * len * 0.45, f: f * (0.8 + b * 0.25), to: f * (1.9 + rand(seed, i + b) * 0.9), glide: len * 0.5, a: 0.006, d: len * 0.55, g: lvl * (b ? 0.34 : 0.5), pan, out });
        s.hiss({ t, f: 700, to: 1600, q: 3, d: len * 0.7, g: lvl * 0.1, pan, out });
        break;
      case 'beetroot':
        vowel(s, out, t, f, up(f, mood === 'upset' ? -4 : 2.2), len, y.v, k, lvl, pan, 'square', { vib: [11, mood === 'upset' ? 70 : 28] });
        break;
      case 'pigeons':
        // Four of them, more or less agreeing.
        for (let b = 0; b < 3; b++) s.tone({ t: t + b * 0.017 + rand(seed + b, i) * 0.02, f: up(f, [0, 2.4, -2.1][b]), to: up(f, [2, 4, 0.5][b]), glide: len * 0.5, a: 0.03, hold: len * 0.35, d: len * 0.4, g: lvl * [0.34, 0.24, 0.24][b], trem: [25 + b * 2, 0.8], pan: pan + (b - 1) * 0.16, out });
        break;
      case 'frost':
        s.fm({ t, f, ratio: 2.76, index: 0.5, a: 0.02, d: len * 2.2, dull: 0.4, g: lvl * 0.5, pan, out });
        s.tone({ t: t + 0.02, f: up(f, 7), a: 0.03, d: len * 1.8, g: lvl * 0.16, pan, out });
        break;
      case 'statue':
        vowel(s, out, t, f, up(f, -1.5), len, y.v === 'i' || y.v === 'e' ? 'o' : y.v, k, lvl, pan, 'sawtooth');
        s.hiss({ t, f: 360, to: 240, q: 0.9, a: 0.02, hold: len * 0.4, d: len * 0.5, g: lvl * 0.16, trem: [43, 0.9], pan, out });
        break;
      case 'fossil':
        vowel(s, out, t, f, up(f, -2), len, y.v === 'i' ? 'u' : y.v, k, lvl, pan, 'sawtooth', { trem: [21, 0.4] });
        s.tone({ t, f: f * 0.5, a: 0.03, hold: len * 0.4, d: len * 0.6, g: lvl * 0.24, pan, out });
        break;
      case 'signal': {
        // Tuned to whatever is on.
        const n = [0, 3, 5, 7, 10, 12, 15][Math.floor(rand(seed + text.length, i * 3) * 7)];
        vowel(s, out, t, up(k.f, n), up(k.f, n), len * 0.8, y.v, k, lvl, pan, 'square', { trem: [60, 0.6] });
        s.hiss({ t: t + len * 0.7, f: 2400 + rand(seed, i) * 2500, q: 1.1, d: 0.05, g: lvl * 0.17, pan, out });
        break;
      }
    }
    t += len;
  });
  if (sp === 'signal') s.hiss({ t, f: 3200, q: 0.8, d: 0.14, g: lvl * 0.13, pan, out });
}
