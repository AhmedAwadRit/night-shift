// Runs inside a browser that nobody sees. Builds every model of the browser version with
// its own code and hands each one back as a .glb with house material names.
import * as THREE from 'three';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { buildFitting } from '/src/view/fittings.ts';
import { goodsGeo } from '/src/view/goods.ts';
import { SOLID } from '/src/view/lighting.ts';
import { creature } from '/src/view/creatures.ts';
import { apronMesh, CLERK, mopMesh, Person, stranger } from '/src/view/people.ts';
import { disguise } from '/src/view/cast.ts';
import { still } from '/src/view/actor.ts';
import { Shell } from '/src/view/shell.ts';
import { Bus, Street } from '/src/view/street.ts';
import { FIXTURES } from '/src/sim/data/fixtures.ts';
import { PRODUCTS } from '/src/sim/data/products.ts';

const exporter = new GLTFExporter();
const cache = new Map();

/** The same surface, under the name the native version reads it by. */
function house(m) {
  if (cache.has(m)) return cache.get(m);
  if (!m.color) {
    // Written as a shader of its own: the water body and the television snow.
    const n = new THREE.MeshStandardMaterial({ color: m.uniforms?.uColor?.value?.isColor ? m.uniforms.uColor.value.clone() : new THREE.Color(m.transparent ? '#3aa7e0' : '#9aa0a8'), transparent: m.transparent, opacity: m.transparent ? 0.75 : 1, vertexColors: m.vertexColors, side: m.side });
    n.name = m.transparent ? 'old_glass' : 'old_emit';
    n.emissive = n.color.clone();
    cache.set(m, n);
    return n;
  }
  const glow = m.isMeshBasicMaterial;
  const cut = m.alphaTest > 0;
  const glass = m.transparent && !cut;
  const n = new THREE.MeshStandardMaterial({ map: m.map, vertexColors: m.vertexColors, color: m.color.clone(), side: m.side, transparent: glass, opacity: m.opacity, alphaTest: m.alphaTest, roughness: 0.9, metalness: 0 });
  if (glow) n.emissive = m.color.clone();
  n.name = ['old', glass && 'glass', glow && 'emit', cut && 'cut', m.side === THREE.DoubleSide && 'two'].filter(Boolean).join('_');
  cache.set(m, n);
  return n;
}

async function save(path, root, keep = () => true) {
  root.updateMatrixWorld(true);
  const drop = [];
  root.traverse((o) => {
    if (o.isSprite || o.isLine || o.isLineSegments || o.isInstancedMesh || o.isLight || !keep(o)) drop.push(o);
    else if (o.isMesh) {
      o.material = house(o.material);
      const c = o.geometry.attributes.color;
      if (!c && o.material.vertexColors) {
        const n = o.geometry.attributes.position.count;
        o.geometry.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3));
      }
    }
    o.visible = true;
  });
  for (const o of drop) o.removeFromParent();
  const buf = await exporter.parseAsync(root, { binary: true, onlyVisible: false });
  await fetch(`/save?name=${encodeURIComponent(path)}`, { method: 'POST', body: buf });
}

const pose = (a, look = {}) => {
  const m = Object.assign(still(), { t: 2.2 }, look);
  for (let i = 0; i < 20; i++) a.update(1 / 30, m);
  a.root.position.set(0, 0, 0);
  a.root.rotation.set(0, 0, 0);
  return a.root;
};

const names = [];
try {
  for (const id of Object.keys(PRODUCTS)) {
    const g = new THREE.Group();
    g.add(new THREE.Mesh(goodsGeo(id), SOLID));
    await save(`products/${id}`, g);
    names.push(id);
  }
  for (const id of Object.keys(FIXTURES)) {
    const f = buildFitting(id);
    f.tick?.(1.3, 1, 1 / 60);
    f.setProgress?.(1, 1);
    f.tick?.(1.3, 1, 1 / 60);
    f.slots.forEach((s, i) => s.forEach((v, j) => {
      const e = new THREE.Object3D();
      e.name = `slot_${i}_${String(j).padStart(2, '0')}`;
      e.position.copy(v);
      f.root.add(e);
    }));
    await save(`fixtures/${id}`, f.root);
    names.push(id);
  }
  const clerk = new Person(CLERK);
  clerk.torso.add(apronMesh('#e4572e'));
  await save('people/clerk', pose(clerk));
  const bare = new Person(CLERK);
  const apron = apronMesh('#e4572e');
  bare.torso.add(apron);
  pose(bare);
  await save('creatures/clerk', bare.root, (o) => !o.isMesh || o === apron);
  await save('people/mop', mopMesh());
  for (let i = 1; i <= 8; i++) await save(`people/person_${i}`, pose(new Person(stranger(i * 7 + 5))));
  for (const [i, sp] of ['moth', 'reservoir', 'beetroot', 'pigeons', 'frost', 'statue', 'fossil', 'signal'].entries()) {
    await save(`people/${sp}`, pose(new Person(disguise(sp, 11 + i))));
    await save(`creatures/${sp}`, pose(creature(sp)));
    names.push(sp);
  }
  const shell = new Shell({ w: 9, d: 8, counter: 5, spots: 3, wall: 'dado', wallPal: ['#cfdccb', '#8fb8a4', '#2f6f5e'], counterColor: '#c8553d', sign: 'BAY 4', signColor: '#e4572e', backbars: 0 });
  shell.setTill('40.00');
  shell.setClock(22 * 60 + 7);
  const out = shell.outside;
  out.removeFromParent();
  await save('shop/shell_front', out);
  await save('shop/shell_9x8', shell.root, (o) => !(o.isMesh && o.layers.mask === 4));
  const bus = new Bus();
  bus.lights = 1;
  bus.update(0, 0);
  bus.root.position.set(0, 0, 0);
  await save('street/bus', bus.root);
  const st = new Street();
  st.bus.root.removeFromParent();
  st.backdrop.removeFromParent();
  await save('street/stop', st.root);
  document.title = 'done';
  await fetch('/save?done=' + names.length, { method: 'POST' });
} catch (e) {
  await fetch('/save?failed=' + encodeURIComponent(String(e?.stack ?? e)), { method: 'POST' });
}
