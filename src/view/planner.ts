// What the floor shows while something is being moved: tiles, and whether it fits.
import * as THREE from 'three';
import type { FixtureKind } from '../sim/data/fixtures';
import { dims, footprint, spotZ, type Rot, type Save } from '../sim/shop';
import { LAYER } from './lighting';

export class Planner {
  readonly root = new THREE.Group();
  private grid: THREE.LineSegments | null = null;
  private keep: THREE.Mesh | null = null;
  private size = '';
  private readonly pads: THREE.Mesh[] = [];
  private readonly good = new THREE.MeshBasicMaterial({ color: '#4dff9a', transparent: true, opacity: 0.34, depthWrite: false, depthTest: false });
  private readonly bad = new THREE.MeshBasicMaterial({ color: '#ff3d1f', transparent: true, opacity: 0.46, depthWrite: false, depthTest: false });

  constructor() {
    const g = new THREE.PlaneGeometry(0.94, 0.94);
    g.rotateX(-Math.PI / 2);
    for (let i = 0; i < 4; i++) {
      const m = new THREE.Mesh(g, this.good);
      m.layers.set(LAYER.LIE);
      m.renderOrder = 8;
      m.visible = false;
      this.pads.push(m);
      this.root.add(m);
    }
    this.root.position.y = 0.014;
    this.root.visible = false;
  }

  private build(s: Save): void {
    const dm = dims(s);
    const key = `${dm.w}.${dm.d}`;
    if (key === this.size) return;
    this.size = key;
    this.grid?.removeFromParent();
    this.keep?.removeFromParent();
    const p: number[] = [];
    for (let x = 2; x <= dm.w; x++) p.push(x, 0, 0, x, 0, dm.d);
    for (let z = 0; z <= dm.d; z++) p.push(2, 0, z, dm.w, 0, z);
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    this.grid = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#0d2b24', transparent: true, opacity: 0.45, depthWrite: false }));
    this.grid.layers.set(LAYER.LIE);
    this.grid.renderOrder = 2;
    this.root.add(this.grid);
    // The doorway and the places people stand have to stay clear.
    const q: number[] = [];
    const tile = (x: number, z: number) => q.push(x + 0.06, 0, z + 0.06, x + 0.06, 0, z + 0.94, x + 0.94, 0, z + 0.94, x + 0.06, 0, z + 0.06, x + 0.94, 0, z + 0.94, x + 0.94, 0, z + 0.06);
    tile(3, 0);
    tile(4, 0);
    tile(4, 1);
    for (let i = 0; i < dm.spots; i++) tile(2, Math.floor(spotZ(i, dm)));
    const kg = new THREE.BufferGeometry();
    kg.setAttribute('position', new THREE.Float32BufferAttribute(q, 3));
    this.keep = new THREE.Mesh(kg, new THREE.MeshBasicMaterial({ color: '#ffb21e', transparent: true, opacity: 0.22, depthWrite: false }));
    this.keep.layers.set(LAYER.LIE);
    this.keep.renderOrder = 2;
    this.root.add(this.keep);
  }

  show(s: Save, kind: FixtureKind, x: number, z: number, rot: Rot, ok: boolean): void {
    this.build(s);
    this.root.visible = true;
    const fp = footprint(kind, rot);
    this.pads.forEach((m, i) => {
      m.visible = i < fp.w * fp.d;
      m.material = ok ? this.good : this.bad;
      m.position.set(x + (i % fp.w) + 0.5, 0, z + Math.floor(i / fp.w) + 0.5);
    });
  }

  hide(): void {
    this.root.visible = false;
  }
}
