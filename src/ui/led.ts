// A dot-matrix board, lamp by lamp. The same face as the front of the buses.
import { dots } from '../view/textures';

export interface Lit {
  /** Column bitmasks, bit 0 at the top. */
  cols: number[];
  x: number;
  y: number;
  color?: string;
}

const AMBER = '#ffb21e';

export class Led {
  readonly el: HTMLCanvasElement;
  private readonly g: CanvasRenderingContext2D;
  private pitch = 3;
  /** What each lamp shows, and how warm it still is. */
  private want: Uint8Array;
  private heat: Float32Array;
  private palette: string[] = ['', AMBER];
  private dirty = true;

  constructor(readonly w: number, readonly h: number, cls = 'led') {
    this.el = document.createElement('canvas');
    this.el.className = cls;
    this.g = this.el.getContext('2d')!;
    this.want = new Uint8Array(w * h);
    this.heat = new Float32Array(w * h);
  }

  /** Lamp spacing in real screen pixels. */
  size(pitch: number, dpr: number): void {
    this.pitch = pitch;
    this.el.width = this.w * pitch + pitch;
    this.el.height = this.h * pitch + pitch;
    this.el.style.width = `${this.el.width / dpr}px`;
    this.el.style.height = `${this.el.height / dpr}px`;
    this.dirty = true;
  }

  clear(): void {
    this.want.fill(0);
    this.dirty = true;
  }

  private ink(color: string): number {
    let i = this.palette.indexOf(color);
    if (i < 0) i = this.palette.push(color) - 1;
    return i;
  }

  put(x: number, y: number, color = AMBER): void {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    this.want[y * this.w + x] = this.ink(color);
  }

  text(s: string, x: number, y: number, color = AMBER): number {
    const d = dots(s);
    d.forEach((bits, i) => {
      for (let r = 0; r < 8; r++) if (bits & (1 << r)) this.put(x + i, y + r, color);
    });
    this.dirty = true;
    return d.length;
  }

  static width(s: string): number {
    return dots(s).length;
  }

  bar(x: number, y: number, w: number, h: number, color = AMBER): void {
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.put(x + i, y + j, color);
    this.dirty = true;
  }

  /** Lamps come on at once and die away over a few frames. */
  draw(dt: number): void {
    let moving = false;
    const { w, h, pitch: p, g } = this;
    const n = w * h;
    for (let i = 0; i < n; i++) {
      const on = this.want[i] ? 1 : 0;
      const was = this.heat[i];
      if (on && was < 1) this.heat[i] = Math.min(1, was + dt * 14);
      else if (!on && was > 0) this.heat[i] = Math.max(0, was - dt * 9);
      if (this.heat[i] !== was) moving = true;
    }
    if (!moving && !this.dirty) return;
    this.dirty = false;
    g.fillStyle = '#0a0906';
    g.fillRect(0, 0, this.el.width, this.el.height);
    const r = p > 2 ? p - 1 : p;
    const off = Math.floor((p - r) / 2) + Math.floor(p / 2);
    g.fillStyle = '#231a0b';
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (this.heat[y * w + x] < 0.98) this.lamp(x * p + off, y * p + off, r);
    for (let i = 0; i < n; i++) {
      const k = this.heat[i];
      if (k <= 0.02) continue;
      if (this.want[i]) this.was[i] = this.want[i];
      g.globalAlpha = k;
      g.fillStyle = this.palette[this.was[i] || 1];
      this.lamp((i % w) * p + off, Math.floor(i / w) * p + off, r);
    }
    g.globalAlpha = 1;
  }
  private was = new Uint8Array(40000);

  private lamp(x: number, y: number, r: number): void {
    if (r < 4) this.g.fillRect(x, y, r, r);
    else {
      // Knock the corners off once there is room to.
      const k = r > 6 ? 2 : 1;
      this.g.fillRect(x + k, y, r - k * 2, r);
      this.g.fillRect(x, y + k, r, r - k * 2);
    }
  }
}
