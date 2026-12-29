// Small models of the improvements, only ever seen in the wholesaler's list.
import type { UpgradeId } from '../sim/data/upgrades';
import { goodsGeo } from './goods';
import { at, ball, box, cyl, join, loft, tube, type Geo } from './kit';
import { hash } from './textures';

const crate = (c = '#c98a4b'): Geo => join(
  ...[0.02, 0.15].flatMap((y) => [-1, 1].flatMap((s) => [at(box(0.56, 0.1, 0.03, c), 0, y, s * 0.19), at(box(0.03, 0.1, 0.38, '#b97a3e'), s * 0.27, y, 0)])),
  at(box(0.54, 0.02, 0.36, '#a86f38'), 0, 0, 0),
  ...Array.from({ length: 6 }, (_, i) => at(box(0.13, 0.17 + hash(i, 3) * 0.07, 0.13, ['#e4572e', '#2766c4', '#ffd21f', '#4fd07a', '#ffffff', '#ff5fa0'][i]), -0.17 + (i % 3) * 0.17, 0.03, -0.08 + Math.floor(i / 3) * 0.15, 0, hash(i, 1) * 0.4)),
);

const TILE = [['#dfe3d2', '#3f7a68'], ['#dfe2d8', '#4f8a78'], ['#eef0ea', '#a9b8b0']];

export function upgradeGeo(id: UpgradeId, level: number): Geo {
  const n = level;
  switch (id) {
    case 'floor': {
      const [a, b] = TILE[Math.min(2, n)];
      const g: Geo[] = [];
      for (let i = 0; i < 4; i++) g.push(at(box(0.46, 0.05, 0.46, i % 3 ? b : a), (i % 2 ? 0.24 : -0.24), 0, i < 2 ? -0.24 : 0.24));
      // A leaning spare, with the light on it.
      g.push(at(box(0.46, 0.05, 0.46, a), 0.05, 0.28, -0.3, 1.15), at(box(0.08, 0.052, 0.4, '#ffffff'), -0.06, 0.281, -0.3, 1.15, 0.35));
      if (n === 1) for (let i = 0; i < 26; i++) g.push(at(box(0.05, 0.004, 0.04, ['#c8713f', '#4f8a78', '#f3f0e4'][i % 3]), (hash(i, 1) - 0.5) * 0.9, 0.051, (hash(i, 2) - 0.5) * 0.9, 0, hash(i, 3) * 3));
      if (n === 2) for (let i = 0; i < 5; i++) g.push(tube([[-0.45 + i * 0.16, 0.053, -0.45], [-0.3 + i * 0.13, 0.053, -0.05], [-0.4 + i * 0.2, 0.053, 0.45]], 0.007, { c: '#8fa198', seg: 3 }));
      return join(g);
    }
    case 'mop':
      if (n === 0) return join(tube([[0, 0.08, 0], [0.1, 1.15, -0.12]], 0.022, { c: '#c79a5b', seg: 6 }), at(box(0.78, 0.05, 0.14, '#2766c4'), 0, 0.06, 0), ...Array.from({ length: 13 }, (_, i) => tube([[-0.36 + i * 0.06, 0.07, 0.02], [-0.37 + i * 0.062, 0.03, 0.12], [-0.38 + i * 0.064, 0.015, 0.24]], [0.03, 0.035, 0.022], { c: i % 2 ? '#eef0e6' : '#cfd6cc', seg: 4 })));
      return join(
        loft([{ y: 0, r: 0.38 }, { y: 0.05, r: 0.4 }, { y: 0.09, r: 0.38 }], { c: '#dfe5e2', seg: 16 }), at(loft([{ y: 0, r: 0.34 }, { y: 0.16, r: 0.3 }, { y: 0.24, r: 0.16 }], { c: '#e4572e', seg: 14 }), 0, 0.09, 0),
        tube([[0, 0.3, 0], [0.05, 0.75, -0.22], [0.06, 1.1, -0.38]], 0.03, { c: '#9aa7a4', seg: 6 }), at(box(0.46, 0.05, 0.06, '#22332f'), 0.06, 1.1, -0.38), at(box(0.16, 0.1, 0.1, '#22332f'), 0.06, 0.98, -0.33),
      );
    case 'basket': {
      const s = n ? 1.22 : 1;
      const c = n ? '#2766c4' : '#e4572e';
      const g: Geo[] = [at(box(0.56 * s, 0.03, 0.38 * s, c), 0, 0.02, 0)];
      for (let i = 0; i < 9; i++) for (const e of [-1, 1]) g.push(at(box(0.022, 0.34, 0.022, c), (-0.28 + i * 0.07) * s, 0.02, e * 0.2 * s, e * 0.12));
      for (let i = 0; i < 6; i++) for (const e of [-1, 1]) g.push(at(box(0.022, 0.34, 0.022, c), e * 0.29 * s, 0.02, (-0.17 + i * 0.068) * s, 0, 0, -e * 0.12));
      for (const y of [0.18, 0.36]) for (const e of [-1, 1]) g.push(at(box(0.66 * s, 0.035, 0.03, c), 0, y, e * (0.2 + y * 0.12) * s), at(box(0.03, 0.035, 0.46 * s, c), e * (0.29 + y * 0.12) * s, y, 0));
      g.push(tube([[-0.33 * s, 0.38, 0], [-0.26 * s, 0.62, 0.05], [0.26 * s, 0.62, 0.05], [0.33 * s, 0.38, 0]], 0.022, { c: '#22332f', seg: 5 }));
      g.push(at(goodsGeo('socks').clone(), -0.12, 0.05, 0, 0, 0.3), at(goodsGeo('candles').clone(), 0.14, 0.05, 0.02, 0, -0.2));
      if (n) g.push(at(goodsGeo('biscuits').clone(), 0.02, 0.05, -0.12));
      return join(g);
    }
    case 'mat': {
      const L = n ? 1.5 : 0.9;
      return join(
        at(box(L, 0.05, 0.62, '#22332f'), 0, 0, 0), at(box(L - 0.1, 0.03, 0.52, '#8a6a42'), 0, 0.045, 0),
        ...Array.from({ length: Math.round(L * 42) }, (_, i) => at(box(0.03, 0.05, 0.03, i % 3 ? '#a07c4e' : '#74572f'), (hash(i, 1) - 0.5) * (L - 0.14), 0.06, (hash(i, 2) - 0.5) * 0.46)),
        ...[-1, 1].map((e) => at(box(L - 0.18, 0.055, 0.04, '#e4572e'), 0, 0.055, e * 0.18)),
      );
    }
    case 'backbar': {
      const g: Geo[] = [at(box(1.1, 0.9, 0.05, '#8fb8a4'), 0, 0, -0.22), at(box(1.1, 0.06, 0.38, '#c98a4b'), 0, 0.28, 0), at(box(0.05, 0.22, 0.3, '#8a5a2e'), -0.42, 0.07, -0.05), at(box(0.05, 0.22, 0.3, '#8a5a2e'), 0.42, 0.07, -0.05)];
      for (let i = 0; i <= Math.min(2, n); i++) g.push(at(goodsGeo((['candles', 'biscuits', 'pickles'] as const)[i]).clone(), -0.32 + i * 0.32, 0.34, 0.02));
      return join(g);
    }
    case 'deep': {
      const g: Geo[] = [at(box(0.72, 0.03, 1.05, '#e9eeee'), 0, 0.12, 0), ...[-1, 1].flatMap((a) => [-1, 1].map((b) => at(box(0.04, 0.62, 0.04, '#b9c6c4'), a * 0.36, 0, b * 0.52)))];
      for (let i = 0; i < 8; i++) g.push(at(goodsGeo('fishflakes').clone(), i % 2 ? 0.16 : -0.16, 0.15, 0.4 - Math.floor(i / 2) * 0.26));
      g.push(at(box(0.72, 0.07, 0.02, '#ffe14a'), 0, 0.09, 0.535));
      return join(g);
    }
    case 'flap':
      return join(
        at(box(0.7, 0.72, 0.6, '#c8553d'), -0.52, 0, 0), at(box(0.76, 0.06, 0.68, '#f1eee2'), -0.52, 0.72, 0), at(box(0.5, 0.72, 0.6, '#c8553d'), 0.68, 0, 0), at(box(0.56, 0.06, 0.68, '#f1eee2'), 0.68, 0.72, 0),
        at(box(0.05, 0.6, 0.66, '#f1eee2'), 0.4, 0.78, 0, 0, 0, -0.12), at(box(0.42, 0.02, 0.5, '#22332f'), 0.14, 0, 0),
      );
    case 'brew':
      return join(at(goodsGeo('coffee').clone(), -0.17, 0, 0.05), at(goodsGeo('coffee').clone(), 0.17, 0, -0.02), at(box(0.8, 0.03, 0.44, '#9aa7a4'), 0, -0.03, 0));
    case 'trolley':
      return join(
        at(box(1.05, 0.05, 0.62, '#2766c4'), 0, 0.14, 0), ...[-1, 1].flatMap((a) => [-1, 1].map((b) => at(cyl(0.07, 0.07, 0.06, '#15191a', 9), a * 0.4, 0.07, b * 0.24 - 0.03, Math.PI / 2))),
        tube([[-0.5, 0.18, -0.26], [-0.6, 0.95, -0.26], [-0.6, 0.95, 0.26], [-0.5, 0.18, 0.26]], 0.025, { c: '#b9c6c4', seg: 5 }), at(crate(), 0.1, 0.19, 0, 0, 0.08), at(crate('#b9803f'), 0.06, 0.45, 0, 0, -0.12),
      );
    case 'room': {
      const g: Geo[] = [];
      for (let r = 0; r < 7; r++) for (let i = 0; i < 6; i++) {
        const x = -0.72 + i * 0.27 + (r % 2 ? 0.13 : 0);
        const y = r * 0.13;
        // A ragged hole with daylight behind it.
        if (Math.hypot(x - 0.02, (y - 0.4) * 1.1) < 0.36) continue;
        g.push(at(box(0.25, 0.115, 0.16, hash(i, r) > 0.6 ? '#b5452f' : '#c8553d'), x, y, 0));
      }
      for (let i = 0; i < 6; i++) g.push(at(box(0.22, 0.1, 0.13, i % 2 ? '#c8553d' : '#a63d28'), -0.3 + hash(i, 1) * 0.6, i > 3 ? 0.1 : 0, 0.24 + hash(i, 2) * 0.24, 0, hash(i, 3) * 3));
      g.push(at(box(1.3, 0.85, 0.02, n ? '#ffe9a8' : '#dcefe4'), 0, 0.02, -0.12));
      if (n) g.push(at(ball(0.05, '#ffb21e'), 0.1, 0.5, -0.05));
      return join(g);
    }
  }
}
