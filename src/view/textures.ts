// Every texture in the game is drawn here, pixel by pixel, at load.
import * as THREE from 'three';

export type Ctx = CanvasRenderingContext2D;

export function hash(x: number, y = 0, s = 0): number {
  let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

export function canvas(w: number, h: number, draw: (c: Ctx, w: number, h: number) => void): HTMLCanvasElement {
  const el = document.createElement('canvas');
  el.width = w;
  el.height = h;
  const c = el.getContext('2d')!;
  c.imageSmoothingEnabled = false;
  draw(c, w, h);
  return el;
}

export function toTexture(el: HTMLCanvasElement, repeat = false): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(el);
  t.magFilter = THREE.NearestFilter;
  t.minFilter = THREE.NearestMipmapLinearFilter;
  t.generateMipmaps = true;
  t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}

export function tex(w: number, h: number, draw: (c: Ctx, w: number, h: number) => void, repeat = false): THREE.CanvasTexture {
  return toTexture(canvas(w, h, draw), repeat);
}

/** Per-pixel texture: return a CSS colour for each pixel, or null for clear. */
export function pixels(w: number, h: number, f: (x: number, y: number) => string | null, repeat = false): THREE.CanvasTexture {
  return tex(
    w,
    h,
    (c) => {
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; x++) {
          const k = f(x, y);
          if (k) {
            c.fillStyle = k;
            c.fillRect(x, y, 1, 1);
          }
        }
    },
    repeat,
  );
}

/** Shift a hex colour lighter (+) or darker (-). */
export function tone(hex: string, k: number): string {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.max(0, Math.min(255, Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k))));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}

// ---------------------------------------------------------------- floors

export type FloorPattern = 'lino' | 'checker' | 'rosette' | 'wave' | 'terrazzo' | 'octagon' | 'marble' | 'cross';
export type Pal3 = [string, string, string];

/** 4x4 tiles at 32px each, so neighbouring tiles are never identical. */
export function floorTexture(kind: FloorPattern, p: Pal3): THREE.CanvasTexture {
  const S = 32;
  const N = 4;
  const [a, b, c] = p;
  return pixels(
    S * N,
    S * N,
    (X, Y) => {
      const tx = Math.floor(X / S);
      const ty = Math.floor(Y / S);
      const x = X % S;
      const y = Y % S;
      const j = (hash(tx, ty, 7) - 0.5) * 0.09; // each tile fired slightly differently
      const r = hash(X, Y, 3);
      const cx = x - 15.5;
      const cy = y - 15.5;
      const ax = Math.abs(cx);
      const ay = Math.abs(cy);
      const d = Math.hypot(cx, cy);
      const corner = Math.hypot(16 - ax, 16 - ay);
      const grout = x === 0 || y === 0;
      switch (kind) {
        case 'lino': {
          const sq = (Math.floor(X / 64) + Math.floor(Y / 64)) % 2;
          const base = sq ? a : b;
          if (r > 0.965) return tone(c, 0.14);
          if (r > 0.9) return tone(base, -0.07);
          if (X % 64 === 0 || Y % 64 === 0) return tone(base, -0.18);
          return tone(base, (hash(X >> 1, Y >> 1, 5) - 0.5) * 0.05);
        }
        case 'checker': {
          const k = (tx + ty) % 2 ? a : b;
          if (grout) return tone(c, 0);
          return tone(k, j + (x === 1 || y === 1 ? 0.12 : 0) - (x === 31 || y === 31 ? 0.1 : 0));
        }
        case 'rosette': {
          // Hydraulic cement tile: quarter rings meet at the corners, an eight-petal star sits in the middle.
          if (grout) return tone(a, -0.28);
          const ang = Math.atan2(cy, cx);
          const petal = 9.5 * (0.62 + 0.38 * Math.abs(Math.cos(ang * 4)));
          if (corner < 4.5) return tone(c, j);
          if (corner > 8 && corner < 11.5) return tone(b, j);
          if (corner > 13 && corner < 14.4) return tone(c, j + 0.1);
          if (d < 2.6) return tone(a, 0.2);
          if (d < petal) return tone(b, j + (d > petal - 1.6 ? 0.15 : 0));
          return tone(a, j + (r - 0.5) * 0.04);
        }
        case 'wave': {
          // Pavement-style wave, two stones to the period.
          const w = Math.sin((X / (S * 2)) * Math.PI * 2) * 7;
          const band = Math.floor((((Y + w) % S) + S) % S / (S / 2));
          const stone = (Math.floor(X / 4) + Math.floor(Y / 4)) * 0.5;
          const edge = X % 4 === 0 || Y % 4 === 0;
          return tone(band ? a : b, (hash(Math.floor(X / 4), Math.floor(Y / 4), stone | 0) - 0.5) * 0.16 - (edge ? 0.12 : 0));
        }
        case 'terrazzo': {
          const gx = Math.floor(X / 5);
          const gy = Math.floor(Y / 5);
          const ox = gx * 5 + 1 + Math.floor(hash(gx, gy, 1) * 3);
          const oy = gy * 5 + 1 + Math.floor(hash(gx, gy, 2) * 3);
          const inChip = Math.abs(X - ox) + Math.abs(Y - oy) * (0.7 + hash(gx, gy, 9)) < 1 + hash(gx, gy, 3) * 1.8;
          if ((X % 64 === 0 || Y % 64 === 0) && kind === 'terrazzo') return '#b59a52';
          if (inChip && hash(gx, gy, 4) > 0.2) return tone(hash(gx, gy, 5) > 0.5 ? b : c, (hash(gx, gy, 6) - 0.5) * 0.3);
          return tone(a, (r - 0.5) * 0.05);
        }
        case 'octagon': {
          if (ax + ay > 22.5) return tone(b, j - (ax + ay < 24 ? 0.25 : 0));
          if (ax > 14.6 || ay > 14.6 || ax + ay > 21) return tone(c, 0);
          return tone(a, j + (r - 0.5) * 0.03);
        }
        case 'cross': {
          if (grout) return tone(a, -0.28);
          if (ax < 3 || ay < 3) return tone(ax < 3 && ay < 3 ? c : b, j);
          if (Math.abs(ax - ay) < 1.6 && d > 7) return tone(c, j + 0.12);
          if (corner < 6) return tone(b, j + 0.1);
          return tone(a, j);
        }
        case 'marble': {
          const k = (tx + ty) % 2 ? a : b;
          if (grout) return tone(b, -0.3);
          const v = Math.sin((x + y * 0.6 + hash(tx, ty, 2) * 60) * 0.21 + Math.sin(y * 0.3 + hash(tx, ty, 3) * 9) * 1.7);
          return tone(k, j + (Math.abs(v) < 0.08 ? ((tx + ty) % 2 ? -0.22 : 0.3) : 0) + (r - 0.5) * 0.03);
        }
      }
    },
    true,
  );
}

// ---------------------------------------------------------------- walls

export type WallPattern = 'dado' | 'azulejo' | 'metro' | 'panel';

/** One metre of wall, 32px wide by 86px high (2.7m), bottom at the bottom. */
export function wallTexture(kind: WallPattern, p: Pal3): THREE.CanvasTexture {
  const [paint, tile, trim] = p;
  const H = 86;
  return pixels(
    64,
    H,
    (x, yTop) => {
      const y = H - 1 - yTop;
      const r = hash(x, y, 11);
      if (y < 4) return tone(trim, y === 3 ? 0.12 : 0);
      if (kind === 'panel') {
        if (y < 44) return x % 8 === 0 ? tone(tile, -0.22) : tone(tile, (x % 8 === 1 ? 0.1 : 0) + (r - 0.5) * 0.05);
      } else if (y < 44) {
        if (kind === 'metro') {
          const row = Math.floor(y / 5);
          const xx = (x + (row % 2) * 6) % 12;
          if (y % 5 === 4 || xx === 0) return tone(tile, -0.3);
          return tone(tile, (hash(Math.floor((x + (row % 2) * 6) / 12), row, 4) - 0.5) * 0.14 + (y % 5 === 3 ? 0.16 : 0));
        }
        const q = 8;
        const tx = Math.floor(x / q);
        const ty = Math.floor(y / q);
        const lx = x % q;
        const ly = y % q;
        if (lx === 0 || ly === 0) return tone(tile, -0.3);
        if (kind === 'azulejo') {
          const cx = Math.abs(lx - 4);
          const cy = Math.abs(ly - 4);
          if (cx + cy < 2 || cx + cy === 4) return tone(tile, 0.55);
          return tone(tile, (hash(tx, ty, 2) - 0.5) * 0.14);
        }
        return tone(tile, (hash(tx, ty, 2) - 0.5) * 0.16 + (ly === q - 1 ? 0.2 : 0));
      }
      if (y < 47) return tone(trim, y === 46 ? 0.15 : 0);
      if (y > H - 4) return tone(trim, -0.1);
      return tone(paint, (r - 0.5) * 0.03 - (y > H - 12 ? 0.05 : 0));
    },
    true,
  );
}

// ---------------------------------------------------------------- dot matrix

// Classic 5x7 column font, printable ASCII from space to Z.
const F57 =
  '0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649562050 0008070300 001C224100 0041221C00 2A1C7F1C2A 08083E0808 0080703000 0808080808 0000606000 2010080402 3E5149453E 00427F4000 7249494946 2141494D33 1814127F10 2745454539 3C4A494931 4121110907 3649494936 464949291E 0000140000 0040340000 0008142241 1414141414 0041221408 0201590906 3E415D594E 7C1211127C 7F49494936 3E41414122 7F4141413E 7F49494941 7F09090901 3E41415173 7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F021C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 2649494932 03017F0103 3F4040403F 1F2040201F 3F4038403F 6314081463 0304780403 6159494D43'.split(
    ' ',
  );

/** Lit dots for a string, as column bitmasks (bit 0 is the top row). */
export function dots(s: string): number[] {
  const out: number[] = [];
  for (const ch of s.toUpperCase()) {
    const i = ch.charCodeAt(0) - 32;
    const g = F57[i] ?? F57[31];
    const cols = g.match(/../g)!.map((h) => parseInt(h, 16));
    // Narrow glyphs keep the board from reading as a grid of boxes.
    const narrow = ch === ' ' ? [0, 0, 0] : ch === '1' ? cols.slice(1, 4) : ch === 'I' ? cols.slice(1, 4) : ch === ':' || ch === '.' || ch === '!' || ch === "'" ? cols.slice(1, 4) : cols;
    out.push(...narrow, 0);
  }
  out.pop();
  return out;
}

/** Draw dot-matrix text into a pixel canvas, one pixel per dot. */
export function drawDots(c: Ctx, s: string, x: number, y: number, on: string): number {
  const d = dots(s);
  c.fillStyle = on;
  d.forEach((bits, i) => {
    for (let r = 0; r < 8; r++) if (bits & (1 << r)) c.fillRect(x + i, y + r, 1, 1);
  });
  return d.length;
}

// ---------------------------------------------------------------- light

/** Soft round glow for additive sprites. */
export const HALO = () =>
  tex(32, 32, (c, w, h) => {
    const g = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)');
    g.addColorStop(0.25, 'rgba(255,255,255,0.45)');
    g.addColorStop(0.6, 'rgba(255,255,255,0.12)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
  });
