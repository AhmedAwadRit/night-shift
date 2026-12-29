// Models for everything on sale, big and simple enough to read at 12 pixels wide.
import * as THREE from 'three';
import type { ProductId } from '../sim/data/products';
import { at, ball, box, curve, cyl, join, loft, paint, tube, type Geo } from './kit';
import { hash } from './textures';

const bag = (c: string, top: string, h = 0.27, w = 0.115, d = 0.07): Geo =>
  loft(
    [
      { y: 0, rx: w * 0.86, rz: d * 0.85, n: 4, c }, { y: 0.03, rx: w, rz: d, n: 3, c }, { y: h * 0.55, rx: w, rz: d * 1.05, n: 2.6, c },
      { y: h * 0.86, rx: w * 0.92, rz: d * 0.4, n: 3, c: top }, { y: h, rx: w * 0.98, rz: 0.012, n: 4, c: top },
    ],
    { seg: 10 },
  );

const BUILD: Record<ProductId, () => Geo> = {
  sandwich: () => {
    // Triangular wedge, crust at the back, filling at the front.
    const wedge = (y: number, h: number, c: string, k = 1) => {
      const g = loft([{ y: 0, r: 0.17 * k }, { y: h, r: 0.17 * k }], { seg: 3, c, flat: true, start: Math.PI / 2 });
      return at(g, 0, y, 0);
    };
    return at(join(wedge(0, 0.05, '#e9c27e'), wedge(0.05, 0.025, '#ffd23b', 1.06), wedge(0.075, 0.02, '#63b84a', 1.1), wedge(0.095, 0.02, '#e8503a', 1.02), wedge(0.115, 0.05, '#f3d79c')), 0, 0.13, 0, Math.PI / 2 - 0.12);
  },
  water: () => join(
    loft([{ y: 0, r: 0.052 }, { y: 0.02, r: 0.06 }, { y: 0.1, r: 0.055 }, { y: 0.13, r: 0.06 }, { y: 0.2, r: 0.058 }, { y: 0.25, r: 0.025 }], { c: '#8fdcff', seg: 8 }),
    loft([{ y: 0.09, r: 0.062 }, { y: 0.16, r: 0.063 }], { c: '#1f7fd6', seg: 8 }),
    at(cyl(0.026, 0.026, 0.035, '#f4f8fb', 7), 0, 0.25, 0),
  ),
  newspaper: () => join(
    box(0.25, 0.055, 0.2, '#e9e6da'),
    at(box(0.25, 0.012, 0.2, '#f7f4e8'), 0.006, 0.055, 0.004, 0, 0.05),
    at(box(0.2, 0.006, 0.035, '#1d1d22'), 0, 0.067, -0.065),
    at(box(0.09, 0.006, 0.08, '#6d7278'), -0.055, 0.067, 0.02),
    ...[0, 1, 2].map((i) => at(box(0.085, 0.006, 0.012, '#8d9196'), 0.052, 0.067, -0.01 + i * 0.03)),
  ),
  painkillers: () => join(
    box(0.17, 0.085, 0.085, '#ffffff'), at(box(0.172, 0.026, 0.087, '#e63a2e'), 0, 0.03, 0),
    at(at(box(0.16, 0.08, 0.08, '#ffffff'), 0, 0, 0, 0, 0.24), 0.01, 0.087, 0), at(at(box(0.163, 0.024, 0.083, '#e63a2e'), 0, 0.028, 0, 0, 0.24), 0.01, 0.087, 0),
  ),
  socks: () => {
    const sock = (x: number, ry: number) => {
      const g = tube(curve([[0, 0.27, -0.03], [0, 0.17, -0.03], [0, 0.075, -0.02], [0, 0.045, 0.05], [0, 0.045, 0.125]], 12), [0.05, 0.05, 0.048, 0.047, 0.046, 0.047, 0.05, 0.053, 0.053, 0.052, 0.05, 0.045, 0.028], { seg: 7, c: '#d43a34' });
      paint(g, (_x, y, z) => (y > 0.235 || z > 0.09 || (z < 0 && y < 0.06) ? '#fff1d2' : Math.floor(y * 24) % 2 ? '#fff1d2' : null));
      return at(g, x, 0, 0, 0, ry);
    };
    return join(sock(0.055, 0.14), sock(-0.055, -0.1));
  },
  bulb: () => join(
    at(box(0.15, 0.1, 0.15, '#2766c4'), 0, 0, 0), at(box(0.152, 0.03, 0.152, '#ffd23b'), 0, 0.04, 0),
    at(cyl(0.038, 0.04, 0.05, '#a9b2b8', 7), 0, 0.1, 0),
    at(ball(0.082, '#fff2a0', { seg: 9, rings: 6 }), 0, 0.215, 0),
  ),
  coffee: () => join(
    loft([{ y: 0, r: 0.052, c: '#f5efe2' }, { y: 0.07, r: 0.06, c: '#8a5a33' }, { y: 0.071, r: 0.066, c: '#8a5a33' }, { y: 0.15, r: 0.072, c: '#8a5a33' }, { y: 0.151, r: 0.068, c: '#f5efe2' }, { y: 0.19, r: 0.074, c: '#f5efe2' }], { seg: 10 }),
    at(loft([{ y: 0, r: 0.08 }, { y: 0.018, r: 0.078 }, { y: 0.03, r: 0.06 }], { c: '#2c2622', seg: 10 }), 0, 0.19, 0),
  ),
  crisps: () => join(bag('#ffc81f', '#e8401f', 0.28, 0.11, 0.07), at(ball(0.055, '#ffffff', { sz: 0.4 }), 0, 0.15, 0.062), at(ball(0.034, '#e8401f', { sz: 0.5 }), 0, 0.15, 0.078)),
  candles: () => join(
    ...[[-0.05, -0.02, 0.22], [0.0, 0.03, 0.27], [0.052, -0.015, 0.19], [-0.02, -0.055, 0.25], [0.035, 0.045, 0.21]].map(([x, z, h]) => join(at(cyl(0.024, 0.022, h, '#fff3d8', 7), x, 0, z), at(cyl(0.004, 0.003, 0.028, '#33271c', 4), x, h, z))),
    at(loft([{ y: 0, rx: 0.088, rz: 0.078 }, { y: 0.045, rx: 0.088, rz: 0.078 }], { c: '#d43a34', seg: 9 }), 0, 0.07, 0),
  ),
  fizz: () => loft([{ y: 0, r: 0.045, c: '#cfd6dc' }, { y: 0.015, r: 0.058, c: '#e81f4f' }, { y: 0.07, r: 0.058, c: '#e81f4f' }, { y: 0.071, r: 0.0585, c: '#ffffff' }, { y: 0.1, r: 0.0585, c: '#ffffff' }, { y: 0.101, r: 0.058, c: '#e81f4f' }, { y: 0.165, r: 0.058, c: '#e81f4f' }, { y: 0.185, r: 0.046, c: '#cfd6dc' }], { seg: 9 }),
  fishflakes: () => join(
    loft([{ y: 0, r: 0.075, c: '#ff7a1c' }, { y: 0.17, r: 0.075, c: '#ff7a1c' }], { seg: 10 }), loft([{ y: 0.05, r: 0.077 }, { y: 0.12, r: 0.077 }], { c: '#17508f', seg: 10 }),
    at(ball(0.036, '#ffd23b', { sx: 1.3, sz: 0.4 }), 0, 0.085, 0.075), at(cyl(0.079, 0.074, 0.035, '#ffd23b', 10), 0, 0.17, 0),
  ),
  salt: () => join(
    loft([{ y: 0, r: 0.066, c: '#1d58b8' }, { y: 0.075, r: 0.066, c: '#1d58b8' }, { y: 0.076, r: 0.067, c: '#ffffff' }, { y: 0.15, r: 0.067, c: '#ffffff' }, { y: 0.151, r: 0.066, c: '#1d58b8' }, { y: 0.22, r: 0.066, c: '#1d58b8' }], { seg: 10 }),
    at(box(0.036, 0.012, 0.03, '#d6dde3'), 0.02, 0.22, 0.01),
  ),
  plantfood: () => join(
    loft([{ y: 0, rx: 0.075, rz: 0.05, n: 3 }, { y: 0.15, rx: 0.075, rz: 0.05, n: 3 }, { y: 0.2, rx: 0.035, rz: 0.032 }, { y: 0.23, r: 0.028 }], { c: '#1f8f3e', seg: 10 }),
    at(cyl(0.032, 0.03, 0.04, '#ffffff', 8), 0, 0.225, 0), at(box(0.1, 0.085, 0.012, '#fff6cf'), 0, 0.035, 0.047),
    at(ball(0.03, '#3fbf4d', { sx: 0.5, sz: 0.3 }), 0.012, 0.085, 0.056, 0, 0, -0.6), at(ball(0.026, '#3fbf4d', { sx: 0.5, sz: 0.3 }), -0.014, 0.08, 0.056, 0, 0, 0.7),
  ),
  pickles: () => join(
    loft([{ y: 0, r: 0.066 }, { y: 0.015, r: 0.074 }, { y: 0.14, r: 0.074 }, { y: 0.17, r: 0.058 }], { c: '#a9c23a', seg: 10 }),
    ...Array.from({ length: 9 }, (_, i) => at(ball(0.026, '#f3f0cf', { seg: 6, rings: 4 }), Math.cos(i * 2.2) * 0.058, 0.035 + (i % 3) * 0.042, Math.sin(i * 2.2) * 0.058)),
    at(cyl(0.064, 0.064, 0.032, '#d9a52b', 10), 0, 0.17, 0),
  ),
  birdseed: () => join(bag('#e6c98c', '#2f8f4a', 0.29, 0.115, 0.075), at(ball(0.044, '#3f86d8', { sx: 1.25, sz: 0.4 }), 0, 0.14, 0.07), at(ball(0.022, '#3f86d8', { sz: 0.6 }), 0.05, 0.17, 0.066), at(box(0.026, 0.01, 0.012, '#ffb01f'), 0.078, 0.165, 0.062)),
  biscuits: () => join(
    loft([{ y: 0, r: 0.066, c: '#e9b45f' }, { y: 0.02, r: 0.068, c: '#c9252b' }, { y: 0.2, r: 0.068, c: '#c9252b' }, { y: 0.21, r: 0.066, c: '#e9b45f' }, { y: 0.24, r: 0.066, c: '#f4cb7e' }], { seg: 11 }),
    loft([{ y: 0.08, r: 0.07 }, { y: 0.145, r: 0.07 }], { c: '#fff2c4', seg: 11 }), at(ball(0.026, '#c9252b', { sz: 0.3 }), 0, 0.112, 0.068),
  ),
  ice: () => join(
    ...Array.from({ length: 12 }, (_, i) => at(box(0.075, 0.07, 0.075, i % 3 ? '#c9f0ff' : '#ffffff'), (hash(i, 1) - 0.5) * 0.14, 0.01 + Math.floor(i / 4) * 0.062, (hash(i, 2) - 0.5) * 0.1, hash(i, 3), hash(i, 4) * 3, hash(i, 5))),
    at(loft([{ y: 0, r: 0.05, c: '#8fd8ff' }, { y: 0.03, r: 0.018, c: '#1f6fd6' }, { y: 0.06, r: 0.05, c: '#bfeaff' }], { seg: 7 }), 0, 0.2, 0),
  ),
  peas: () => join(bag('#1fa03c', '#ffffff', 0.25, 0.125, 0.07), ...Array.from({ length: 7 }, (_, i) => at(ball(0.026, '#8ff05a', { seg: 6, rings: 4 }), (hash(i, 7) - 0.5) * 0.14, 0.05 + hash(i, 8) * 0.12, 0.066))),
  lolly: () => join(
    at(box(0.026, 0.1, 0.012, '#e9c890'), 0, 0, 0),
    loft([{ y: 0.09, rx: 0.052, rz: 0.03, c: '#ffd21f' }, { y: 0.15, rx: 0.05, rz: 0.03, c: '#ffd21f' }, { y: 0.151, rx: 0.05, rz: 0.03, c: '#ff7a1c' }, { y: 0.21, rx: 0.045, rz: 0.028, c: '#ff7a1c' }, { y: 0.211, rx: 0.045, rz: 0.028, c: '#f0244a' }, { y: 0.27, rx: 0.03, rz: 0.02, c: '#f0244a' }, { y: 0.29, rx: 0.01, rz: 0.008, c: '#f0244a' }], { seg: 9 }),
  ),
  chocolate: () => join(box(0.17, 0.24, 0.035, '#5b2a8c'), at(box(0.172, 0.05, 0.036, '#ffce3a'), 0, 0.19, 0), at(box(0.12, 0.035, 0.038, '#ffffff'), 0, 0.09, 0)),
  glue: () => join(
    at(box(0.17, 0.27, 0.014, '#ffde2e'), 0, 0, -0.03), at(box(0.17, 0.06, 0.016, '#1b1c22'), 0, 0.21, -0.03),
    loft([{ y: 0.02, rx: 0.045, rz: 0.008 }, { y: 0.12, rx: 0.04, rz: 0.03 }, { y: 0.145, r: 0.02 }], { c: '#ffffff', seg: 8 }), at(cyl(0.021, 0.012, 0.06, '#e8281f', 7), 0, 0.142, 0),
  ),
  milk: () => join(
    box(0.125, 0.18, 0.125, '#ffffff'), at(box(0.127, 0.06, 0.127, '#2f86e0'), 0, 0.04, 0), at(box(0.127, 0.06, 0.127, '#ffffff', 1, 0.08), 0, 0.18, 0), at(box(0.127, 0.03, 0.014, '#2f86e0'), 0, 0.235, 0),
  ),
  hotdog: () => join(
    at(loft([{ y: -0.12, r: 0.03 }, { y: -0.09, rx: 0.05, rz: 0.06 }, { y: 0.09, rx: 0.05, rz: 0.06 }, { y: 0.12, r: 0.03 }], { c: '#e2a352', seg: 9 }), 0, 0.06, 0, 0, 0, Math.PI / 2),
    at(loft([{ y: -0.15, r: 0.014 }, { y: -0.13, r: 0.03 }, { y: 0.13, r: 0.03 }, { y: 0.15, r: 0.014 }], { c: '#c2401f', seg: 8 }), 0, 0.1, 0.0, 0, 0, Math.PI / 2),
    tube(Array.from({ length: 11 }, (_, i): [number, number, number] => [-0.12 + i * 0.024, 0.132, i % 2 ? 0.016 : -0.016]), 0.008, { c: '#ffd21f', seg: 4 }),
  ),
  batteries: () => join(
    at(box(0.2, 0.27, 0.014, '#1d2a3c'), 0, 0, -0.03), at(box(0.2, 0.05, 0.016, '#29c4d6'), 0, 0.22, -0.03),
    ...[-0.066, -0.022, 0.022, 0.066].map((x) => join(at(loft([{ y: 0, r: 0.02, c: '#17181c' }, { y: 0.1, r: 0.02, c: '#17181c' }, { y: 0.101, r: 0.0205, c: '#e8892c' }, { y: 0.155, r: 0.02, c: '#e8892c' }], { seg: 7 }), x, 0.03, 0), at(cyl(0.008, 0.008, 0.012, '#dfe6ea', 5), x, 0.185, 0))),
  ),
  foil: () => join(
    at(box(0.27, 0.07, 0.075, '#e63a2e'), 0, 0, 0), at(box(0.2, 0.05, 0.077, '#ffffff'), 0, 0.01, 0),
    at(loft([{ y: -0.13, r: 0.034 }, { y: 0.13, r: 0.034 }], { c: '#dfeaf2', seg: 9, flat: true }), 0, 0.09, 0, 0, 0, Math.PI / 2),
    at(box(0.24, 0.004, 0.09, '#f7fcff'), 0, 0.108, 0.05, 0.5),
  ),
};

const cache = new Map<ProductId, Geo>();
export function goodsGeo(id: ProductId): Geo {
  let g = cache.get(id);
  if (!g) cache.set(id, (g = at(BUILD[id](), 0, 0, 0, 0, 0, 0, 1.28)));
  return g;
}

/** Frozen goods and the like sit lower and lie at odd angles. */
export const jumbled = (id: ProductId): boolean => id === 'ice' || id === 'peas' || id === 'lolly';
void THREE;
