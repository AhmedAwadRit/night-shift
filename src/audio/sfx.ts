// Every one-off noise in the shop, built from scratch each time it is asked for.
import { hz, up, type Synth } from './synth';

export interface Play {
  pan?: number;
  pitch?: number;
  gain?: number;
  /** Which rung of a ladder this is, for things that climb. */
  step?: number;
}

type Make = (s: Synth, t: number, o: Required<Play>) => void;

/** A struck metal bar: the shop's own voice for good news. */
const bar = (s: Synth, t: number, n: number, g: number, pan: number, d = 1.1): void => {
  const f = hz(n);
  s.tone({ t, f, d, g, pan, wet: 0.4 });
  s.tone({ t, f: f * 4, d: d * 0.22, g: g * 0.26, pan, wet: 0.3 });
  s.tone({ t, f: f * 9.8, d: 0.03, g: g * 0.1, pan });
};

const thud = (s: Synth, t: number, f: number, g: number, pan: number, d = 0.14): void => {
  s.tone({ t, f: f * 1.7, to: f, glide: 0.035, d, g, pan, wet: 0.12 });
  s.hiss({ t, f: f * 6, q: 0.8, d: d * 0.35, g: g * 0.5, pan, wet: 0.1 });
};

/** Tins and jars touching. */
const clink = (s: Synth, t: number, f: number, g: number, pan: number): void => {
  s.fm({ t, f, ratio: 2.41, index: 0.7, d: 0.09, dull: 0.4, g, pan, wet: 0.25 });
  s.hiss({ t, f: f * 2, q: 1.5, d: 0.016, g: g * 0.5, pan });
};

/** Air brakes, doors, anything that lets go of its breath. */
const gasp = (s: Synth, t: number, d: number, g: number, pan: number): void => {
  s.hiss({ t, type: 'highpass', f: 2600, to: 1500, a: 0.012, d, g, pan, wet: 0.2 });
  s.hiss({ t, f: 900, q: 0.8, a: 0.01, d: d * 0.6, g: g * 0.6, pan, wet: 0.1 });
};

const LADDER = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28];

export const SFX: Record<string, Make> = {
  // ------------------------------------------------------------- menus
  move: (s, t, o) => s.tone({ t, f: 940 * o.pitch, type: 'triangle', d: 0.03, g: 0.1 * o.gain }),
  tab: (s, t, o) => (s.hiss({ t, f: 2100, q: 1.2, d: 0.03, g: 0.13 * o.gain }), s.tone({ t, f: 520, type: 'triangle', d: 0.05, g: 0.12 * o.gain })),
  open: (s, t, o) => (s.hiss({ t, f: 1300, to: 4200, q: 0.8, a: 0.02, d: 0.1, g: 0.14 * o.gain }), s.hiss({ t: t + 0.075, f: 3000, q: 1.2, d: 0.03, g: 0.1 * o.gain })),
  shut: (s, t, o) => s.hiss({ t, f: 3600, to: 1000, q: 0.8, a: 0.01, d: 0.1, g: 0.12 * o.gain }),
  start: (s, t, o) => {
    thud(s, t, 95, 0.4 * o.gain, 0);
    [57, 64, 69, 71].forEach((n, i) => bar(s, t + 0.05 + i * 0.085, n, 0.2 * o.gain, 0, 1.8));
  },
  no: (s, t, o) => [0, 0.09].forEach((k) => s.tone({ t: t + k, f: 175 * o.pitch, to: 150, type: 'triangle', d: 0.07, g: 0.3 * o.gain, pan: o.pan })),
  print: (s, t, o) => {
    s.tone({ t, f: 205 * (0.97 + Math.random() * 0.06), type: 'sawtooth', hold: 0.022, d: 0.012, g: 0.055 * o.gain, lp: 2600 });
    s.hiss({ t, f: 3300, q: 1, hold: 0.02, d: 0.014, g: 0.065 * o.gain });
  },

  // ------------------------------------------------------------- handling things
  take: (s, t, o) => (s.hiss({ t, f: 1500, to: 2600, q: 1.4, d: 0.04, g: 0.17 * o.gain, pan: o.pan }), s.tone({ t: t + 0.008, f: 430 * o.pitch, to: 640 * o.pitch, glide: 0.05, d: 0.08, g: 0.17 * o.gain, pan: o.pan })),
  putback: (s, t, o) => (s.tone({ t, f: 560 * o.pitch, to: 380 * o.pitch, glide: 0.05, d: 0.08, g: 0.15 * o.gain, pan: o.pan }), s.hiss({ t: t + 0.04, f: 900, q: 1, d: 0.03, g: 0.15 * o.gain, pan: o.pan })),
  crate: (s, t, o) => (thud(s, t, 130, 0.28 * o.gain, o.pan), [0.03, 0.055, 0.085].forEach((k, i) => clink(s, t + k, 1400 + i * 260, 0.055 * o.gain, o.pan))),
  drop: (s, t, o) => (thud(s, t, 88, 0.42 * o.gain, o.pan, 0.2), thud(s, t + 0.075, 120, 0.16 * o.gain, o.pan), [0.02, 0.06, 0.11].forEach((k, i) => clink(s, t + k, 1100 + i * 330, 0.05 * o.gain, o.pan))),
  restock: (s, t, o) => [0, 0.07, 0.135, 0.19].forEach((k, i) => (clink(s, t + k, (900 + i * 130) * o.pitch, 0.1 * o.gain, o.pan), thud(s, t + k, 170, 0.09 * o.gain, o.pan, 0.05))),
  ready: (s, t, o) => [0, 0.16].forEach((k) => bar(s, t + k, 88, 0.12 * o.gain, o.pan, 0.7)),
  salt: (s, t, o) => {
    for (let i = 0; i < 9; i++) s.hiss({ t: t + i * 0.026 + Math.random() * 0.012, type: 'highpass', f: 3800 + Math.random() * 2500, d: 0.03, g: 0.12 * o.gain, pan: o.pan });
    s.hiss({ t: t + 0.22, f: 5200, to: 1700, q: 2, a: 0.03, d: 0.4, g: 0.08 * o.gain, pan: o.pan });
  },

  // ------------------------------------------------------------- money and how it is going
  till: (s, t, o) => {
    s.hiss({ t, f: 1900, q: 1.2, d: 0.035, g: 0.2 * o.gain, pan: -0.25 });
    thud(s, t + 0.045, 150, 0.24 * o.gain, -0.25, 0.1);
    for (const [f, g] of [[2093, 0.15], [2637, 0.1], [4186, 0.05]] as const) s.tone({ t: t + 0.05, f: f * o.pitch, d: 0.42, g: g * o.gain, pan: -0.25, wet: 0.35 });
  },
  perfect: (s, t, o) => bar(s, t + 0.1, 67 + LADDER[Math.min(LADDER.length - 1, o.step)], 0.22 * o.gain, 0.05, 1.2),
  streak: (s, t, o) => [0, 4, 7, 12, 16].forEach((n, i) => bar(s, t + 0.2 + i * 0.06, 72 + n, 0.15 * o.gain, -0.1 + i * 0.06, 1.3)),
  'streak-lost': (s, t, o) => [67, 64, 60].forEach((n, i) => s.tone({ t: t + i * 0.1, f: hz(n), to: hz(n - 1), type: 'triangle', d: 0.2, g: 0.13 * o.gain, lp: 1400 })),
  coin: (s, t, o) => [[1319, 0], [1760, 0.07]].forEach(([f, k]) => s.fm({ t: t + k, f: f * o.pitch, ratio: 1.51, index: 0.3, d: 0.2, dull: 0.3, g: 0.12 * o.gain, pan: o.pan, wet: 0.3 })),
  refuse: (s, t, o) => [[63, 0], [58, 0.12]].forEach(([n, k]) => (s.tone({ t: t + k, f: hz(n), type: 'square', d: 0.13, g: 0.1 * o.gain, lp: 900, pan: o.pan }), thud(s, t + k, 120, 0.14 * o.gain, o.pan, 0.07))),
  harm: (s, t, o) => {
    thud(s, t, 62, 0.5 * o.gain, o.pan, 0.3);
    for (const n of [41, 47, 54]) s.fm({ t, f: hz(n), ratio: 1.414, index: 2.4, d: 0.6, dull: 0.6, g: 0.13 * o.gain, pan: o.pan, far: 0.3 });
  },
  learned: (s, t, o) => {
    // A pencil, then the penny dropping.
    [0, 0.07, 0.125, 0.2].forEach((k, i) => s.hiss({ t: t + k, f: 2700 + (i % 2) * 900, q: 2.2, a: 0.01, d: 0.05, g: 0.09 * o.gain }));
    [76, 83].forEach((n, i) => bar(s, t + 0.3 + i * 0.09, n, 0.14 * o.gain, 0.1, 1.2));
  },
  trust: (s, t, o) => [[60, 0], [64, 0.02], [67, 0.04], [71, 0.06], [65, 0.42], [69, 0.44], [72, 0.46], [76, 0.48]].forEach(([n, k]) => bar(s, t + 0.35 + k, n, 0.1 * o.gain, 0, 1.6)),
  keepsake: (s, t, o) => {
    [53, 60, 64, 67, 69, 72, 76, 79, 84].forEach((n, i) => bar(s, t + i * 0.11, n, 0.14 * o.gain, -0.3 + i * 0.07, 2.4));
    for (const n of [53, 57, 60, 64]) for (const c of [-6, 6]) s.tone({ t, f: hz(n), cents: c, type: 'sawtooth', a: 0.8, hold: 0.8, d: 1.6, g: 0.026 * o.gain, lp: 700, lpTo: 1400, far: 0.7 });
  },
  help: (s, t, o) => [64, 69, 73].forEach((n, i) => bar(s, t + i * 0.09, n, 0.14 * o.gain, o.pan, 1)),
  strand: (s, t, o) => {
    // The bus, getting further away.
    for (const n of [55, 59]) s.tone({ t: t + 0.1, f: hz(n), to: hz(n - 0.7), type: 'sawtooth', a: 0.05, hold: 0.3, d: 0.5, g: 0.05 * o.gain, lp: 620, pan: 0.7, far: 0.6 });
    [62, 57].forEach((n, i) => s.tone({ t: t + 0.35 + i * 0.24, f: hz(n), type: 'triangle', d: 0.5, g: 0.13 * o.gain, wet: 0.4 }));
  },

  // ------------------------------------------------------------- the building
  chime: (s, t, o) => [[76, 0], [72, 0.24]].forEach(([n, k]) => (s.tone({ t: t + k, f: hz(n), type: 'triangle', d: 0.75, g: 0.15 * o.gain, pan: 0.15, wet: 0.5 }), s.tone({ t: t + k, f: hz(n) * 3, d: 0.3, g: 0.025 * o.gain, pan: 0.15, wet: 0.5 }))),
  'open-up': (s, t, o) => {
    // The shutter, going up a slat at a time.
    for (let i = 0; i < 15; i++) {
      const k = i * 0.045 - i * i * 0.0006;
      s.hiss({ t: t + k, f: 1100 + i * 90, q: 1.6, d: 0.03, g: 0.13 * o.gain, pan: 0.1, wet: 0.2 });
      s.tone({ t: t + k, f: 170 + i * 12, type: 'square', d: 0.02, g: 0.05 * o.gain, lp: 1300, pan: 0.1 });
    }
    thud(s, t + 0.62, 80, 0.4 * o.gain, 0.1, 0.22);
  },
  'tube-on': (s, t, o) => {
    [0, 0.09, 0.15].forEach((k) => s.fm({ t: t + k, f: 2850 * o.pitch, ratio: 1.71, index: 0.5, d: 0.05, g: 0.08 * o.gain, pan: o.pan }));
    s.tone({ t: t + 0.18, f: 100, type: 'sawtooth', a: 0.05, d: 0.5, g: 0.07 * o.gain, hp: 260, lp: 2200, pan: o.pan });
  },
  'tube-off': (s, t, o) => (s.fm({ t, f: 2300 * o.pitch, ratio: 1.71, index: 0.6, d: 0.07, g: 0.1 * o.gain, pan: o.pan, wet: 0.3 }), thud(s, t, 210, 0.12 * o.gain, o.pan, 0.05)),
  'power-off': (s, t, o) => {
    thud(s, t, 74, 0.55 * o.gain, -0.4, 0.25);
    s.hiss({ t: t + 0.02, f: 2400, q: 1, d: 0.05, g: 0.2 * o.gain, pan: -0.4, wet: 0.4 });
    s.tone({ t: t + 0.05, f: 200, to: 32, type: 'sawtooth', glide: 1.1, d: 1.2, g: 0.09 * o.gain, lp: 900, lpTo: 120 });
  },
  'power-on': (s, t, o) => {
    thud(s, t, 90, 0.5 * o.gain, -0.4, 0.2);
    s.tone({ t: t + 0.05, f: 48, to: 200, type: 'sawtooth', glide: 0.45, a: 0.1, hold: 0.3, d: 0.5, g: 0.075 * o.gain, lp: 300, lpTo: 1200 });
    [0.12, 0.2, 0.31, 0.37, 0.5].forEach((k, i) => s.fm({ t: t + k, f: 2500 + i * 150, ratio: 1.71, index: 0.5, d: 0.05, g: 0.06 * o.gain, pan: -0.5 + i * 0.25 }));
  },
  dawn: (s, t, o) => [50, 57, 62, 66, 69, 73].forEach((n, i) => {
    bar(s, t + 0.2 + i * 0.16, n + 12, 0.09 * o.gain, -0.3 + i * 0.12, 2.4);
    s.tone({ t: t + i * 0.1, f: hz(n), type: 'sawtooth', cents: (i % 2) * 8 - 4, a: 1.2, hold: 0.6, d: 1.9, g: 0.022 * o.gain, lp: 520, lpTo: 1500, far: 0.7 });
  }),
  reveal: (s, t, o) => {
    // Everything holds its breath, then the floor answers.
    s.hiss({ t, f: 500, to: 5200, q: 1.1, glide: 0.5, a: 0.48, d: 0.05, g: 0.16 * o.gain, wet: 0.3 });
    s.tone({ t: t + 0.5, f: 72, to: 34, glide: 0.5, d: 1.5, g: 0.5 * o.gain });
    for (const [f, k] of [[523, 0], [741, 0.05], [988, 0.1], [1397, 0.17], [1975, 0.26]] as const)
      s.fm({ t: t + 0.5 + k, f, ratio: 1.997, index: 0.35, a: 0.01, d: 2.6, dull: 0.7, g: 0.085 * o.gain, pan: (k - 0.12) * 4, vib: [0.8, 14], far: 0.8 });
  },

  // ------------------------------------------------------------- buses
  'bus-in': (s, t, o) => {
    const p = 0.55;
    s.tone({ t, f: 92, to: 41, type: 'sawtooth', glide: 3.2, a: 1.3, hold: 1.3, d: 0.9, g: 0.17 * o.gain, lp: 210, lpTo: 330, pan: p, trem: [19, 0.3], wet: 0.1 });
    s.tone({ t, f: 138, to: 61, type: 'square', glide: 3.2, a: 1.5, hold: 1.1, d: 0.8, g: 0.05 * o.gain, lp: 420, pan: p });
    s.hiss({ t, f: 1500, to: 700, q: 0.5, glide: 3.2, a: 1.6, hold: 0.8, d: 0.9, g: 0.085 * o.gain, pan: p, pink: true });
    s.tone({ t: t + 1.9, f: 1480, to: 1220, glide: 1.2, a: 0.5, hold: 0.3, d: 0.35, g: 0.012 * o.gain, pan: p, vib: [9, 22] });
  },
  'bus-stop': (s, t, o) => {
    gasp(s, t, 0.55, 0.2 * o.gain, 0.45);
    thud(s, t + 0.32, 105, 0.25 * o.gain, 0.4);
    s.hiss({ t: t + 0.36, f: 700, to: 1500, q: 1.5, a: 0.06, d: 0.25, g: 0.1 * o.gain, pan: 0.4 });
    bar(s, t + 0.62, 79, 0.08 * o.gain, 0.4, 0.9);
  },
  'bus-shut': (s, t, o) => (s.hiss({ t, f: 1500, to: 700, q: 1.5, a: 0.05, d: 0.25, g: 0.1 * o.gain, pan: 0.4 }), thud(s, t + 0.28, 100, 0.27 * o.gain, 0.4), gasp(s, t + 0.42, 0.3, 0.13 * o.gain, 0.4)),
  'bus-out': (s, t, o) => {
    s.tone({ t, f: 40, to: 112, type: 'sawtooth', glide: 2.7, a: 0.25, hold: 1.1, d: 2, g: 0.19 * o.gain, lp: 230, lpTo: 400, pan: 0.6, trem: [17, 0.35] });
    s.tone({ t, f: 60, to: 168, type: 'square', glide: 2.7, a: 0.3, hold: 0.9, d: 1.8, g: 0.045 * o.gain, lp: 500, pan: 0.65 });
    s.hiss({ t: t + 0.4, f: 600, to: 1900, q: 0.5, glide: 2.5, a: 0.9, hold: 0.4, d: 1.7, g: 0.1 * o.gain, pan: 0.7, pink: true });
  },
  honk: (s, t, o) => [0, 0.2].forEach((k, i) => [56, 60].forEach((n) => s.tone({ t: t + k, f: hz(n), type: 'sawtooth', a: 0.012, hold: i ? 0.26 : 0.09, d: 0.07, g: 0.12 * o.gain, lp: 1500, pan: 0.5, wet: 0.35 }))),
  tick: (s, t, o) => (s.tone({ t, f: up(1050, o.step), type: 'square', d: 0.035, g: 0.1 * o.gain, lp: 3200, pan: 0.05 })),

  // ------------------------------------------------------------- when it goes wrong
  'incident-person': (s, t, o) => [0, 0.16].forEach((k) => s.hiss({ t: t + k, f: 2900, to: 1700, q: 1.8, d: 0.06, g: 0.5 * o.gain, pan: o.pan })),
  'incident-moth': (s, t, o) => {
    s.hiss({ t, f: 850, to: 1800, q: 0.8, a: 0.08, hold: 0.8, d: 0.7, g: 0.42 * o.gain, trem: [27, 0.95], pan: o.pan, wet: 0.2 });
    s.hiss({ t, type: 'highpass', f: 5200, a: 0.1, hold: 0.7, d: 0.6, g: 0.07 * o.gain, trem: [27, 0.9], pan: o.pan });
    [0.12, 0.5, 0.74].forEach((k, i) => clink(s, t + k, 2600 - i * 300, 0.13 * o.gain, [-0.4, 0.4, 0][i]));
  },
  'incident-reservoir': (s, t, o) => {
    thud(s, t, 58, 0.46 * o.gain, o.pan, 0.4);
    s.hiss({ t, f: 2600, to: 320, q: 0.6, glide: 0.9, a: 0.02, hold: 0.1, d: 1.1, g: 0.5 * o.gain, pan: o.pan, wet: 0.4 });
    for (let i = 0; i < 12; i++) {
      const f = 420 + Math.random() * 900;
      s.tone({ t: t + 0.35 + i * 0.09 + Math.random() * 0.06, f, to: f * 1.9, glide: 0.05, d: 0.07, g: 0.11 * o.gain, pan: Math.random() - 0.5, wet: 0.4 });
    }
  },
  'incident-beetroot': (s, t, o) => {
    // A proper wail.
    [0, 0.52, 1.0].forEach((k, i) => {
      const f = 560 - i * 40;
      for (const [m, q] of [[1, 0.2], [2, 0.12]] as const) s.tone({ t: t + k, f: f * 1.25 * m, to: f * 0.7 * m, type: 'sawtooth', glide: 0.45, a: 0.05, hold: 0.24, d: 0.16, g: q * o.gain, lp: 2600, lpTo: 1100, q: 3, vib: [8, 55], pan: o.pan, wet: 0.3 });
    });
    for (let i = 0; i < 8; i++) s.tone({ t: t + 0.2 + i * 0.13, f: 500 + Math.random() * 500, to: 1300, glide: 0.04, d: 0.05, g: 0.08 * o.gain, pan: o.pan, wet: 0.3 });
  },
  'incident-pigeons': (s, t, o) => {
    for (let i = 0; i < 16; i++) s.hiss({ t: t + i * 0.055 + Math.random() * 0.03, f: 700 + Math.random() * 700, q: 0.9, a: 0.008, d: 0.055, g: 0.36 * o.gain * (1 - i / 22), pan: Math.max(-1, Math.min(1, o.pan + (Math.random() - 0.5) * 1.2)), wet: 0.15 });
    [0.1, 0.45, 0.85].forEach((k, i) => s.tone({ t: t + k, f: 330 + i * 40, to: 420 + i * 30, a: 0.03, hold: 0.09, d: 0.12, g: 0.17 * o.gain, trem: [26, 0.85], pan: o.pan }));
  },
  'incident-frost': (s, t, o) => {
    for (let i = 0; i < 15; i++) s.hiss({ t: t + i * i * 0.006, f: 2600 + Math.random() * 3800, q: 5, d: 0.022, g: 0.34 * o.gain, pan: Math.random() - 0.5, wet: 0.4 });
    for (const f of [1568, 2217, 2960, 3729]) s.fm({ t: t + 0.05, f, ratio: 2.76, index: 0.3, a: 0.25, d: 1.8, g: 0.05 * o.gain, pan: Math.random() - 0.5, far: 0.6 });
    s.hiss({ t, f: 340, to: 900, q: 0.8, a: 0.3, d: 0.9, g: 0.2 * o.gain, pan: o.pan });
  },
  'incident-statue': (s, t, o) => {
    s.hiss({ t, f: 230, to: 160, q: 1.2, a: 0.08, hold: 0.8, d: 0.4, g: 0.85 * o.gain, trem: [23, 0.9], pan: o.pan, wet: 0.3 });
    s.hiss({ t, f: 1300, q: 0.8, a: 0.1, hold: 0.7, d: 0.3, g: 0.1 * o.gain, trem: [23, 0.95], pan: o.pan });
    thud(s, t + 1.0, 52, 0.56 * o.gain, o.pan, 0.45);
    for (let i = 0; i < 6; i++) clink(s, t + 1.05 + i * 0.06, 700 + Math.random() * 900, 0.06 * o.gain, o.pan);
  },
  'incident-fossil': (s, t, o) => {
    for (const [m, g] of [[1, 0.3], [1.5, 0.16], [2.02, 0.12]] as const) s.tone({ t, f: 92 * m, to: 58 * m, type: 'sawtooth', glide: 1.1, a: 0.16, hold: 0.5, d: 0.7, g: g * o.gain, lp: 420, lpTo: 260, q: 4, trem: [22, 0.55], pan: o.pan, wet: 0.3 });
    [0.9, 1.25].forEach((k) => thud(s, t + k, 44, 0.62 * o.gain, o.pan, 0.42));
    [1.0, 1.08, 1.33, 1.4].forEach((k, i) => clink(s, t + k, 1200 + i * 300, 0.09 * o.gain, (i % 2) - 0.5));
  },
  'incident-signal': (s, t, o) => {
    for (let i = 0; i < 7; i++) s.hiss({ t: t + i * 0.13, f: 1500 + Math.random() * 4500, q: 0.7, hold: 0.07, d: 0.04, g: 0.2 * o.gain, pan: o.pan, wet: 0.2 });
    [0, 0.13, 0.26, 0.52, 0.65].forEach((k, i) => s.tone({ t: t + k, f: [740, 1175, 587, 1568, 880][i], type: 'square', hold: 0.06, d: 0.02, g: 0.07 * o.gain, lp: 3000, pan: o.pan }));
    s.tone({ t: t + 0.8, f: 2900, to: 240, glide: 0.7, type: 'sawtooth', d: 0.7, g: 0.06 * o.gain, lp: 4200, pan: o.pan, vib: [30, 80] });
  },

  // ------------------------------------------------------------- between nights
  buy: (s, t, o) => (SFX.till(s, t, o), thud(s, t + 0.2, 110, 0.34 * o.gain, -0.2, 0.16)),
  sell: (s, t, o) => (s.hiss({ t, f: 1200, to: 500, q: 0.9, d: 0.14, g: 0.16 * o.gain }), [0.09, 0.16, 0.23].forEach((k, i) => SFX.coin(s, t + k, { ...o, pitch: 1 - i * 0.12, gain: o.gain * 0.7 }))),
  lift: (s, t, o) => (s.hiss({ t, f: 420, to: 950, q: 1.6, a: 0.02, d: 0.09, g: 0.2 * o.gain }), s.tone({ t, f: 240, to: 330, glide: 0.08, type: 'triangle', d: 0.11, g: 0.15 * o.gain })),
  place: (s, t, o) => (thud(s, t, 92, 0.46 * o.gain, 0, 0.19), [0.03, 0.07].forEach((k, i) => clink(s, t + k, 1300 + i * 420, 0.05 * o.gain, 0))),
  nudge: (s, t, o) => (s.hiss({ t, f: 620, q: 1.2, d: 0.045, g: 0.34 * o.gain }), s.tone({ t, f: 190, d: 0.03, g: 0.09 * o.gain })),
  turn: (s, t, o) => [0, 0.045, 0.09].forEach((k, i) => s.hiss({ t: t + k, f: 900 + i * 260, q: 1.6, d: 0.03, g: 0.4 * o.gain })),
  paint: (s, t, o) => [0, 0.11].forEach((k, i) => s.hiss({ t: t + k, f: 1500 + i * 500, to: 3000 + i * 500, q: 0.9, a: 0.03, d: 0.09, g: 0.16 * o.gain, pan: i ? 0.15 : -0.15 })),

  // ------------------------------------------------------------- feet and floor
  step: (s, t, o) => (s.hiss({ t, f: 420 * o.pitch, q: 0.9, d: 0.032, g: 0.13 * o.gain, pan: o.pan }), s.tone({ t, f: 98 * o.pitch, d: 0.04, g: 0.1 * o.gain, pan: o.pan })),
  splat: (s, t, o) => (s.hiss({ t, f: 1300 * o.pitch, to: 600, q: 1.3, d: 0.05, g: 0.12 * o.gain, pan: o.pan, wet: 0.2 }), s.tone({ t, f: 300 * o.pitch, to: 520, glide: 0.03, d: 0.035, g: 0.05 * o.gain, pan: o.pan })),
  squeak: (s, t, o) => s.tone({ t, f: 860 * o.pitch, to: 1250 * o.pitch, glide: 0.08, type: 'triangle', a: 0.012, d: 0.09, g: 0.045 * o.gain, pan: o.pan, vib: [38, 60], wet: 0.3 }),
  slip: (s, t, o) => s.tone({ t, f: 640, to: 1900, glide: 0.22, type: 'triangle', a: 0.02, d: 0.24, g: 0.12 * o.gain, pan: o.pan, wet: 0.3 }),
};
