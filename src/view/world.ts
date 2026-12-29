// The whole picture: turns the saved shop and the running night into things on screen.
import * as THREE from 'three';
import { FIXTURES, type FixtureKind } from '../sim/data/fixtures';
import { PRODUCTS, type ProductId } from '../sim/data/products';
import { FLOORS, WALLS } from '../sim/data/style';
import { FLOOR_BLUR, FLOOR_GLOSS } from '../sim/data/upgrades';
import { BUS, type Clerk, type Night } from '../sim/night';
import { Grime } from '../sim/grime';
import { Rng } from '../sim/rng';
import { allSlots, BACKBAR_Z, capOf, dims, DOOR, footprint, has, slotTiles, spotZ, SPOT_X, type Placed, type Rot, type Save, type SlotRef } from '../sim/shop';
import type { Guest } from '../sim/types';
import { damp } from './actor';
import { ClerkView, GuestView } from './cast';
import { buildFitting, type Fitting } from './fittings';
import { Fx } from './fx';
import { goodsGeo } from './goods';
import { LAYER, SOLID, setLayer, world } from './lighting';
import { Planner } from './planner';
import { Stage } from './stage';
import { BUS_STOP_X, KERB_Z } from './street';

interface Shown {
  p: Placed;
  f: Fitting;
  /** Drop-in bounce when just placed. */
  pop: number;
}

export class World {
  readonly stage: Stage;
  readonly fx = new Fx();
  readonly planner = new Planner();
  /** Between nights the shelves are shown as they will be once the delivery is in. */
  planned = false;
  /** Somebody to stand about while the shop is shut. */
  private idle: Clerk | null = null;
  private facade = false;
  private dawn = 0;
  /** How light it is outside when no night is running to say so. */
  daylight = 0;
  /** Overrides the hour, for the endings. */
  sky: number | null = null;
  private clockAt = 21 * 60 + 45;
  private readonly shop = new THREE.Group();
  private fixtures = new Map<number, Shown>();
  private goods = new Map<ProductId, { mesh: THREE.InstancedMesh; places: { ref: SlotRef; at: THREE.Matrix4[] }[] }>();
  private guests = new Map<number, GuestView>();
  clerk: ClerkView | null = null;
  night: Night | null = null;
  private save!: Save;
  private grime: Grime | null = null;
  private door = 0;
  private fogOpen = 0;
  private shellKey = '';
  private readonly ice = new Map<object, THREE.Mesh>();
  private busSign = -1;
  /** Tube brightness as drawn, eased and flickering. */
  private glowing: number[] = [];
  private closing = 0;
  /** How far the floor gives itself over to being a mirror. */
  deep = 0;
  private wasOut: boolean[] = [];
  onTubeOff?: (i: number) => void;
  private flick: number[] = [];
  private readonly v = new THREE.Vector3();
  private readonly m4 = new THREE.Matrix4();
  private readonly target: THREE.Mesh;
  /** Lets settings turn off flicker and shake. */
  calm = false;

  constructor(canvas: HTMLCanvasElement) {
    this.stage = new Stage(canvas);
    this.stage.scene.add(this.shop, this.fx.root, this.planner.root);
    // Corner brackets round whatever the button would use.
    const g = new THREE.BufferGeometry();
    const p: number[] = [];
    const L = 0.24;
    const W = 0.045;
    for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]] as const) {
      const x = sx * 0.5;
      const z = sz * 0.5;
      const quad = (x0: number, z0: number, x1: number, z1: number) => p.push(x0, 0, z0, x0, 0, z1, x1, 0, z1, x0, 0, z0, x1, 0, z1, x1, 0, z0);
      quad(Math.min(x, x - sx * L), Math.min(z, z - sz * W), Math.max(x, x - sx * L), Math.max(z, z - sz * W));
      quad(Math.min(x, x - sx * W), Math.min(z, z - sz * L), Math.max(x, x - sx * W), Math.max(z, z - sz * L));
    }
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    this.target = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#ffb02e', side: THREE.DoubleSide, depthTest: false, transparent: true }));
    this.target.renderOrder = 9;
    this.target.layers.set(LAYER.LIE);
    this.target.visible = false;
    this.stage.scene.add(this.target);
  }

  // ------------------------------------------------------------- building

  /** Rebuild whatever changed since last time. */
  setSave(save: Save): void {
    this.save = save;
    const dm = dims(save);
    const st = save.style;
    const key = JSON.stringify([dm, st.wall, st.wallPal, st.counter, st.sign, st.signColor, save.backbar.length, save.up.flap ?? 0]);
    if (key !== this.shellKey) {
      this.shellKey = key;
      const wall = WALLS.find((w) => w.kind === st.wall) ?? WALLS[0];
      this.stage.setShell({
        w: dm.w, d: dm.d, counter: dm.counter, spots: dm.spots, wall: st.wall, wallPal: wall.pals[st.wallPal] ?? wall.pals[0],
        counterColor: st.counter, sign: st.sign, signColor: st.signColor, backbars: save.backbar.length, flap: !!save.up.flap,
      });
      this.glowing = this.stage.tubes.map(() => 1);
      this.flick = this.stage.tubes.map(() => 0);
      this.stage.shell.outside.visible = this.facade;
      this.stage.shell.setClock(this.clockAt);
    }
    this.stage.shell.setTill(save.money.toFixed(2));
    this.setFloor(save);
    const live = new Set(save.fixtures.map((f) => f.uid));
    for (const [uid, s] of this.fixtures) if (!live.has(uid)) {
      s.f.root.removeFromParent();
      this.fixtures.delete(uid);
    }
    for (const p of save.fixtures) {
      let s = this.fixtures.get(p.uid);
      if (!s) {
        s = { p, f: buildFitting(p.kind), pop: 0 };
        this.fixtures.set(p.uid, s);
        this.shop.add(s.f.root);
      }
      s.p = p;
      this.putFixture(s.f.root, p.kind, p.x, p.z, p.rot);
    }
    this.contacts();
    this.stock();
  }

  putFixture(root: THREE.Object3D, kind: FixtureKind, x: number, z: number, rot: Rot): void {
    const fp = footprint(kind, rot);
    root.position.set(x + fp.w / 2, 0, z + fp.d / 2);
    root.rotation.y = (rot * Math.PI) / 2;
    root.updateMatrixWorld(true);
  }

  fixtureRoot(uid: number): THREE.Object3D | null {
    return this.fixtures.get(uid)?.f.root ?? null;
  }

  popFixture(uid: number): void {
    const s = this.fixtures.get(uid);
    if (s) s.pop = 1;
  }

  setFloor(save: Save): void {
    const st = save.style;
    const f = FLOORS.find((q) => q.kind === st.floor) ?? FLOORS[0];
    const key = `${f.kind}.${st.floorPal}`;
    if (this.floorKey !== key) {
      this.floorKey = key;
      this.stage.floor.setPattern(f.kind, f.pals[st.floorPal] ?? f.pals[0]);
    }
    const tier = save.up.floor ?? 0;
    this.stage.floor.uniforms.uGloss.value = FLOOR_GLOSS[tier];
    this.stage.floor.uniforms.uBlur.value = FLOOR_BLUR[tier];
  }
  private floorKey = '';

  private contacts(): void {
    const dm = dims(this.save);
    const r = [{ x: 1.05, z: 1, w: 0.85, d: dm.counter }];
    for (const p of this.save.fixtures) {
      const fp = footprint(p.kind, p.rot);
      r.push({ x: p.x + 0.07, z: p.z + 0.1, w: fp.w - 0.14, d: fp.d - 0.2 });
    }
    this.stage.floor.setContacts(dm.w, dm.d, r);
  }

  /** Rebuild the instanced stock from the layout. */
  stock(): void {
    for (const g of this.goods.values()) {
      g.mesh.removeFromParent();
      g.mesh.dispose();
    }
    this.goods.clear();
    const by = new Map<ProductId, { ref: SlotRef; at: THREE.Matrix4[] }[]>();
    for (const ref of allSlots(this.save)) {
      const id = ref.state.product;
      if (!id) continue;
      const pts: THREE.Matrix4[] = [];
      if (ref.uid < 0) {
        (this.stage.shell.backbarSlots[ref.index] ?? []).forEach((v, i) => pts.push(new THREE.Matrix4().makeRotationY(Math.PI / 2 + ((i * 7) % 5) * 0.06 - 0.12).setPosition(v)));
      } else {
        const s = this.fixtures.get(ref.uid);
        const local = s?.f.slots[ref.index] ?? [];
        local.forEach((v, i) => {
          const m = new THREE.Matrix4().makeRotationY((((i * 13 + ref.uid * 5) % 7) - 3) * 0.05).setPosition(v);
          pts.push(new THREE.Matrix4().multiplyMatrices(s!.f.root.matrixWorld, m));
        });
      }
      if (!by.has(id)) by.set(id, []);
      by.get(id)!.push({ ref, at: pts });
    }
    for (const [id, places] of by) {
      const max = places.reduce((n, p) => n + p.at.length, 0);
      const mesh = new THREE.InstancedMesh(goodsGeo(id), SOLID, Math.max(1, max));
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      this.shop.add(mesh);
      this.goods.set(id, { mesh, places });
      this.count(id);
    }
  }

  /** Show as many units as there are. */
  count(id: ProductId): void {
    const g = this.goods.get(id);
    if (!g) return;
    let n = 0;
    for (const p of g.places) {
      const q = this.planned ? capOf(this.save, p.ref.kind) : p.ref.state.qty;
      for (let i = 0; i < Math.min(q, p.at.length); i++) g.mesh.setMatrixAt(n++, p.at[i]);
    }
    g.mesh.count = n;
    g.mesh.instanceMatrix.needsUpdate = true;
  }

  /** Where the front unit of a place stands, for things flying to and from it. */
  slotPoint(ref: SlotRef, out = new THREE.Vector3()): THREE.Vector3 {
    const id = ref.state.product;
    const p = id ? this.goods.get(id)?.places.find((q) => q.ref.uid === ref.uid && q.ref.index === ref.index) : null;
    const m = p?.at[Math.min(Math.max(0, ref.state.qty), p.at.length - 1)];
    if (m) return out.setFromMatrixPosition(m);
    return out.set(ref.x, 0.8, ref.z);
  }

  // ------------------------------------------------------------- floor

  /** Give the floor a map to show: the night's own, or a tidy one for daytime. */
  bindFloor(g: Grime | null): void {
    if (!g) {
      const dm = dims(this.save);
      g = new Grime(dm.w, dm.d);
      const r = new Rng(3);
      for (let i = 0; i < 4; i++) g.splash(r.range(2, dm.w), r.range(1, dm.d), 0.8, 0.08, 0, r);
    }
    this.grime = g;
    this.stage.floor.bindGrime(g.data, g.w, g.h);
  }

  // ------------------------------------------------------------- night

  /** The clerk as the save has them. Whoever took over from the last one is still nobody. */
  private dress(): void {
    this.clerk?.root.removeFromParent();
    const s = this.save;
    const own = s.ended !== 'left';
    this.clerk = new ClerkView(s.style.apron, own ? s.found : [], own && has(s, 'signal'));
    this.stage.scene.add(this.clerk.root);
  }

  /** Between nights: a tidy shop with the clerk standing about in it. */
  /** Locking up: the tubes go off one by one and leave the morning to it. */
  lightsOut(): void {
    this.closing = 0.01;
  }

  startDay(daylight = 0.24): void {
    this.closing = 0;
    this.deep = 0;
    this.endNight();
    this.planned = true;
    this.daylight = this.dawn = daylight;
    this.sky = null;
    this.stock();
    this.bindFloor(null);
    this.idle = {
      x: 0.55, z: 3.2, vx: 0, vz: 0, heading: Math.PI / 2, speed: 0, dist: 0, mopping: false, hands: [], crate: 0, shoes: 0, stepAt: 0, foot: false,
      path: [], then: null, target: null, slide: 0, outside: false, stall: 0,
    };
    this.dress();
    this.setClock(21 * 60 + 45);
  }

  private setClock(min: number): void {
    this.clockAt = min;
    this.stage.shell.setClock(min);
  }

  /** New apron, straight on. */
  redress(): void {
    if (this.clerk) this.dress();
    this.clerk?.cheer();
  }

  startNight(n: Night): void {
    this.endNight();
    this.planned = false;
    this.idle = null;
    this.sky = null;
    this.closing = 0;
    this.deep = 0;
    this.dawn = 0;
    this.stock();
    this.night = n;
    this.bindFloor(n.grime);
    this.dress();
    this.busSign = -1;
    this.stage.street.bus.root.visible = false;
  }

  endNight(): void {
    for (const g of this.guests.values()) g.dispose();
    this.guests.clear();
    this.clerk?.root.removeFromParent();
    this.clerk = null;
    this.night = null;
    for (const m of this.ice.values()) m.removeFromParent();
    this.ice.clear();
    this.fx.clear();
    this.stage.street.bus.root.visible = false;
    world.uPower.value = 1;
    this.target.visible = false;
    this.planner.hide();
  }

  guest(g: Guest): GuestView | undefined {
    return this.guests.get(g.id);
  }

  flicker(i: number, k = 1): void {
    if (!this.calm) this.flick[i] = Math.max(this.flick[i] ?? 0, k);
  }

  update(dt: number, shown = dt): void {
    const n = this.night;
    const t = this.stage.t;
    if (n) this.nightly(n, dt);
    else if (this.idle && this.clerk) this.clerk.update(dt, this.idle);
    // The last hour of the night gets light by itself. Early evening is only half dark.
    const light = this.sky ?? (n?.phase === 'last' ? 0.45 : n ? Math.max(0, Math.min(1, (n.clock - 1715) / 85)) : this.daylight);
    this.dawn = damp(this.dawn, light, 1.5, dt);
    world.uDawn.value = this.dawn;
    // From above it falls in front of everything, so it thins out for the day view.
    this.stage.street.setRain(Math.max(0, 1 - this.dawn * 1.4) * (this.idle && !this.facade ? 0.5 : 1));
    // Doors slide for anyone close enough.
    let near = 0;
    if (n) {
      for (const g of n.guests) if (g.state !== 'riding' && Math.abs(g.x - DOOR.x) < 1.2 && Math.abs(g.z) < 1.25) near = 1;
      if (n.clerk.outside && Math.abs(n.clerk.z) < 1.3 && Math.abs(n.clerk.x - DOOR.x) < 1.4) near = 1;
    }
    this.door = damp(this.door, Math.max(near, this.fogOpen), near ? 11 : 5, dt);
    this.stage.shell.setDoor(this.door);

    const power = n ? n.power : 1;
    world.uPower.value = power;
    for (const [, s] of this.fixtures) {
      s.f.tick?.(t, power, dt);
      if (s.pop > 0) {
        s.pop = Math.max(0, s.pop - dt * 3.4);
        const k = s.pop;
        s.f.root.position.y = Math.abs(Math.sin(k * Math.PI * 1.5)) * 0.3 * k;
        s.f.root.scale.set(1 + Math.sin(k * 9) * 0.06 * k, 1 - Math.sin(k * 9) * 0.08 * k, 1 + Math.sin(k * 9) * 0.06 * k);
      }
    }
    if (this.closing) this.closing += dt;
    for (let i = 0; i < this.glowing.length; i++) {
      const out = this.closing > 0.9 + i * 0.34;
      if (out && !this.wasOut[i]) this.onTubeOff?.(i);
      this.wasOut[i] = out;
      const want = out ? 0 : n ? n.tubes[i] : 1;
      this.glowing[i] = damp(this.glowing[i], want, out ? 26 : 9, dt);
      this.flick[i] = Math.max(0, this.flick[i] - dt * 2.6);
      const buzz = this.flick[i] > 0 && Math.sin(t * 71 + i * 9) + Math.sin(t * 43) > 0.1 ? 0.35 : 1;
      this.stage.tubes[i] = this.glowing[i] * buzz;
    }
    if (this.grime?.changed) {
      this.grime.changed = false;
      this.stage.floor.touchGrime();
    }
    const f = this.stage.floor.uniforms;
    f.uDeep.value = damp(f.uDeep.value, this.deep, 3, shown);
    // Everyone on the tiles gets a clear patch to be seen in, whatever the pattern.
    this.stage.floor.clearFloor();
    for (const v of this.guests.values()) this.stage.floor.stand(v.root.position.x, v.root.position.z, v.tall, v.half);
    if (this.clerk) this.stage.floor.stand(this.clerk.root.position.x, this.clerk.root.position.z, this.clerk.body.height, 0.26);
    this.fx.update(dt);
    this.stage.update(shown);
  }

  private nightly(n: Night, dt: number): void {
    // Guests come and go.
    for (const g of n.guests) {
      if (g.state === 'riding') continue;
      let v = this.guests.get(g.id);
      if (!v) {
        v = new GuestView(g);
        this.guests.set(g.id, v);
        this.stage.scene.add(v.root);
      }
      v.update(dt, n, this.fx);
      if (v.flick >= 0) {
        this.flicker(v.flick, 0.5);
        v.flick = -1;
      }
    }
    for (const [id, v] of this.guests) if (!n.guests.includes(v.g)) {
      v.dispose();
      this.guests.delete(id);
    }
    this.clerk?.update(dt, n.clerk);

    // Machines.
    for (const s of n.slots) {
      if (s.kind !== 'coffee' && s.kind !== 'grill') continue;
      this.fixtures.get(s.uid)?.f.setProgress?.(n.brewing(s), s.state.qty);
    }

    // Ice on the floor.
    for (const z of n.zones) {
      if (z.kind !== 'ice') continue;
      let m = this.ice.get(z);
      if (!m) {
        const g = new THREE.CircleGeometry(z.r, 11);
        g.rotateX(-Math.PI / 2);
        const p = g.attributes.position;
        for (let i = 1; i < p.count; i++) {
          const k = 0.82 + ((i * 37) % 10) * 0.03;
          p.setX(i, p.getX(i) * k);
          p.setZ(i, p.getZ(i) * k);
        }
        m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#bfeaff', transparent: true, opacity: 0.3, depthWrite: false }));
        m.position.set(z.x, 0.012, z.z);
        m.layers.set(LAYER.LIE);
        m.renderOrder = 2;
        this.ice.set(z, m);
        this.stage.scene.add(m);
      }
      m.scale.setScalar(Math.min(1, z.t / 3 + 0.05));
    }
    for (const [z, m] of this.ice) if (!n.zones.includes(z as never)) {
      m.removeFromParent();
      this.ice.delete(z);
    }

    // The bus.
    const b = n.bus;
    const bus = this.stage.street.bus;
    const key = n.phase === 'last' ? 999 : b.i;
    if (b.phase === 'coming' && this.busSign !== key) {
      this.busSign = key;
      if (n.phase === 'last') bus.setRoute('', 'NOT IN SERVICE');
      else bus.setRoute(n.plannedBus!.route.no, n.plannedBus!.route.name);
      bus.setX(-28);
    }
    bus.root.visible = b.phase === 'coming' || b.phase === 'open' || b.phase === 'shut' || b.phase === 'leaving';
    if (b.phase === 'coming') {
      const k = Math.min(1, b.t / BUS.coming);
      const e = 1 - Math.pow(1 - k, 2.6);
      bus.setX(-28 + (BUS_STOP_X + 28) * e);
      bus.braking = k > 0.45 ? 1 : 0;
      bus.sway = k > 0.9 ? Math.sin((k - 0.9) * 10 * Math.PI) * 0.012 : 0;
      bus.lights = 1;
      bus.open = 0;
    } else if (b.phase === 'open') {
      bus.setX(BUS_STOP_X);
      bus.open = damp(bus.open, 1, 7, dt);
      bus.braking = 1;
      bus.sway = 0;
      bus.lights = 1;
    } else if (b.phase === 'shut') bus.open = damp(bus.open, 0, 9, dt);
    else if (b.phase === 'leaving') {
      const k = b.t / BUS.leaving;
      bus.setX(BUS_STOP_X + k * k * 34);
      bus.braking = 0;
      bus.open = 0;
      bus.sway = Math.sin(Math.min(1, k * 4) * Math.PI) * -0.01;
    }
    this.setClock(n.clock);
  }

  /** What stands under a point on the screen: a fixture, or a shelf behind the till. */
  at(x: number, y: number): { uid: number; index: number } | null {
    const ray = this.stage.rayAt(x, y);
    const hit = new THREE.Vector3();
    let best: { uid: number; index: number } | null = null;
    let bd = 1e9;
    for (const p of this.save.fixtures) {
      const fp = footprint(p.kind, p.rot);
      this.box.min.set(p.x + 0.06, 0, p.z + 0.06);
      this.box.max.set(p.x + fp.w - 0.06, FIXTURES[p.kind].height, p.z + fp.d - 0.06);
      if (!ray.intersectBox(this.box, hit)) continue;
      const d = hit.distanceTo(ray.origin);
      if (d >= bd) continue;
      bd = d;
      const tiles = slotTiles(p);
      let index = 0;
      let td = 1e9;
      tiles.forEach(([tx, tz], i) => {
        const q = Math.hypot(tx + 0.5 - hit.x, tz + 0.5 - hit.z);
        if (q < td) [td, index] = [q, i];
      });
      best = { uid: p.uid, index };
    }
    this.save.backbar.forEach((_, i) => {
      this.box.min.set(-0.05, 1.15, BACKBAR_Z(i) - 0.52);
      this.box.max.set(0.4, 2.3, BACKBAR_Z(i) + 0.52);
      if (!ray.intersectBox(this.box, hit)) return;
      const d = hit.distanceTo(ray.origin);
      if (d < bd) [bd, best] = [d, { uid: -1, index: i }];
    });
    return best;
  }
  private readonly box = new THREE.Box3();

  /** Brackets round a patch of floor, for whatever is picked out in the daytime. */
  outline(b: { x: number; z: number; w: number; d: number } | null): void {
    this.target.visible = !!b;
    if (!b) return;
    const k = 0.04 + Math.sin(this.stage.t * 5) * 0.02;
    this.target.position.set(b.x + b.w / 2, 0.02, b.z + b.d / 2);
    this.target.scale.set(b.w + k * 2, 1, b.d + k * 2);
  }

  /** Outline what the button would act on. */
  mark(n: Night | null): void {
    const t = n?.clerk.target;
    this.target.visible = false;
    if (!n || !t) return;
    const m = this.target;
    const k = 1 + Math.sin(this.stage.t * 6) * 0.035;
    if (t.kind === 'slot') {
      const r = t.ref;
      if (r.uid < 0) return;
      const h = r.kind === 'coffee' || r.kind === 'grill' ? 0.02 : 0.02;
      m.position.set(r.x, h, r.z);
      m.scale.set(1.04 * k, 1, 1.04 * k);
    } else if (t.kind === 'guest') {
      m.position.set(t.guest.x, 0.02, t.guest.z);
      m.scale.set(0.72 * k, 1, 0.72 * k);
    } else if (t.kind === 'tube') {
      m.position.set(n.tubeAt[t.i][0], 0.02, n.tubeAt[t.i][1]);
      m.scale.set(1.3 * k, 1, 1.3 * k);
    } else return;
    m.visible = true;
  }

  // ------------------------------------------------------------- odds and ends

  /** A fixture that is not in the save yet, for placing by hand. */
  ghost(kind: FixtureKind): THREE.Group {
    const f = buildFitting(kind);
    setLayer(f.root, LAYER.LIE);
    return f.root;
  }

  point(x: number, y: number, z: number): THREE.Vector3 {
    return this.v.set(x, y, z);
  }

  spot(i: number): THREE.Vector3 {
    return this.v.set(SPOT_X, 0, spotZ(i, dims(this.save)));
  }

  /** Put the roof, the sign and the missing walls on, for looking at it from the road. */
  front(on: boolean): void {
    this.facade = on;
    if (this.stage.shell) this.stage.shell.outside.visible = on;
  }

  /** What it is like out there, for the ears. */
  get air(): { dawn: number; door: number } {
    return { dawn: this.dawn, door: this.door };
  }

  /** Hold the doors open, for the title and the ending. */
  holdDoor(on: boolean): void {
    this.fogOpen = on ? 1 : 0;
  }
}
void FIXTURES;
void PRODUCTS;
void KERB_Z;
