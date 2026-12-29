// Look development scene: everything standing still in good light. Dev only.
import * as THREE from 'three';
import { Stage } from '../view/stage';
import { buildFitting, type Fitting } from '../view/fittings';
import { goodsGeo } from '../view/goods';
import { SOLID, LAYER, setLayer } from '../view/lighting';
import { creature, type CreatureKind } from '../view/creatures';
import { apronMesh, CLERK, mopMesh, Person, stranger } from '../view/people';
import { still, type Actor, type Motion } from '../view/actor';
import { BUS_STOP_X } from '../view/street';
import type { FixtureKind } from '../sim/data/fixtures';
import type { ProductId } from '../sim/data/products';

export function runLookdev(): void {
  const q = new URLSearchParams(location.search);
  const stage = new Stage(document.getElementById('view') as HTMLCanvasElement);
  stage.setShell({ w: 9, d: 8, counter: 5, spots: 3, wall: 'dado', wallPal: ['#cfdccb', '#8fb8a4', '#2f6f5e'], counterColor: '#c8553d', sign: 'BAY 4', signColor: '#e4572e', backbars: 2 });
  stage.floor.setPattern((q.get('floor') as never) ?? 'checker', q.get('floor') === 'lino' ? ['#b9b48f', '#a7ab8c', '#6f745f'] : ['#dfe3d2', '#3f7a68', '#a9b5a2']);
  const GW = 72;
  const GH = 64;
  const g = new Uint8Array(GW * GH * 2);
  for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
    const i = (y * GW + x) * 2;
    const d = Math.hypot(x - 34, y - 8);
    g[i] = q.has('dirty') ? Math.max(0, 200 - d * 6) + Math.random() * 40 : Math.max(0, 90 - d * 9);
    g[i + 1] = Number(q.get('wet') ?? 0) * 255;
  }
  stage.floor.bindGrime(g, GW, GH);
  stage.floor.uniforms.uGloss.value = Number(q.get('gloss') ?? 0.6);
  stage.floor.uniforms.uBlur.value = Number(q.get('blur') ?? 0.004);

  const fits: Fitting[] = [];
  const contacts: { x: number; z: number; w: number; d: number; k?: number }[] = [{ x: 1, z: 1, w: 0.9, d: 5 }];
  const place = (k: FixtureKind, x: number, z: number, w: number, d: number, goods: ProductId[] = [], turn = false) => {
    const f = buildFitting(k);
    f.root.position.set(x + w / 2, 0, z + d / 2);
    if (turn) f.root.rotation.y = Math.PI / 2;
    stage.scene.add(f.root);
    fits.push(f);
    contacts.push({ x: x + 0.06, z: z + 0.1, w: w - 0.12, d: d - 0.2 });
    goods.forEach((id, i) => {
      const u = f.slots[i];
      const im = new THREE.InstancedMesh(goodsGeo(id), SOLID, u.length);
      const m = new THREE.Matrix4();
      u.forEach((p, k2) => im.setMatrixAt(k2, m.makeRotationY((k2 % 3) * 0.1 - 0.1).setPosition(p)));
      im.castShadow = im.receiveShadow = true;
      f.root.add(im);
    });
  };
  const set = q.get('set') ?? 'shop';
  if (set === 'decor') {
    (['plant', 'cactus', 'lamp', 'umbrellas', 'gumball', 'heater', 'cat', 'jukebox', 'claw'] as FixtureKind[]).forEach((k, i) => place(k, 2.4 + (i % 5) * 1.25, 2 + Math.floor(i / 5) * 1.8, 1, 1));
    place('aquarium', 2.4, 5.6, 2, 1);
    place('photobooth', 4.8, 5.6, 2, 1);
    place('bench', 7, 5.6, 2, 1);
  } else if (set === 'goods') {
    const all: ProductId[] = ['sandwich', 'water', 'newspaper', 'painkillers', 'socks', 'bulb', 'candles', 'fishflakes', 'salt', 'plantfood', 'pickles', 'birdseed', 'biscuits', 'glue', 'milk', 'batteries', 'foil', 'crisps', 'fizz', 'chocolate'];
    for (let i = 0; i < 9; i++) place('rack', 2.3 + (i % 3) * 2.2, 2 + Math.floor(i / 3) * 1.9, 2, 1, [all[i * 2], all[i * 2 + 1]]);
    place('freezer', 2.3, 7, 2, 1, ['ice', 'peas']);
    place('coffee', 5, 7, 1, 1, ['coffee']);
    place('grill', 6.2, 7, 1, 1, ['hotdog']);
  } else {
    place('rack', 5, 3, 2, 1, ['socks', 'bulb']);
    place('rack', 5, 5, 2, 1, ['newspaper', 'painkillers']);
    place('rack', 5, 7, 2, 1, ['pickles', 'birdseed']);
    place('fridge', 8, 1, 1, 1, ['sandwich']);
    place('fridge', 8, 2, 1, 1, ['water']);
    place('rack', 8, 3, 1, 2, ['biscuits', 'fishflakes'], true);
    place('coffee', 0, 0, 1, 1, ['coffee']);
    place('plant', 8, 6, 1, 1);
    place('freezer', 3, 7, 2, 1, ['ice', 'peas']);
  }
  stage.floor.setContacts(9, 8, contacts);

  const acts: { a: Actor; m: Motion }[] = [];
  const add = (a: Actor, x: number, z: number, ry: number, layer: number, m: Partial<Motion> = {}) => {
    a.root.position.x = x;
    a.root.position.z = z;
    a.root.rotation.y = ry;
    setLayer(a.root, layer);
    stage.scene.add(a.root);
    acts.push({ a, m: { ...still(), t: Math.random() * 5, ...m } });
  };
  const kinds: CreatureKind[] = ['moth', 'reservoir', 'beetroot', 'pigeons', 'frost', 'statue', 'fossil', 'signal'];
  if (set === 'cast') {
    kinds.forEach((k, i) => add(creature(k), 2.7 + (i % 4) * 1.6, 2.3 + Math.floor(i / 4) * 2.6, 0.3, LAYER.SHARED));
  } else if (set === 'people') {
    for (let i = 0; i < 15; i++) add(new Person(stranger(i + Number(q.get('seed') ?? 0))), 2.6 + (i % 5) * 1.3, 1.6 + Math.floor(i / 5) * 2, 0.35, LAYER.SHARED, { mood: (['neutral', 'happy', 'worried'] as const)[i % 3] });
  } else if (set === 'shop') {
    const pairs: [number, number, CreatureKind][] = [[2.55, 1.9, 'moth'], [2.55, 3.5, 'beetroot'], [2.55, 5.1, 'pigeons'], [4.3, 1.4, 'reservoir']];
    pairs.forEach(([x, z, k], i) => {
      const ry = -0.7;
      add(new Person(stranger(i * 7 + 3)), x, z, ry, LAYER.LIE);
      add(creature(k), x, z, ry, LAYER.TRUTH);
    });
    const c = new Person(CLERK);
    add(c, 0.55, 3.4, Math.PI / 2, LAYER.LIE);
    const ap = apronMesh('#e4572e');
    c.torso.add(ap);
    const mop = mopMesh();
    mop.position.set(0.3, 0, 5.4);
    stage.scene.add(mop);
  }

  const bus = stage.street.bus;
  bus.root.visible = !q.has('nobus');
  bus.setX(BUS_STOP_X);
  bus.setRoute('N12', 'LAMP WORKS');
  bus.lights = 1;
  bus.open = 1;
  stage.shell.setDoor(Number(q.get('door') ?? 0));
  stage.shell.setClock(23 * 60 + 20);
  const cam = q.get('cam');
  if (cam === 'title') {
    stage.shell.outside.visible = true;
    stage.cut({ x: 4.4, y: 1.5, z: 0, yaw: 180 + 12, pitch: 5, view: 7.4 });
  } else if (cam === 'close') stage.cut({ x: 3.4, y: 0.3, z: 3.6, view: 5 });
  else stage.cut({ x: Number(q.get('x') ?? 4.3), z: Number(q.get('z') ?? 3.4), view: Number(q.get('view') ?? 8.4), yaw: Number(q.get('yaw') ?? 28), pitch: Number(q.get('pitch') ?? 35) });
  if (q.has('px')) stage.pipe.targetHeight = Number(q.get('px'));
  stage.pipe.resize();
  addEventListener('resize', () => stage.pipe.resize());

  let last = performance.now();
  const frame = (now: number) => {
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    for (const { a, m } of acts) {
      m.t += dt;
      if (q.has('walk')) {
        m.speed = 2;
        m.dist += dt * 2;
      }
      a.update(dt, m);
    }
    for (const f of fits) f.tick?.(stage.t, 1, dt);
    stage.update(dt);
    stage.render();
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
  Object.assign(window, { stage, THREE });
}
