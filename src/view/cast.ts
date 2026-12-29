// Pairs every guest with a disguise above the floor and the truth below it.
import * as THREE from 'three';
import type { ProductId } from '../sim/data/products';
import type { Species } from '../sim/data/species';
import { SPECIES } from '../sim/data/species';
import type { Clerk, Night } from '../sim/night';
import type { Guest } from '../sim/types';
import { clamp01, damp, lerp, node, part, still, type Actor, type Motion } from './actor';
import { creature, Pigeons, type CreatureKind } from './creatures';
import type { Fx } from './fx';
import { goodsGeo } from './goods';
import { at, ball, box, cyl, join, loft, tris, tube, type Geo } from './kit';
import { LAYER, setLayer, SOLID, SOLID2 } from './lighting';
import { apronMesh, CLERK, mopMesh, Person, stranger, type Look } from './people';
import { hash, tone } from './textures';

/** The coat each of them picked, and what gives it away. */
export function disguise(sp: Species, seed: number): Look {
  const l = stranger(seed);
  switch (sp) {
    case 'moth':
      return { ...l, coat: 'parka', furry: true, trim: '#e6d9b8', hat: 'none', hairKind: l.hairKind === 'bald' ? 'curly' : l.hairKind, scarf: undefined, bag: undefined };
    case 'reservoir':
      return { ...l, coat: 'raincoat', hat: 'hood', coatColor: '#3d5560', hatColor: '#3d5560', scarf: undefined, hairKind: 'long', hair: tone(l.hair, -0.3) };
    case 'beetroot':
      return { ...l, coat: 'cardigan', coatColor: '#6b4a3c', hat: 'bucket', hatColor: '#77705f', wide: 1.16, tall: 0.92, scarf: undefined, skin: '#d9959a' };
    case 'pigeons':
      return { ...l, coat: 'overcoat', coatColor: '#62666f', hat: 'none', hairKind: 'short', hair: '#5a6076', scarf: undefined, bag: undefined, wide: 1.1 };
    case 'frost':
      return { ...l, coat: 'tee', shorts: true, coatColor: '#8f9ba6', legs: '#6b7360', hat: 'none', skin: '#dfe6ec', hair: '#e3e8ec', wide: 1.2, tall: 1.08, scarf: undefined };
    case 'statue':
      return { ...l, coat: 'overcoat', coatColor: '#7d807c', hat: 'none', hairKind: 'bald', skin: '#cfcfc6', scarf: undefined, bag: undefined, beard: false, glasses: false, tall: 1.05 };
    case 'fossil':
      return { ...l, coat: 'overcoat', coatColor: '#9a7f55', hat: 'wide', hatColor: '#6b5639', scarf: '#5b4a3f', glasses: true, bump: true, hairKind: 'bald', tall: 0.9, wide: 1.05 };
    case 'signal':
      return { ...l, coat: 'jacket', headphones: true, hat: 'none', hairKind: 'short', scarf: undefined, tall: 1.06 };
    default:
      return l;
  }
}

const LEAF = (): Geo => join(
  ...[-1, 0.2, 1].map((s, i) => tris([[0, 0, 0], [s * 0.05 - 0.03, 0.1, 0.01], [s * 0.1, 0.2 + i * 0.02, -0.01], [s * 0.05 + 0.04, 0.09, 0]], [[0, 1, 2], [0, 2, 3]], ['#3f9a44', '#5fbf52', '#2f7a3a'][i])),
);

export class GuestView {
  readonly root = new THREE.Group();
  readonly truth: Actor;
  readonly coat: Person | null;
  /** How much floor their reflection takes up. */
  readonly tall: number;
  readonly half: number;
  private readonly m: Motion = still();
  private held: { id: ProductId; meshes: THREE.Mesh[] } | null = null;
  private t = Math.random() * 9;
  private puff = 0;
  private slip = 0;
  private revealed = false;
  private readonly head = new THREE.Vector3();

  constructor(readonly g: Guest) {
    if (g.species === 'person') {
      const p = new Person(stranger(g.seed));
      this.truth = p;
      this.coat = null;
      this.root.add(p.root);
      setLayer(p.root, LAYER.SHARED);
    } else {
      this.truth = creature(g.species as CreatureKind);
      this.root.add(this.truth.root);
      this.coat = new Person(disguise(g.species, g.seed));
      if (g.species === 'beetroot') part(this.coat.head, at(LEAF(), 0.02, 0.4, 0), SOLID2);
      this.root.add(this.coat.root);
      setLayer(this.coat.root, LAYER.LIE);
      setLayer(this.truth.root, g.open ? LAYER.SHARED : LAYER.TRUTH);
      this.coat.root.visible = !g.open;
      this.revealed = g.open;
    }
    const b = new THREE.Box3().setFromObject(this.truth.root);
    this.tall = b.max.y;
    this.half = Math.min(0.62, Math.max(b.max.x - b.min.x, b.max.z - b.min.z) * 0.44);
    this.sync(0);
  }

  /** Where a speech bubble should point. */
  anchor(out: THREE.Vector3): THREE.Vector3 {
    const h = this.coat && this.coat.root.visible ? this.coat.height : this.truth.height;
    return out.set(this.root.position.x, h * 1.02 + this.root.position.y, this.root.position.z);
  }

  private carry(id: ProductId | null): void {
    if (this.held?.id === (id ?? undefined)) return;
    for (const m of this.held?.meshes ?? []) m.removeFromParent();
    this.held = null;
    if (!id) return;
    const mk = (a: Actor, layer: number) => {
      const m = new THREE.Mesh(goodsGeo(id), SOLID);
      m.castShadow = true;
      m.layers.set(layer);
      a.hands.add(m);
      return m;
    };
    const meshes = [mk(this.truth, this.coat && !this.revealed ? LAYER.TRUTH : LAYER.SHARED)];
    if (this.coat && !this.revealed) meshes.push(mk(this.coat, LAYER.LIE));
    this.held = { id, meshes };
  }

  private sync(dt: number): void {
    const g = this.g;
    this.root.position.set(g.x, 0, g.z);
    this.root.rotation.y = g.heading;
    const m = this.m;
    this.t += dt;
    m.t = this.t;
    m.speed = g.speed;
    m.dist = g.dist;
    m.look = g.look;
    m.talk = g.says && g.says.t < 1.3 && g.says.tone !== 'note' ? 1 : 0;
    m.mood = g.mood;
    m.pose = g.seat && g.state === 'stranded' && !g.path.length ? 'sit' : g.state === 'helping' && g.chore?.step === 'do' && !g.chore.ref ? 'mop' : g.got ? 'hold' : 'none';
  }

  update(dt: number, n: Night, fx: Fx): void {
    const g = this.g;
    this.carry(g.got);
    this.sync(dt);
    if (g.seat && !g.path.length) this.root.position.y = 0.02;

    // When it all gets too much, the coat comes off by itself.
    const acting = g.state === 'acting' && !!g.act;
    this.slip = damp(this.slip, acting ? 1 : 0, 14, dt);
    if (this.coat) {
      const show = g.open || acting;
      if (show !== this.revealed) {
        this.revealed = show;
        this.coat.root.visible = !show;
        setLayer(this.truth.root, show ? LAYER.SHARED : LAYER.TRUTH);
        const c = disguise(g.species, g.seed).coatColor;
        fx.burst(g.x, 0.9, g.z, { n: 26, colors: [c, tone(c, 0.2), tone(c, -0.2), '#ffffff'], speed: 1.8, up: 2.4, life: 0.6, size: 0.07, spread: 0.3 });
        const h = this.held?.id ?? null;
        for (const q of this.held?.meshes ?? []) q.removeFromParent();
        this.held = null;
        this.carry(h);
      }
    }
    this.truth.root.position.set(0, 0, 0);
    this.truth.root.rotation.set(0, 0, 0);
    this.truth.root.scale.setScalar(1);
    if (acting) this.perform(n, fx, dt);
    const frozen = acting && g.species === 'statue';
    if (!frozen) this.truth.update(dt, this.m);
    if (this.coat?.root.visible) {
      this.coat.update(dt, this.m);
      this.tell(dt, n, fx);
    }
  }

  /** Little things that show above the floor, for anyone paying attention. */
  private tell(dt: number, n: Night, fx: Fx): void {
    const g = this.g;
    const c = this.coat!;
    this.puff -= dt;
    switch (g.species) {
      case 'moth':
        if (g.state === 'waiting') {
          c.head.rotation.x = -0.34 - Math.sin(this.t * 0.9) * 0.12;
          c.head.rotation.y += Math.sin(this.t * 0.6) * 0.03;
        }
        break;
      case 'reservoir':
        if (this.puff < 0) {
          this.puff = 0.16;
          fx.burst(g.x + (Math.random() - 0.5) * 0.4, 0.5 + Math.random() * 0.5, g.z + (Math.random() - 0.5) * 0.3, { n: 1, colors: ['#8fe0ff', '#c4f2ff'], speed: 0.05, up: 0, life: 0.5, size: 0.045 });
        }
        break;
      case 'pigeons': {
        const b = ((g.dist * 2.6) % 1);
        c.head.position.z = 0.005 + (g.speed > 0.2 ? (b < 0.3 ? b / 0.3 : 1 - (b - 0.3) / 0.7) * 0.11 : 0);
        c.head.rotation.y = Math.round(Math.sin(this.t * 1.4) * 2) * 0.24;
        if (this.puff < 0) {
          this.puff = 1.3 + Math.random() * 1.4;
          fx.burst(g.x, 0.9, g.z, { n: 1, colors: ['#9aa8c0', '#eef0f2'], speed: 0.4, up: 0.4, gravity: 0.7, life: 2, size: 0.07 });
        }
        break;
      }
      case 'frost':
        if (this.puff < 0) {
          this.puff = 1.5;
          this.anchor(this.head);
          fx.burst(this.head.x + Math.sin(g.heading) * 0.3, this.head.y - 0.32, this.head.z + Math.cos(g.heading) * 0.3, { n: 7, colors: ['#ffffff', '#dff3fb'], speed: 0.3, up: 0.35, gravity: -0.5, life: 0.9, size: 0.055, spread: 0.06 });
        }
        break;
      case 'statue':
        c.root.rotation.z = Math.sin(g.dist * 5.1) * 0.1 * Math.min(1, g.speed);
        c.armL.rotation.set(0, 0, 0.04);
        c.armR.rotation.set(-0.5, 0, -0.04);
        break;
      case 'signal':
        n.tubeAt.forEach(([x, z], i) => {
          if (n.tubes[i] && Math.hypot(x - g.x, z - g.z) < 2.6 && Math.random() < dt * 2.2) this.flick = i;
        });
        break;
      default:
        break;
    }
  }

  /** Index of a tube to flicker this frame, or -1. */
  flick = -1;

  private perform(n: Night, fx: Fx, dt: number): void {
    const g = this.g;
    const a = g.act!;
    const r = this.truth.root;
    const k = a.t / a.dur;
    this.puff -= dt;
    switch (g.species) {
      case 'moth': {
        const [tx, tz] = a.tube >= 0 ? n.tubeAt[a.tube] : [g.x, g.z - 0.5];
        const up = a.t < 1.2 ? Math.pow(a.t / 1.2, 1.6) : k > 0.78 ? Math.max(0, 1 - (k - 0.78) / 0.2) : 1;
        const w = Math.sin(a.t * 17) * 0.12;
        // Local frame is turned with the guest, so undo that first.
        const dx = (tx - g.x) * up + w;
        const dz = (tz - g.z) * up + Math.cos(a.t * 13) * 0.12;
        const c = Math.cos(-g.heading);
        const s = Math.sin(-g.heading);
        r.position.set(dx * c + dz * s, up * 1.05 + Math.sin(a.t * 24) * 0.06, -dx * s + dz * c);
        this.m.mood = 'happy';
        if (this.puff < 0 && up > 0.3) {
          this.puff = 0.05;
          fx.burst(g.x + dx, 1.2 + up, g.z + dz, { n: 2, colors: ['#f7dca2', '#f0b96a'], speed: 0.5, up: 0.4, gravity: 1.2, life: 1.1, size: 0.035 });
        }
        break;
      }
      case 'reservoir': {
        const f = a.t < 0.5 ? a.t / 0.5 : k > 0.72 ? 1 - (k - 0.72) / 0.28 : 1;
        r.scale.set(1 + f * 0.9, Math.max(0.03, 1 - f), 1 + f * 0.9);
        if (a.t < 0.7 && this.puff < 0) {
          this.puff = 0.04;
          fx.burst(g.x, 0.5, g.z, { n: 12, colors: ['#8fe0ff', '#4fb8e8', '#e6fbff'], speed: 3.4, up: 2.6, life: 0.7, size: 0.07, spread: 0.2 });
        }
        break;
      }
      case 'pigeons':
        (this.truth as Pigeons).fly = clamp01(a.t * 2.2) * clamp01((a.dur - a.t) * 1.6);
        if (this.puff < 0) {
          this.puff = 0.09;
          fx.burst(g.x + (Math.random() - 0.3) * 4, 1.8, g.z + (Math.random() - 0.5) * 3, { n: 1, colors: ['#9aa8c0', '#eef0f2', '#6d7b98'], speed: 0.5, up: 0.2, gravity: 0.8, life: 1.8, size: 0.07 });
        }
        break;
      case 'frost':
        r.position.y = Math.abs(Math.sin(a.t * 9)) * 0.14 * (1 - k);
        r.rotation.z = Math.sin(a.t * 18) * 0.05;
        if (this.puff < 0) {
          this.puff = 0.07;
          fx.burst(g.x, 1.3, g.z, { n: 6, colors: ['#ffffff', '#cfefff', '#8fd4f5'], speed: 2.2, up: 1.4, gravity: 3.5, life: 0.9, size: 0.06, spread: 0.4 });
        }
        break;
      case 'statue':
        if (a.t < 0.35 && this.puff < 0) {
          this.puff = 0.1;
          fx.burst(g.x, 0.9, g.z, { n: 16, colors: ['#e9e6da', '#cfcabb', '#b7b2a4'], speed: 1.4, up: 1.2, life: 0.8, size: 0.07, spread: 0.4 });
        }
        break;
      case 'fossil':
        r.rotation.x = -Math.sin(clamp01(a.t / 1.4) * Math.PI) * 0.32;
        r.scale.setScalar(1 + Math.sin(clamp01(a.t / 1.4) * Math.PI) * 0.16);
        this.m.talk = 1;
        break;
      case 'signal':
        r.rotation.z = (Math.random() - 0.5) * 0.12 * (1 - k);
        if (this.puff < 0) {
          this.puff = 0.06;
          fx.burst(g.x, 1.5, g.z, { n: 3, colors: ['#ffffff', '#ff4fa0', '#4dffb8', '#ffe04a'], speed: 1.6, up: 0.8, gravity: 0, life: 0.35, size: 0.06, spread: 0.3 });
        }
        break;
      case 'beetroot':
        this.m.mood = 'worried';
        break;
      default:
        break;
    }
  }

  dispose(): void {
    this.root.removeFromParent();
  }
}

// ------------------------------------------------------------- the clerk

/** Things handed back, worn only by the reflection. */
function keepsakeParts(p: Person, sp: Species): void {
  const put = (parent: THREE.Object3D, g: Geo) => {
    const m = part(parent, g, SOLID2);
    m.layers.set(LAYER.TRUTH);
    return m;
  };
  switch (sp) {
    case 'moth': {
      const c = '#d23f34';
      put(p.torso, join(
        loft([{ y: 0.42, rx: 0.14, rz: 0.13 }, { y: 0.49, rx: 0.165, rz: 0.155 }, { y: 0.55, rx: 0.13, rz: 0.125 }], { c, seg: 10 }),
        ...[0, 1, 2, 3, 4].map((i) => at(box(0.085, 0.065, 0.035, i % 2 ? '#f5e9cf' : c), 0.075, 0.4 - i * 0.065, 0.17 + i * 0.004, 0.05)),
      ));
      break;
    }
    case 'reservoir':
      put(p.armL, join(
        at(loft([{ y: 0, r: 0.012 }, { y: 0.06, r: 0.03 }, { y: 0.5, r: 0.055 }, { y: 0.56, r: 0.02 }], { c: '#2f7fd0', seg: 7 }), 0.06, -0.98, 0.09),
        tube([[0.06, -0.43, 0.09], [0.06, -0.3, 0.09], [0.06, -0.26, 0.13], [0.06, -0.3, 0.17]], 0.016, { c: '#1b4f96', seg: 5 }),
      ));
      break;
    case 'frost':
      for (const [a, s] of [[p.armL, 1], [p.armR, -1]] as const)
        put(a, join(at(ball(0.078, '#3fae6a', { sy: 1.2, seg: 7 }), s * 0.03, -0.51, 0.045), at(ball(0.034, '#3fae6a', { seg: 5 }), s * -0.03, -0.47, 0.08), at(cyl(0.066, 0.066, 0.05, '#f5e9cf', 8), s * 0.03, -0.46, 0.04)));
      break;
    case 'beetroot':
      for (const l of [p.legL, p.legR])
        put(l, join(at(loft([{ y: 0, rx: 0.08, rz: 0.135, n: 3 }, { y: 0.09, rx: 0.075, rz: 0.12, n: 3 }, { y: 0.14, rx: 0.075, rz: 0.08, z: -0.03 }, { y: 0.36, rx: 0.09, rz: 0.09, z: -0.03 }], { c: '#e8b21f', seg: 9 }), 0, -0.7, 0.04), at(cyl(0.093, 0.093, 0.03, '#b98512', 9), 0, -0.36, 0.01)));
      break;
    case 'pigeons':
      put(p.head, join(
        loft([{ y: 0.27, rx: 0.27, rz: 0.29 }, { y: 0.295, rx: 0.26, rz: 0.28 }, { y: 0.305, r: 0.185 }], { c: '#33415e', seg: 12 }),
        loft([{ y: 0.29, r: 0.182 }, { y: 0.4, r: 0.17 }, { y: 0.46, r: 0.1 }, { y: 0.475, r: 0.03 }], { c: '#3f5078', seg: 11 }),
        loft([{ y: 0.3, r: 0.186 }, { y: 0.335, r: 0.183 }], { c: '#e9c04a', seg: 11 }),
      ));
      break;
    case 'statue':
      put(p.torso, join(
        at(cyl(0.05, 0.05, 0.018, '#f2c230', 12), 0.1, -0.08, 0.215, Math.PI / 2), at(cyl(0.038, 0.038, 0.02, '#fffbe8', 12), 0.1, -0.08, 0.217, Math.PI / 2),
        tube([[0.1, -0.03, 0.215], [0.06, 0.06, 0.2], [-0.03, 0.08, 0.2]], 0.009, { c: '#f2c230', seg: 4 }),
      ));
      break;
    case 'fossil': {
      const c = '#b58f57';
      put(p.torso, join(
        loft([{ y: -0.5, rx: 0.27, rz: 0.235, c: tone(c, -0.2) }, { y: 0, rx: 0.222, rz: 0.178 }, { y: 0.2, rx: 0.226, rz: 0.166 }, { y: 0.37, rx: 0.24, rz: 0.156 }, { y: 0.46, rx: 0.19, rz: 0.13 }, { y: 0.5, rx: 0.1, rz: 0.09 }], { c, seg: 12, capTop: false, capBottom: false }),
        ...[-1, 1].map((s) => at(box(0.08, 0.17, 0.018, tone(c, 0.12), 1.25), s * 0.06, 0.3, 0.158, -0.12, s * 0.2, s * 0.32)),
      ));
      for (const [a, s] of [[p.armL, 1], [p.armR, -1]] as const) put(a, tube([[0, 0.02, 0], [s * 0.035, -0.22, 0.005], [s * 0.03, -0.43, 0.035]], [0.076, 0.068, 0.064], { c, seg: 7 }));
      break;
    }
    default:
      break;
  }
}

const CRATE = (): Geo => join(
  ...[0.02, 0.14].flatMap((y) => [-1, 1].flatMap((s) => [at(box(0.52, 0.09, 0.025, '#c98a4b'), 0, y, s * 0.18), at(box(0.025, 0.09, 0.36, '#b97a3e'), s * 0.25, y, 0)])),
  at(box(0.5, 0.02, 0.34, '#a86f38'), 0, 0, 0),
  ...Array.from({ length: 6 }, (_, i) => at(box(0.13, 0.15 + hash(i, 3) * 0.06, 0.13, ['#e4572e', '#2766c4', '#ffd21f', '#4fd07a', '#ffffff', '#ff5fa0'][i]), -0.16 + (i % 3) * 0.16, 0.03, -0.07 + Math.floor(i / 3) * 0.14, 0, hash(i, 1) * 0.4)),
);

export class ClerkView {
  readonly root = new THREE.Group();
  readonly body = new Person(CLERK);
  private readonly mop = mopMesh();
  private readonly crate: THREE.Mesh;
  private readonly m: Motion = still();
  private apronA: THREE.Mesh;
  private apronB: THREE.Mesh;
  private items: THREE.Mesh[] = [];
  private shown = '';
  private t = 0;
  private spin = 0;
  readonly hands = new THREE.Group();
  private twin: Person | null = null;
  private readonly tm: Motion = still();
  waving = false;

  constructor(apron: string, found: Species[], named: boolean) {
    this.root.add(this.body.root);
    setLayer(this.body.root, named ? LAYER.SHARED : LAYER.LIE);
    this.apronA = apronMesh(apron);
    this.apronB = apronMesh(apron);
    this.body.torso.add(this.apronA, this.apronB);
    this.apronA.layers.set(LAYER.LIE);
    // The one thing the floor will admit to.
    this.apronB.layers.set(LAYER.TRUTH);
    for (const f of found) keepsakeParts(this.body, f);
    this.root.add(this.mop);
    this.crate = part(this.root, CRATE());
    this.crate.position.set(0, 0.78, 0.36);
    this.crate.visible = false;
    this.body.torso.add(this.hands);
    this.hands.position.set(0, 0.06, 0.36);
  }

  addKeepsake(sp: Species): void {
    keepsakeParts(this.body, sp);
    if (sp === 'signal') setLayer(this.body.root, LAYER.SHARED);
  }

  handsAt(out: THREE.Vector3): THREE.Vector3 {
    return this.hands.getWorldPosition(out);
  }

  /** For one picture only, what is in the floor stops copying what is on it. */
  split(apron: string, found: Species[]): void {
    const p = new Person(CLERK);
    p.torso.add(apronMesh(apron));
    for (const f of found) keepsakeParts(p, f);
    setLayer(this.body.root, LAYER.LIE);
    setLayer(p.root, LAYER.TRUTH);
    this.root.add(p.root);
    this.twin = p;
  }

  /** A little flourish when something good happens. */
  cheer(): void {
    this.spin = 1;
  }

  update(dt: number, c: Clerk): void {
    this.t += dt;
    this.root.position.set(c.x, 0, c.z);
    this.root.rotation.y = c.heading;
    const m = this.m;
    m.t = this.t;
    m.speed = c.speed;
    m.dist = c.dist;
    m.pose = c.mopping ? 'mop' : c.crate ? 'carry' : c.hands.length ? 'hold' : 'none';
    m.mood = this.spin > 0.05 ? 'happy' : 'neutral';
    this.spin = Math.max(0, this.spin - dt * 1.6);
    this.body.update(dt, m);
    this.body.root.rotation.z = c.slide ? Math.sin(this.t * 14) * 0.14 : 0;
    if (this.twin) {
      this.tm.t = this.t;
      this.tm.pose = this.waving ? 'wave' : 'none';
      this.twin.update(dt, this.tm);
      if (this.waving) this.twin.setExpression(2);
    }
    this.mop.visible = c.mopping;
    if (c.mopping) {
      const s = Math.sin(this.t * 9);
      this.mop.position.set(s * 0.24, 0, 0.46);
      this.mop.rotation.set(-0.36, 0, s * -0.22);
    }
    this.crate.visible = c.crate > 0;
    this.crate.position.y = 0.78 + Math.sin(c.dist * 5.4) * 0.02;
    const key = c.hands.join();
    if (key !== this.shown) {
      this.shown = key;
      for (const i of this.items) i.removeFromParent();
      const n = c.hands.length;
      this.items = c.hands.map((id, i) => {
        const q = new THREE.Mesh(goodsGeo(id), SOLID);
        q.castShadow = true;
        const top = i === n - 1;
        // The one you would hand over sits highest and in front.
        q.position.set(n === 1 ? 0 : (i - (n - 1) / 2) * 0.24, top ? 0.05 : -0.03, top ? 0.1 : 0);
        q.scale.setScalar(top ? 1 : 0.84);
        this.hands.add(q);
        return q;
      });
    }
    this.hands.rotation.x = lerp(this.hands.rotation.x, 0, 0.2);
  }
}
void SPECIES;
void node;
