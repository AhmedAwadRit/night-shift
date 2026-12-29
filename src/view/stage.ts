// Scene, lights and camera. Knows how the shop looks, not what happens in it.
import * as THREE from 'three';
import { Floor } from './floor';
import { LAYER, MAX_TUBES, world } from './lighting';
import { Pipeline } from './pipeline';
import { Shell, type ShellSpec } from './shell';
import { tubeSpots } from '../sim/shop';
import { Street } from './street';
import { damp, lerp } from './actor';

export interface Shot {
  x: number;
  y: number;
  z: number;
  /** Degrees around the target; 0 looks due north. */
  yaw: number;
  pitch: number;
  /** World units from top to bottom of the picture at the target. */
  view: number;
}

export class Stage {
  readonly pipe: Pipeline;
  readonly scene = new THREE.Scene();
  readonly floor: Floor;
  readonly street = new Street();
  shell!: Shell;
  readonly key = new THREE.DirectionalLight('#ffffff', 2.5);
  readonly sky = new THREE.HemisphereLight('#f6fff9', '#8fae9f', 2.0);
  readonly shot: Shot = { x: 4.3, y: 0.6, z: 3.6, yaw: 28, pitch: 35, view: 8.4 };
  readonly want: Shot = { ...this.shot };
  /** How quickly the camera chases what it wants. */
  ease = 4;
  private trauma = 0;
  /** Picture brightness, for cuts between scenes. */
  fade = 1;
  t = 0;
  tubes: number[] = [];

  constructor(canvas: HTMLCanvasElement) {
    this.pipe = new Pipeline(canvas);
    this.floor = new Floor(this.pipe.mirror.texture, this.pipe.mirrorMatrix);
    this.key.castShadow = true;
    this.key.shadow.mapSize.set(1024, 1024);
    this.key.shadow.bias = -0.0006;
    this.key.shadow.normalBias = 0.025;
    this.key.shadow.radius = 3;
    this.key.layers.enableAll();
    this.sky.layers.enableAll();
    this.key.target.layers.enableAll();
    this.scene.add(this.key, this.key.target, this.sky, this.floor.group, this.street.root);
  }

  setShell(spec: ShellSpec): void {
    this.shell?.dispose();
    this.shell = new Shell(spec);
    this.scene.add(this.shell.root);
    this.floor.setSize(spec.w, spec.d);
    world.uShop.value.set(spec.w, spec.d);
    const spots = tubeSpots(spec.w, spec.d);
    this.tubes = spots.map(() => 1);
    for (let i = 0; i < MAX_TUBES; i++) {
      const s = spots[i];
      world.uTubes.value[i].set(s?.[0] ?? 0, s?.[1] ?? 0, s ? 1 : 0, Math.max(spec.w / (spec.w > 10 ? 3 : 2), spec.d / 2) * 0.78);
    }
    // Key light: high, from over the viewer's left shoulder.
    const c = new THREE.Vector3(spec.w / 2, 0, spec.d / 2 - 1.5);
    this.key.target.position.copy(c);
    this.key.position.set(c.x - 4.2, 11, c.z + 4.6);
    const s = this.key.shadow.camera;
    const r = Math.max(spec.w, spec.d) * 0.5 + 3.4;
    s.left = -r;
    s.right = r;
    s.top = r;
    s.bottom = -r;
    s.near = 1;
    s.far = 26;
    s.updateProjectionMatrix();
  }

  shake(k: number): void {
    this.trauma = Math.min(1, this.trauma + k);
  }

  cut(s: Partial<Shot>): void {
    Object.assign(this.want, s);
    Object.assign(this.shot, this.want);
  }

  /** Narrow windows see less sideways, so pull back until the shop still fits. */
  get pull(): number {
    return lerp(1, Math.max(1, 1.28 / this.pipe.cam.aspect), 0.8);
  }

  private readonly pos = new THREE.Vector3();

  update(dt: number): void {
    this.t += dt;
    world.uTime.value = this.t;
    const s = this.shot;
    const w = this.want;
    for (const k of ['x', 'y', 'z', 'yaw', 'pitch', 'view'] as const) s[k] = damp(s[k], w[k], this.ease, dt);
    const c = this.pipe.cam;
    const dist = (s.view * this.pull) / 2 / Math.tan(THREE.MathUtils.degToRad(c.fov / 2));
    const yaw = THREE.MathUtils.degToRad(s.yaw);
    const pit = THREE.MathUtils.degToRad(s.pitch);
    this.pos.set(s.x + Math.sin(yaw) * Math.cos(pit) * dist, s.y + Math.sin(pit) * dist, s.z + Math.cos(yaw) * Math.cos(pit) * dist);
    c.position.copy(this.pos);
    c.up.set(0, 1, 0);
    c.lookAt(s.x, s.y, s.z);
    this.trauma = Math.max(0, this.trauma - dt * 1.7);
    if (this.trauma > 0) {
      const k = this.trauma * this.trauma * 0.12;
      c.position.x += Math.sin(this.t * 71) * k;
      c.position.y += Math.sin(this.t * 83) * k;
    }
    for (let i = 0; i < this.tubes.length; i++) world.uTubes.value[i].z = this.tubes[i];
    this.shell?.setTubes(this.tubes);
    this.pipe.post.uniforms.uFade.value = this.fade;
    this.street.update(dt, this.t);
  }

  render(): void {
    this.pipe.render(this.scene);
  }

  /** World point to CSS pixels. */
  project(v: THREE.Vector3, out: { x: number; y: number }): void {
    this.pos.copy(v).project(this.pipe.cam);
    const k = this.pipe.scale / (window.devicePixelRatio || 1);
    out.x = (this.pos.x * 0.5 + 0.5) * this.pipe.width * k;
    out.y = (-this.pos.y * 0.5 + 0.5) * this.pipe.height * k;
  }

  private readonly ray = new THREE.Raycaster();
  private readonly ndc = new THREE.Vector2();
  private readonly plane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);

  /** CSS pixels to a line into the picture. */
  rayAt(x: number, y: number): THREE.Ray {
    const k = this.pipe.scale / (window.devicePixelRatio || 1);
    this.ndc.set((x / (this.pipe.width * k)) * 2 - 1, -((y / (this.pipe.height * k)) * 2 - 1));
    this.ray.setFromCamera(this.ndc, this.pipe.cam);
    return this.ray.ray;
  }

  /** CSS pixels to a point on the floor. */
  pick(x: number, y: number, out: THREE.Vector3): boolean {
    return !!this.rayAt(x, y).intersectPlane(this.plane, out);
  }
}
void LAYER;
