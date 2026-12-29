// The disguise: ordinary people in ordinary coats. Also the clerk.
import * as THREE from 'three';
import { at, ball, box, card, cyl, ground, join, loft, paint, shell, tube, type Col, type Geo, type Ring } from './kit';
import { lit, SOLID, SOLID2 } from './lighting';
import { hash, tex, tone, type Ctx } from './textures';
import { damp, node, part, type Actor, type Motion } from './actor';

export type CoatKind = 'overcoat' | 'raincoat' | 'parka' | 'jacket' | 'cardigan' | 'tee';
export type HatKind = 'none' | 'beanie' | 'bucket' | 'flat' | 'scarf' | 'hood' | 'wide' | 'cap' | 'visor';
export type HairKind = 'short' | 'bob' | 'bun' | 'bald' | 'curly' | 'long';

export interface Look {
  skin: string;
  hair: string;
  hairKind: HairKind;
  coat: CoatKind;
  coatColor: string;
  trim: string;
  legs: string;
  shoes: string;
  hat: HatKind;
  hatColor: string;
  scarf?: string;
  glasses?: boolean;
  headphones?: boolean;
  bag?: string;
  beard?: boolean;
  shorts?: boolean;
  /** Lump under the back of the coat. */
  bump?: boolean;
  furry?: boolean;
  tall: number;
  wide: number;
  eyes: number;
}

const HEAD: Ring[] = [
  { y: 0.0, r: 0.07 },
  { y: 0.025, rx: 0.115, rz: 0.11 },
  { y: 0.09, rx: 0.157, rz: 0.15 },
  { y: 0.18, rx: 0.175, rz: 0.172 },
  { y: 0.27, rx: 0.166, rz: 0.17 },
  { y: 0.34, rx: 0.12, rz: 0.125 },
  { y: 0.375, r: 0.045 },
];

const grow = (r: Ring[], k: number, from = 0): Ring[] =>
  r.slice(from).map((q) => ({ y: q.y + k * 0.25, rx: (q.rx ?? q.r!) + k, rz: (q.rz ?? q.r!) + k }));

// ------------------------------------------------------------------ faces

const FW = 28;
const FH = 20;

/** Four expressions side by side: neutral, blink, happy, worried. */
function faceTexture(l: Look): THREE.CanvasTexture {
  return tex(FW * 4, FH, (c) => {
    for (let e = 0; e < 4; e++) drawFace(c, e * FW, e, l);
  });
}

function drawFace(c: Ctx, ox: number, e: number, l: Look): void {
  const ink = '#1c1a20';
  const R = (x: number, y: number, w: number, h: number, k: string) => {
    c.fillStyle = k;
    c.fillRect(ox + x, y, w, h);
  };
  const gap = 5 + (l.eyes % 2);
  const exL = 14 - gap - 1;
  const exR = 14 + gap - 1;
  const ey = 7;
  // Cheeks first, so they sit under everything.
  const blush = tone(l.skin, -0.16);
  R(exL - 2, ey + 6, 3, 2, blush);
  R(exR + 1, ey + 6, 3, 2, blush);
  for (const ex of [exL, exR]) {
    if (e === 1) R(ex - 1, ey + 3, 4, 1, ink);
    else if (e === 2) {
      R(ex - 1, ey + 2, 1, 1, ink);
      R(ex, ey + 1, 2, 1, ink);
      R(ex + 2, ey + 2, 1, 1, ink);
    } else {
      R(ex, ey, 2, 5, ink);
      R(ex, ey, 1, 1, '#ffffff');
    }
  }
  const brow = l.hairKind === 'bald' ? tone(l.skin, -0.4) : tone(l.hair, -0.1);
  const by = e === 3 ? 4 : e === 2 ? 3 : 4;
  R(exL - 1, by + (e === 3 ? 0 : 0), 4, 1, brow);
  R(exR - 1, by, 4, 1, brow);
  if (e === 3) {
    R(exL + 2, by - 1, 1, 1, brow);
    R(exR - 1, by - 1, 1, 1, brow);
  }
  R(13, ey + 5, 2, 1, tone(l.skin, -0.24)); // nose shade
  const lip = tone(l.skin, -0.45);
  if (l.beard) {
    R(7, 14, 14, 6, tone(l.hair, 0));
    R(9, 13, 10, 1, tone(l.hair, 0));
  }
  if (e === 2) {
    R(11, 15, 1, 1, lip);
    R(12, 16, 4, 1, lip);
    R(16, 15, 1, 1, lip);
  } else if (e === 3) {
    R(12, 15, 4, 2, '#5b2a2a');
  } else R(12, 15, 4, 1, lip);
  if (l.glasses) {
    c.strokeStyle = '#26303a';
    c.lineWidth = 1;
    c.strokeRect(ox + exL - 2.5, ey - 1.5, 6, 7);
    c.strokeRect(ox + exR - 2.5, ey - 1.5, 6, 7);
    R(exL + 4, ey + 1, exR - exL - 6, 1, '#26303a');
  }
}

// ------------------------------------------------------------------ pieces

function hairGeo(l: Look): Geo | null {
  if (l.hairKind === 'bald') return null;
  const k = l.hairKind === 'curly' ? 0.045 : 0.022;
  const low = l.hairKind === 'bob' ? -0.02 : l.hairKind === 'long' ? -0.2 : 0.08;
  const rings: Ring[] = [
    { y: low, rx: 0.15 + k + (l.hairKind === 'bob' ? 0.03 : 0), rz: 0.14 + k },
    ...grow(HEAD, k, 2),
  ];
  const g = loft(rings, {
    seg: 10,
    c: l.hair,
    warp: l.hairKind === 'curly' ? (a, i) => 1 + 0.07 * Math.sin(a * 5 + i * 2.1) : undefined,
  });
  // Cut a fringe: anything in front climbs up to the hairline.
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const z = p.getZ(i);
    const x = p.getX(i);
    const y = p.getY(i);
    const f = Math.max(0, Math.min(1, (z / 0.17 + 0.05) / 0.5));
    const part = 0.265 + 0.03 * Math.sin(x * 16 + l.eyes);
    const line = low + (part - low) * f;
    if (y < line) {
      p.setY(i, line);
      if (f > 0.6) p.setZ(i, z * 0.985);
    }
  }
  g.computeVertexNormals();
  paint(g, (_x, y) => tone(l.hair, (y - 0.2) * 0.9));
  if (l.hairKind === 'bun') return join(g, at(ball(0.085, tone(l.hair, 0.06)), 0, 0.35, -0.13));
  return g;
}

function hatGeo(l: Look): Geo | null {
  const c = l.hatColor;
  switch (l.hat) {
    case 'none':
      return null;
    case 'beanie':
      return join(
        loft([{ y: 0.24, r: 0.2 }, { y: 0.3, r: 0.202 }], { c: tone(c, 0.14), seg: 10 }),
        loft([{ y: 0.29, r: 0.192 }, { y: 0.37, r: 0.165 }, { y: 0.43, r: 0.09 }, { y: 0.45, r: 0.03 }], { c, seg: 10 }),
        at(ball(0.04, tone(c, 0.2)), 0, 0.47, 0),
      );
    case 'bucket':
      return join(
        loft([{ y: 0.22, r: 0.265 }, { y: 0.3, r: 0.19 }], { c: tone(c, -0.08), seg: 10 }),
        loft([{ y: 0.3, r: 0.188 }, { y: 0.42, r: 0.15 }], { c, seg: 10 }),
      );
    case 'wide':
      return join(
        loft([{ y: 0.275, r: 0.33 }, { y: 0.295, r: 0.33 }, { y: 0.31, r: 0.19 }], { c: tone(c, -0.06), seg: 12 }),
        loft([{ y: 0.3, r: 0.185 }, { y: 0.44, rx: 0.15, rz: 0.165 }, { y: 0.45, rx: 0.1, rz: 0.12 }], { c, seg: 10 }),
        loft([{ y: 0.305, r: 0.19 }, { y: 0.335, r: 0.186 }], { c: '#1e1c1c', seg: 10 }),
      );
    case 'flat':
      return join(
        loft([{ y: 0.28, rx: 0.2, rz: 0.21 }, { y: 0.35, rx: 0.2, rz: 0.22, z: 0.02 }, { y: 0.39, rx: 0.12, rz: 0.14, z: 0.01 }], { c, seg: 10 }),
        at(box(0.24, 0.02, 0.12, tone(c, -0.15)), 0, 0.275, 0.2, 0.15),
      );
    case 'cap':
    case 'visor': {
      const peak = at(loft([{ y: 0, rx: 0.15, rz: 0.13 }, { y: 0.018, rx: 0.145, rz: 0.125 }], { c: tone(c, -0.12), seg: 10 }), 0, 0.275, 0.16, 0.14);
      const band = loft([{ y: 0.265, r: 0.188 }, { y: 0.315, r: 0.184 }], { c, seg: 10 });
      if (l.hat === 'visor') return join(peak, band);
      return join(peak, loft([{ y: 0.27, r: 0.188 }, { y: 0.35, r: 0.165 }, { y: 0.41, r: 0.08 }, { y: 0.42, r: 0.02 }], { c, seg: 10 }));
    }
    case 'scarf': {
      // Headscarf, tied under the chin.
      const g = loft(grow(HEAD, 0.03, 1), { c, seg: 10 });
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) if (p.getZ(i) > 0.1 && p.getY(i) < 0.27 && Math.abs(p.getX(i)) < 0.13) p.setZ(i, 0.06);
      return join(g, at(box(0.09, 0.06, 0.05, tone(c, -0.1)), 0, -0.02, 0.13));
    }
    case 'hood': {
      const g = loft([{ y: -0.02, rx: 0.17, rz: 0.17 }, ...grow(HEAD, 0.045, 2)], { c, seg: 10 });
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) if (p.getZ(i) > 0.09 && p.getY(i) < 0.29 && Math.abs(p.getX(i)) < 0.15) p.setZ(i, 0.07);
      return g;
    }
  }
}

function torsoGeo(l: Look): Geo {
  const c = l.coatColor;
  const dk = tone(c, -0.22);
  const w = l.wide;
  const hem = l.coat === 'overcoat' ? -0.44 : l.coat === 'raincoat' ? -0.36 : l.coat === 'parka' ? -0.2 : l.coat === 'cardigan' ? -0.12 : -0.06;
  const flare = l.coat === 'raincoat' ? 0.1 : l.coat === 'overcoat' ? 0.055 : 0.02;
  const R = (y: number, rx: number, rz: number, k: Col = c): Ring => ({ y, rx: rx * w, rz: rz * w, n: 2.5, c: k });
  const g = loft(
    [
      R(hem, 0.215 + flare, 0.17 + flare, dk),
      R(hem + 0.03, 0.213 + flare, 0.168 + flare),
      R(0, 0.208 + flare * 0.3, 0.16 + flare * 0.25),
      R(0.18, 0.218, 0.158),
      R(0.36, 0.232, 0.148),
      R(0.45, 0.19, 0.125),
      R(0.5, 0.092, 0.085),
    ],
    { seg: 12, warp: l.furry ? (a, i) => 1.06 + 0.05 * Math.sin(a * 6 + i * 2.4) : undefined },
  );
  const bits: Geo[] = [g];
  const front = (y: number) => 0.166 * w + (y < 0 ? flare * Math.min(1, -y / 0.4) : 0);
  if (l.coat !== 'tee') {
    // Placket and buttons.
    for (let i = 0; i < 4; i++) {
      const y = 0.3 - i * 0.13;
      if (y > hem + 0.04) bits.push(at(box(0.028, 0.028, 0.02, l.trim), 0.035, y, front(y) - 0.012));
    }
    bits.push(at(box(0.012, 0.34 - hem, 0.012, dk), 0, hem + 0.04, front(hem) - 0.02 - flare * 0.4, -flare * 0.75));
    // Pocket flaps.
    for (const s of [-1, 1]) bits.push(at(box(0.1, 0.022, 0.02, dk), s * 0.115 * w, -0.02, 0.142 * w + flare * 0.3, 0, s * 0.42));
  }
  if (l.coat === 'overcoat') {
    for (const s of [-1, 1]) bits.push(at(box(0.07, 0.17, 0.018, tone(c, 0.1), 1.25), s * 0.05, 0.27, 0.146 * w, -0.12, s * 0.2, s * 0.32));
  }
  if (l.coat === 'parka') bits.push(loft([{ y: 0.42, rx: 0.17, rz: 0.15 }, { y: 0.5, rx: 0.2, rz: 0.185 }, { y: 0.54, rx: 0.15, rz: 0.14 }], { c: l.trim, seg: 10, warp: (a, i) => 1 + 0.06 * Math.sin(a * 7 + i) }));
  else if (l.coat === 'raincoat' && l.hat !== 'hood') bits.push(at(loft([{ y: 0, rx: 0.16, rz: 0.1 }, { y: 0.08, rx: 0.19, rz: 0.13 }, { y: 0.13, rx: 0.12, rz: 0.08 }], { c: tone(c, -0.08), seg: 9 }), 0, 0.4, -0.1));
  else if (l.coat !== 'tee') bits.push(loft([{ y: 0.45, rx: 0.13, rz: 0.12 }, { y: 0.52, rx: 0.115, rz: 0.11 }], { c: tone(c, 0.1), seg: 9 }));
  if (l.furry) bits.push(loft([{ y: 0.38, rx: 0.2, rz: 0.17 }, { y: 0.48, rx: 0.26, rz: 0.22 }, { y: 0.56, rx: 0.22, rz: 0.19 }], { c: l.trim, seg: 12, warp: (a, i) => 1 + 0.09 * Math.sin(a * 8 + i * 1.3) }));
  if (l.scarf) {
    bits.push(loft([{ y: 0.44, rx: 0.13, rz: 0.12 }, { y: 0.49, rx: 0.15, rz: 0.14 }, { y: 0.54, rx: 0.12, rz: 0.115 }], { c: l.scarf, seg: 9 }));
    bits.push(at(box(0.07, 0.26, 0.03, tone(l.scarf, -0.1)), 0.07, 0.22, 0.15 * w));
  }
  if (l.bump) bits.push(at(ball(0.17, tone(c, -0.05), { sx: 0.8, sy: 0.9 }), 0, 0.02, -0.2));
  if (l.bag) {
    bits.push(tube([[-0.16, 0.44, 0.05], [0.02, 0.2, 0.175 * w], [0.23 * w, -0.06, 0.09]], 0.014, { c: tone(l.bag, -0.3), seg: 4 }));
    bits.push(at(box(0.09, 0.2, 0.22, l.bag, 0.92), 0.27 * w, -0.24, 0.02));
  }
  return ground(join(bits), hem, 0.35, 0.66);
}

function armGeo(l: Look, s: number): Geo {
  const sleeve = l.coat === 'tee' ? l.skin : l.coatColor;
  const g = join(
    tube([[0, 0.02, 0], [s * 0.035, -0.22, 0.005], [s * 0.03, -0.43, 0.035]], [0.066, 0.058, 0.055], { c: sleeve, seg: 7 }),
    l.coat === 'tee' ? tube([[0, 0.03, 0], [s * 0.03, -0.14, 0]], [0.074, 0.076], { c: l.coatColor, seg: 7 }) : null,
    l.coat !== 'tee' ? at(cyl(0.06, 0.06, 0.035, tone(l.coatColor, -0.2), 7), s * 0.03, -0.445, 0.035) : null,
    at(ball(0.05, l.skin, { sy: 1.15, seg: 6, rings: 4 }), s * 0.03, -0.48, 0.045),
  );
  return g;
}

function legGeo(l: Look): Geo {
  const long = l.shorts ? 0.24 : 0.62;
  return ground(
    join(
      tube([[0, 0.02, 0], [0, -long * 0.55, 0.012], [0, -long, 0]], [0.09, 0.074, 0.068], { c: l.legs, seg: 7 }),
      l.shorts ? tube([[0, -0.2, 0], [0, -0.42, 0.012], [0, -0.62, 0]], [0.056, 0.055, 0.042], { c: l.skin, seg: 6 }) : null,
      at(loft([{ y: 0, rx: 0.062, rz: 0.115, n: 3 }, { y: 0.05, rx: 0.06, rz: 0.108, n: 3 }, { y: 0.095, rx: 0.052, rz: 0.06, z: -0.035 }], { c: l.shoes, seg: 8 }), 0, -0.7, 0.04),
    ),
    -0.7,
    -0.3,
    0.6,
  );
}

const faceGeo = (): Geo =>
  shell(grow(HEAD, 0.004).slice(1, 6), Math.PI * 0.19, Math.PI * 0.81, 8);

// ------------------------------------------------------------------ rig

export class Person implements Actor {
  readonly root = new THREE.Group();
  readonly hands: THREE.Object3D;
  readonly height: number;
  readonly head: THREE.Group;
  readonly torso: THREE.Group;
  readonly hips: THREE.Group;
  readonly armL: THREE.Group;
  readonly armR: THREE.Group;
  readonly legL: THREE.Group;
  readonly legR: THREE.Group;
  private face: THREE.Mesh;
  private faceTex: THREE.CanvasTexture;
  private blink = 1 + Math.random() * 3;
  private poseA = 0;
  private lift = 0;
  private sit = 0;

  constructor(readonly look: Look) {
    this.height = 1.6 * look.tall;
    const s = look.tall;
    this.root.scale.set(s, s, s);
    this.hips = node(this.root, 0, 0.7, 0);
    this.legL = node(this.hips, 0.095, 0, 0);
    this.legR = node(this.hips, -0.095, 0, 0);
    part(this.legL, legGeo(look));
    part(this.legR, legGeo(look));
    this.torso = node(this.hips);
    part(this.torso, torsoGeo(look));
    this.armL = node(this.torso, 0.232 * look.wide, 0.39, 0);
    this.armR = node(this.torso, -0.232 * look.wide, 0.39, 0);
    part(this.armL, armGeo(look, 1));
    part(this.armR, armGeo(look, -1));
    this.hands = node(this.torso, 0, 0.12, 0.4);
    this.head = node(this.torso, 0, 0.5, 0.005);
    const bits: Geo[] = [loft(HEAD, { seg: 10, c: look.skin })];
    paint(bits[0], (_x, y) => tone(look.skin, y < 0.06 ? -0.2 : (y - 0.2) * 0.25));
    for (const e of [-1, 1]) bits.push(at(ball(0.035, tone(look.skin, -0.08), { sx: 0.5, seg: 5, rings: 3 }), e * 0.172, 0.17, -0.005));
    const covered = look.hat !== 'none' && look.hat !== 'visor';
    const hair = hairGeo(look);
    if (hair) {
      if (covered) {
        const p = hair.attributes.position;
        for (let i = 0; i < p.count; i++) if (p.getY(i) > 0.27) p.setXYZ(i, p.getX(i) * 0.8, 0.27, p.getZ(i) * 0.8);
      }
      bits.push(hair);
    }
    const hat = hatGeo(look);
    if (hat) bits.push(hat);
    if (look.headphones) {
      bits.push(tube([[0.19, 0.18, 0], [0.18, 0.34, 0], [0, 0.43, 0], [-0.18, 0.34, 0], [-0.19, 0.18, 0]], 0.02, { c: '#2b2f36', seg: 5 }));
      for (const e of [-1, 1]) bits.push(at(cyl(0.065, 0.055, 0.05, '#c8462f', 8), e * 0.17, 0.17, 0, 0, 0, -e * Math.PI * 0.5));
    }
    part(this.head, join(bits));
    this.faceTex = faceTexture(look);
    this.faceTex.repeat.set(0.25, 1);
    this.face = part(this.head, faceGeo(), lit({ map: this.faceTex, alphaTest: 0.5 }), false);
  }

  setExpression(i: number): void {
    this.faceTex.offset.x = i * 0.25;
  }

  update(dt: number, m: Motion): void {
    const w = Math.min(1, m.speed / 1.6);
    const ph = m.dist * 5.4;
    const sw = Math.sin(ph) * 0.62 * w;
    const br = Math.sin(m.t * 2.1) * 0.5 + 0.5;
    this.sit = damp(this.sit, m.pose === 'sit' ? 1 : 0, 10, dt);
    this.poseA = damp(this.poseA, m.pose === 'hold' || m.pose === 'carry' ? 1 : 0, 14, dt);
    this.hips.position.y = 0.7 - this.sit * 0.36 + Math.abs(Math.cos(ph)) * 0.035 * w - 0.018 * w;
    this.legL.rotation.x = sw * (1 - this.sit) - this.sit * 1.42;
    this.legR.rotation.x = -sw * (1 - this.sit) - this.sit * 1.42;
    this.torso.rotation.set(0.05 * w + (m.mood === 'upset' ? 0.12 : 0), 0, Math.sin(ph) * 0.03 * w);
    this.torso.scale.set(1, 1 + br * 0.008, 1);
    const hold = this.poseA;
    if (m.pose === 'mop') {
      const k = Math.sin(m.t * 9);
      this.torso.rotation.x = 0.26;
      this.torso.rotation.y = k * 0.16;
      this.armL.rotation.set(-1.0 + k * 0.14, 0, -0.32);
      this.armR.rotation.set(-0.72 - k * 0.14, 0, 0.36);
    } else {
      this.armL.rotation.set(-sw * 0.8 * (1 - hold) - hold * 1.18, 0, (0.05 + br * 0.015) * (1 - hold) - hold * 0.3);
      this.armR.rotation.set(sw * 0.8 * (1 - hold) - hold * 1.18, 0, -(0.05 + br * 0.015) * (1 - hold) + hold * 0.3);
    }
    if (m.pose === 'wave') this.armR.rotation.set(0.1, 0, damp(this.lift, -2.55, 5, dt) + Math.sin(m.t * 7.5) * 0.24);
    this.lift = damp(this.lift, m.pose === 'wave' ? -2.55 : 0, 5, dt);
    if (m.mood === 'happy') this.root.position.y = Math.abs(Math.sin(m.t * 9)) * 0.06;
    else this.root.position.y = damp(this.root.position.y, 0, 14, dt);
    this.head.rotation.y = damp(this.head.rotation.y, m.look, 9, dt);
    this.head.rotation.x = Math.sin(m.t * 11) * 0.06 * m.talk + (m.mood === 'upset' ? 0.22 : 0);
    this.head.rotation.z = Math.sin(m.t * 0.7) * 0.03;
    this.blink -= dt;
    if (this.blink < -0.12) this.blink = 1.6 + Math.random() * 3.4;
    const mood = m.mood === 'happy' ? 2 : m.mood === 'worried' || m.mood === 'upset' ? 3 : 0;
    this.setExpression(this.blink < 0 ? 1 : mood);
  }
}

// ------------------------------------------------------------------ wardrobe

const pick = <T>(a: readonly T[], r: number): T => a[Math.min(a.length - 1, Math.floor(r * a.length))];
const SKIN = ['#f0cba4', '#e3b088', '#c98f63', '#a96f47', '#7d4e32', '#5b3826', '#f4d8bd', '#d39e74'];
const HAIR = ['#2a211d', '#4a3326', '#6e4a2c', '#9a7146', '#8f8b88', '#d8d4cd', '#1d1c22', '#7a3d25'];
// Rain, putty, slate, bus-seat. Nothing here is allowed to be a bright colour.
const COAT = ['#3b4757', '#8f8674', '#646b6e', '#565b45', '#5b4a3f', '#573c40', '#44565b', '#343a40', '#77705f', '#4d5a4c'];
const TRIM = ['#cbbf9f', '#2a2b2e', '#a89870', '#90979a'];
const LEGS = ['#2c313a', '#3b3733', '#454b4f', '#33302f', '#51493d'];
const SHOES = ['#231f1e', '#3a2a20', '#2d3034', '#4c4440'];

/** A plausible stranger. Tells are added on top by species. */
export function stranger(seed: number): Look {
  const r = (i: number) => hash(seed, i, 91);
  const coat = pick<CoatKind>(['overcoat', 'raincoat', 'parka', 'jacket', 'overcoat', 'raincoat'], r(1));
  const hat = pick<HatKind>(['none', 'none', 'none', 'beanie', 'bucket', 'flat', 'scarf', 'hood', 'cap', 'none'], r(2));
  const cc = pick(COAT, r(3));
  return {
    skin: pick(SKIN, r(4)),
    hair: pick(HAIR, r(5)),
    hairKind: pick<HairKind>(['short', 'short', 'bob', 'bun', 'curly', 'long', 'bald', 'bob'], r(6)),
    coat,
    coatColor: cc,
    trim: pick(TRIM, r(7)),
    legs: pick(LEGS, r(8)),
    shoes: pick(SHOES, r(9)),
    hat,
    hatColor: hat === 'hood' ? cc : pick(COAT, r(10)),
    scarf: r(11) > 0.74 ? pick(COAT, r(12)) : undefined,
    glasses: r(13) > 0.76,
    bag: r(14) > 0.62 ? pick(COAT, r(15)) : undefined,
    beard: r(16) > 0.84,
    tall: 0.94 + r(17) * 0.13,
    wide: 0.94 + r(18) * 0.16,
    eyes: Math.floor(r(19) * 4),
  };
}

export const CLERK: Look = {
  skin: '#d9a47a',
  hair: '#33261f',
  hairKind: 'short',
  coat: 'tee',
  coatColor: '#e6ebe0',
  trim: '#ffffff',
  legs: '#2d3b44',
  shoes: '#e9e6da',
  hat: 'visor',
  hatColor: '#e4572e',
  tall: 1.0,
  wide: 0.98,
  eyes: 1,
};

/** Bib apron, worn over anything or nothing. */
export function apronGeo(c: string): Geo {
  const dk = tone(c, -0.2);
  const bib: Ring[] = [
    { y: -0.36, rx: 0.262, rz: 0.222, c: dk },
    { y: -0.33, rx: 0.26, rz: 0.22, c },
    { y: -0.05, rx: 0.234, rz: 0.188, c },
    { y: 0.05, rx: 0.232, rz: 0.183, c },
  ];
  const top: Ring[] = [
    { y: 0.05, rx: 0.232, rz: 0.183, c },
    { y: 0.2, rx: 0.24, rz: 0.178, c },
    { y: 0.36, rx: 0.25, rz: 0.168, c: tone(c, 0.12) },
  ];
  return join(
    shell(bib, Math.PI * 0.03, Math.PI * 0.97, 10, { both: true }),
    shell(top, Math.PI * 0.3, Math.PI * 0.7, 5, { both: true }),
    // Waist ties and neck loop.
    shell([{ y: 0.0, rx: 0.236, rz: 0.19 }, { y: 0.045, rx: 0.236, rz: 0.19 }], Math.PI * 0.95, Math.PI * 2.05, 8, { c: dk, both: true }),
    at(ball(0.045, dk, { sx: 1.7, sy: 0.8, sz: 0.6 }), 0, 0.02, -0.2),
    tube([[0.12, 0.35, 0.15], [0.12, 0.47, 0.06], [0.06, 0.5, -0.07], [-0.06, 0.5, -0.07], [-0.12, 0.47, 0.06], [-0.12, 0.35, 0.15]], 0.014, { c: dk, seg: 4 }),
    // Pocket.
    at(box(0.17, 0.11, 0.012, dk), 0, -0.13, 0.196, -0.05),
    at(card(0.075, 0.05, '#fffbe8'), -0.075, 0.24, 0.184, -0.05, -0.38),
  );
}

export const apronMesh = (c: string): THREE.Mesh => {
  const m = new THREE.Mesh(apronGeo(c), SOLID2);
  m.castShadow = true;
  return m;
};

export function mopMesh(): THREE.Group {
  const g = new THREE.Group();
  const stick = join(
    tube([[0, 0.05, 0], [0, 1.35, 0]], 0.02, { c: '#c79a5b', seg: 5 }),
    at(box(0.2, 0.05, 0.07, '#3f6f8e'), 0, 0.05, 0),
    ...Array.from({ length: 9 }, (_, i) => {
      const a = (i / 9) * Math.PI * 2;
      return tube([[Math.cos(a) * 0.05, 0.07, Math.sin(a) * 0.03], [Math.cos(a) * 0.15, 0.03, Math.sin(a) * 0.12], [Math.cos(a) * 0.23, 0.012, Math.sin(a) * 0.2]], [0.028, 0.032, 0.02], { c: i % 2 ? '#eef0e6' : '#cfd6cc', seg: 4 });
    }),
  );
  const m = new THREE.Mesh(stick, SOLID);
  m.castShadow = true;
  g.add(m);
  return g;
}
