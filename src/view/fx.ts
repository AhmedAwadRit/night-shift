// Small moving things: crumbs, drops, coins, feathers, and stock in mid-air.
import * as THREE from 'three';
import type { ProductId } from '../sim/data/products';
import { goodsGeo } from './goods';
import { SOLID } from './lighting';

interface Bit {
  x: number;
  y: number;
  z: number;
  vx: number;
  vy: number;
  vz: number;
  life: number;
  age: number;
  size: number;
  g: number;
  drag: number;
  spin: number;
  c: THREE.Color;
  floor: boolean;
}

export interface Burst {
  n: number;
  colors: string[];
  speed?: number;
  up?: number;
  gravity?: number;
  life?: number;
  size?: number;
  spread?: number;
  drag?: number;
}

const MAX = 700;

export class Fx {
  readonly root = new THREE.Group();
  private bits: Bit[] = [];
  private mesh: THREE.InstancedMesh;
  private m = new THREE.Matrix4();
  private q = new THREE.Quaternion();
  private e = new THREE.Euler();
  private p = new THREE.Vector3();
  private s = new THREE.Vector3();
  private flights: { mesh: THREE.Mesh; a: THREE.Vector3; b: THREE.Vector3; to: (() => THREE.Vector3) | null; t: number; dur: number; arc: number; done?: () => void }[] = [];
  private cache = new Map<string, THREE.Color>();
  /** Reduced motion turns the confetti down. */
  amount = 1;

  constructor() {
    this.mesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: '#ffffff' }), MAX);
    this.mesh.frustumCulled = false;
    this.mesh.count = 0;
    this.root.add(this.mesh);
  }

  private col(c: string): THREE.Color {
    let v = this.cache.get(c);
    if (!v) this.cache.set(c, (v = new THREE.Color(c)));
    return v;
  }

  burst(x: number, y: number, z: number, o: Burst): void {
    const n = Math.ceil(o.n * this.amount);
    for (let i = 0; i < n && this.bits.length < MAX; i++) {
      const a = Math.random() * Math.PI * 2;
      const v = (o.speed ?? 1.5) * (0.4 + Math.random() * 0.8);
      const r = (o.spread ?? 0.05) * Math.sqrt(Math.random());
      this.bits.push({
        x: x + Math.cos(a) * r, y: y + (Math.random() - 0.5) * (o.spread ?? 0.05), z: z + Math.sin(a) * r,
        vx: Math.cos(a) * v, vy: (o.up ?? 2) * (0.5 + Math.random() * 0.7), vz: Math.sin(a) * v,
        life: (o.life ?? 0.7) * (0.6 + Math.random() * 0.7), age: 0, size: (o.size ?? 0.05) * (0.7 + Math.random() * 0.7),
        g: o.gravity ?? 9, drag: o.drag ?? 0.5, spin: (Math.random() - 0.5) * 14, c: this.col(o.colors[Math.floor(Math.random() * o.colors.length)]), floor: true,
      });
    }
  }

  /** Send a product through the air. */
  fly(id: ProductId, from: THREE.Vector3, to: THREE.Vector3 | (() => THREE.Vector3), dur = 0.28, arc = 0.5, done?: () => void): void {
    const mesh = new THREE.Mesh(goodsGeo(id), SOLID);
    mesh.castShadow = true;
    mesh.position.copy(from);
    this.root.add(mesh);
    this.flights.push({ mesh, a: from.clone(), b: typeof to === 'function' ? to() : to.clone(), to: typeof to === 'function' ? to : null, t: 0, dur, arc, done });
  }

  update(dt: number): void {
    let k = 0;
    for (let i = this.bits.length - 1; i >= 0; i--) {
      const b = this.bits[i];
      b.age += dt;
      if (b.age >= b.life) {
        this.bits[i] = this.bits[this.bits.length - 1];
        this.bits.pop();
        continue;
      }
      b.vy -= b.g * dt;
      const d = Math.exp(-b.drag * dt * 4);
      b.vx *= d;
      b.vz *= d;
      b.x += b.vx * dt;
      b.y += b.vy * dt;
      b.z += b.vz * dt;
      if (b.y < b.size * 0.5) {
        b.y = b.size * 0.5;
        b.vy = Math.abs(b.vy) > 1 ? -b.vy * 0.35 : 0;
        b.vx *= 0.5;
        b.vz *= 0.5;
      }
    }
    for (const b of this.bits) {
      const f = b.age / b.life;
      const s = b.size * (f > 0.6 ? 1 - (f - 0.6) / 0.4 : 1);
      this.e.set(b.spin * b.age, b.spin * b.age * 0.7, 0);
      this.m.compose(this.p.set(b.x, b.y, b.z), this.q.setFromEuler(this.e), this.s.setScalar(Math.max(0.001, s)));
      this.mesh.setMatrixAt(k, this.m);
      this.mesh.setColorAt(k, b.c);
      k++;
    }
    this.mesh.count = k;
    this.mesh.instanceMatrix.needsUpdate = true;
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;

    for (let i = this.flights.length - 1; i >= 0; i--) {
      const f = this.flights[i];
      f.t += dt / f.dur;
      if (f.to) f.b.copy(f.to());
      const t = Math.min(1, f.t);
      const e = t * t * (3 - 2 * t);
      f.mesh.position.lerpVectors(f.a, f.b, e);
      f.mesh.position.y += Math.sin(t * Math.PI) * f.arc;
      f.mesh.rotation.y = t * 5;
      if (t >= 1) {
        f.mesh.removeFromParent();
        this.flights.splice(i, 1);
        f.done?.();
      }
    }
  }

  clear(): void {
    this.bits.length = 0;
    for (const f of this.flights) f.mesh.removeFromParent();
    this.flights.length = 0;
  }
}
