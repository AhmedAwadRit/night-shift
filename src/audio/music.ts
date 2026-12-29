// The radio on the shelf behind the till. Six short tunes, written out bar by
// bar and played by a small bored band through one ceiling speaker.
import { hz, up, type Synth } from './synth';

type Player = 'vibes' | 'organ' | 'whistle' | 'reed' | 'celesta' | 'nylon' | 'keys';
type Groove = 'bossa' | 'waltz' | 'slow' | 'shuffle' | 'cha' | 'still';

/** Chords for the bar, then the tune: note and length in eighths, "-3" for a rest. */
type Bar = [string, string];

interface Song {
  bpm: number;
  /** Eighths in a bar. */
  bar: number;
  swing: number;
  groove: Groove;
  lead: Player;
  other: Player;
  comp: Player;
  A: Bar[];
  B: Bar[];
}

export const SONGS = {
  bayFour: {
    bpm: 126, bar: 8, swing: 0.04, groove: 'bossa', lead: 'vibes', other: 'whistle', comp: 'nylon',
    A: [
      ['Dm9', '-1 A4:1 C5:1 E5:2 D5:1 C5:2'], ['G13', 'B4:3 A4:1 E4:4'], ['Cmaj7', '-1 G4:1 B4:1 D5:2 C5:1 B4:2'], ['A7b9', 'A4:3 G4:1 Bb4:2 E4:2'],
      ['Dm9', '-1 A4:1 C5:1 E5:2 F5:1 E5:2'], ['G13', 'D5:3 E5:1 B4:4'], ['Em7', '-1 D5:1 B4:1 G4:2 A4:1 B4:2'], ['A7b9', 'C#5:5 -3'],
    ],
    B: [
      ['Fmaj7', 'A5:3 G5:1 E5:4'], ['Fm6', 'Ab5:3 G5:1 D5:4'], ['Em7', 'G5:3 F#5:1 D5:4'], ['A7b9', 'F5:3 E5:1 C#5:4'],
      ['Dm9', '-1 D5:1 E5:1 F5:2 A5:1 G5:2'], ['G13', 'F5:2 E5:1 D5:2 B4:3'], ['Cmaj7', 'E5:6 -2'], ['A7b9', '-8'],
    ],
  },
  lampWorks: {
    bpm: 138, bar: 6, swing: 0, groove: 'waltz', lead: 'reed', other: 'celesta', comp: 'keys',
    A: [
      ['Fm9', 'C5:4 Ab4:1 C5:1'], ['Bbm7', 'Db5:4 Bb4:2'], ['Eb9', 'Bb4:4 G4:1 Bb4:1'], ['Abmaj7', 'C5:4 Ab4:2'],
      ['Dbmaj7', 'Ab4:4 F4:1 Ab4:1'], ['Gm7b5', 'Bb4:3 Ab4:1 G4:2'], ['C7b9', 'E4:2 G4:2 Db5:2'], ['Fm6', 'C5:4 -2'],
    ],
    B: [
      ['Db6', 'F5:4 Db5:2'], ['Db6', 'Eb5:2 Db5:2 Bb4:2'], ['Abmaj7', 'C5:6'], ['Abmaj7', '-2 Eb5:2 C5:2'],
      ['Bbm7', 'Db5:4 F5:2'], ['Eb9', 'G5:4 F5:2'], ['C7b9', 'E5:4 Db5:2'], ['C7b9', 'C5:4 -2'],
    ],
  },
  reservoir: {
    bpm: 84, bar: 8, swing: 0.17, groove: 'slow', lead: 'whistle', other: 'vibes', comp: 'keys',
    A: [
      ['Ebmaj7', '-2 D5:2 F5:1 G5:3'], ['Dm7', 'F5:2 D5:1 C5:5'], ['Gm9', '-2 Bb4:2 C5:1 D5:3'], ['Gm9', 'G4:6 -2'],
      ['Cm9', '-2 Eb5:2 D5:1 C5:3'], ['Dm7', 'D5:2 F5:1 A5:5'], ['Ebmaj7', 'G5:3 F5:1 D5:4'], ['D7b9', 'F#5:3 D5:5'],
    ],
    B: [
      ['Cm9', 'Eb5:3 D5:1 Bb4:4'], ['F13', 'C5:3 D5:1 A4:4'], ['Bbmaj7', '-2 F5:2 D5:2 C5:2'], ['Ebmaj7', 'D5:4 G4:4'],
      ['Am7b5', '-2 Eb5:2 C5:2 A4:2'], ['D7b9', 'C5:3 Bb4:1 F#4:4'], ['Gm9', 'G4:6 -2'], ['G7b9', '-8'],
    ],
  },
  allotments: {
    bpm: 116, bar: 8, swing: 0.3, groove: 'shuffle', lead: 'reed', other: 'whistle', comp: 'nylon',
    A: [
      ['G6', 'D5:2 B4:1 G4:1 A4:2 B4:2'], ['E7b9', 'G#4:3 B4:1 D5:4'], ['Am7', 'C5:2 A4:1 E4:1 G4:2 A4:2'], ['D13', 'F#4:3 A4:1 C5:4'],
      ['G6', 'B4:1 C5:1 D5:2 G5:2 D5:2'], ['E7b9', 'E5:3 D5:1 B4:4'], ['Am7 D13', 'C5:2 E5:1 C5:1 A4:2 F#4:2'], ['G6', 'G4:5 -3'],
    ],
    B: [
      ['Cmaj7', 'E5:3 G5:1 E5:4'], ['Cm6', 'Eb5:3 G5:1 Eb5:4'], ['Bm7', 'D5:3 F#5:1 D5:4'], ['E7b9', 'B4:1 C5:1 D5:1 G#4:1 B4:4'],
      ['A13', 'C#5:3 E5:1 C#5:2 A4:2'], ['A13', 'G4:2 A4:2 C#5:2 E5:2'], ['Am7', 'D5:3 C5:1 A4:4'], ['D13', '-1 D5:1 C5:1 A4:1 F#4:4'],
    ],
  },
  twentyTwo: {
    bpm: 118, bar: 8, swing: 0, groove: 'cha', lead: 'organ', other: 'vibes', comp: 'keys',
    A: [
      ['Gm7', '-1 D5:1 D5:1 F5:1 D5:2 Bb4:2'], ['C9', 'C5:1 D5:1 E5:2 -4'], ['Gm7', '-1 D5:1 D5:1 F5:1 G5:2 F5:2'], ['C9', 'E5:1 D5:1 C5:2 -4'],
      ['Fmaj7', '-1 A4:1 C5:1 E5:1 G5:2 E5:2'], ['Bbmaj7', 'F5:1 D5:1 Bb4:2 A4:4'], ['Em7b5', '-1 G4:1 Bb4:1 D5:1 E5:2 G5:2'], ['A7b9', 'F5:1 E5:1 C#5:2 A4:4'],
    ],
    B: [
      ['Dm9', 'F5:3 E5:1 D5:1 E5:1 F5:2'], ['Dm9', 'A5:4 F5:4'], ['Gm9', 'Bb5:3 A5:1 G5:1 F5:1 E5:2'], ['Gm9', 'D5:6 -2'],
      ['A7b9', 'C#5:2 E5:2 G5:2 Bb5:2'], ['A7b9', 'A5:3 G5:1 F5:1 E5:1 C#5:2'], ['Dm6', 'D5:5 -3'], ['A7b9', '-8'],
    ],
  },
  coldStores: {
    bpm: 78, bar: 8, swing: 0.08, groove: 'slow', lead: 'celesta', other: 'whistle', comp: 'keys',
    A: [
      ['Em9', 'B5:2 G5:1 F#5:3 E5:2'], ['Cmaj7', 'G5:4 D5:4'], ['Am9', 'C6:2 B5:1 G5:3 E5:2'], ['Bsus', 'F#5:6 -2'],
      ['Em9', 'B5:2 G5:1 F#5:3 E5:2'], ['Gmaj7', 'D5:2 F#5:2 A5:4'], ['F#m7b5', 'C6:2 A5:1 F#5:3 E5:2'], ['B7b9', 'D#5:6 -2'],
    ],
    B: [
      ['Cmaj7', 'E5:2 G5:2 B5:4'], ['D6', 'A5:3 F#5:1 D5:4'], ['Bm7', 'D5:2 F#5:2 A5:4'], ['Em9', 'G5:6 -2'],
      ['Am9', 'C5:2 E5:2 G5:3 B5:1'], ['B7b9', 'A5:2 F#5:2 C5:2 D#5:2'], ['Em9', 'E5:8'], ['Em9', '-8'],
    ],
  },
} satisfies Record<string, Song>;

export type SongId = keyof typeof SONGS;
export const SHOP: SongId[] = ['bayFour', 'lampWorks', 'reservoir', 'allotments', 'twentyTwo', 'coldStores'];

/** How the band is set up tonight. */
export interface Setting {
  songs: SongId[];
  /** Through the ceiling speaker, or right here. */
  tinny: number;
  level: number;
  speed?: number;
  shift?: number;
  groove?: Groove;
  lead?: Player;
  comp?: Player;
  drums?: number;
  pad?: number;
  form?: string;
}

/** The one setting nobody has ever changed on the organ. */
const DRAWBARS = [1, 0.72, 0.5, 0.2, 0.08, 0.16, 0, 0.1];

export const NAMES: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
export const note = (s: string): number => {
  let n = NAMES[s[0]];
  let i = 1;
  if (s[i] === '#') (n++, i++);
  else if (s[i] === 'b') (n--, i++);
  return n + (Number(s.slice(i)) + 1) * 12;
};

const SHAPES: Record<string, number[]> = {
  maj7: [4, 7, 11, 14], '6': [4, 7, 9, 14], m7: [3, 7, 10, 14], m9: [3, 7, 10, 14], m6: [3, 7, 9, 14], '9': [4, 7, 10, 14], '13': [4, 9, 10, 14],
  '7b9': [4, 7, 10, 13], m7b5: [3, 6, 10, 12], sus: [5, 7, 10, 14],
};

interface Chord {
  root: number;
  fifth: number;
  /** Four notes, close together, always in the same octave so they barely move. */
  notes: number[];
}

const chord = (s: string): Chord => {
  const acc = s[1] === '#' ? 1 : s[1] === 'b' ? -1 : 0;
  const root = (NAMES[s[0]] + acc + 12) % 12;
  const q = s.slice(acc ? 2 : 1);
  const shape = SHAPES[q] ?? SHAPES.maj7;
  const notes = shape.map((i) => 54 + ((((root + i - 54) % 12) + 12) % 12)).sort((a, b) => a - b);
  return { root: root + (root >= 4 ? 36 : 48), fifth: q === 'm7b5' ? 6 : 7, notes };
};

interface Score {
  chords: Chord[];
  tune: { at: number; n: number; len: number }[];
}

const read = (b: Bar, bar: number): Score => {
  const tune: Score['tune'] = [];
  let at = 0;
  for (const w of b[1].split(' ')) {
    if (w[0] === '-') {
      at += Number(w.slice(1));
      continue;
    }
    const [n, len] = w.split(':');
    tune.push({ at, n: note(n), len: Number(len) });
    at += Number(len);
  }
  if (at !== bar) console.warn('bar does not add up', b);
  return { chords: b[0].split(' ').map(chord), tune };
};

const scores = new Map<string, Score[]>();
const score = (id: SongId, part: 'A' | 'B'): Score[] => {
  const k = id + part;
  let s = scores.get(k);
  if (!s) scores.set(k, (s = SONGS[id][part].map((b) => read(b as Bar, SONGS[id].bar))));
  return s;
};

export class Band {
  readonly bus: GainNode;
  /** Goes to the speaker and to the open air; `tinny` decides which. */
  private readonly speaker: GainNode;
  private readonly open: GainNode;
  private readonly tape: DelayNode;
  private readonly wow: GainNode;
  private readonly level: GainNode;
  private readonly fade: GainNode;
  private set: Setting | null = null;
  private track = 0;
  private place = 0;
  private bar = 0;
  private step = 0;
  private next = 0;
  private resting = false;
  /** Raised when a bus is about to go. */
  hurry = 0;
  /** Raised while everybody is getting what they need. More of the band joins in. */
  warm = 0;

  constructor(private readonly s: Synth, out: AudioNode) {
    const c = s.ctx;
    s.band = true;
    this.bus = c.createGain();
    this.fade = c.createGain();
    this.fade.gain.value = 0;
    this.level = c.createGain();
    this.tape = c.createDelay(3);
    this.tape.delayTime.value = 0.03;
    this.speaker = c.createGain();
    this.open = c.createGain();
    this.bus.connect(this.fade);
    this.fade.connect(this.tape);

    // Slightly worn tape. Pushed hard when something in the shop goes wrong.
    const lfo = c.createOscillator();
    lfo.frequency.value = 0.63;
    this.wow = c.createGain();
    this.wow.gain.value = 0.00035;
    lfo.connect(this.wow);
    this.wow.connect(this.tape.delayTime);
    lfo.start();

    const hp = c.createBiquadFilter();
    hp.type = 'highpass';
    hp.frequency.value = 190;
    const pk = c.createBiquadFilter();
    pk.type = 'peaking';
    pk.frequency.value = 1500;
    pk.gain.value = 4;
    pk.Q.value = 0.8;
    const lp = c.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 4600;
    this.tape.connect(this.speaker);
    this.speaker.connect(hp);
    hp.connect(pk);
    pk.connect(lp);
    lp.connect(this.level);
    this.tape.connect(this.open);
    this.open.connect(this.level);
    if (s.room) {
      const w = c.createGain();
      w.gain.value = 0.2;
      this.level.connect(w);
      w.connect(s.room);
    }
    this.level.connect(out);
  }

  /** Start a set, letting whatever was on fade first. */
  play(set: Setting | null, from = 0): void {
    const c = this.s.ctx;
    const t = c.currentTime;
    const f = this.fade.gain;
    f.cancelScheduledValues(t);
    f.setTargetAtTime(0, t, this.set ? 0.3 : 0.01);
    this.set = set;
    this.track = from;
    this.place = this.bar = this.step = 0;
    this.resting = false;
    this.next = t + 1.5;
    if (!set) return;
    f.setTargetAtTime(1, t + 1.3, 0.12);
    this.level.gain.setTargetAtTime(set.level, t + 1.2, 0.05);
    this.speaker.gain.setTargetAtTime(set.tinny, t + 1.2, 0.05);
    this.open.gain.setTargetAtTime(1 - set.tinny, t + 1.2, 0.05);
    this.tape.delayTime.cancelScheduledValues(t);
    this.tape.delayTime.setValueAtTime(0.03, t + 1.2);
  }

  /** The tape drags for a moment. */
  drag(k: number, secs: number): void {
    const t = this.s.now;
    this.wow.gain.cancelScheduledValues(t);
    this.wow.gain.setTargetAtTime(0.0055 * k, t, 0.08);
    this.wow.gain.setTargetAtTime(0.00035, t + secs, 0.5);
  }

  /** Power cut: it winds down to nothing. Power back: it winds up again. */
  power(on: boolean): void {
    if (!this.set) return;
    const t = this.s.now;
    const d = this.tape.delayTime;
    const f = this.fade.gain;
    f.cancelScheduledValues(t);
    d.cancelScheduledValues(t);
    if (!on) {
      const n = 32;
      const curve = new Float32Array(n);
      for (let i = 0; i < n; i++) curve[i] = 0.03 + 0.62 * (i / (n - 1)) ** 2;
      d.setValueCurveAtTime(curve, t, 1.25);
      f.setTargetAtTime(0, t + 0.75, 0.16);
    } else {
      d.setTargetAtTime(0.03, t, 0.28);
      f.setTargetAtTime(1, t + 0.1, 0.3);
    }
  }

  update(): void {
    const set = this.set;
    if (!set) return;
    const now = this.s.now;
    // After a long pause, pick up from here instead of catching up all at once.
    if (this.next < now - 0.3) this.next = now + 0.05;
    while (this.next < now + 0.22) this.tick(set);
  }

  private tick(set: Setting): void {
    const id = set.songs[this.track % set.songs.length];
    const song: Song = SONGS[id];
    const eighth = 30 / (song.bpm * (set.speed ?? 1));
    if (this.resting) {
      this.resting = false;
      this.next += 2.4;
      return;
    }
    const form = set.form ?? 'AABA';
    const part = form[this.place] as 'A' | 'B';
    const bars = score(id, part);
    const b = bars[this.bar];
    const swing = this.step % 2 ? song.swing * eighth : 0;
    this.beat(set, song, b, bars[(this.bar + 1) % bars.length], this.next + swing, eighth);
    this.next += eighth;
    if (++this.step < song.bar) return;
    this.step = 0;
    if (++this.bar < bars.length) return;
    this.bar = 0;
    if (++this.place < form.length) return;
    this.place = 0;
    this.track++;
    this.resting = true;
  }

  private beat(set: Setting, song: Song, b: Score, nextBar: Score, t: number, e: number): void {
    const i = this.step;
    const two = this.bar % 2 === 1;
    const sh = set.shift ?? 0;
    const ch = b.chords[Math.min(b.chords.length - 1, Math.floor((i / song.bar) * b.chords.length))];
    const drums = set.drums ?? 1;
    const human = () => (Math.random() - 0.5) * 0.012;
    const vel = (v: number) => v * (0.86 + Math.random() * 0.28);
    const comp = set.comp ?? song.comp;
    const strum = (len: number, v: number) => ch.notes.forEach((n, k) => this.sound(comp, n + sh, t + k * 0.011 + human(), len * e, vel(v), -0.22));
    const bass = (n: number, len: number, v = 1) => this.bass(n + sh, t + human(), len * e, vel(v));

    switch (set.groove ?? song.groove) {
      case 'bossa': {
        const q = i + (two ? 8 : 0);
        if ([0, 3, 6, 10, 13].includes(q)) strum(q === 0 || q === 6 ? 2.4 : 1.4, 0.13);
        if (i === 0) bass(ch.root, 2.8);
        if (i === 3) bass(ch.root + ch.fifth, 0.9, 0.7);
        if (i === 4) bass(ch.root + ch.fifth, 2.6, 0.9);
        if (i === 7) bass(nextBar.chords[0].root, 0.9, 0.7);
        if (drums) {
          this.shaker(t, (i % 2 ? 0.05 : 0.03) * drums);
          this.shaker(t + e / 2, 0.018 * drums);
          if ([0, 3, 6, 10, 13].includes(q)) this.stick(t, 0.1 * drums);
          if (i === 0 || i === 4) this.kick(t, 0.2 * drums);
          if (i === 3 || i === 7) this.kick(t, 0.11 * drums);
        }
        break;
      }
      case 'waltz':
        if (i === 0) bass(two ? ch.root + ch.fifth : ch.root, 1.8);
        if (i === 2 || i === 4) strum(1.3, 0.1);
        if (drums) {
          if (i === 0) this.kick(t, 0.16 * drums);
          if (i === 2 || i === 4) this.brush(t, 0.07 * drums, 0.16);
          if (i === 5) this.brush(t, 0.03 * drums, 0.08);
        }
        break;
      case 'slow':
        if (i === 0) (strum(3.4, 0.13), bass(ch.root, 2.6));
        if (i === 3) (strum(3.6, 0.09), bass(ch.root, 0.8, 0.6));
        if (i === 5) bass(ch.root + ch.fifth, 1.6, 0.7);
        if (drums) {
          if (i === 0 || i === 5) this.kick(t, (i ? 0.13 : 0.22) * drums);
          if (i === 2 || i === 6) (this.stick(t, 0.12 * drums), this.brush(t, 0.05 * drums, 0.2));
          this.shaker(t, (i % 2 ? 0.022 : 0.036) * drums);
        }
        break;
      case 'shuffle':
        if (i === 0) bass(ch.root, 1.5);
        if (i === 4) bass(b.chords.length > 1 ? ch.root : ch.root + ch.fifth - 12, 1.5, 0.9);
        if (i === 2 || i === 6) strum(0.9, 0.17);
        if (i === 3 || i === 7) strum(0.35, 0.07);
        if (drums) {
          if (i === 0 || i === 4) this.kick(t, 0.17 * drums);
          if (i === 2 || i === 6) this.brush(t, 0.09 * drums, 0.12);
          this.shaker(t, (i % 2 ? 0.018 : 0.03) * drums);
        }
        break;
      case 'cha':
        if (i === 0) bass(ch.root, 2.4);
        if (i === 3) bass(ch.root + ch.fifth, 0.9, 0.8);
        if (i === 6) bass(ch.root + 12, 1.4, 0.7);
        if (i === 1 || i === 3 || i === 5 || i === 7) strum(0.5, i === 7 ? 0.05 : 0.1);
        if (drums) {
          if (i === 0 || i === 4) this.scrape(t, 0.075 * drums, e * 1.5);
          else if (i % 2 === 0 || i === 3 || i === 7) this.scrape(t, 0.05 * drums, e * 0.4);
          if (i === 0 || i === 6) this.kick(t, 0.17 * drums);
          if (i % 2 === 0) this.bell(t, 0.035 * drums);
          if (i === 6 || i === 7) this.conga(t, i === 6 ? 196 : 174, 0.12 * drums);
        }
        break;
      case 'still':
        if (i === 0) bass(ch.root, song.bar * 0.9, 0.8);
        if (i === 0 || i === 2 || i === 4) this.sound(comp, ch.notes[i / 2] + sh, t + human(), e * 4, vel(0.11), -0.18);
        if (i === 5) this.sound(comp, ch.notes[3] + sh, t + human(), e * 3, vel(0.1), 0.12);
        break;
    }
    if (this.warm > 0.12 && drums) {
      // Going well: somebody picks up the chords an octave up, then a tambourine.
      const q = (i * 3 + this.bar) % 4;
      if (i % 2 === 1) this.sound('vibes', ch.notes[q] + 12 + sh, t + human(), e * 1.3, vel(0.075 * this.warm), 0.4);
      if (this.warm > 0.6 && (i === 2 || i === 6)) for (const f of [5200, 7400]) this.s.hiss({ t, f, q: 3, d: 0.07, g: 0.035 * this.warm, out: this.bus, pan: -0.3 });
    }
    if (this.hurry > 0.02) {
      for (let k = 0; k < 2; k++) this.shaker(t + (k * e) / 2, 0.075 * this.hurry * (k ? 0.6 : 1));
    }
    if (set.pad && i === 0) for (const n of ch.notes) this.pad(n + sh, t, e * song.bar, set.pad);

    const second = this.place === 1 || this.place === 3;
    const who = set.lead ?? (this.place === 1 ? song.other : song.lead);
    for (const m of b.tune) if (m.at === i) {
      const len = m.len * e;
      this.sound(who, m.n + sh, t + human(), len, vel(0.24), 0.16);
      // Last time round somebody joins in underneath, on the nearest chord note.
      if (second && this.place === 3) {
        const pcs = ch.notes.map((n) => n % 12);
        let u = m.n - 3;
        while (!pcs.includes(((u % 12) + 12) % 12)) u--;
        this.sound(set.lead ?? song.other, u + sh, t + human(), len, vel(0.12), -0.1);
      }
    }
    // Nobody likes a silence: fill the long rests with the chord, going up.
    const last = b.tune[b.tune.length - 1];
    const free = last ? last.at + last.len : 0;
    if (song.bar - free >= 3 && i >= free + (last ? 0 : 1) && drums) {
      const k = i - free;
      if (k < 4 && second) this.sound('vibes', ch.notes[k % 4] + 12 + sh, t + human(), e * 1.6, vel(0.08), 0.35);
    }
  }

  // ------------------------------------------------------------- the players

  private sound(p: Player, n: number, t: number, len: number, v: number, pan: number): void {
    const s = this.s;
    const out = this.bus;
    const f = hz(n);
    switch (p) {
      case 'vibes':
        s.tone({ t, f, d: Math.max(0.7, len * 1.6), g: v, trem: [5.2, 0.45], out, pan });
        s.tone({ t, f: f * 4, d: 0.22, g: v * 0.2, out, pan });
        s.tone({ t, f: f * 10, d: 0.03, g: v * 0.08, out, pan });
        break;
      case 'celesta':
        s.fm({ t, f, ratio: 4, index: 0.55, d: Math.max(0.8, len * 1.4), dull: 0.3, g: v * 0.8, out, pan });
        s.tone({ t, f: f * 2, d: 0.5, g: v * 0.2, out, pan });
        break;
      case 'organ':
        s.tone({ t, f, bars: DRAWBARS, a: 0.012, hold: Math.max(0.04, len * 0.8), d: 0.06, g: v * 0.3, vib: [6.1, 9], out, pan });
        break;
      case 'whistle':
        s.tone({ t, f, a: 0.045, hold: Math.max(0.05, len * 0.72), d: 0.16, g: v * 0.86, vib: [5.4, 13], out, pan });
        s.tone({ t, f: up(f, -0.6), to: f, glide: 0.07, a: 0.02, d: 0.09, g: v * 0.3, out, pan });
        s.hiss({ t, f: f * 2, q: 6, a: 0.04, hold: len * 0.6, d: 0.12, g: v * 0.1, out, pan });
        break;
      case 'reed':
        s.tone({ t, f, type: 'sawtooth', a: 0.03, hold: Math.max(0.04, len * 0.74), d: 0.09, g: v * 0.42, lp: 1500, lpTo: 1150, vib: [4.9, 8], out, pan });
        s.tone({ t, f, type: 'square', cents: 7, a: 0.03, hold: Math.max(0.04, len * 0.74), d: 0.09, g: v * 0.2, lp: 1900, out, pan });
        break;
      case 'nylon':
        s.pluck(n, { t, d: Math.max(0.35, len * 1.25), g: v * 1.5, bright: 0.42, out, pan });
        break;
      case 'keys':
        s.fm({ t, f, ratio: 1, index: 0.9, d: Math.max(0.5, len * 1.15), dull: 0.35, g: v * 0.92, trem: [4.4, 0.22], out, pan });
        s.fm({ t, f, ratio: 14, index: 0.3, d: 0.09, g: v * 0.16, out, pan });
        break;
    }
  }

  private bass(n: number, t: number, len: number, v: number): void {
    const f = hz(n);
    this.s.tone({ t, f, type: 'triangle', a: 0.006, hold: len * 0.35, d: len * 0.7, g: 0.34 * v, lp: 720, lpTo: 240, out: this.bus });
    this.s.tone({ t, f: f * 2, d: Math.min(0.3, len), g: 0.09 * v, out: this.bus });
  }

  private pad(n: number, t: number, len: number, v: number): void {
    for (const c of [-7, 6]) this.s.tone({ t, f: hz(n), type: 'sawtooth', cents: c, a: len * 0.3, hold: len * 0.35, d: len * 0.55, g: 0.028 * v, lp: 620, lpTo: 880, out: this.bus, pan: c * 0.06, far: 0.3 });
  }

  private kick(t: number, g: number): void {
    this.s.tone({ t, f: 104, to: 46, glide: 0.06, d: 0.15, g, out: this.bus });
  }

  private stick(t: number, g: number): void {
    this.s.tone({ t, f: 1720, d: 0.028, g: g * 0.55, type: 'triangle', out: this.bus, pan: 0.25 });
    this.s.hiss({ t, f: 2600, q: 2.5, d: 0.022, g: g * 0.9, out: this.bus, pan: 0.25 });
  }

  private brush(t: number, g: number, d: number): void {
    this.s.hiss({ t, f: 3400, q: 0.6, a: 0.012, d, g, out: this.bus, pan: 0.2 });
  }

  private shaker(t: number, g: number): void {
    this.s.hiss({ t, type: 'highpass', f: 6200, a: 0.008, d: 0.045, g, out: this.bus, pan: 0.4 });
  }

  private scrape(t: number, g: number, len: number): void {
    this.s.hiss({ t, f: 3100, to: 4200, q: 2.4, a: 0.01, hold: len * 0.6, d: 0.05, g, trem: [58, 0.95], out: this.bus, pan: 0.35 });
  }

  private bell(t: number, g: number): void {
    for (const f of [562, 845]) this.s.tone({ t, f, type: 'square', d: 0.07, g: g * 0.6, hp: 500, out: this.bus, pan: -0.35 });
  }

  private conga(t: number, f: number, g: number): void {
    this.s.tone({ t, f: f * 1.25, to: f, glide: 0.03, d: 0.16, g, out: this.bus, pan: -0.3 });
  }
}
