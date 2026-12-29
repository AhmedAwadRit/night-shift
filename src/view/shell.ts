// The building: glass front to the north with the buses beyond it, a solid wall
// to the west behind the counter, and nothing at all on the two near sides.
import * as THREE from 'three';
import { at, ball, box, card, cyl, ground, join, loft, shell, tint, tube, type Geo } from './kit';
import { glow, LAYER, lit, setLayer, SOLID, world } from './lighting';
import { GLASS } from './fittings';
import { node, part } from './actor';
import { tubeSpots } from '../sim/shop';
import { canvas, drawDots, hash, pixels, tex, toTexture, tone, wallTexture, type Pal3, type WallPattern } from './textures';

export interface ShellSpec {
  w: number;
  d: number;
  /** Counter length in tiles, starting at z=1. */
  counter: number;
  /** Number of places at the counter. */
  spots: number;
  wall: WallPattern;
  wallPal: Pal3;
  counterColor: string;
  sign: string;
  signColor: string;
  backbars: number;
  /** A lift-up section at the door end of the counter. */
  flap?: boolean;
}

export const DOOR_X = 4.2;
export const WALL_H = 2.7;

/** Vertical quad from (x0,z0) to (x1,z1), textured in metres along its length. */
function wall(x0: number, z0: number, x1: number, z1: number, y0: number, y1: number, uPer = 0.5): Geo {
  const L = Math.hypot(x1 - x0, z1 - z0);
  const g = card(L, y1 - y0, '#ffffff', [0, y0 / WALL_H, L * uPer, y1 / WALL_H]);
  return at(g, (x0 + x1) / 2, y0, (z0 + z1) / 2, 0, Math.atan2(-(z1 - z0), x1 - x0));
}

const signFont = (px: number) => `900 ${px}px "Arial Black", "Arial", sans-serif`;

export class Shell {
  readonly root = new THREE.Group();
  /** Back-bar places on the wall behind the counter, in world space. */
  backbarSlots: THREE.Vector3[][] = [];
  private leaves: THREE.Group[] = [];
  private tubeMeshes: THREE.Mesh[] = [];
  private clockH!: THREE.Group;
  private clockM!: THREE.Group;
  private till!: THREE.CanvasTexture;
  private tillCanvas!: HTMLCanvasElement;
  private streaks!: THREE.CanvasTexture;
  /** Roof, sign and front dressing that only the title camera should see. */
  readonly outside = new THREE.Group();
  readonly bell = new THREE.Vector3();

  constructor(readonly spec: ShellSpec) {
    this.build();
  }

  private build(): void {
    const { w, d } = this.spec;
    const solid: Geo[] = [];
    const wt = wallTexture(this.spec.wall, this.spec.wallPal);
    const wm = lit({ map: wt });
    const [paintC, tileC, trimC] = this.spec.wallPal;

    // West wall, inside face, and the dark cut edges that say "this is a cross-section".
    part(this.root, wall(0, d, 0, 0, 0, WALL_H), wm);
    solid.push(at(box(0.2, WALL_H, d + 0.2, '#22332f'), -0.12, 0, d / 2 - 0.1));
    solid.push(at(box(0.24, 0.05, d + 0.22, '#3c5a51'), -0.11, WALL_H, d / 2 - 0.1));
    // Near edges.
    solid.push(at(box(w + 0.3, 0.1, 0.14, '#2b4a42'), w / 2, 0, d + 0.07), at(box(0.14, 0.1, d, '#2b4a42'), w + 0.07, 0, d / 2));

    // North front: low tiled wall, posts, rails, glass.
    const x0 = DOOR_X - 1;
    const x1 = DOOR_X + 1;
    const low = 0.52;
    for (const [a, b] of [[0, x0], [x1, w]] as const) {
      if (b - a < 0.2) continue;
      part(this.root, wall(a, 0, b, 0, 0, low), wm);
      solid.push(at(box(b - a, low, 0.16, '#5f7f73'), (a + b) / 2, 0, -0.085));
      solid.push(at(box(b - a, 0.05, 0.26, '#e6eee6'), (a + b) / 2, low, -0.06));
      const n = Math.max(1, Math.round((b - a) / 1.6));
      for (let i = 0; i <= n; i++) solid.push(at(box(0.07, 2.42 - low, 0.09, '#2f6f5e'), a + ((b - a) * i) / n + (i === 0 ? 0.035 : i === n ? -0.035 : 0), low + 0.05, -0.08));
      solid.push(at(box(b - a, 0.05, 0.07, '#2f6f5e'), (a + b) / 2, 1.95, -0.08));
    }
    solid.push(at(box(w + 0.2, 0.2, 0.14, '#2f6f5e'), w / 2 - 0.1, 2.42, -0.08));
    solid.push(at(box(w + 0.22, 0.04, 0.18, '#4b8f7c'), w / 2 - 0.1, 2.62, -0.08));
    solid.push(at(box(0.12, 2.42, 0.18, '#2f6f5e'), x0, 0, -0.08), at(box(0.12, 2.42, 0.18, '#2f6f5e'), x1, 0, -0.08));
    solid.push(at(box(2.0, 0.22, 0.22, '#24564a'), DOOR_X, 2.2, -0.08));
    solid.push(at(box(2.0, 0.015, 0.5, '#6f7f79'), DOOR_X, 0.001, -0.1));

    this.streaks = pixels(32, 32, (x, y) => {
      const k = (x + y) % 32;
      if (k < 7) return 'rgba(210,255,240,0.16)';
      if (k > 10 && k < 13) return 'rgba(210,255,240,0.12)';
      return 'rgba(150,220,205,0.05)';
    }, true);
    const gm = glow({ map: this.streaks, transparent: true, opacity: 0.55, side: THREE.DoubleSide });
    for (const [a, b] of [[0, x0], [x1, w]] as const) {
      if (b - a < 0.2) continue;
      const g = part(this.root, at(card(b - a, 1.9, '#ffffff', [0, 0, (b - a) * 0.5, 1]), (a + b) / 2, low, -0.08), gm, false);
      g.renderOrder = 5;
      g.layers.set(LAYER.LIE);
    }

    // Sliding doors.
    for (const s of [-1, 1]) {
      const g = node(this.root, DOOR_X + s * 0.5, 0, -0.03 - (s > 0 ? 0.05 : 0));
      part(g, join(
        at(box(0.96, 0.12, 0.05, '#3f8a75'), 0, 0.01, 0), at(box(0.96, 0.08, 0.05, '#3f8a75'), 0, 2.12, 0),
        ...[-1, 1].map((e) => at(box(0.07, 2.18, 0.05, '#3f8a75'), e * 0.445, 0.01, 0)),
        at(box(0.05, 0.36, 0.09, '#e9eeee'), -s * 0.36, 0.9, 0),
      ));
      const gl = part(g, at(card(0.84, 2.0, '#ffffff', [0, 0, 0.42, 1]), 0, 0.12, 0), gm, false);
      gl.renderOrder = 5;
      gl.layers.set(LAYER.LIE);
      const band = part(g, join(at(box(0.84, 0.07, 0.01, '#fff3d0'), 0, 1.15, 0.02), at(box(0.84, 0.07, 0.01, '#fff3d0'), 0, 1.15, -0.02)));
      band.castShadow = false;
      this.leaves.push(g);
    }

    this.counter(solid);
    this.backWall(solid, tileC, trimC, paintC);
    this.ceiling();
    this.dressOutside();
    part(this.root, join(solid));
    this.root.add(this.outside);
  }

  /** Counter, till and the clutter that lives on it. */
  private counter(solid: Geo[]): void {
    const flap = this.spec.flap ? 1 : 0;
    const L = this.spec.counter - flap;
    const c = this.spec.counterColor;
    const z0 = 1 + flap;
    const zc = z0 + L / 2;
    if (flap) {
      // The hinged bit, standing open against the end of the counter.
      solid.push(join(
        at(box(0.82, 0.9, 0.05, '#f1eee2'), 1.48, 1.0, z0 + 0.02, 0.08), at(box(0.7, 0.03, 0.06, '#c4b48c'), 1.48, 1.0, z0 - 0.02),
        at(box(0.05, 0.94, 0.05, tone(c, -0.12)), 1.86, 0, 1.03), at(box(0.05, 0.94, 0.05, tone(c, -0.12)), 1.1, 0, 1.03),
      ));
    }
    const body = [
      at(box(0.62, 0.92, L - 0.1, tone(c, -0.12)), 1.46, 0.02, zc),
      at(box(0.7, 0.1, L - 0.06, '#22332f'), 1.47, 0, zc),
      at(box(0.86, 0.055, L, '#f1eee2'), 1.48, 0.95, zc),
      at(box(0.88, 0.02, L + 0.02, '#c4b48c'), 1.48, 0.935, zc),
    ];
    // Ribbed front panels.
    for (let z = z0 + 0.14; z < z0 + L - 0.08; z += 0.14) body.push(at(box(0.03, 0.72, 0.085, tone(c, 0.05)), 1.785, 0.14, z));
    solid.push(ground(join(body), 0, 0.5, 0.62));

    // Till at the far end from the gap, readout facing the camera.
    const tz = z0 + 0.42;
    solid.push(join(
      at(box(0.44, 0.13, 0.5, '#d8cfb4'), 1.4, 1.0, tz), at(box(0.34, 0.12, 0.44, '#e9e2c9', 0.8), 1.36, 1.13, tz),
      ...Array.from({ length: 12 }, (_, i) => at(box(0.05, 0.02, 0.055, i === 11 ? '#e4572e' : i % 4 === 3 ? '#5f8f84' : '#fffdf2'), 1.26 + (i % 3) * 0.075, 1.24, tz - 0.12 + Math.floor(i / 3) * 0.08)),
      at(box(0.06, 0.16, 0.05, '#d8cfb4'), 1.52, 1.13, tz - 0.12),
    ));
    this.tillCanvas = canvas(40, 12, () => {});
    this.till = toTexture(this.tillCanvas);
    this.till.minFilter = THREE.NearestFilter;
    this.till.generateMipmaps = false;
    this.setTill('0.00');
    solid.push(at(box(0.09, 0.15, 0.36, '#b9b094'), 1.55, 1.29, tz - 0.1, 0, 0.35));
    part(this.root, at(card(0.32, 0.105), 1.602, 1.31, tz - 0.083, 0, Math.PI / 2 + 0.35), glow({ map: this.till }), false);

    // Bell, tip jar, scratch cards, a small sad lamp of sweets.
    const z1 = z0 + L - 0.34;
    this.bell.set(1.66, 1.04, z1);
    solid.push(join(
      at(cyl(0.07, 0.07, 0.015, '#7a5a1e', 10), 1.66, 1.0, z1), at(loft([{ y: 0, r: 0.066 }, { y: 0.03, r: 0.056 }, { y: 0.055, r: 0.02 }, { y: 0.07, r: 0.012 }], { c: '#ffd257', seg: 10 }), 1.66, 1.015, z1),
      at(loft([{ y: 0, r: 0.055 }, { y: 0.14, r: 0.062 }], { c: '#cfe8e0', seg: 9 }), 1.3, 1.0, z1 + 0.02),
      ...[0, 1, 2, 3, 4].map((i) => at(cyl(0.024, 0.024, 0.01, i % 2 ? '#ffd257' : '#d3dadd', 7), 1.3 + (hash(i, 1) - 0.5) * 0.05, 1.142 + i * 0.006, z1 + 0.02 + (hash(i, 2) - 0.5) * 0.05)),
      at(box(0.16, 0.24, 0.05, '#2766c4', 1, 0.6), 1.36, 1.0, z0 + 1.05, 0, Math.PI / 2 - 0.3),
      ...[0, 1, 2].map((i) => at(box(0.13, 0.055, 0.012, ['#ff5fa0', '#ffd21f', '#4fd07a'][i]), 1.395, 1.03 + i * 0.066, z0 + 1.04, 0, Math.PI / 2 - 0.3)),
    ));
    // Bin and stool behind the counter.
    solid.push(at(join(shell([{ y: 0, r: 0.13, c: '#3a4a52' }, { y: 0.34, r: 0.17, c: '#54666f' }], 0, 6.3, 9, { both: true })), 0.26, 0, z0 + 0.25));
  }

  private backWall(solid: Geo[], tileC: string, trimC: string, _paint: string): void {
    const { d, backbars } = this.spec;
    void tileC;
    void trimC;
    // Back-bar shelves: the quickest products in the shop to reach.
    for (let i = 0; i < backbars; i++) {
      const z = 1.6 + i * 1.12;
      solid.push(
        at(box(0.3, 0.04, 1.04, '#a86f38'), 0.16, 1.3, z), at(box(0.3, 0.04, 1.04, '#a86f38'), 0.16, 1.74, z), at(box(0.3, 0.04, 1.04, '#8f5b2c'), 0.16, 2.16, z),
        ...[-1, 1].map((s) => at(box(0.28, 0.9, 0.035, '#8f5b2c'), 0.155, 1.3, z + s * 0.51)),
        at(box(0.012, 0.055, 0.3, '#ffe04a'), 0.318, 1.29, z - 0.2), at(box(0.012, 0.055, 0.26, '#ffffff'), 0.318, 1.73, z + 0.14), at(box(0.006, 0.016, 0.16, '#22262a'), 0.327, 1.308, z - 0.2),
      );
      const u: THREE.Vector3[] = [];
      for (const y of [1.335, 1.775]) for (const dz of [-0.3, 0, 0.3]) u.push(new THREE.Vector3(0.17, y, z + dz));
      this.backbarSlots.push(u);
    }
    for (let i = backbars; i < 3; i++) {
      // Where a shelf could go: old posters for now.
      const z = 1.6 + i * 1.12;
      const p = tex(24, 32, (c) => {
        const k = i * 40;
        c.fillStyle = `hsl(${30 + k},60%,72%)`;
        c.fillRect(0, 0, 24, 32);
        c.fillStyle = `hsl(${200 + k},45%,32%)`;
        c.fillRect(2, 3, 20, 3);
        c.fillRect(2, 24, 14, 2);
        c.fillRect(2, 27, 18, 1);
        c.beginPath();
        c.arc(12, 15, 6, 0, 7);
        c.fill();
        c.fillStyle = `hsl(${10 + k},75%,55%)`;
        c.fillRect(9, 10, 6, 11);
      });
      part(this.root, at(card(0.62, 0.82), 0.012, 1.36, z, 0, Math.PI / 2, 0.03), lit({ map: p }), false);
    }

    // Clock.
    const ck = node(this.root, 0.05, 2.28, 5.35);
    ck.rotation.y = Math.PI / 2;
    part(ck, join(at(cyl(0.21, 0.21, 0.05, '#22332f', 16), 0, 0, 0, Math.PI / 2), at(cyl(0.18, 0.18, 0.052, '#fffdf2', 16), 0, 0, 0.004, Math.PI / 2), ...Array.from({ length: 12 }, (_, i) => at(box(0.012, 0.03, 0.006, '#22262a'), Math.sin((i * Math.PI) / 6) * 0.15, Math.cos((i * Math.PI) / 6) * 0.15 - 0.015, 0.058))));
    this.clockH = node(ck, 0, 0, 0.062);
    this.clockM = node(ck, 0, 0, 0.066);
    part(this.clockH, at(box(0.02, 0.1, 0.004, '#15181a'), 0, 0, 0), SOLID, false);
    part(this.clockM, at(box(0.014, 0.145, 0.004, '#e4572e'), 0, 0, 0), SOLID, false);

    // Stockroom door, south end of the wall.
    const z = d - 0.85;
    const strips = Array.from({ length: 7 }, (_, i) => at(box(0.02, 1.95, 0.13, i % 2 ? '#dfeee6' : '#c2d8cd'), 0.02, 0.03, z - 0.42 + i * 0.14));
    solid.push(at(box(0.05, 2.08, 1.12, '#2f6f5e'), 0.0, 0, z), at(box(0.02, 2.0, 1.0, '#101c1a'), 0.02, 0, z), ...strips);
    const st = tex(40, 10, (c) => {
      c.fillStyle = '#e4572e';
      c.fillRect(0, 0, 40, 10);
      drawDots(c, 'STOCK', 6, 1, '#fff3d0');
    });
    part(this.root, at(card(0.7, 0.18), 0.03, 2.14, z, 0, Math.PI / 2), lit({ map: st }), false);

    // Notice board with paper on it, and a fire extinguisher that has seen things.
    solid.push(at(box(0.03, 0.55, 0.8, '#b98a4a'), 0.015, 1.42, 5.9), ...Array.from({ length: 5 }, (_, i) => at(box(0.012, 0.16, 0.13, ['#ffffff', '#ffe04a', '#ffd6e4', '#d6f0ff', '#ffffff'][i]), 0.036, 1.48 + (i % 2) * 0.24, 5.64 + i * 0.13, 0, 0, 0)));
    solid.push(at(join(loft([{ y: 0, r: 0.07 }, { y: 0.32, r: 0.07 }, { y: 0.38, r: 0.03 }], { c: '#d8301f', seg: 9 }), at(box(0.06, 0.04, 0.03, '#1a1d1f'), 0, 0.38, 0), tube([[0.02, 0.4, 0], [0.09, 0.32, 0.02], [0.08, 0.14, 0.02]], 0.012, { c: '#1a1d1f', seg: 4 })), 0.1, 0.5, d - 1.62));
  }

  /** Only the mirror can see the ceiling: dark, with the tubes burning in it. */
  private ceiling(): void {
    const { w, d } = this.spec;
    const c = new THREE.PlaneGeometry(w, d);
    c.rotateX(Math.PI / 2);
    c.translate(w / 2, WALL_H + 0.12, d / 2);
    const m = new THREE.Mesh(tint(c.toNonIndexed(), '#16302b'), new THREE.MeshBasicMaterial({ vertexColors: true }));
    m.layers.set(LAYER.TRUTH);
    this.root.add(m);
    const spots = tubeSpots(w, d);
    spots.forEach(([x, z]) => {
      const g = part(this.root, join(at(box(1.5, 0.05, 0.1, '#f4fff8'), x, WALL_H + 0.03, z - 0.09), at(box(1.5, 0.05, 0.1, '#f4fff8'), x, WALL_H + 0.03, z + 0.09)), glow(), false);
      g.layers.set(LAYER.TRUTH);
      this.tubeMeshes.push(g);
    });
  }

  private dressOutside(): void {
    const { w, d, sign, signColor } = this.spec;
    const o = this.outside;
    // Lightbox sign across the front.
    const W = 256;
    const H = 40;
    const st = tex(W, H, (c) => {
      c.fillStyle = '#fff6df';
      c.fillRect(0, 0, W, H);
      c.fillStyle = signColor;
      c.fillRect(0, 0, W, 4);
      c.fillRect(0, H - 4, W, 4);
      c.fillStyle = signColor;
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      let px = 29;
      c.font = signFont(px);
      while (c.measureText(sign).width > W - 16 && px > 10) c.font = signFont(--px);
      c.fillText(sign, W / 2, H / 2 + 1);
    });
    st.minFilter = THREE.NearestFilter;
    st.generateMipmaps = false;
    part(o, at(card(w + 0.1, 0.86), w / 2, 2.72, -0.36, 0, Math.PI), glow({ map: st }), false);
    part(o, join(at(box(w + 0.2, 0.96, 0.3, '#22332f'), w / 2, 2.67, -0.2), at(box(w + 0.6, 0.12, d + 0.7, '#1a2a27'), w / 2, 3.62, d / 2 - 0.1), at(box(w + 0.3, 0.9, 0.2, '#1a2a27'), w / 2, 2.72, d), at(box(0.2, 0.9, d, '#1a2a27'), w + 0.1, 2.72, d / 2), at(box(0.2, 0.9, d, '#1a2a27'), -0.1, 2.72, d / 2)));
    // The walls the diorama leaves out.
    const bk = lit({ map: wallTexture(this.spec.wall, this.spec.wallPal) });
    part(o, wall(w, d, 0, d, 0, WALL_H), lit({ map: bk.map!, side: THREE.DoubleSide }), false);
    part(o, wall(w, 0, w, d, 0, WALL_H), lit({ map: bk.map!, side: THREE.DoubleSide }), false);
    // Lit ceiling for the view in through the glass.
    const cg = new THREE.PlaneGeometry(w, d);
    cg.rotateX(Math.PI / 2);
    cg.translate(w / 2, WALL_H + 0.02, d / 2);
    part(o, tint(cg.toNonIndexed(), '#dcefe4'), glow(), false);
    // Tiled front beside and under the windows, gas bottles, a bench, a menu board.
    const front = pixels(32, 32, (x, y) => {
      const lx = x % 16;
      const ly = y % 16;
      const cx = Math.abs(lx - 8);
      const cy = Math.abs(ly - 8);
      if (lx === 0 || ly === 0) return '#bcd0c4';
      if (cx + cy < 3) return '#e8b52e';
      if (Math.abs(cx + cy - 6) < 1.2 || cx * cy > 24) return '#1f6f86';
      return tone('#f2f3e6', (hash(x >> 4, y >> 4, 3) - 0.5) * 0.1);
    }, true);
    const fm = lit({ map: front });
    for (const [a, b] of [[-0.2, DOOR_X - 1], [DOOR_X + 1, w + 0.2]] as const)
      part(o, at(card(b - a, 0.52, '#ffffff', [0, 0, (b - a) * 2.4, 1.25]), (a + b) / 2, 0, -0.18, 0, Math.PI), fm, false);
    part(o, join(
      ...[0, 1, 2].flatMap((i) => [at(loft([{ y: 0, r: 0.15 }, { y: 0.03, r: 0.16 }, { y: 0.46, r: 0.16 }, { y: 0.56, r: 0.07 }], { c: i === 1 ? '#e8892c' : '#2f86c8', seg: 10 }), w - 0.5 - i * 0.36, 0.02, -0.5), at(cyl(0.05, 0.05, 0.09, '#dfe5e2', 7), w - 0.5 - i * 0.36, 0.56, -0.5)]),
      at(box(1.2, 0.03, 0.03, '#c9d2d2'), w - 0.86, 0.72, -0.7), at(box(1.2, 0.03, 0.03, '#c9d2d2'), w - 0.86, 0.36, -0.7), ...[0, 1, 2, 3, 4, 5].map((i) => at(box(0.02, 0.74, 0.02, '#c9d2d2'), w - 0.28 - i * 0.232, 0, -0.7)),
    ));
    setLayer(o, LAYER.SHARED);
    o.visible = false;
  }

  setTill(s: string): void {
    const c = this.tillCanvas.getContext('2d')!;
    c.fillStyle = '#062019';
    c.fillRect(0, 0, 40, 12);
    const probe = s.slice(-6);
    drawDots(c, probe, 38 - probe.length * 6 + 2, 3, '#4dffb8');
    this.till.needsUpdate = true;
  }

  /** 0 shut, 1 open. */
  setDoor(k: number): void {
    this.leaves[0].position.x = DOOR_X - 0.5 - k * 0.86;
    this.leaves[1].position.x = DOOR_X + 0.5 + k * 0.86;
  }

  /** Minutes since midnight. */
  setClock(min: number): void {
    this.clockM.rotation.z = -((min % 60) / 60) * Math.PI * 2;
    this.clockH.rotation.z = -((min % 720) / 720) * Math.PI * 2;
  }

  setTubes(levels: number[]): void {
    this.tubeMeshes.forEach((m, i) => (m.material as THREE.MeshBasicMaterial).color.setScalar(0.05 + 1.5 * (levels[i] ?? 1) * world.uPower.value));
  }

  dispose(): void {
    this.root.traverse((o) => (o as THREE.Mesh).geometry?.dispose());
    this.root.removeFromParent();
  }
}

void ball;
void GLASS;
