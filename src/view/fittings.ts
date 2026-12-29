// Shop fittings and decor. Each builder returns its solid mesh plus the places
// where stock should stand, so the same data drives gameplay and picture.
import * as THREE from 'three';
import type { FixtureKind } from '../sim/data/fixtures';
import { at, ball, box, card, curve, cyl, ground, join, loft, shell, tris, tube, type Geo } from './kit';
import { glow, lit, SOLID, SOLID2 } from './lighting';
import { hash, tex, tone } from './textures';
import { node, part } from './actor';

export interface Fitting {
  root: THREE.Group;
  /** For each product place: positions of its units, first removed last. */
  slots: THREE.Vector3[][];
  /** Called every frame with elapsed time and whether the power is on. */
  tick?: (t: number, power: number, dt: number) => void;
  /** Machine progress 0..1, 1 = ready. */
  setProgress?: (p: number, count: number) => void;
}

let wireTex: THREE.CanvasTexture | undefined;
const wire = () => (wireTex ??= tex(16, 16, (c) => {
  c.clearRect(0, 0, 16, 16);
  c.fillStyle = '#e8efe9';
  for (let i = 0; i < 16; i += 4) c.fillRect(i, 0, 1, 16);
  c.fillRect(0, 0, 16, 1);
  c.fillRect(0, 15, 16, 1);
}, true));

let glassMat: THREE.MeshLambertMaterial | undefined;
export const GLASS = () => (glassMat ??= lit({ color: '#bfe9e2', transparent: true, opacity: 0.16, depthWrite: false, vertexColors: false, side: THREE.DoubleSide }));

const quad4 = (y: number, dx = 0.2, dz = 0.17): THREE.Vector3[] => [
  new THREE.Vector3(-dx, y, -dz), new THREE.Vector3(dx, y, -dz), new THREE.Vector3(-dx, y, dz), new THREE.Vector3(dx, y, dz),
];
const shift = (v: THREE.Vector3[], x: number) => v.map((p) => p.clone().setX(p.x + x));

/** Yellow and white shelf-edge labels along both long sides. */
function priceRail(w: number, y: number, z: number): Geo[] {
  const g: Geo[] = [];
  for (const s of [-1, 1]) {
    g.push(at(box(w - 0.06, 0.07, 0.02, '#d9e3dc'), 0, y, s * z));
    for (let x = -w / 2 + 0.25; x < w / 2; x += 0.5) {
      const k = hash(Math.round(x * 10), Math.round(y * 10), s + 3);
      g.push(at(box(0.2, 0.054, 0.012, k > 0.5 ? '#ffe04a' : '#ffffff'), x + (k - 0.5) * 0.1, y + 0.008, s * (z + 0.012)));
      g.push(at(box(0.1, 0.016, 0.006, '#22262a'), x + (k - 0.5) * 0.1 - 0.02, y + 0.022, s * (z + 0.02)));
    }
  }
  return g;
}

const B: Record<FixtureKind, () => Fitting> = {
  rack: () => {
    const root = new THREE.Group();
    const w = 1.92;
    const d = 0.78;
    part(root, ground(join(
      at(box(w, 0.17, d, '#2b5148'), 0, 0.02, 0),
      at(box(w + 0.02, 0.035, d + 0.02, '#eef4ef'), 0, 0.19, 0),
      at(box(w + 0.02, 0.035, d + 0.02, '#eef4ef'), 0, 0.62, 0),
      ...[-1, 1].flatMap((x) => [-1, 1].map((z) => at(box(0.045, 1.0, 0.045, '#dfe8e2'), x * (w / 2 - 0.02), 0.05, z * (d / 2 - 0.02)))),
      at(box(0.035, 0.42, d - 0.05, '#c9d6cf'), 0, 0.2, 0),
      ...priceRail(w, 0.168, d / 2), ...priceRail(w, 0.6, d / 2),
    ), 0, 0.5, 0.7));
    const wm = lit({ map: wire(), alphaTest: 0.5, side: THREE.DoubleSide });
    for (const z of [-1, 1]) {
      const g = card(w, 0.12, '#ffffff', [0, 0, 8, 0.5]);
      part(root, at(g, 0, 0.655, z * (d / 2)), wm);
    }
    for (const x of [-1, 1]) part(root, at(card(d, 0.34, '#ffffff', [0, 0, 4, 1]), x * (w / 2), 0.655, 0, 0, Math.PI / 2), wm);
    return { root, slots: [-0.48, 0.48].map((x) => shift([...quad4(0.225), ...quad4(0.655)], x)) };
  },

  stand: () => {
    const root = new THREE.Group();
    const c = '#c98a4b';
    const slat = (y: number) => [-1, 1].flatMap((s) => [at(box(0.8, 0.1, 0.03, tone(c, (hash(y * 10, s) - 0.5) * 0.2)), 0, y, s * 0.36), at(box(0.03, 0.1, 0.72, tone(c, (hash(y * 10, s + 5) - 0.5) * 0.2)), s * 0.385, y, 0)]);
    part(root, ground(join(
      ...[0.06, 0.2, 0.34, 0.48].flatMap(slat),
      at(box(0.76, 0.03, 0.7, '#a86f38'), 0, 0.42, 0),
      ...[-1, 1].flatMap((x) => [-1, 1].map((z) => at(box(0.06, 0.6, 0.06, '#8f5b2c'), x * 0.36, 0, z * 0.33))),
      at(box(0.26, 0.1, 0.014, '#ffe04a'), 0, 0.5, 0.39), at(box(0.14, 0.03, 0.01, '#22262a'), -0.02, 0.53, 0.4),
    ), 0, 0.5, 0.65));
    return { root, slots: [[...quad4(0.45, 0.17, 0.15), new THREE.Vector3(0, 0.74, -0.02), new THREE.Vector3(0.02, 0.74, 0.14)]] };
  },

  fridge: () => {
    const root = new THREE.Group();
    part(root, ground(join(
      at(box(0.86, 0.42, 0.84, '#f2f6f2'), 0, 0.02, 0),
      ...[0, 1, 2, 3].map((i) => at(box(0.6, 0.02, 0.012, '#9fb0a8'), 0, 0.1 + i * 0.05, 0.425)),
      at(box(0.8, 0.02, 0.78, '#dbe8e4'), 0, 0.92, 0),
      ...[-1, 1].flatMap((x) => [-1, 1].map((z) => at(box(0.05, 1.1, 0.05, '#e6eee9'), x * 0.405, 0.42, z * 0.395))),
      at(box(0.86, 0.2, 0.84, '#e4572e'), 0, 1.5, 0),
    ), 0, 0.4, 0.7));
    part(root, join(at(box(0.7, 0.1, 0.012, '#fff7df'), 0, 1.55, 0.425), at(box(0.012, 0.1, 0.7, '#fff7df'), 0.435, 1.55, 0), at(box(0.76, 0.02, 0.74, '#f4ffff'), 0, 1.475, 0)), glow());
    const gl = join(...[-1, 1].flatMap((s) => [at(card(0.78, 1.05), 0, 0.44, s * 0.4), at(card(0.76, 1.05), s * 0.41, 0.44, 0, 0, Math.PI / 2)]));
    const g = part(root, gl, GLASS(), false);
    g.renderOrder = 4;
    return { root, slots: [[...quad4(0.45, 0.18, 0.17), ...quad4(0.945, 0.18, 0.17)]] };
  },

  freezer: () => {
    const root = new THREE.Group();
    part(root, ground(join(
      loft([{ y: 0.03, rx: 0.93, rz: 0.4, n: 9 }, { y: 0.7, rx: 0.95, rz: 0.42, n: 9 }], { c: '#f4f8f8', seg: 24, capTop: false }),
      loft([{ y: 0.42, rx: 0.955, rz: 0.425, n: 9 }, { y: 0.54, rx: 0.957, rz: 0.427, n: 9 }], { c: '#2f86e0', seg: 24, capTop: false, capBottom: false }),
      at(box(1.7, 0.02, 0.68, '#bfe6f5'), 0, 0.4, 0),
      ...[-1, 1].flatMap((s) => [at(box(1.92, 0.05, 0.07, '#dfe9ea'), 0, 0.69, s * 0.385), at(box(0.09, 0.05, 0.84, '#dfe9ea'), s * 0.92, 0.69, 0)]),
      at(box(0.03, 0.05, 0.7, '#dfe9ea'), 0, 0.69, 0),
      ...Array.from({ length: 12 }, (_, i) => at(ball(0.05 + hash(i, 1) * 0.03, '#ffffff', { sy: 0.5, seg: 6, rings: 3 }), -0.85 + i * 0.155, 0.69, 0.34 * (i % 2 ? 1 : -1))),
    ), 0, 0.4, 0.72));
    const g = part(root, at(card(1.7, 0.66), 0, 0.73, 0.33, -Math.PI / 2), GLASS(), false);
    g.renderOrder = 4;
    return { root, slots: [-0.47, 0.47].map((x) => shift([...quad4(0.36, 0.2, 0.15), ...quad4(0.5, 0.17, 0.13)], x)) };
  },

  coffee: () => {
    const root = new THREE.Group();
    part(root, ground(join(
      at(box(0.86, 0.84, 0.78, '#7d4a2d'), 0, 0.02, 0),
      at(box(0.38, 0.66, 0.02, '#91583a'), -0.21, 0.1, 0.39), at(box(0.38, 0.66, 0.02, '#91583a'), 0.21, 0.1, 0.39),
      at(box(0.92, 0.05, 0.84, '#e9e4d6'), 0, 0.86, 0),
    ), 0, 0.5, 0.65));
    part(root, join(
      at(box(0.64, 0.5, 0.42, '#c9d2d2'), 0, 0.91, -0.12), at(box(0.66, 0.1, 0.52, '#e4572e'), 0, 1.36, -0.07), at(box(0.6, 0.04, 0.3, '#3a4245'), 0, 0.91, 0.2),
      at(box(0.56, 0.24, 0.02, '#20282a'), 0, 1.0, 0.1), at(cyl(0.05, 0.04, 0.09, '#20282a', 8), 0, 1.24, 0.17), at(box(0.04, 0.03, 0.16, '#1a1d1f'), 0, 1.25, 0.3),
      ...[0, 1, 2, 3].map((i) => at(cyl(0.05, 0.036, 0.12, '#f5efe2', 8), 0.22 - (i % 2) * 0.12, 1.46 + (i > 1 ? 0.06 : 0), -0.16)),
      tube([[-0.24, 1.3, 0.14], [-0.27, 1.12, 0.24], [-0.25, 1.02, 0.26]], 0.014, { c: '#f0f4f4', seg: 4 }),
    ));
    const lamp = part(root, at(ball(0.03, '#ffffff', { seg: 6, rings: 4 }), 0.22, 1.41, 0.2), glow({ color: '#2a2a2a' }), false);
    const bar = part(root, at(box(0.3, 0.035, 0.01, '#ffffff'), 0, 1.4, 0.195), glow({ color: '#ffb02e' }), false);
    const steam = Array.from({ length: 3 }, (_, i) => {
      const s = new THREE.Mesh(ball(0.05, '#ffffff', { seg: 6, rings: 4 }), glow({ transparent: true, opacity: 0.25 }));
      s.userData.o = i / 3;
      root.add(s);
      return s;
    });
    let prog = 0;
    let ready = 0;
    return {
      root,
      slots: [[new THREE.Vector3(0, 0.95, 0.19), new THREE.Vector3(0.19, 0.95, 0.2)]],
      setProgress: (p, n) => { prog = p; ready = n; },
      tick: (t, power) => {
        const m = lamp.material as THREE.MeshBasicMaterial;
        m.color.set(power < 0.5 ? '#1a1a1a' : ready ? '#3dff7a' : prog > 0 ? (Math.sin(t * 14) > 0 ? '#ffb02e' : '#5a3a10') : '#d8402a');
        bar.scale.x = Math.max(0.001, prog > 0 && !ready ? prog : ready ? 1 : 0);
        for (const s of steam) {
          const k = (t * 0.6 + s.userData.o) % 1;
          s.visible = ready > 0 || prog > 0.3;
          s.position.set(Math.sin(t * 2 + s.userData.o * 9) * 0.04, 1.2 + k * 0.4, 0.2);
          s.scale.setScalar(0.5 + k * 1.2);
          (s.material as THREE.MeshBasicMaterial).opacity = (1 - k) * 0.28;
        }
      },
    };
  },

  grill: () => {
    const root = new THREE.Group();
    part(root, ground(join(
      at(box(0.86, 0.84, 0.78, '#c23a26'), 0, 0.02, 0), at(box(0.7, 0.3, 0.02, '#fff0cf'), 0, 0.34, 0.39), at(box(0.44, 0.09, 0.01, '#c23a26'), 0, 0.45, 0.402),
      at(box(0.92, 0.05, 0.84, '#dfe5e2'), 0, 0.86, 0), at(box(0.8, 0.1, 0.62, '#aeb8b8'), 0, 0.91, 0),
    ), 0, 0.5, 0.65));
    const rollers = Array.from({ length: 6 }, (_, i) => part(root, at(loft([{ y: -0.35, r: 0.028 }, { y: 0.35, r: 0.028 }], { c: '#eef3f3', seg: 6, flat: true }), 0, 0, 0, 0, 0, Math.PI / 2)));
    rollers.forEach((r, i) => r.position.set(0, 1.03, -0.22 + i * 0.09));
    part(root, join(at(box(0.8, 0.03, 0.5, '#e9eeee'), 0, 1.36, -0.04), ...[-1, 1].map((s) => at(box(0.03, 0.36, 0.03, '#aeb8b8'), s * 0.38, 1.0, -0.27))));
    const heat = part(root, at(box(0.7, 0.012, 0.36, '#ff9a4a'), 0, 1.345, -0.04), glow(), false);
    const g = part(root, join(at(card(0.8, 0.35), 0, 1.0, 0.22, -0.25), ...[-1, 1].map((s) => at(card(0.46, 0.34), s * 0.4, 1.01, -0.04, 0, Math.PI / 2))), GLASS(), false);
    g.renderOrder = 4;
    const lamp = part(root, at(ball(0.03, '#ffffff', { seg: 6, rings: 4 }), 0.33, 0.955, 0.33), glow({ color: '#2a2a2a' }), false);
    let prog = 0;
    let ready = 0;
    return {
      root,
      slots: [[new THREE.Vector3(0, 0.99, -0.15), new THREE.Vector3(0, 0.99, 0.0), new THREE.Vector3(0, 0.99, 0.14)]],
      setProgress: (p, n) => { prog = p; ready = n; },
      tick: (t, power) => {
        rollers.forEach((r) => (r.rotation.x = t * 1.4 * power));
        (heat.material as THREE.MeshBasicMaterial).color.setScalar(power < 0.5 ? 0.12 : 0.9 + Math.sin(t * 5) * 0.05);
        (lamp.material as THREE.MeshBasicMaterial).color.set(power < 0.5 ? '#1a1a1a' : ready ? '#3dff7a' : prog > 0 ? (Math.sin(t * 14) > 0 ? '#ffb02e' : '#5a3a10') : '#d8402a');
      },
    };
  },

  plant: () => {
    const root = new THREE.Group();
    part(root, join(loft([{ y: 0, r: 0.17 }, { y: 0.3, r: 0.23 }, { y: 0.34, r: 0.24 }, { y: 0.35, r: 0.2 }], { c: '#d8693a', seg: 10 }), at(cyl(0.2, 0.2, 0.01, '#3a2a1c', 10), 0, 0.33, 0)));
    const leaves = node(root, 0, 0.3, 0);
    part(leaves, join(...Array.from({ length: 11 }, (_, i) => {
      const a = i * 2.4;
      const h = 0.2 + i * 0.075;
      const L = 0.36 - i * 0.012;
      const g = tris([[0, 0, 0], [-0.1, 0.05, L * 0.45], [0.1, 0.05, L * 0.45], [0, 0.03, L], [0, -0.01, L * 0.5]], [[0, 1, 4], [0, 4, 2], [1, 3, 4], [4, 3, 2]], i % 3 ? '#2f8a45' : '#48ad58');
      return at(at(g, 0, 0, 0, -0.5), 0, h, 0, 0, a);
    }), tube([[0, 0, 0], [0.02, 0.5, 0.01], [0, 1.0, 0]], [0.03, 0.022, 0.01], { c: '#5a4a2c', seg: 5 })), SOLID2);
    return { root, slots: [], tick: (t) => { leaves.rotation.z = Math.sin(t * 0.8) * 0.015; } };
  },

  cactus: () => {
    const root = new THREE.Group();
    const rib = (a: number) => 1 + 0.1 * Math.cos(a * 8);
    part(root, join(
      loft([{ y: 0, r: 0.16 }, { y: 0.24, r: 0.21 }, { y: 0.27, r: 0.21 }], { c: '#3f7fc0', seg: 9 }),
      loft([{ y: 0.24, r: 0.12 }, { y: 0.5, r: 0.14 }, { y: 0.86, r: 0.13 }, { y: 0.96, r: 0.05 }], { c: '#3f9b4a', seg: 16, warp: rib }),
      tube(curve([[0.1, 0.5, 0], [0.26, 0.52, 0], [0.28, 0.74, 0]], 6), [0.06, 0.065, 0.065, 0.06, 0.06, 0.055, 0.03], { c: '#46a852', seg: 7 }),
      tube(curve([[-0.1, 0.62, 0], [-0.24, 0.63, 0], [-0.25, 0.84, 0]], 6), [0.055, 0.06, 0.06, 0.055, 0.055, 0.05, 0.025], { c: '#46a852', seg: 7 }),
      ...Array.from({ length: 5 }, (_, i) => at(ball(0.035, '#ff5fa0', { sy: 1.4, seg: 5, rings: 3 }), Math.cos(i * 1.26) * 0.04, 0.99, Math.sin(i * 1.26) * 0.04)),
    ));
    return { root, slots: [] };
  },

  bench: () => {
    const root = new THREE.Group();
    part(root, ground(join(
      ...[-0.17, 0, 0.17].map((z, i) => at(box(1.8, 0.05, 0.14, i % 2 ? '#c98a4b' : '#b97a3c'), 0, 0.42, z)),
      ...[-0.7, 0.7].flatMap((x) => [at(box(0.07, 0.42, 0.4, '#2b5148'), x, 0, 0), at(box(0.12, 0.03, 0.5, '#2b5148'), x, 0, 0)]),
    ), 0, 0.4, 0.6));
    return { root, slots: [] };
  },

  lamp: () => {
    const root = new THREE.Group();
    part(root, join(at(cyl(0.18, 0.16, 0.04, '#b98a2e', 10), 0, 0, 0), tube([[0, 0.02, 0], [0, 1.2, 0]], 0.018, { c: '#d9a83c', seg: 5 })));
    const sh = part(root, shell([{ y: 1.12, r: 0.24, c: '#ffdf9a' }, { y: 1.45, r: 0.15, c: '#ffc861' }], 0, Math.PI * 2, 12, { both: true }), glow());
    return { root, slots: [], tick: (_t, p) => (sh.material as THREE.MeshBasicMaterial).color.setScalar(0.15 + 0.95 * p) };
  },

  umbrellas: () => {
    const root = new THREE.Group();
    const um = (x: number, z: number, c: string, a: number) => at(join(
      loft([{ y: 0.05, r: 0.01 }, { y: 0.15, r: 0.03 }, { y: 0.55, r: 0.055 }, { y: 0.6, r: 0.02 }], { c, seg: 6, flat: true }),
      tube(curve([[0, 0.58, 0], [0, 0.76, 0], [0.03, 0.82, 0], [0.07, 0.78, 0]], 6), 0.013, { c: '#4a3220', seg: 4 }),
    ), x, 0.02, z, 0.1, a, 0.12);
    part(root, join(
      shell([{ y: 0, r: 0.2, c: '#2b5148' }, { y: 0.46, r: 0.23, c: '#3b6b5f' }], 0, Math.PI * 2, 10, { both: true }), at(cyl(0.2, 0.2, 0.02, '#1b322d', 10), 0, 0, 0),
      um(0.08, 0.05, '#d8402a', 0), um(-0.09, 0.03, '#2f6fb8', 2), um(0.02, -0.1, '#e8b52e', 4),
    ), SOLID2);
    return { root, slots: [] };
  },

  gumball: () => {
    const root = new THREE.Group();
    const cols = ['#ff3b3b', '#ffd21f', '#3b8bff', '#35c45a', '#ff8ad0', '#ffffff'];
    part(root, join(
      at(cyl(0.19, 0.16, 0.05, '#a8261c', 10), 0, 0, 0), at(cyl(0.05, 0.05, 0.4, '#c9d2d2', 8), 0, 0.05, 0), at(box(0.26, 0.24, 0.26, '#d8301f'), 0, 0.42, 0), at(box(0.1, 0.08, 0.03, '#e9eeee'), 0, 0.5, 0.135),
      at(cyl(0.12, 0.05, 0.08, '#d8301f', 10), 0, 1.02, 0),
      ...Array.from({ length: 34 }, (_, i) => { const a = i * 2.4; const y = 0.7 + (i / 34) * 0.22; const r = Math.sqrt(Math.max(0, 0.0324 - Math.pow(y - 0.85, 2))) * (0.6 + 0.35 * hash(i, 2)); return at(ball(0.034, cols[i % 6], { seg: 6, rings: 4 }), Math.cos(a) * r, y, Math.sin(a) * r); }),
    ));
    const g = part(root, at(ball(0.2, '#ffffff', { seg: 10, rings: 7 }), 0, 0.85, 0), GLASS(), false);
    g.renderOrder = 4;
    return { root, slots: [] };
  },

  heater: () => {
    const root = new THREE.Group();
    part(root, join(at(box(0.5, 0.05, 0.3, '#2b5148'), 0, 0, 0), at(box(0.06, 0.2, 0.06, '#2b5148'), 0, 0.04, 0), shell([{ y: 0, r: 0.26, c: '#dfe8e2' }, { y: 0.02, r: 0.26, c: '#dfe8e2' }], 0, 6.3, 12).rotateX(Math.PI / 2).translate(0, 0.42, 0.06), at(loft([{ y: 0, r: 0.25 }, { y: 0.14, r: 0.2 }], { c: '#e4572e', seg: 12 }), 0, 0.42, -0.08, Math.PI / 2)));
    const fan = node(root, 0, 0.42, 0.075);
    part(fan, join(...[0, 1, 2, 3].map((i) => at(at(box(0.09, 0.2, 0.012, '#f4f8f8', 1.5), 0, 0.02, 0, 0, 0.5), 0, 0, 0, 0, 0, (i * Math.PI) / 2)), at(ball(0.045, '#ffd21f'), 0, 0, 0.02)));
    return { root, slots: [], tick: (_t, p, dt) => { fan.rotation.z += dt * 22 * p; } };
  },

  aquarium: () => {
    const root = new THREE.Group();
    part(root, ground(join(at(box(1.8, 0.55, 0.66, '#7d4a2d'), 0, 0.02, 0), at(box(0.82, 0.42, 0.02, '#91583a'), -0.43, 0.08, 0.335), at(box(0.82, 0.42, 0.02, '#91583a'), 0.43, 0.08, 0.335)), 0, 0.5, 0.65));
    part(root, join(at(box(1.7, 0.06, 0.56, '#ffcf8a'), 0, 0.58, 0), at(box(1.76, 0.05, 0.62, '#1f2a30'), 0, 1.24, 0), ...[-1, 1].flatMap((x) => [-1, 1].map((z) => at(box(0.03, 0.66, 0.03, '#1f2a30'), x * 0.86, 0.58, z * 0.285))),
      at(ball(0.14, '#8a93a0', { sy: 0.7, flat: true }), -0.5, 0.66, 0), at(ball(0.1, '#6f7884', { sy: 0.8, flat: true }), -0.32, 0.65, 0.08), ...[0.4, 0.52, 0.62, -0.66].map((x, i) => tube(curve([[x, 0.62, 0.05 - i * 0.05], [x + 0.04, 0.8, 0], [x - 0.03, 0.98 + i * 0.03, 0.02]], 5), [0.03, 0.028, 0.024, 0.02, 0.014, 0.004], { c: i % 2 ? '#3fbf4d' : '#8fe05a', seg: 4 }))));
    part(root, at(box(1.7, 0.012, 0.56, '#dffcff'), 0, 1.225, 0), glow(), false);
    const water = part(root, at(box(1.7, 0.6, 0.56, '#36c6e8'), 0, 0.6, 0), lit({ transparent: true, opacity: 0.3, depthWrite: false }), false);
    water.renderOrder = 3;
    const fish = Array.from({ length: 5 }, (_, i) => {
      const f = node(root);
      const c = ['#ff7a1c', '#ffd21f', '#ff4f8a', '#f4f8ff', '#ff7a1c'][i];
      part(f, join(at(ball(0.05, c, { sx: 0.5, sy: 0.8, sz: 1.5, seg: 7 }), 0, 0, 0), tris([[0, 0, -0.06], [0, 0.05, -0.13], [0, -0.05, -0.13]], [[0, 1, 2]], c)), SOLID2);
      return f;
    });
    return { root, slots: [], tick: (t) => fish.forEach((f, i) => { const s = 0.35 + i * 0.07; const a = t * s + i * 1.7; f.position.set(Math.sin(a) * 0.68, 0.78 + i * 0.075 + Math.sin(t + i) * 0.03, Math.cos(a * 1.3) * 0.16); f.rotation.y = Math.cos(a) > 0 ? Math.PI / 2 : -Math.PI / 2; }) };
  },

  cat: () => {
    const root = new THREE.Group();
    part(root, loft([{ y: 0.0, r: 0.34 }, { y: 0.09, r: 0.38 }, { y: 0.15, r: 0.33 }, { y: 0.11, r: 0.2 }], { c: '#d8402a', seg: 12 }));
    const b = node(root, 0, 0.1, 0);
    const f = '#e8963c';
    part(b, join(at(ball(0.2, f, { sx: 1.25, sy: 0.72, sz: 1.0, seg: 9 }), 0, 0.12, -0.02), at(ball(0.13, '#fff0dc', { sx: 1.1, sy: 0.5, sz: 0.6 }), 0.04, 0.09, 0.12), tube(curve([[-0.22, 0.08, -0.04], [-0.24, 0.07, 0.16], [-0.02, 0.06, 0.25], [0.14, 0.07, 0.22]], 7), [0.045, 0.045, 0.045, 0.042, 0.04, 0.036, 0.032, 0.02], { cs: [f, '#b8621c', f, '#b8621c', f, '#b8621c', f, '#fff0dc'], seg: 6 })));
    const h = node(b, 0.2, 0.17, 0.08);
    part(h, join(ball(0.11, f, { sy: 0.88, seg: 8 }), ...[-1, 1].map((s) => at(loft([{ y: 0, rx: 0.04, rz: 0.02 }, { y: 0.075, r: 0.004 }], { c: '#b8621c', seg: 4 }), s * 0.06, 0.07, 0, 0, 0, -s * 0.25)), at(ball(0.045, '#fff0dc', { sy: 0.7 }), 0, -0.03, 0.08), at(ball(0.012, '#ff7f8f'), 0, -0.012, 0.122), ...[-1, 1].map((s) => at(box(0.04, 0.01, 0.01, '#3a1d0c'), s * 0.045, 0.012, 0.1, 0, 0, s * 0.2))));
    return { root, slots: [], tick: (t) => { b.scale.y = 1 + Math.sin(t * 1.4) * 0.03; h.rotation.z = Math.sin(t * 0.3) * 0.06; } };
  },

  jukebox: () => {
    const root = new THREE.Group();
    part(root, ground(join(loft([{ y: 0.02, rx: 0.42, rz: 0.3, n: 6 }, { y: 0.9, rx: 0.42, rz: 0.3, n: 6 }, { y: 1.22, rx: 0.38, rz: 0.28, n: 4 }, { y: 1.42, rx: 0.2, rz: 0.24, n: 3 }], { c: '#8a2f1c', seg: 16 }), at(box(0.5, 0.34, 0.03, '#2a1a14'), 0, 0.14, 0.3), ...[0, 1, 2, 3, 4].map((i) => at(box(0.035, 0.3, 0.02, '#e8b52e'), -0.18 + i * 0.09, 0.16, 0.315)), at(box(0.56, 0.12, 0.05, '#e9e4d6'), 0, 0.62, 0.3, -0.4)), 0, 0.5, 0.7));
    const arc = part(root, join(tube(curve([[-0.36, 0.1, 0.3], [-0.36, 0.9, 0.3], [-0.24, 1.26, 0.28], [0, 1.38, 0.26], [0.24, 1.26, 0.28], [0.36, 0.9, 0.3], [0.36, 0.1, 0.3]], 20), 0.035, { c: '#ffffff', seg: 6 })), glow({ color: '#ffb02e' }), false);
    const disc = part(root, at(cyl(0.17, 0.17, 0.015, '#15151a', 14), 0, 0, 0, Math.PI / 2), SOLID);
    disc.position.set(0, 1.0, 0.31);
    part(root, at(cyl(0.05, 0.05, 0.02, '#ffd21f', 10), 0, 1.0, 0.325, Math.PI / 2));
    return { root, slots: [], tick: (t, p) => { (arc.material as THREE.MeshBasicMaterial).color.setHSL((t * 0.05) % 1, 0.9, 0.12 + 0.46 * p); disc.rotation.z = -t * 3 * p; } };
  },

  claw: () => {
    const root = new THREE.Group();
    part(root, ground(join(at(box(0.88, 0.72, 0.84, '#e4572e'), 0, 0.02, 0), at(box(0.5, 0.26, 0.02, '#1f2a30'), -0.1, 0.12, 0.42), at(box(0.7, 0.05, 0.2, '#fff0cf'), 0, 0.72, 0.42), at(cyl(0.012, 0.012, 0.1, '#22262a', 5), -0.18, 0.76, 0.44), at(ball(0.035, '#ff2f2f'), -0.18, 0.88, 0.44), at(cyl(0.04, 0.04, 0.03, '#ffd21f', 8), 0.16, 0.77, 0.44), at(box(0.9, 0.26, 0.86, '#ffd21f'), 0, 1.68, 0), ...[-1, 1].flatMap((x) => [-1, 1].map((z) => at(box(0.05, 0.98, 0.05, '#f2f6f2'), x * 0.41, 0.72, z * 0.39))),
      ...Array.from({ length: 16 }, (_, i) => at(join(ball(0.1, ['#ff8ad0', '#7fd0ff', '#ffd21f', '#9be06a', '#ffffff'][i % 5], { seg: 7 }), at(ball(0.035, '#2a2a30'), 0.03, 0.03, 0.08)), (hash(i, 1) - 0.5) * 0.6, 0.8 + hash(i, 2) * 0.12, (hash(i, 3) - 0.5) * 0.56))), 0, 0.5, 0.7));
    part(root, join(at(box(0.7, 0.14, 0.012, '#d8301f'), 0, 1.74, 0.435), at(box(0.78, 0.015, 0.74, '#ffffff'), 0, 1.67, 0)), glow());
    const g = part(root, join(...[-1, 1].flatMap((s) => [at(card(0.8, 0.94), 0, 0.74, s * 0.4), at(card(0.76, 0.94), s * 0.42, 0.74, 0, 0, Math.PI / 2)])), GLASS(), false);
    g.renderOrder = 4;
    const claw = node(root, 0, 1.6, 0);
    part(claw, join(tube([[0, 0.05, 0], [0, -0.28, 0]], 0.01, { c: '#22262a', seg: 4 }), at(ball(0.05, '#c9d2d2'), 0, -0.3, 0), ...[0, 1, 2].map((i) => { const a = i * 2.09; return tube([[Math.cos(a) * 0.03, -0.32, Math.sin(a) * 0.03], [Math.cos(a) * 0.1, -0.38, Math.sin(a) * 0.1], [Math.cos(a) * 0.05, -0.47, Math.sin(a) * 0.05]], 0.014, { c: '#c9d2d2', seg: 4 }); })));
    return { root, slots: [], tick: (t) => { claw.position.x = Math.sin(t * 0.4) * 0.24; claw.position.z = Math.cos(t * 0.31) * 0.2; } };
  },

  photobooth: () => {
    const root = new THREE.Group();
    part(root, ground(join(at(box(1.86, 1.86, 0.06, '#f2f6f2'), 0, 0.02, -0.38), at(box(0.7, 1.86, 0.8, '#2f6f5e'), -0.57, 0.02, 0), at(box(0.06, 1.86, 0.8, '#2f6f5e'), 0.89, 0.02, 0), at(box(1.9, 0.14, 0.86, '#2f6f5e'), 0, 1.86, 0), at(cyl(0.15, 0.15, 0.42, '#d8a83c', 10), 0.4, 0.02, -0.05), at(box(0.24, 0.34, 0.02, '#1f2a30'), -0.57, 1.05, 0.41), ...[0, 1, 2, 3].map((i) => at(box(0.13, 0.1, 0.02, ['#c98f63', '#7fd0ff', '#ffd21f', '#ff8ad0'][i]), -0.32, 0.6 + i * 0.13, 0.41))), 0, 0.5, 0.7));
    part(root, at(box(1.5, 0.1, 0.02, '#fff7df'), 0, 1.88, 0.435), glow());
    const cur = tris([], [], '#fff');
    void cur;
    const c = shell(Array.from({ length: 2 }, (_, i) => ({ y: 0.55 + i * 1.28, r: 1, c: i ? '#e4572e' : '#b83f1c' })), 0, 1, 14, { both: true });
    const p = c.attributes.position;
    for (let i = 0; i < p.count; i++) { const a = Math.atan2(p.getZ(i), p.getX(i)); p.setX(i, 0.36 + a * 0.48); p.setZ(i, 0.36 + Math.sin(a * 40) * 0.03); }
    c.computeVertexNormals();
    part(root, c, SOLID2);
    return { root, slots: [] };
  },
};

export function buildFitting(kind: FixtureKind): Fitting {
  return B[kind]();
}
