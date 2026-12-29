// What is actually standing there. Eight true forms, seen first in the floor.
import * as THREE from 'three';
import { at, ball, box, card, curve, cyl, ground, join, loft, paint, shell, tint, tris, tube, type Geo, type Ring } from './kit';
import { glow, lit, LIGHT_GLSL, SOLID, SOLID2, world } from './lighting';
import { hash, pixels, tex, tone } from './textures';
import { damp, node, part, type Actor, type Motion } from './actor';

const PI = Math.PI;

abstract class Creature implements Actor {
  readonly root = new THREE.Group();
  abstract readonly height: number;
  /** Everything that bobs, inside the root. */
  protected body = node(this.root);
  hands: THREE.Object3D = node(this.root, 0, 0.85, 0.42);
  abstract update(dt: number, m: Motion): void;
}

// ---------------------------------------------------------------- moth

let wingTex: THREE.CanvasTexture;
function mothWing(): THREE.CanvasTexture {
  if (wingTex) return wingTex;
  const W = 48;
  const H = 72;
  wingTex = pixels(W, H, (x, y) => {
    // x grows away from the spine, y grows downward.
    const u = x / W;
    const v = y / H;
    const lead = 0.02 + u * u * 0.42; // leading edge falls away
    const outer = 1 - 0.1 * Math.abs(Math.sin(u * PI * 3.2)) - u * u * 0.34;
    const side = 1 - 0.9 * Math.pow(Math.max(0, v - 0.45), 1.7) - 0.04 * Math.abs(Math.sin(v * PI * 5));
    if (v < lead || v > outer || u > side) return null;
    const rim = Math.min(v - lead, outer - v, side - u);
    const n = (hash(x, y, 4) - 0.5) * 0.12;
    const eye = Math.hypot((u - 0.55) * W, (v - 0.52) * H * 0.9);
    if (eye < 1.6) return '#ffffff';
    if (eye < 4) return '#2b57c9';
    if (eye < 6) return '#15101f';
    if (eye < 7.6) return '#ffd34d';
    if (eye < 9) return '#4a1c14';
    if (rim < 0.03) return '#3d1710';
    if (rim < 0.1) return tone('#f7dca2', n);
    if (rim < 0.13) return tone('#7a2c1a', n);
    const band = Math.sin((v * 1.1 + u * 0.55) * 21);
    if (band > 0.82) return tone('#f0b96a', n);
    return tone('#d1552b', n + (u < 0.2 ? -0.18 : 0) - v * 0.12);
  });
  return wingTex;
}

/** Comb antenna. */
function plume(s: number, c: string): Geo {
  const ps = curve([[0, 0, 0], [s * 0.1, 0.17, 0.05], [s * 0.26, 0.3, 0.1], [s * 0.42, 0.34, 0.12]], 13);
  const pts: [number, number, number][] = [];
  const f: [number, number, number][] = [];
  ps.forEach((p, i) => {
    const t = i / 13;
    const w = Math.sin(t * PI * 0.92 + 0.15) * 0.09 * (i % 2 ? 1 : 0.35);
    pts.push([p[0] - s * w * 0.7, p[1] + w, p[2]], [p[0], p[1], p[2] + 0.01], [p[0] + s * w * 0.7, p[1] - w, p[2]]);
    if (i) {
      const a = (i - 1) * 3;
      const b = i * 3;
      f.push([a, a + 1, b], [b, a + 1, b + 1], [a + 1, a + 2, b + 1], [b + 1, a + 2, b + 2]);
    }
  });
  return tris(pts, f, c);
}

export class Moth extends Creature {
  readonly height = 1.9;
  private wl: THREE.Group;
  private wr: THREE.Group;
  private al: THREE.Group;
  private ar: THREE.Group;
  private ll: THREE.Group;
  private lr: THREE.Group;
  private head: THREE.Group;
  constructor() {
    super();
    const fuzz = (k: number, n: number) => (a: number, i: number) => 1 + k * Math.sin(a * n + i * 2.2);
    part(
      this.body,
      join(
        loft(
          Array.from({ length: 9 }, (_, i): Ring => ({ y: 0.38 + i * 0.075, r: [0.03, 0.08, 0.12, 0.15, 0.17, 0.18, 0.185, 0.18, 0.17][i], z: -0.09 + i * 0.008, c: i % 2 ? '#f0b05c' : '#7b3018' })),
          { seg: 9 },
        ),
        loft([{ y: 0.94, r: 0.16, c: '#e9c186' }, { y: 1.06, r: 0.215, c: '#f7deac' }, { y: 1.2, r: 0.215, c: '#fdf0cd' }, { y: 1.32, r: 0.14, c: '#f7deac' }], { seg: 12, warp: fuzz(0.07, 6) }),
        loft([{ y: 1.24, r: 0.16 }, { y: 1.33, r: 0.29 }, { y: 1.41, r: 0.27 }, { y: 1.47, r: 0.12 }], { seg: 14, c: '#fff6df', warp: fuzz(0.12, 7) }),
        ...[-1, 1].flatMap((s) => [
          tube([[s * 0.17, 1.16, 0.08], [s * 0.31, 0.98, 0.2], [s * 0.15, 0.86, 0.36]], [0.045, 0.034, 0.022], { c: '#8a3a1e' }),
          tube([[s * 0.15, 1.02, 0.09], [s * 0.28, 0.82, 0.17], [s * 0.17, 0.72, 0.3]], [0.038, 0.03, 0.02], { c: '#8a3a1e' }),
        ]),
      ),
    );
    this.head = node(this.body, 0, 1.5, 0.05);
    part(
      this.head,
      join(
        ball(0.13, '#e2a765', { seg: 8 }),
        ...[-1, 1].flatMap((s) => [at(ball(0.088, '#5a0f2a', { seg: 8 }), s * 0.1, 0.02, 0.06), at(ball(0.024, '#ffd9e4', { seg: 5, rings: 3 }), s * 0.135, 0.065, 0.125)]),
        tube([[0, -0.04, 0.12], [0, -0.1, 0.16], [0, -0.09, 0.2], [0, -0.05, 0.19]], 0.014, { c: '#4a1c14' }),
      ),
    );
    this.al = node(this.head, 0.05, 0.1, 0.04);
    this.ar = node(this.head, -0.05, 0.1, 0.04);
    part(this.al, plume(1, '#ffb24a'), SOLID2);
    part(this.ar, plume(-1, '#ffb24a'), SOLID2);
    const wm = lit({ map: mothWing(), alphaTest: 0.5, side: THREE.DoubleSide });
    this.wl = node(this.body, 0.05, 0, -0.13);
    this.wr = node(this.body, -0.05, 0, -0.13);
    const wing = (s: number) => {
      const g = card(0.84, 1.24);
      g.translate(0.42, 0.14, 0);
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) p.setZ(i, -Math.pow(p.getX(i), 2) * 0.12);
      return s < 0 ? at(g, 0, 0, 0, 0, 0, 0, [-1, 1, 1]) : g;
    };
    part(this.wl, wing(1), wm);
    part(this.wr, wing(-1), wm);
    this.ll = node(this.body, 0.07, 0.56, 0);
    this.lr = node(this.body, -0.07, 0.56, 0);
    for (const l of [this.ll, this.lr])
      part(l, join(tube([[0, 0, 0], [0, -0.28, 0.05], [0, -0.52, -0.01]], [0.06, 0.042, 0.03], { c: '#8a3a1e' }), at(ball(0.05, '#3d1710', { sz: 1.7, sy: 0.6 }), 0, -0.53, 0.04)));
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.5);
    const ph = m.dist * 6;
    this.ll.rotation.x = Math.sin(ph) * 0.6 * w;
    this.lr.rotation.x = -Math.sin(ph) * 0.6 * w;
    this.body.position.y = 0.02 + Math.abs(Math.sin(ph)) * 0.05 * w + Math.sin(m.t * 2) * 0.012;
    const burst = Math.max(0, Math.sin(m.t * 0.9 + 1) - 0.86) * 7;
    const f = Math.sin(m.t * (14 + burst * 12)) * (0.03 + burst * 0.18 + w * 0.05 + (m.mood === 'happy' ? 0.35 : 0));
    const open = 0.5 + (m.mood === 'upset' ? -0.35 : 0);
    this.wl.rotation.y = open + f;
    this.wr.rotation.y = -open - f;
    this.wl.rotation.z = 0.05;
    this.wr.rotation.z = -0.05;
    this.al.rotation.z = Math.sin(m.t * 3.1) * 0.09;
    this.ar.rotation.z = -Math.sin(m.t * 2.7 + 1) * 0.09;
    this.head.rotation.set(-0.12 + Math.sin(m.t * 1.3) * 0.05, m.look, 0);
  }
}

// ---------------------------------------------------------------- reservoir

const waterMat = new THREE.ShaderMaterial({
  transparent: true,
  depthWrite: false,
  side: THREE.DoubleSide,
  uniforms: { ...world },
  vertexShader: /* glsl */ `
    uniform float uTime; varying vec3 vN; varying vec3 vV; varying vec3 vWPos; varying float vY;
    void main() {
      vec3 p = position;
      float k = smoothstep(0.0, 0.25, p.y);
      p.x += sin(p.y * 8.0 - uTime * 3.4) * 0.018 * k;
      p.z += cos(p.y * 7.0 - uTime * 2.9) * 0.018 * k;
      vec3 n = normalize(normal + 0.35 * vec3(cos(p.y * 8.0 - uTime * 3.4), 0.3 * sin(p.x * 20.0 + uTime * 2.0), sin(p.y * 7.0 - uTime * 2.9)));
      vec4 w = modelMatrix * vec4(p, 1.0); vWPos = w.xyz; vY = p.y;
      vec4 v = viewMatrix * w; vV = -v.xyz; vN = normalMatrix * n;
      gl_Position = projectionMatrix * v;
    }`,
  fragmentShader: /* glsl */ `
    ${LIGHT_GLSL}
    varying vec3 vN; varying vec3 vV; varying vec3 vWPos; varying float vY;
    void main() {
      float f = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 1.6);
      float caust = pow(0.5 + 0.5 * sin(vY * 24.0 + vWPos.x * 18.0 - uTime * 3.0), 6.0) * 0.25;
      vec3 c = mix(vec3(0.0, 0.30, 0.46), vec3(0.45, 0.98, 1.0), clamp(f + caust, 0.0, 1.0));
      gl_FragColor = vec4(c * (0.35 + 0.75 * zoneLight(vWPos)), mix(0.46, 0.95, f));
    }`,
});

function koi(): Geo {
  const b = loft(
    [{ y: -0.2, rx: 0.012, rz: 0.03 }, { y: -0.12, rx: 0.03, rz: 0.045 }, { y: 0, rx: 0.052, rz: 0.066 }, { y: 0.1, rx: 0.048, rz: 0.056 }, { y: 0.17, rx: 0.025, rz: 0.03 }],
    { seg: 8, c: '#fff4e6' },
  );
  paint(b, (x, y) => (hash(Math.round(y * 14 + 9), x > 0 ? 1 : 0, 3) > 0.42 ? '#ff4d12' : null));
  return join(
    b,
    tris([[0, -0.17, 0], [0, -0.34, 0.09], [0, -0.28, 0], [0, -0.34, -0.09]], [[0, 1, 2], [0, 2, 3]], '#ff7a3a'),
    tris([[0.03, 0.03, 0.03], [0.13, -0.05, 0.06], [0.04, -0.05, 0.03]], [[0, 1, 2]], '#ffd2b0'),
    tris([[-0.03, 0.03, 0.03], [-0.13, -0.05, 0.06], [-0.04, -0.05, 0.03]], [[0, 1, 2]], '#ffd2b0'),
    ...[-1, 1].map((s) => at(ball(0.013, '#111111', { seg: 4, rings: 2 }), s * 0.034, 0.12, 0.022)),
  );
}

export class Reservoir extends Creature {
  readonly height = 1.85;
  private fish: THREE.Group;
  private tail: THREE.Mesh;
  private bubbles: THREE.Mesh[] = [];
  private pad: THREE.Group;
  constructor() {
    super();
    const water = join(
      loft([
        { y: 0.0, rx: 0.4, rz: 0.36 }, { y: 0.05, rx: 0.31, rz: 0.28 }, { y: 0.16, r: 0.2 }, { y: 0.42, rx: 0.18, rz: 0.17 }, { y: 0.7, rx: 0.22, rz: 0.2 },
        { y: 1.0, rx: 0.265, rz: 0.225 }, { y: 1.22, rx: 0.27, rz: 0.21 }, { y: 1.35, rx: 0.2, rz: 0.16 }, { y: 1.42, r: 0.11 }, { y: 1.48, r: 0.13 },
        { y: 1.58, r: 0.18 }, { y: 1.7, r: 0.17 }, { y: 1.79, r: 0.08 },
      ], { seg: 12 }),
      ...[-1, 1].map((s) => tube(curve([[s * 0.24, 1.24, 0], [s * 0.4, 1.0, 0.05], [s * 0.36, 0.74, 0.2]], 5), [0.085, 0.08, 0.075, 0.07, 0.065, 0.045], { seg: 8 })),
    );
    const wm = part(this.body, water, waterMat);
    wm.renderOrder = 3;
    wm.receiveShadow = false;
    this.fish = node(this.body);
    this.tail = part(this.fish, at(koi(), 0, 0, 0, PI / 2, 0, 0, 1.12), SOLID);
    part(this.body, join(
      ...[[0.07, 0.03], [-0.08, 0.05], [0.0, -0.09]].map(([x, z], i) => tube(curve([[x, 0.05, z], [x + 0.03, 0.3, z - 0.02], [x - 0.03, 0.52 + i * 0.07, z + 0.02]], 5), [0.018, 0.016, 0.014, 0.012, 0.01, 0.004], { c: i % 2 ? '#7fd13a' : '#2f9e3c', seg: 4 })),
    ), SOLID);
    for (let i = 0; i < 5; i++) this.bubbles.push(part(this.body, ball(0.016 + (i % 3) * 0.007, '#eaffff', { seg: 5, rings: 3 }), glow(), false));
    this.pad = node(this.body, 0, 1.79, 0);
    part(this.pad, join(
      loft([{ y: 0, r: 0.24, c: '#2c8a35' }, { y: 0.02, r: 0.245, c: '#59c043' }], { seg: 11, warp: (a) => (Math.abs(((a + 0.6) % (2 * PI)) - 0.3) < 0.3 ? 0.35 : 1) }),
      ...Array.from({ length: 6 }, (_, i) => at(ball(0.045, i % 2 ? '#ff9ccb' : '#ffd0e6', { sx: 0.5, sy: 1.5, seg: 5, rings: 3 }), 0.1 + Math.cos(i * 1.05) * 0.04, 0.07, 0.03 + Math.sin(i * 1.05) * 0.04, Math.sin(i * 1.05) * 0.6, 0, -Math.cos(i * 1.05) * 0.6)),
      at(ball(0.022, '#ffd34d', { seg: 5, rings: 3 }), 0.1, 0.1, 0.03),
    ));
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.5);
    this.body.position.y = 0;
    this.body.scale.set(1 + Math.sin(m.t * 2.3) * 0.02 + w * 0.03 * Math.sin(m.dist * 6), 1 - Math.sin(m.t * 2.3) * 0.015, 1 + Math.sin(m.t * 2.3) * 0.02);
    this.body.rotation.x = w * 0.07;
    const s = m.mood === 'happy' ? 3 : m.mood === 'upset' ? 2.2 : 1;
    const a = m.t * 1.25 * s;
    const y = 1.02 + Math.sin(m.t * 0.63) * 0.24;
    this.fish.position.set(Math.cos(a) * 0.115, y, Math.sin(a) * 0.09);
    this.fish.rotation.set(-Math.cos(m.t * 0.63) * 0.35, -a + Math.sin(m.t * 9 * s) * 0.14, 0);
    this.bubbles.forEach((b, i) => {
      const p = (m.t * (0.22 + i * 0.05) + i * 0.27) % 1;
      b.position.set(Math.sin(i * 4 + m.t) * 0.1, 0.2 + p * 1.4, Math.cos(i * 3 + m.t) * 0.09);
    });
    this.pad.rotation.set(Math.sin(m.t * 1.7) * 0.07, m.t * 0.1, Math.cos(m.t * 1.4) * 0.07);
  }
}

// ---------------------------------------------------------------- beetroot

function leaf(L: number, W: number): Geo {
  const n = 7;
  const pts: [number, number, number][] = [];
  const cols: string[] = [];
  const f: [number, number, number][] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const w = Math.sin(Math.pow(t, 0.75) * PI) * W * (i % 2 ? 1.06 : 0.9);
    const y = t * L;
    const z = -Math.pow(t, 2) * L * 0.55;
    pts.push([-w, y + 0.02, z + w * 0.28], [0, y, z], [w, y + 0.02, z + w * 0.28]);
    cols.push(t > 0.8 ? '#5fc24c' : '#2f9a40', '#e02a6e', t > 0.8 ? '#5fc24c' : '#23833a');
    if (i) {
      const a = (i - 1) * 3;
      const b = i * 3;
      f.push([a, a + 1, b], [b, a + 1, b + 1], [a + 1, a + 2, b + 1], [b + 1, a + 2, b + 2]);
    }
  }
  return tris(pts, f, cols);
}

export class Beetroot extends Creature {
  readonly height = 1.75;
  private leaves: THREE.Group[] = [];
  private ll: THREE.Group;
  private lr: THREE.Group;
  private arms: THREE.Group[] = [];
  private lids: THREE.Mesh;
  constructor() {
    super();
    const skin = loft(
      [
        { y: 0.36, r: 0.07, c: '#7a1040' }, { y: 0.46, r: 0.22, c: '#8d1449' }, { y: 0.6, r: 0.36, c: '#a51a55' }, { y: 0.78, r: 0.43, c: '#c22464' },
        { y: 0.95, r: 0.41, c: '#cf2f70' }, { y: 1.08, r: 0.31, c: '#b91f5e' }, { y: 1.14, r: 0.2, c: '#e77aa4' }, { y: 1.19, r: 0.13, c: '#8d1449' },
      ],
      { seg: 13, warp: (a, i) => 1 + 0.035 * Math.sin(a * 3 + i) },
    );
    part(
      this.body,
      join(
        skin,
        tube(curve([[0, 0.42, -0.06], [-0.05, 0.22, -0.24], [0.07, 0.1, -0.4], [0.02, 0.05, -0.6]], 9), [0.09, 0.07, 0.05, 0.04, 0.03, 0.022, 0.016, 0.012, 0.008, 0.004], { cs: ['#8d1449', '#a51a55', '#b73a6c', '#c96a90', '#e0a0ba'] }),
        // Face.
        ...[-1, 1].flatMap((s) => [
          at(ball(0.062, '#fff4ea', { seg: 7, sz: 0.6 }), s * 0.145, 0.9, 0.375),
          at(ball(0.034, '#1d0d1c', { seg: 6, rings: 4, sz: 0.6 }), s * 0.14, 0.895, 0.41),
          at(box(0.09, 0.016, 0.02, '#6b0d38'), s * 0.15, 0.985, 0.385, 0, 0, s * -0.32),
        ]),
        at(box(0.1, 0.02, 0.02, '#5a0a2f'), 0, 0.775, 0.425),
        ...[-1, 1].map((s) => at(ball(0.05, '#e65a92', { sz: 0.3, sy: 0.7 }), s * 0.23, 0.81, 0.36)),
      ),
    );
    this.lids = part(this.body, join(...[-1, 1].map((s) => at(ball(0.068, '#c22464', { seg: 7, sz: 0.62 }), s * 0.145, 0.9, 0.38))));
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * PI * 2 + 0.3;
      const p = node(this.body, Math.cos(a) * 0.05, 1.14, Math.sin(a) * 0.05);
      p.rotation.y = -a - PI / 2;
      const L = 0.44 + (i % 3) * 0.1;
      const lean = 0.34 + (i % 2) * 0.32;
      const inner = node(p);
      inner.rotation.x = -lean;
      part(inner, join(tube([[0, 0, 0], [0, 0.24, 0]], [0.03, 0.022], { c: '#e02a6e' }), at(leaf(L, 0.13), 0, 0.2, 0)), SOLID2);
      this.leaves.push(inner);
    }
    this.ll = node(this.body, 0.15, 0.52, 0);
    this.lr = node(this.body, -0.15, 0.52, 0);
    for (const [l, s] of [[this.ll, 1], [this.lr, -1]] as const)
      part(l, tube([[0, 0, 0], [s * 0.05, -0.24, 0.03], [s * 0.01, -0.44, 0], [s * 0.05, -0.51, 0.14]], [0.12, 0.085, 0.05, 0.012], { cs: ['#a51a55', '#b73a6c', '#d98ca8', '#f3cbd8'], seg: 7 }));
    for (const s of [1, -1]) {
      const g = node(this.body, s * 0.39, 0.88, 0.02);
      part(g, join(
        tube([[0, 0, 0], [s * 0.15, -0.16, 0.08], [s * 0.1, -0.33, 0.2]], [0.055, 0.036, 0.022], { cs: ['#b91f5e', '#c96a90', '#e8b3c6'] }),
        ...[-0.05, 0, 0.05].map((k) => tube([[s * 0.1, -0.33, 0.2], [s * 0.1 + k, -0.4, 0.26]], [0.014, 0.004], { c: '#f3cbd8', seg: 4 })),
      ));
      this.arms.push(g);
    }
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.5);
    const ph = m.dist * 6.5;
    this.ll.rotation.x = Math.sin(ph) * 0.65 * w;
    this.lr.rotation.x = -Math.sin(ph) * 0.65 * w;
    this.body.position.y = Math.abs(Math.cos(ph)) * 0.05 * w;
    this.body.rotation.z = Math.sin(ph) * 0.09 * w + Math.sin(m.t * 1.6) * 0.015;
    const amp = m.mood === 'happy' ? 0.2 : m.mood === 'upset' ? 0.02 : 0.06;
    const droop = m.mood === 'upset' ? -0.75 : 0;
    this.leaves.forEach((l, i) => {
      l.rotation.x = -(0.34 + (i % 2) * 0.32) + droop + Math.sin(m.t * 2.2 + i * 1.3) * amp - w * 0.1;
      l.rotation.z = Math.cos(m.t * 1.9 + i) * amp;
    });
    this.arms.forEach((a, i) => (a.rotation.x = Math.sin(ph + i * PI) * 0.4 * w - (m.pose === 'hold' ? 0.8 : 0)));
    this.lids.visible = (m.t + 0.6) % 3.7 < 0.13;
  }
}

// ---------------------------------------------------------------- pigeons

function pigeonBody(white: boolean, i: number): Geo {
  const g0 = white ? '#eef0f2' : ['#8b9ab5', '#7a89a6', '#97a4ba', '#6d7b98'][i % 4];
  const bar = white ? '#c9cfd8' : '#2b3244';
  const b = loft(
    [
      { y: -0.24, rx: 0.02, rz: 0.012 }, { y: -0.15, rx: 0.075, rz: 0.05 }, { y: -0.03, rx: 0.115, rz: 0.1 }, { y: 0.08, rx: 0.11, rz: 0.105 }, { y: 0.17, rx: 0.07, rz: 0.075 },
    ],
    { seg: 9, c: g0 },
  );
  paint(b, (x, y, z) => {
    if (Math.abs(x) > 0.06 && ((y > -0.1 && y < -0.05) || (y > -0.18 && y < -0.13))) return bar;
    if (y > 0.1) return white ? '#e6eaf2' : z > 0 ? '#8a5cc4' : '#28a878';
    if (z > 0.06) return tone('#98a4b8', 0.1);
    return null;
  });
  return join(
    at(b, 0, 0.2, 0, 0.95),
    at(box(0.1, 0.022, 0.17, bar), 0, 0.075, -0.24, -0.55),
    ...[-1, 1].map((s) => join(
      tube([[s * 0.045, 0.13, 0.0], [s * 0.05, 0.03, 0.015]], 0.011, { c: '#ff5d74', seg: 4 }),
      at(box(0.045, 0.014, 0.08, '#ff5d74'), s * 0.05, 0, 0.03),
    )),
  );
}
function pigeonHead(white: boolean): Geo {
  return join(
    loft([{ y: -0.05, r: 0.07, c: white ? '#dfe5ee' : '#22a878' }, { y: 0.02, r: 0.055, c: white ? '#eef0f2' : '#7c4ec0' }, { y: 0.06, r: 0.05, c: white ? '#ffffff' : '#5e6c88' }], { seg: 8 }),
    at(ball(0.058, white ? '#ffffff' : '#5e6c88', { seg: 8 }), 0, 0.095, 0.012),
    at(loft([{ y: 0, r: 0.02, c: '#ffffff' }, { y: 0.02, r: 0.017, c: '#2a2a30' }, { y: 0.06, r: 0.003, c: '#2a2a30' }], { seg: 5 }), 0, 0.09, 0.06, 1.75),
    ...[-1, 1].flatMap((s) => [at(ball(0.017, '#ff8a1e', { seg: 5, rings: 3 }), s * 0.047, 0.108, 0.03), at(ball(0.008, '#140a05', { seg: 4, rings: 2 }), s * 0.061, 0.11, 0.034)]),
  );
}

export class Pigeons extends Creature {
  readonly height = 1.65;
  private birds: { g: THREE.Group; head: THREE.Group; base: THREE.Vector3; yaw: number; wings: THREE.Group[] }[] = [];
  /** 0 = stacked up in a coat, 1 = all over the shop. */
  fly = 0;
  constructor() {
    super();
    const spots: [number, number, number, number][] = [
      [0.13, 0, 0.0, 0.25], [-0.13, 0, 0.0, -0.25],
      [0.15, 0.33, -0.02, -0.7], [-0.15, 0.33, -0.02, 0.7],
      [0.2, 0.68, 0, 1.15], [-0.2, 0.68, 0, -1.15],
      [0, 1.02, 0.02, 0],
    ];
    spots.forEach(([x, y, z, yaw], i) => {
      const g = node(this.body, x, y, z);
      g.rotation.y = yaw;
      const s = i === 6 ? 1.38 : 1.16;
      g.scale.setScalar(s);
      part(g, pigeonBody(i === 4, i));
      const head = node(g, 0, 0.32, 0.125);
      part(head, pigeonHead(i === 4));
      const wings = [-1, 1].map((e) => {
        const w = node(g, e * 0.08, 0.26, -0.02);
        part(w, tris([[0, 0, 0.1], [e * 0.3, 0.02, 0.06], [e * 0.36, 0, -0.1], [e * 0.1, 0, -0.14], [0, 0, -0.08]], [[0, 1, 2], [0, 2, 3], [0, 3, 4]], i === 4 ? '#f4f6fa' : '#9aa8c0'), SOLID2);
        w.visible = false;
        return w;
      });
      this.birds.push({ g, head, base: new THREE.Vector3(x, y, z), yaw, wings });
    });
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.5);
    const step = m.dist * 7;
    this.birds.forEach((b, i) => {
      const hop = Math.max(0, Math.sin(m.t * 0.8 + i * 2.4) - 0.93) * 14;
      const jolly = m.mood === 'happy' ? Math.abs(Math.sin(m.t * 10 + i)) * 0.06 : 0;
      b.g.position.y = b.base.y + hop * 0.05 + jolly + (i < 2 ? Math.max(0, Math.sin(step + i * PI)) * 0.05 * w : Math.sin(step + i) * 0.012 * w);
      b.g.rotation.y = b.yaw + Math.sin(m.t * 0.7 + i * 1.7) * 0.18;
      b.g.rotation.z = Math.sin(m.t * 1.3 + i * 2) * 0.05;
      // Heads snap rather than glide. That is the whole pigeon.
      const snap = Math.round(Math.sin(m.t * 1.1 + i * 2.7) * 2) / 2;
      b.head.rotation.y = damp(b.head.rotation.y, snap * 0.9, 18, 1 / 60);
      const bob = w > 0.1 ? ((step / PI + i * 0.3) % 1) : 0;
      b.head.position.z = 0.125 + (w > 0.1 ? (bob < 0.3 ? bob / 0.3 : 1 - (bob - 0.3) / 0.7) * 0.05 : 0);
      const f = this.fly;
      b.g.position.x = b.base.x;
      b.g.position.z = b.base.z;
      for (const q of b.wings) q.visible = f > 0.02;
      if (f > 0.02) {
        const a = m.t * (1.5 + i * 0.16) + i * 2.1;
        const r = (1.1 + (i % 4) * 0.62) * f;
        b.g.position.x += Math.cos(a) * r + 1.1 * f;
        b.g.position.z += Math.sin(a) * r * 0.9;
        b.g.position.y += (1.1 + Math.sin(m.t * 3.1 + i * 1.9) * 0.55 - b.base.y * 0.5) * f;
        b.g.rotation.y = -a;
        const k = Math.sin(m.t * 26 + i) * 0.95;
        b.wings[0].rotation.z = -k;
        b.wings[1].rotation.z = k;
      }
    });
  }
}

// ---------------------------------------------------------------- frost

export class Frost extends Creature {
  readonly height = 2.05;
  private arms: THREE.Group[] = [];
  private legs: THREE.Group[] = [];
  constructor() {
    super();
    const shag = (a: number, i: number) => 1 + 0.085 * Math.sin(a * 6 + i * 2.6) + 0.03 * Math.sin(a * 11 + i);
    const icicle = (x: number, y: number, z: number, L: number) => at(loft([{ y: 0, r: 0.004, c: '#ffffff' }, { y: L, r: 0.034, c: '#8fe3ff' }], { seg: 5, flat: true }), x, y - L, z);
    part(
      this.body,
      join(
        loft(
          [
            { y: 0.2, r: 0.26, c: '#3a8fd6' }, { y: 0.32, r: 0.42, c: '#56aee8' }, { y: 0.55, r: 0.49, c: '#7cc8f4' }, { y: 0.82, r: 0.5, c: '#a6e0fb' },
            { y: 1.08, r: 0.47, c: '#c9effe' }, { y: 1.32, r: 0.42, c: '#e6f9ff' }, { y: 1.54, r: 0.33, c: '#ffffff' }, { y: 1.7, r: 0.22, c: '#ffffff' }, { y: 1.8, r: 0.08, c: '#ffffff' },
          ],
          { seg: 16, warp: shag },
        ),
        // Face, set deep.
        at(ball(0.17, '#12305e', { sx: 1.15, sy: 0.85, sz: 0.5, seg: 9 }), 0, 1.47, 0.29, -0.2),
        ...[-1, 1].map((s) => at(ball(0.036, '#fff27a', { seg: 6, rings: 4 }), s * 0.075, 1.5, 0.37)),
        at(box(0.09, 0.018, 0.02, '#7cc8f4'), 0, 1.4, 0.37),
        // Whatever was in the freezer with it.
        at(box(0.05, 0.18, 0.09, '#e58b2c'), 0.36, 0.86, 0.27, 0.3, 0.6, 0.5),
        ...[[0.12, 0.72], [0.19, 0.66], [0.08, 0.63], [0.16, 0.77]].map(([x, y]) => at(ball(0.035, '#37b53c', { seg: 6, rings: 4 }), -x, y, 0.47)),
        // Crystals across the shoulders.
        ...[[0.34, 1.32, -0.1, -0.6, 0.42], [0.2, 1.46, -0.24, -0.35, 0.52], [-0.02, 1.52, -0.3, 0, 0.6], [-0.22, 1.46, -0.22, 0.38, 0.5], [-0.36, 1.32, -0.08, 0.62, 0.4]].map(
          ([x, y, z, r, L]) => at(loft([{ y: 0, r: 0.075, c: '#2f86d8' }, { y: L * 0.62, r: 0.085, c: '#5fd0ff' }, { y: L, r: 0.005, c: '#e8fdff' }], { seg: 5, flat: true }), x, y, z, -0.35, 0, r),
        ),
        ...Array.from({ length: 11 }, (_, i) => icicle(Math.cos(i * 0.57) * 0.4, 0.38, Math.sin(i * 0.57) * 0.4, 0.12 + (i % 3) * 0.05)),
      ),
    );
    for (const s of [1, -1]) {
      const g = node(this.body, s * 0.4, 1.22, 0.02);
      part(g, join(
        loft([{ y: -0.72, r: 0.09, x: s * 0.13, z: 0.14, c: '#7cc8f4' }, { y: -0.5, r: 0.145, x: s * 0.15, z: 0.08, c: '#a6e0fb' }, { y: -0.22, r: 0.15, x: s * 0.1, c: '#d8f5ff' }, { y: 0.06, r: 0.12, c: '#ffffff' }], { seg: 10, warp: shag }),
        at(ball(0.1, '#2f6fc4', { sy: 0.8 }), s * 0.13, -0.76, 0.15),
        ...[0, 1, 2].map((i) => icicle(s * (0.08 + i * 0.05), -0.4 - i * 0.05, -0.06 + i * 0.03, 0.17)),
      ));
      this.arms.push(g);
      const l = node(this.body, s * 0.2, 0.3, 0);
      part(l, join(cyl(0.13, 0.15, 0.24, '#3a8fd6', 8), at(ball(0.15, '#2f6fc4', { sy: 0.5, sz: 1.3 }), 0, -0.0, 0.05)));
      l.children[0].position.y = -0.24;
      this.legs.push(l);
    }
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.4);
    const ph = m.dist * 4.6;
    this.legs.forEach((l, i) => (l.rotation.x = Math.sin(ph + i * PI) * 0.5 * w));
    this.arms.forEach((a, i) => (a.rotation.x = Math.sin(ph + i * PI + PI) * 0.4 * w - (m.pose === 'hold' ? 0.7 : 0)));
    this.body.rotation.z = Math.sin(ph) * 0.07 * w;
    this.body.position.y = Math.abs(Math.cos(ph)) * 0.04 * w;
    const b = Math.sin(m.t * 1.5) * 0.012;
    this.body.scale.set(1 + b, 1 - b * 0.6, 1 + b);
    if (m.mood === 'happy') this.body.position.y += Math.abs(Math.sin(m.t * 8)) * 0.08;
  }
}

// ---------------------------------------------------------------- statue

export class Statue extends Creature {
  readonly height = 2.1;
  constructor() {
    super();
    const M = '#f1ece1';
    const gold = '#ffbe2e';
    const crack = (pts: [number, number, number][]) => tube(pts, 0.014, { c: gold, seg: 4 });
    const toga = loft(
      [
        { y: 0.36, rx: 0.31, rz: 0.27 }, { y: 0.44, rx: 0.29, rz: 0.25 }, { y: 0.8, rx: 0.235, rz: 0.2 }, { y: 1.05, rx: 0.215, rz: 0.17 },
        { y: 1.25, rx: 0.25, rz: 0.175 }, { y: 1.42, rx: 0.26, rz: 0.165 }, { y: 1.52, rx: 0.17, rz: 0.13 }, { y: 1.58, r: 0.08 },
      ],
      { seg: 22, warp: (a, i) => (i < 4 ? 1 + 0.085 * Math.sin(a * 9 + i * 0.35) : 1 + 0.02 * Math.sin(a * 5)) },
    );
    paint(toga, (x, y, z) => {
      const r = Math.hypot(x / 1.15, z);
      const base = 0.29 - (y - 0.36) * 0.13;
      return y < 1.05 && r < base * 0.86 ? '#a9a6c4' : hash(Math.round(x * 30), Math.round(y * 14), 8) > 0.88 ? '#cfcbd8' : M;
    });
    part(
      this.body,
      join(
        // Plinth. It never got off it.
        box(0.72, 0.09, 0.72, '#8d6a4e'),
        at(box(0.6, 0.2, 0.6, '#a9815c'), 0, 0.09, 0),
        at(box(0.68, 0.07, 0.68, '#c39a6c'), 0, 0.29, 0),
        at(box(0.3, 0.1, 0.012, gold), 0, 0.14, 0.302),
        ...[0, 1, 2].map((i) => at(box(0.2 - i * 0.03, 0.012, 0.006, '#7a5410'), 0, 0.165 + i * 0.024, 0.31)),
        toga,
        // Sash.
        tube(curve([[-0.24, 1.44, 0.03], [-0.04, 1.3, 0.2], [0.2, 1.1, 0.16], [0.25, 1.0, -0.02]], 7), [0.05, 0.06, 0.065, 0.065, 0.06, 0.055, 0.05, 0.03], { c: '#dcd6cc', seg: 6 }),
        // Raised arm, ends too soon.
        tube([[0.25, 1.42, 0], [0.42, 1.52, 0.04], [0.47, 1.78, 0.06]], [0.075, 0.068, 0.058], { c: M, seg: 7 }),
        at(cyl(0.058, 0.05, 0.02, '#c9b28f', 7), 0.47, 1.77, 0.06),
        // The other holds the drapery.
        tube([[-0.25, 1.42, 0], [-0.34, 1.17, 0.05], [-0.18, 1.02, 0.19]], [0.075, 0.065, 0.05], { c: M, seg: 7 }),
        at(ball(0.055, M), -0.16, 1.01, 0.2),
        // Head.
        at(loft([{ y: 0, r: 0.075 }, { y: 0.05, rx: 0.1, rz: 0.11 }, { y: 0.14, rx: 0.135, rz: 0.145 }, { y: 0.24, rx: 0.14, rz: 0.15 }, { y: 0.32, r: 0.09 }, { y: 0.34, r: 0.03 }], { seg: 10, c: M }), 0, 1.57, 0.02),
        at(loft([{ y: 0.13, r: 0.14 }, { y: 0.2, r: 0.172 }, { y: 0.3, r: 0.155 }, { y: 0.37, r: 0.07 }], { seg: 14, c: '#d8d2c6', warp: (a, i) => 1 + 0.09 * Math.sin(a * 7 + i * 1.7) }), 0, 1.57, -0.015),
        at(box(0.035, 0.07, 0.03, M, 0.6), 0, 1.7, 0.165),
        ...[-1, 1].map((s) => at(ball(0.026, '#8f8ba8', { sz: 0.5, sy: 0.7 }), s * 0.055, 1.755, 0.155)),
        at(box(0.06, 0.012, 0.01, '#8f8ba8'), 0, 1.655, 0.155),
        // Repairs.
        crack([[0.06, 1.88, 0.14], [0.09, 1.78, 0.155], [0.05, 1.72, 0.165], [0.1, 1.62, 0.13]]),
        crack([[-0.02, 1.5, 0.15], [0.05, 1.42, 0.18], [-0.01, 1.34, 0.19], [0.09, 1.24, 0.19], [0.05, 1.12, 0.185]]),
        crack([[0.2, 0.98, 0.14], [0.22, 0.84, 0.17], [0.13, 0.72, 0.22], [0.18, 0.58, 0.23]]),
        crack([[0.36, 1.5, 0.1], [0.41, 1.46, 0.1], [0.46, 1.52, 0.1]]),
        ...[[-0.2, 0.42, 0.22], [-0.26, 0.4, 0.12], [-0.12, 0.4, 0.27]].map(([x, y, z]) => at(ball(0.06, '#6fae3c', { sy: 0.6 }), x, y, z)),
      ),
    );
  }
  update(_dt: number, m: Motion): void {
    // Walks the way you walk a fridge: corner, corner, corner.
    const w = Math.min(1, m.speed / 1.2);
    const ph = m.dist * 4.4;
    const s = Math.sin(ph);
    this.body.rotation.z = Math.sign(s) * Math.pow(Math.abs(s), 0.6) * 0.15 * w;
    this.body.rotation.y = Math.cos(ph) * 0.2 * w;
    this.body.position.y = Math.abs(s) * 0.05 * w;
    if (m.mood === 'happy') this.body.rotation.z += Math.sin(m.t * 12) * 0.05;
  }
}

// ---------------------------------------------------------------- fossil

export class Fossil extends Creature {
  readonly height = 1.8;
  private tail: THREE.Group[] = [];
  private jaw: THREE.Group;
  private head: THREE.Group;
  private ll: THREE.Group;
  private lr: THREE.Group;
  constructor() {
    super();
    const B = '#f0b95c';
    const D = '#b06f2c';
    const vert = (s: number) => join(at(ball(0.045 * s, B, { seg: 6, rings: 4 }), 0, 0, 0), at(box(0.022 * s, 0.1 * s, 0.05 * s, D, 0.7), 0, 0.02 * s, 0), at(box(0.1 * s, 0.02 * s, 0.03 * s, D), 0, -0.01, 0));
    const spine = curve([[0, 0.92, -0.18], [0, 0.98, 0.06], [0, 1.06, 0.26], [0, 1.24, 0.4], [0, 1.44, 0.42]], 11);
    const ribs: Geo[] = [];
    for (let i = 0; i < 6; i++) {
      const [, y, z] = spine[2 + i];
      const k = Math.sin(((i + 1) / 7) * PI);
      for (const s of [-1, 1])
        ribs.push(tube(curve([[0, y, z], [s * 0.19 * (0.6 + k * 0.5), y - 0.08, z + 0.03], [s * 0.17 * (0.6 + k * 0.5), y - 0.26 * (0.5 + k * 0.5), z + 0.08], [s * 0.03, y - 0.34 * (0.5 + k * 0.5), z + 0.12]], 6), [0.022, 0.024, 0.022, 0.018, 0.014, 0.011, 0.008], { c: i % 2 ? B : '#dfa348', seg: 4 }));
    }
    part(
      this.body,
      join(
        ...spine.map(([x, y, z], i) => at(vert(1.25 - i * 0.04), x, y, z, -i * 0.09)),
        ribs,
        at(box(0.2, 0.17, 0.13, B, 0.6), 0, 0.8, -0.16, 0.3),
        at(box(0.05, 0.2, 0.05, D), 0, 0.68, -0.05, 0.6),
        // Arms, such as they are.
        ...[-1, 1].map((s) => join(
          tube([[s * 0.13, 0.92, 0.36], [s * 0.17, 0.8, 0.44], [s * 0.13, 0.78, 0.56]], [0.026, 0.02, 0.016], { c: B, seg: 5 }),
          ...[-0.025, 0.025].map((k) => tube([[s * 0.13, 0.78, 0.56], [s * 0.13 + k, 0.75, 0.62]], [0.012, 0.003], { c: '#fff1cf', seg: 4 })),
        )),
        // Museum wire and a sign.
        tube([[-0.13, 1.2, 0.43], [0, 1.08, 0.56], [0.13, 1.2, 0.43]], 0.008, { c: '#c8c8c8', seg: 4 }),
      ),
    );
    const sign = tex(24, 14, (c) => {
      c.fillStyle = '#ffffff';
      c.fillRect(0, 0, 24, 14);
      c.fillStyle = '#e02d1f';
      c.fillRect(0, 0, 24, 4);
      c.fillStyle = '#33383e';
      c.fillRect(3, 6, 18, 1);
      c.fillRect(3, 8, 14, 1);
      c.fillRect(3, 10, 16, 1);
    });
    part(this.body, at(card(0.24, 0.14), 0, 0.94, 0.565, -0.1), lit({ map: sign, side: THREE.DoubleSide }));
    this.head = node(this.body, 0, 1.5, 0.42);
    part(
      this.head,
      join(
        at(loft([{ y: -0.1, rx: 0.1, rz: 0.1, c: D }, { y: 0.02, rx: 0.135, rz: 0.135, c: B }, { y: 0.16, rx: 0.125, rz: 0.125, c: B }, { y: 0.32, rx: 0.08, rz: 0.085, c: '#ffd483' }, { y: 0.44, rx: 0.05, rz: 0.05, c: '#ffd483' }], { seg: 9 }), 0, 0.05, 0, PI / 2),
        ...[-1, 1].flatMap((s) => [
          at(ball(0.056, '#2a1408', { sx: 0.4, seg: 7 }), s * 0.115, 0.09, 0.09),
          at(ball(0.02, '#ff7a2e', { seg: 5, rings: 3 }), s * 0.135, 0.09, 0.1),
          at(ball(0.036, '#2a1408', { sx: 0.4, seg: 6 }), s * 0.09, 0.08, 0.25),
          at(ball(0.018, '#2a1408', { sx: 0.5, seg: 5, rings: 3 }), s * 0.042, 0.08, 0.41),
          ...Array.from({ length: 5 }, (_, i) => at(loft([{ y: 0, r: 0.002 }, { y: 0.045, r: 0.012 }], { c: '#fffaf0', seg: 4 }), s * (0.085 - i * 0.009), -0.06, 0.18 + i * 0.055)),
          at(box(0.03, 0.03, 0.12, D), s * 0.075, 0.15, 0.06),
        ]),
      ),
    );
    this.jaw = node(this.head, 0, -0.03, -0.02);
    part(this.jaw, join(
      at(loft([{ y: 0, rx: 0.09, rz: 0.03, c: D }, { y: 0.2, rx: 0.075, rz: 0.03, c: B }, { y: 0.42, rx: 0.035, rz: 0.022, c: '#ffd483' }], { seg: 8 }), 0, -0.05, 0, PI / 2),
      ...[-1, 1].flatMap((s) => Array.from({ length: 5 }, (_, i) => at(loft([{ y: 0, r: 0.011 }, { y: 0.036, r: 0.002 }], { c: '#fffaf0', seg: 4 }), s * (0.07 - i * 0.009), -0.03, 0.17 + i * 0.052))),
    ));
    let p: THREE.Object3D = node(this.body, 0, 0.9, -0.24);
    for (let i = 0; i < 9; i++) {
      const g = i ? node(p, 0, i < 5 ? -0.012 : 0.012, -0.12) : (p as THREE.Group);
      part(g, at(vert(1.15 - i * 0.1), 0, 0, 0, 1.3));
      this.tail.push(g);
      p = g;
    }
    this.ll = node(this.body, 0.12, 0.84, -0.13);
    this.lr = node(this.body, -0.12, 0.84, -0.13);
    for (const [l, s] of [[this.ll, 1], [this.lr, -1]] as const)
      part(l, ground(join(
        tube([[0, 0.02, 0], [s * 0.04, -0.17, 0.12], [s * 0.05, -0.34, 0.2]], [0.052, 0.034, 0.046], { c: B, seg: 6 }),
        tube([[s * 0.05, -0.34, 0.2], [s * 0.05, -0.5, 0.06], [s * 0.05, -0.64, -0.07]], [0.044, 0.026, 0.034], { c: '#dfa348', seg: 6 }),
        tube([[s * 0.05, -0.64, -0.07], [s * 0.05, -0.8, 0.05]], [0.03, 0.028], { c: B, seg: 5 }),
        ...[-0.06, 0, 0.06].map((k) => tube([[s * 0.05, -0.81, 0.04], [s * 0.05 + k, -0.825, 0.2 - Math.abs(k) * 0.5]], [0.026, 0.012], { c: B, seg: 5 })),
      ), -0.84, -0.4, 0.75));
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.5);
    const ph = m.dist * 5;
    this.ll.rotation.x = Math.sin(ph) * 0.6 * w;
    this.lr.rotation.x = -Math.sin(ph) * 0.6 * w;
    this.body.position.y = Math.abs(Math.cos(ph)) * 0.05 * w;
    this.body.rotation.z = Math.sin(ph) * 0.05 * w;
    const wag = m.mood === 'happy' ? 0.3 : 0.07;
    this.tail.forEach((g, i) => {
      g.rotation.y = Math.sin(m.t * (m.mood === 'happy' ? 9 : 1.6) - i * 0.45) * wag;
      if (i) g.rotation.x = i < 5 ? -0.02 : -0.07;
    });
    this.head.rotation.set(0.12 + Math.sin(m.t * 1.4) * 0.06 + Math.sin(ph * 2) * 0.05 * w, m.look + Math.sin(m.t * 0.6) * 0.15, 0);
    this.jaw.rotation.x = 0.1 + m.talk * Math.abs(Math.sin(m.t * 12)) * 0.32 + (m.mood === 'happy' ? 0.35 : 0);
  }
}

// ---------------------------------------------------------------- signal

const BARS = ['#e8e8e8', '#e8e31b', '#19dfe6', '#1fd63a', '#e01fd2', '#e52020', '#1f2be8', '#101010'];

export class Signal extends Creature {
  readonly height = 2.25;
  private legs: THREE.Group[] = [];
  private beacon: THREE.Mesh;
  private screen: THREE.CanvasTexture;
  private ctx: CanvasRenderingContext2D;
  private head: THREE.Group;
  private dish: THREE.Group;
  private last = -1;
  constructor() {
    super();
    const band = (y: number) => (Math.floor(y / 0.19) % 2 ? '#ffffff' : '#ff3524');
    const strut = (a: [number, number, number], b: [number, number, number], r = 0.02): Geo => {
      const n = 5;
      const ps = Array.from({ length: n + 1 }, (_, i): [number, number, number] => [a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n, a[2] + ((b[2] - a[2]) * i) / n]);
      return join(...ps.slice(1).map((p, i) => tube([ps[i], p], r, { c: band((ps[i][1] + p[1]) / 2 + 4), seg: 4 })));
    };
    const mast: Geo[] = [];
    const cr = (y: number) => 0.17 - (y - 0.62) * 0.075;
    const C: [number, number][] = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
    for (let i = 0; i < 4; i++) {
      const [sx, sz] = C[i];
      const [nx, nz] = C[(i + 1) % 4];
      mast.push(strut([sx * cr(0.62), 0.62, sz * cr(0.62)], [sx * cr(1.98), 1.98, sz * cr(1.98)], 0.022));
      for (let k = 0; k < 5; k++) {
        const y0 = 0.62 + k * 0.27;
        const y1 = y0 + 0.27;
        mast.push(tube([[sx * cr(y0), y0, sz * cr(y0)], [nx * cr(y1), y1, nz * cr(y1)]], 0.012, { c: band(y0 + 0.13), seg: 3 }));
        mast.push(tube([[sx * cr(y0), y0, sz * cr(y0)], [nx * cr(y0), y0, nz * cr(y0)]], 0.013, { c: band(y0), seg: 3 }));
      }
    }
    const yagi = (s: number): Geo => join(
      tube([[s * 0.14, 1.2, 0.06], [s * 0.62, 1.1, 0.26]], 0.016, { c: '#c7ced6', seg: 4 }),
      ...Array.from({ length: 6 }, (_, i) => {
        const t = 0.15 + i * 0.165;
        const x = s * (0.14 + 0.48 * t);
        const y = 1.2 - 0.1 * t;
        const z = 0.06 + 0.2 * t;
        const L = 0.17 - i * 0.017;
        return tube([[x, y - L, z], [x, y + L, z]], 0.011, { c: i % 2 ? '#ffd21f' : '#dfe6ee', seg: 3 });
      }),
    );
    part(
      this.body,
      join(
        mast,
        yagi(1),
        yagi(-1),
        tube(curve([[0.1, 1.42, -0.12], [0.26, 1.0, -0.2], [0.1, 0.66, -0.16], [0.2, 0.34, -0.16]], 9), 0.016, { c: '#1a1d22', seg: 4 }),
        tube(curve([[-0.08, 1.42, -0.12], [-0.22, 1.1, -0.22], [-0.16, 0.8, -0.2]], 7), 0.016, { c: '#1f5fd0', seg: 4 }),
        at(box(0.22, 0.24, 0.14, '#4a525c'), 0, 0.72, 0),
        ...[0, 1, 2].map((i) => at(box(0.03, 0.03, 0.02, ['#2ee05a', '#ffd21f', '#ff3524'][i]), -0.06 + i * 0.06, 0.86, 0.075)),
      ),
    );
    this.beacon = part(this.body, at(ball(0.07, '#ff2a1a', { seg: 7 }), 0, 2.06, 0), glow({ color: '#ffffff' }), false);
    this.head = node(this.body, 0, 1.36, 0.06);
    part(this.head, join(
      box(0.5, 0.42, 0.3, '#e8862e', 0.97),
      at(box(0.3, 0.3, 0.16, '#8f4a16', 0.9), 0, 0.06, -0.2),
      at(box(0.42, 0.33, 0.02, '#1b1e23'), -0.02, 0.045, 0.145),
      at(cyl(0.022, 0.022, 0.03, '#f0f0f0', 6), 0.215, 0.27, 0.15, PI / 2),
      at(cyl(0.022, 0.022, 0.03, '#f0f0f0', 6), 0.215, 0.19, 0.15, PI / 2),
      tube([[0.04, 0.42, -0.05], [0.26, 0.76, -0.1]], [0.012, 0.007], { c: '#e6edf4', seg: 4 }),
      tube([[-0.04, 0.42, -0.05], [-0.22, 0.8, -0.1]], [0.012, 0.007], { c: '#e6edf4', seg: 4 }),
    ));
    const cv = document.createElement('canvas');
    cv.width = 32;
    cv.height = 24;
    this.ctx = cv.getContext('2d')!;
    this.screen = new THREE.CanvasTexture(cv);
    this.screen.magFilter = this.screen.minFilter = THREE.NearestFilter;
    this.screen.generateMipmaps = false;
    this.screen.colorSpace = THREE.SRGBColorSpace;
    part(this.head, at(card(0.37, 0.28), -0.03, 0.07, 0.168), glow({ map: this.screen }), false);
    this.dish = node(this.body, -0.17, 1.86, 0.03);
    part(this.dish, join(
      at(shell([{ y: 0, r: 0.02, c: '#cfd6de' }, { y: 0.03, r: 0.1, c: '#eef3f7' }, { y: 0.09, r: 0.16, c: '#ffffff' }], 0, PI * 2, 10, { both: true }), 0, 0, 0, PI / 2),
      tube([[0, 0, 0.02], [0, 0, 0.16]], 0.008, { c: '#8a929a', seg: 3 }),
      at(ball(0.02, '#ff3524', { seg: 5, rings: 3 }), 0, 0, 0.17),
    ), SOLID2);
    for (let i = 0; i < 3; i++) {
      const a = (i / 3) * PI * 2 + PI / 2;
      const g = node(this.body, Math.cos(a) * 0.12, 0.66, Math.sin(a) * 0.12);
      const x = Math.cos(a) * 0.26;
      const z = Math.sin(a) * 0.26;
      const o = 0.05;
      const px = -Math.sin(a) * o;
      const pz = Math.cos(a) * o;
      part(g, join(
        strut([px, 0, pz], [x, -0.62, z], 0.018),
        strut([-px, 0, -pz], [x, -0.62, z], 0.018),
        ...[0.25, 0.5, 0.75].map((t) => tube([[px * (1 - t) + x * t, -0.62 * t, pz * (1 - t) + z * t], [-px * (1 - t) + x * t, -0.62 * t, -pz * (1 - t) + z * t]], 0.012, { c: '#ffffff', seg: 3 })),
        at(cyl(0.07, 0.05, 0.04, '#2b3036', 7), x, -0.66, z),
      ));
      this.legs.push(g);
    }
  }
  update(_dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.5);
    const ph = m.dist * 6.2;
    this.legs.forEach((l, i) => {
      const s = Math.sin(ph + (i * PI * 2) / 3);
      l.rotation.x = s * 0.28 * w;
      l.position.y = 0.66 + Math.max(0, s) * 0.05 * w;
    });
    this.body.rotation.z = Math.sin(ph) * 0.05 * w;
    this.head.rotation.y = m.look * 0.8 + Math.sin(m.t * 0.8) * 0.1;
    this.dish.rotation.y = Math.sin(m.t * 0.5) * 1.1;
    const on = Math.sin(m.t * 4) > -0.2;
    (this.beacon.material as THREE.MeshBasicMaterial).color.setScalar(on ? 1.6 : 0.25);
    const f = Math.floor(m.t * 10);
    if (f !== this.last) {
      this.last = f;
      this.draw(f, m);
    }
  }
  private draw(f: number, m: Motion): void {
    const c = this.ctx;
    for (let i = 0; i < 8; i++) {
      c.fillStyle = BARS[i];
      c.fillRect(i * 4, 0, 4, 24);
    }
    if (m.mood === 'upset' || f % 47 < 3) {
      for (let y = 0; y < 24; y += 1) for (let x = 0; x < 32; x += 2) if (hash(x, y, f) > 0.45) {
        const v = Math.floor(hash(y, x, f) * 255);
        c.fillStyle = `rgb(${v},${v},${v})`;
        c.fillRect(x, y, 2, 1);
      }
    }
    // Someone left a face on the test card.
    c.fillStyle = '#0a0a0c';
    const bl = f % 41 < 2;
    c.fillRect(8, bl ? 11 : 7, 4, bl ? 2 : 7);
    c.fillRect(20, bl ? 11 : 7, 4, bl ? 2 : 7);
    if (m.mood === 'happy') {
      c.fillRect(11, 17, 2, 2);
      c.fillRect(13, 19, 6, 2);
      c.fillRect(19, 17, 2, 2);
    } else c.fillRect(12, 18, 8, m.talk > 0.1 && f % 2 ? 4 : 2);
    c.fillStyle = 'rgba(255,255,255,0.35)';
    c.fillRect(0, (f * 3) % 24, 32, 1);
    this.screen.needsUpdate = true;
  }
}

export type CreatureKind = 'moth' | 'reservoir' | 'beetroot' | 'pigeons' | 'frost' | 'statue' | 'fossil' | 'signal';

export function creature(k: CreatureKind): Actor {
  switch (k) {
    case 'moth': return new Moth();
    case 'reservoir': return new Reservoir();
    case 'beetroot': return new Beetroot();
    case 'pigeons': return new Pigeons();
    case 'frost': return new Frost();
    case 'statue': return new Statue();
    case 'fossil': return new Fossil();
    case 'signal': return new Signal();
  }
}
void tint;
