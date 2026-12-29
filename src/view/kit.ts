// Geometry kit. Every model in the game is lofted, swept or boxed from these,
// carries its colour in the vertices, and ends up as one merged mesh per moving part.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export type Col = number | string;
export type Geo = THREE.BufferGeometry;
type P3 = [number, number, number];

const tmpC = new THREE.Color();
const tmpM = new THREE.Matrix4();
const tmpQ = new THREE.Quaternion();
const tmpE = new THREE.Euler();

function make(pos: number[], col: number[], uv: number[], idx: number[], flat = false): Geo {
  let g: Geo = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  if (flat) g = g.toNonIndexed();
  g.computeVertexNormals();
  return flat ? g : g.toNonIndexed();
}

export interface Ring {
  y: number;
  r?: number;
  rx?: number;
  rz?: number;
  x?: number;
  z?: number;
  /** Superellipse power: 2 is round, 6 is nearly square. */
  n?: number;
  c?: Col;
}
export interface LoftOpts {
  seg?: number;
  c?: Col;
  capTop?: boolean;
  capBottom?: boolean;
  flat?: boolean;
  /** Radius multiplier by angle and ring index, for folds, fur and scallops. */
  warp?: (a: number, i: number) => number;
  /** Rotate the first vertex, in radians. */
  start?: number;
}

/** Stack of rings along Y. Coats, heads, bottles, bodies. */
export function loft(rings: Ring[], o: LoftOpts = {}): Geo {
  const seg = o.seg ?? 8;
  const pos: number[] = [];
  const col: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];
  const start = o.start ?? 0;
  const y0 = rings[0].y;
  const y1 = rings[rings.length - 1].y;
  const ring = (r: Ring, i: number) => {
    tmpC.set(r.c ?? o.c ?? 0xffffff);
    const rx = r.rx ?? r.r ?? 0;
    const rz = r.rz ?? r.r ?? rx;
    const p = 2 / (r.n ?? 2);
    for (let j = 0; j < seg; j++) {
      const a = start + (j / seg) * Math.PI * 2;
      const ca = Math.cos(a);
      const sa = Math.sin(a);
      const w = o.warp ? o.warp(a, i) : 1;
      pos.push(
        (r.x ?? 0) + Math.sign(ca) * Math.pow(Math.abs(ca), p) * rx * w,
        r.y,
        (r.z ?? 0) + Math.sign(sa) * Math.pow(Math.abs(sa), p) * rz * w,
      );
      col.push(tmpC.r, tmpC.g, tmpC.b);
      uv.push(j / seg, y1 === y0 ? 0 : (r.y - y0) / (y1 - y0));
    }
  };
  rings.forEach(ring);
  for (let i = 0; i < rings.length - 1; i++) {
    for (let j = 0; j < seg; j++) {
      const a = i * seg + j;
      const b = i * seg + ((j + 1) % seg);
      idx.push(a, a + seg, b, b, a + seg, b + seg);
    }
  }
  const cap = (r: Ring, i: number, up: boolean) => {
    const base = pos.length / 3;
    ring(r, i);
    tmpC.set(r.c ?? o.c ?? 0xffffff);
    pos.push(r.x ?? 0, r.y, r.z ?? 0);
    col.push(tmpC.r, tmpC.g, tmpC.b);
    uv.push(0.5, up ? 1 : 0);
    const ctr = base + seg;
    for (let j = 0; j < seg; j++) {
      const a = base + j;
      const b = base + ((j + 1) % seg);
      if (up) idx.push(ctr, b, a);
      else idx.push(ctr, a, b);
    }
  };
  if (o.capTop ?? true) cap(rings[rings.length - 1], rings.length - 1, true);
  if (o.capBottom ?? true) cap(rings[0], 0, false);
  return make(pos, col, uv, idx, o.flat);
}

export interface TubeOpts {
  seg?: number;
  c?: Col;
  /** Colour along the length, first to last point. */
  cs?: Col[];
  flat?: boolean;
  /** Squash the cross-section along its binormal. */
  squash?: number;
}

/** Sweep a round section along points. Limbs, tails, cables, stems, ribs. */
export function tube(pts: P3[], radii: number | number[], o: TubeOpts = {}): Geo {
  const seg = o.seg ?? 5;
  const pos: number[] = [];
  const col: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];
  const v = pts.map((p) => new THREE.Vector3(...p));
  const n = v.length;
  const T = v.map((_, i) =>
    new THREE.Vector3().subVectors(v[Math.min(i + 1, n - 1)], v[Math.max(i - 1, 0)]).normalize(),
  );
  const N = new THREE.Vector3(0, 0, 1);
  if (Math.abs(T[0].dot(N)) > 0.9) N.set(1, 0, 0);
  N.addScaledVector(T[0], -N.dot(T[0])).normalize();
  const B = new THREE.Vector3();
  const q = new THREE.Quaternion();
  for (let i = 0; i < n; i++) {
    if (i > 0) N.applyQuaternion(q.setFromUnitVectors(T[i - 1], T[i]));
    N.addScaledVector(T[i], -N.dot(T[i])).normalize();
    B.crossVectors(T[i], N);
    const r = typeof radii === 'number' ? radii : radii[Math.min(i, radii.length - 1)];
    tmpC.set(o.cs ? o.cs[Math.min(i, o.cs.length - 1)] : (o.c ?? 0xffffff));
    for (let j = 0; j < seg; j++) {
      const a = (j / seg) * Math.PI * 2;
      const ca = Math.cos(a) * r;
      const sa = Math.sin(a) * r * (o.squash ?? 1);
      pos.push(v[i].x + N.x * ca + B.x * sa, v[i].y + N.y * ca + B.y * sa, v[i].z + N.z * ca + B.z * sa);
      col.push(tmpC.r, tmpC.g, tmpC.b);
      uv.push(j / seg, i / (n - 1));
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let j = 0; j < seg; j++) {
      const a = i * seg + j;
      const b = i * seg + ((j + 1) % seg);
      idx.push(a, b, a + seg, b, b + seg, a + seg);
    }
  }
  // Close both ends with a point.
  for (const [i, flip] of [
    [0, true],
    [n - 1, false],
  ] as [number, boolean][]) {
    const ctr = pos.length / 3;
    tmpC.set(o.cs ? o.cs[Math.min(i, o.cs.length - 1)] : (o.c ?? 0xffffff));
    pos.push(v[i].x, v[i].y, v[i].z);
    col.push(tmpC.r, tmpC.g, tmpC.b);
    uv.push(0.5, i ? 1 : 0);
    for (let j = 0; j < seg; j++) {
      const a = i * seg + j;
      const b = i * seg + ((j + 1) % seg);
      if (flip) idx.push(ctr, b, a);
      else idx.push(ctr, a, b);
    }
  }
  return make(pos, col, uv, idx, o.flat);
}

/** Smooth curve through points, for feeding tube(). */
export function curve(pts: P3[], n: number): P3[] {
  const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)));
  return c.getPoints(n).map((p) => [p.x, p.y, p.z]);
}

/** Box centred on X/Z and sitting on y=0. Taper shrinks the top. */
export function box(w: number, h: number, d: number, c: Col, taper = 1, taperZ = taper): Geo {
  const g = new THREE.BoxGeometry(w, h, d).toNonIndexed();
  g.translate(0, h / 2, 0);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    if (p.getY(i) > h * 0.5) {
      p.setX(i, p.getX(i) * taper);
      p.setZ(i, p.getZ(i) * taperZ);
    }
  }
  g.computeVertexNormals();
  return tint(g, c);
}

export function ball(r: number, c: Col, o: { sx?: number; sy?: number; sz?: number; seg?: number; rings?: number; flat?: boolean } = {}): Geo {
  const n = o.rings ?? 5;
  const rings: Ring[] = [];
  for (let i = 0; i <= n; i++) {
    const a = -Math.PI / 2 + (i / n) * Math.PI;
    const rr = Math.max(0.02 * r, Math.cos(a) * r);
    rings.push({ y: Math.sin(a) * r * (o.sy ?? 1), rx: rr * (o.sx ?? 1), rz: rr * (o.sz ?? 1), c });
  }
  return loft(rings, { seg: o.seg ?? 7, flat: o.flat });
}

export function cyl(r0: number, r1: number, h: number, c: Col, seg = 8, flat = false): Geo {
  return loft([{ y: 0, r: r0 }, { y: h, r: r1 }], { seg, c, flat });
}

/** Flat card in the XY plane, centred on X, sitting on y=0, facing +Z. UV covers the card. */
export function card(w: number, h: number, c: Col = 0xffffff, uv: [number, number, number, number] = [0, 0, 1, 1]): Geo {
  const g = new THREE.PlaneGeometry(w, h).toNonIndexed();
  g.translate(0, h / 2, 0);
  const u = g.attributes.uv;
  for (let i = 0; i < u.count; i++) {
    u.setXY(i, uv[0] + u.getX(i) * (uv[2] - uv[0]), uv[1] + u.getY(i) * (uv[3] - uv[1]));
  }
  return tint(g, c);
}

/** Free polygon given as triangles of points. Wings, leaves, fins. */
export function tris(points: P3[], faces: [number, number, number][], c: Col | Col[], doubleSided = true): Geo {
  const pos: number[] = [];
  const col: number[] = [];
  const uv: number[] = [];
  const push = (i: number) => {
    pos.push(...points[i]);
    tmpC.set(Array.isArray(c) ? c[i] : c);
    col.push(tmpC.r, tmpC.g, tmpC.b);
    uv.push(0, 0);
  };
  for (const [a, b, d] of faces) {
    push(a);
    push(b);
    push(d);
    if (doubleSided) {
      push(a);
      push(d);
      push(b);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

export function tint(g: Geo, c: Col): Geo {
  tmpC.set(c);
  const n = g.attributes.position.count;
  const a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) a.set([tmpC.r, tmpC.g, tmpC.b], i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return g;
}

/** Recolour vertices by position. Return null to leave one alone. */
export function paint(g: Geo, fn: (x: number, y: number, z: number, n: THREE.Vector3) => Col | null): Geo {
  const p = g.attributes.position;
  const nn = g.attributes.normal;
  const c = g.attributes.color;
  const v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.set(nn.getX(i), nn.getY(i), nn.getZ(i));
    const r = fn(p.getX(i), p.getY(i), p.getZ(i), v);
    if (r === null) continue;
    tmpC.set(r);
    c.setXYZ(i, tmpC.r, tmpC.g, tmpC.b);
  }
  return g;
}

/** Darken towards the bottom: cheap contact shading that grounds everything. */
export function ground(g: Geo, y0: number, y1: number, k = 0.55): Geo {
  const p = g.attributes.position;
  const c = g.attributes.color;
  for (let i = 0; i < p.count; i++) {
    const t = Math.min(1, Math.max(0, (p.getY(i) - y0) / (y1 - y0)));
    const m = k + (1 - k) * t * t * (3 - 2 * t);
    c.setXYZ(i, c.getX(i) * m, c.getY(i) * m, c.getZ(i) * m);
  }
  return g;
}

/** Transform in place and hand the geometry back, so builders read top to bottom. */
export function at(g: Geo, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, s: number | P3 = 1): Geo {
  const sc = typeof s === 'number' ? new THREE.Vector3(s, s, s) : new THREE.Vector3(...s);
  tmpM.compose(new THREE.Vector3(x, y, z), tmpQ.setFromEuler(tmpE.set(rx, ry, rz)), sc);
  g.applyMatrix4(tmpM);
  if (sc.x * sc.y * sc.z < 0) {
    // Mirrored: flip the winding back.
    for (const k of Object.keys(g.attributes)) {
      const a = g.attributes[k] as THREE.BufferAttribute;
      const n = a.itemSize;
      const arr = a.array as Float32Array;
      for (let t = 0; t < a.count; t += 3) {
        for (let e = 0; e < n; e++) {
          const i1 = (t + 1) * n + e;
          const i2 = (t + 2) * n + e;
          const w = arr[i1];
          arr[i1] = arr[i2];
          arr[i2] = w;
        }
      }
    }
  }
  return g;
}

export function join(...gs: (Geo | Geo[] | null | undefined | false)[]): Geo {
  const list = gs.flat().filter(Boolean) as Geo[];
  const clean = list.map((g) => {
    const h = g.index ? g.toNonIndexed() : g;
    for (const k of Object.keys(h.attributes)) if (!['position', 'normal', 'color', 'uv'].includes(k)) h.deleteAttribute(k);
    return h;
  });
  const m = mergeGeometries(clean, false);
  if (!m) throw new Error('kit.join: geometries do not match');
  return m;
}

/** Open curved sheet: rings swept between two angles (90 degrees is the front, +Z). Aprons, faces, capes. */
export function shell(rings: Ring[], a0: number, a1: number, seg: number, o: { c?: Col; both?: boolean } = {}): Geo {
  const pos: number[] = [];
  const col: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];
  const n = rings.length;
  rings.forEach((r, i) => {
    tmpC.set(r.c ?? o.c ?? 0xffffff);
    const rx = r.rx ?? r.r ?? 0;
    const rz = r.rz ?? r.r ?? rx;
    for (let j = 0; j <= seg; j++) {
      const a = a0 + ((a1 - a0) * j) / seg;
      pos.push((r.x ?? 0) + Math.cos(a) * rx, r.y, (r.z ?? 0) + Math.sin(a) * rz);
      col.push(tmpC.r, tmpC.g, tmpC.b);
      uv.push(1 - j / seg, i / (n - 1));
    }
  });
  for (let i = 0; i < n - 1; i++)
    for (let j = 0; j < seg; j++) {
      const a = i * (seg + 1) + j;
      const c = a + seg + 1;
      idx.push(a, c, a + 1, a + 1, c, c + 1);
    }
  const g = make(pos, col, uv, idx);
  if (!o.both) return g;
  const back = make(pos, col, uv, idx.slice().reverse());
  return join(g, back);
}
