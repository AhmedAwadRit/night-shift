// The floor, as a fine grid of dirt and water. Two bytes per cell, in the layout
// the floor shader reads directly.
import type { PrintKind } from './data/species';
import { Rng } from './rng';

export const CELLS = 16;

/** Footprints, one character per cell, toes at the top. */
const MASKS: Record<PrintKind, string[]> = {
  shoe: ['.##.', '####', '####', '####', '.##.', '....', '.##.', '.##.'],
  dust: ['#..#', '....', '#..#', '....', '#..#'],
  wet: ['.###.', '#####', '#####', '#####', '.###.', '.....', '.###.', '..#..'],
  soil: ['#...#', '.#.#.', '..#..', '.###.', '..#..', '..#.#', '#....'],
  birds: ['#.#.#', '.###.', '..#..', '..#..'],
  frost: ['#.#.#.#', '#######', '#######', '.#####.', '.#####.', '..###..', '..###..'],
  plinth: ['#########', '#########', '##.....##', '##.....##', '##.....##', '##.....##', '#########', '#########'],
  claw: ['#...#...#', '#...#...#', '.#..#..#.', '.##.#.##.', '..#####..', '...###...', '...###...', '....#....', '....#....'],
  pads: ['.##...##.', '.##...##.', '.........', '.........', '...###...', '...###...'],
};

/** How far apart the feet land, and how far to either side. */
export const GAIT: Record<PrintKind, { step: number; side: number }> = {
  shoe: { step: 0.44, side: 0.11 },
  dust: { step: 0.34, side: 0.05 },
  wet: { step: 0.42, side: 0.12 },
  soil: { step: 0.4, side: 0.13 },
  birds: { step: 0.24, side: 0.2 },
  frost: { step: 0.56, side: 0.2 },
  plinth: { step: 0.62, side: 0.05 },
  claw: { step: 0.52, side: 0.14 },
  pads: { step: 0.42, side: 0.1 },
};

const sm = (a: number, b: number, v: number): number => {
  const t = Math.max(0, Math.min(1, (v - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

export class Grime {
  readonly w: number;
  readonly h: number;
  readonly data: Uint8Array<ArrayBuffer>;
  /** Set whenever the picture needs uploading again. */
  changed = true;
  private drain = 0;

  constructor(readonly tw: number, readonly td: number) {
    this.w = tw * CELLS;
    this.h = td * CELLS;
    this.data = new Uint8Array(this.w * this.h * 2);
  }

  private each(x: number, z: number, r: number, f: (i: number, d: number) => void): void {
    const cx = x * CELLS;
    const cz = z * CELLS;
    const cr = r * CELLS;
    const x0 = Math.max(0, Math.floor(cx - cr));
    const x1 = Math.min(this.w - 1, Math.ceil(cx + cr));
    const z0 = Math.max(0, Math.floor(cz - cr));
    const z1 = Math.min(this.h - 1, Math.ceil(cz + cr));
    for (let j = z0; j <= z1; j++) {
      for (let i = x0; i <= x1; i++) {
        const d = Math.hypot(i + 0.5 - cx, j + 0.5 - cz) / cr;
        if (d <= 1) f((j * this.w + i) * 2, d);
      }
    }
    this.changed = true;
  }

  /** One footprint. Muddy feet add dirt; wet feet rinse it off and leave a shine. */
  stamp(kind: PrintKind, x: number, z: number, heading: number, left: boolean, mud: number): void {
    if (x < -0.5 || z < -0.5 || x > this.tw + 0.5 || z > this.td + 0.5) return;
    const m = MASKS[kind];
    const mh = m.length;
    const mw = m[0].length;
    const s = Math.sin(heading);
    const c = Math.cos(heading);
    const side = GAIT[kind].side * (left ? 1 : -1);
    const px = (x + c * side) * CELLS;
    const pz = (z - s * side) * CELLS;
    const R = Math.ceil(Math.hypot(mw, mh) / 2) + 1;
    const wet = kind === 'wet' || kind === 'frost';
    for (let j = -R; j <= R; j++) {
      for (let i = -R; i <= R; i++) {
        const gx = Math.floor(px) + i;
        const gz = Math.floor(pz) + j;
        if (gx < 0 || gz < 0 || gx >= this.w || gz >= this.h) continue;
        const dx = gx + 0.5 - px;
        const dz = gz + 0.5 - pz;
        // Heading 0 walks toward +z.
        const u = Math.floor(dx * c - dz * s + mw / 2);
        const v = Math.floor(mh / 2 - (dx * s + dz * c));
        if (u < 0 || v < 0 || u >= mw || v >= mh || m[v][left ? u : mw - 1 - u] !== '#') continue;
        const k = (gz * this.w + gx) * 2;
        if (wet) {
          this.data[k] = this.data[k] * 0.4 + mud * 26;
          this.data[k + 1] = Math.max(this.data[k + 1], 235);
        } else {
          this.data[k] = Math.min(238, this.data[k] + mud * (kind === 'dust' ? 90 : kind === 'soil' ? 190 : 150));
        }
      }
    }
    this.changed = true;
  }

  /** Mop a round patch. Returns roughly how many tiles' worth of dirt came up. */
  mop(x: number, z: number, r: number, dt: number, shine = 1): number {
    let up = 0;
    const k = 1 - Math.exp(-dt * 11);
    this.each(x, z, r, (i, d) => {
      const e = 1 - sm(0.72, 1, d);
      const was = this.data[i];
      const now = Math.floor(was * (1 - k * e));
      up += was - now;
      this.data[i] = now;
      this.data[i + 1] = Math.max(this.data[i + 1], 255 * e * shine);
    });
    return up / 255 / (CELLS * CELLS);
  }

  /** Something lands on the floor: soil, water, crumbs. */
  splash(x: number, z: number, r: number, dirt: number, wet: number, rng: Rng): void {
    this.each(x, z, r, (i, d) => {
      const e = (1 - d * d) * (0.55 + rng.next() * 0.9);
      if (dirt > 0) this.data[i] = Math.min(240, this.data[i] + dirt * 255 * e);
      if (dirt < 0) this.data[i] = Math.max(0, this.data[i] + dirt * 255 * e);
      if (wet > 0 && e > 0.25) this.data[i + 1] = Math.max(this.data[i + 1], Math.min(255, wet * 255 * (0.6 + e * 0.5)));
    });
  }

  /** Slow fade of dirt in a circle, for drying fans. */
  fade(x: number, z: number, r: number, amount: number): void {
    this.each(x, z, r, (i, d) => {
      const v = this.data[i];
      if (v) this.data[i] = Math.max(0, v - Math.max(1, amount * 255 * (1 - d * 0.6)));
    });
  }

  dry(dt: number, seconds: number): void {
    this.drain += (dt * 255) / seconds;
    const n = Math.floor(this.drain);
    if (n < 3) return;
    this.drain -= n;
    const a = this.data;
    for (let i = 1; i < a.length; i += 2) if (a[i]) a[i] = a[i] > n ? a[i] - n : 0;
    this.changed = true;
  }

  dirtAt(x: number, z: number): number {
    const i = Math.floor(x * CELLS);
    const j = Math.floor(z * CELLS);
    if (i < 0 || j < 0 || i >= this.w || j >= this.h) return 0;
    return this.data[(j * this.w + i) * 2] / 255;
  }

  wetAt(x: number, z: number): number {
    const i = Math.floor(x * CELLS);
    const j = Math.floor(z * CELLS);
    if (i < 0 || j < 0 || i >= this.w || j >= this.h) return 0;
    return this.data[(j * this.w + i) * 2 + 1] / 255;
  }

  /** Average dirt in a circle, 0..1. */
  dirtNear(x: number, z: number, r: number): number {
    let s = 0;
    let n = 0;
    for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) {
      s += this.dirtAt(x + (a / 2) * r, z + (b / 2) * r);
      n++;
    }
    return s / n;
  }

  /** How well the floor shows whoever is standing on it here. Matches the shader. */
  clarityAt(x: number, z: number, gloss: number): number {
    const clean = 1 - sm(0.04, 0.42, this.dirtAt(x, z));
    return clean * (gloss + (0.93 - gloss) * this.wetAt(x, z) * clean);
  }

  /** Share of walkable floor that is properly clean. */
  cleanShare(open: (tx: number, tz: number) => boolean): number {
    let ok = 0;
    let n = 0;
    for (let j = 1; j < this.h; j += 3) {
      for (let i = 1; i < this.w; i += 3) {
        if (!open(Math.floor(i / CELLS), Math.floor(j / CELLS))) continue;
        n++;
        if (this.data[(j * this.w + i) * 2] < 46) ok++;
      }
    }
    return n ? ok / n : 1;
  }

  /** How the day shift leaves the place: a day of ordinary shoes. */
  dayTraffic(rng: Rng, amount: number, targets: [number, number][], door: [number, number]): void {
    for (let j = 0; j < this.h; j++) {
      for (let i = 0; i < this.w; i++) {
        const x = i / CELLS;
        const z = j / CELLS;
        const n = 0.5 + 0.25 * Math.sin(x * 1.9 + Math.sin(z * 1.3) * 1.7) + 0.25 * Math.sin(z * 2.3 + Math.sin(x * 1.1 + 2) * 1.4);
        const near = Math.max(0, 1 - Math.hypot(x - door[0], (z - door[1]) * 0.8) / 4);
        this.data[(j * this.w + i) * 2] = Math.min(150, 255 * amount * (0.1 + 0.34 * n + 0.3 * near) * (0.75 + rng.next() * 0.5));
      }
    }
    const trips = Math.round(26 * amount);
    for (let k = 0; k < trips; k++) {
      const [tx, tz] = rng.pick(targets);
      const back = rng.chance(0.5);
      const ax = back ? tx : door[0] + rng.range(-0.5, 0.5);
      const az = back ? tz : door[1];
      const bx = back ? door[0] + rng.range(-0.5, 0.5) : tx;
      const bz = back ? door[1] : tz;
      const L = Math.hypot(bx - ax, bz - az);
      const h = Math.atan2(bx - ax, bz - az);
      for (let s = 0, l = 0; s < L; s += 0.44, l++) {
        const f = s / L;
        this.stamp('shoe', ax + (bx - ax) * f, az + (bz - az) * f, h, l % 2 === 0, amount * rng.range(0.35, 0.8));
      }
    }
    this.changed = true;
  }
}
