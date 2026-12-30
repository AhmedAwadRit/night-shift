// Builds small good and broken models and makes sure check.mjs tells them apart.
//   npm test --prefix tools/native/gltf          (KEEP=folder leaves the models there to look at)
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { deflateSync } from 'node:zlib';
import { Document, NodeIO } from '@gltf-transform/core';
import { check } from './check.mjs';

const DIR = process.env.KEEP ?? fs.mkdtempSync(path.join(os.tmpdir(), 'glb-'));
fs.mkdirSync(DIR, { recursive: true });
if (!process.env.KEEP) process.on('exit', () => fs.rmSync(DIR, { recursive: true, force: true }));

function png(w, h) { // a red picture
  const crc = (b) => { let c = ~0; for (const x of b) { c ^= x; for (let k = 0; k < 8; k++) c = c & 1 ? (c >>> 1) ^ 0xedb88320 : c >>> 1; } return ~c >>> 0; };
  const chunk = (kind, data) => { const b = Buffer.concat([Buffer.from(kind), data]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(data.length); b.copy(o, 4); o.writeUInt32BE(crc(b), b.length + 4); return o; };
  const head = Buffer.alloc(13); head.writeUInt32BE(w); head.writeUInt32BE(h, 4); head.set([8, 2], 8);
  const row = Buffer.alloc(1 + w * 3); for (let x = 0; x < w; x++) row[1 + x * 3] = 200;
  return Buffer.concat([Buffer.from('\x89PNG\r\n\x1a\n', 'latin1'), chunk('IHDR', head), chunk('IDAT', deflateSync(Buffer.concat(Array(h).fill(row)))), chunk('IEND', Buffer.alloc(0))]);
}

/** A half-unit square standing on the floor with a 64 pixel picture: 128 pixels a unit. `spoil` breaks one thing. */
function sheet(spoil = () => {}) {
  const doc = new Document(), buf = doc.createBuffer(), acc = (type, a) => doc.createAccessor().setType(type).setArray(a).setBuffer(buf);
  const tex = doc.createTexture('label').setImage(png(64, 64)).setMimeType('image/png');
  const mat = doc.createMaterial('label').setBaseColorTexture(tex).setMetallicFactor(0);
  mat.getBaseColorTextureInfo().setMagFilter(9728).setMinFilter(9984);
  const prim = doc.createPrimitive().setMaterial(mat).setIndices(acc('SCALAR', new Uint16Array([0, 1, 2, 0, 2, 3])))
    .setAttribute('POSITION', acc('VEC3', new Float32Array([-0.25, 0, 0, 0.25, 0, 0, 0.25, 0.5, 0, -0.25, 0.5, 0])))
    .setAttribute('NORMAL', acc('VEC3', new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1])))
    .setAttribute('TEXCOORD_0', acc('VEC2', new Float32Array([0, 1, 1, 1, 1, 0, 0, 0])));
  const node = doc.createNode('sheet').setMesh(doc.createMesh('sheet').addPrimitive(prim));
  const scene = doc.createScene().addChild(node), kit = { doc, buf, acc, mat, prim, node, scene };
  spoil(kit);
  return kit;
}

function rigged({ doc, acc, prim, node, scene }, second = 'pelvis', weights = [1, 0, 0, 0]) {
  const rig = doc.createNode('rig'), a = doc.createNode('root'), b = doc.createNode(second);
  scene.addChild(rig.addChild(a).addChild(b));
  prim.setAttribute('JOINTS_0', acc('VEC4', new Uint8Array(4 * 4).fill(0))).setAttribute('WEIGHTS_0', acc('VEC4', new Float32Array([...weights, ...weights, ...weights, ...weights])));
  node.setSkin(doc.createSkin('rig').addJoint(a).addJoint(b));
  return a;
}

async function save(name, kit, rewrite) {
  let bytes = Buffer.from(await new NodeIO().writeBinary(kit.doc));
  if (rewrite) {
    const size = bytes.readUInt32LE(12), json = JSON.parse(bytes.subarray(20, 20 + size)), rest = bytes.subarray(20 + size);
    rewrite(json);
    let text = Buffer.from(JSON.stringify(json)); text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 0x20)]);
    const head = Buffer.from(bytes.subarray(0, 20)); head.writeUInt32LE(20 + text.length + rest.length, 8); head.writeUInt32LE(text.length, 12);
    bytes = Buffer.concat([head, text, rest]);
  }
  const file = path.join(DIR, `${name}.glb`);
  fs.writeFileSync(file, bytes);
  return file;
}

const says = (list, ...words) => assert.ok(words.every((w) => list.some((x) => x.includes(w))), `expected ${JSON.stringify(words)} in ${JSON.stringify(list)}`);

test('a good model passes with nothing to say, and is not touched', async () => {
  const file = await save('good', sheet()), before = fs.readFileSync(file);
  const c = await check(file, { tall: 0.5, tris: 2 });
  assert.deepEqual([c.wrong, c.note], [[], []]);
  says(c.say.map(String), 'material,label: 64x64, 128 pixels a unit', 'triangles,2 in 1 part');
  assert.deepEqual(fs.readFileSync(file), before);
});

test('broken files are wrong', async (t) => {
  const cases = {
    cut_short: [sheet(), 'cut short', (f) => fs.truncateSync(f, fs.statSync(f).size - 40)],
    not_a_model: [sheet(), 'not a .glb', (f) => fs.writeFileSync(f, 'hello, I am a text file with a wrong name')],
    points_that_are_not_there: [sheet(({ prim, acc }) => prim.setIndices(acc('SCALAR', new Uint16Array([0, 1, 9])))), 'ACCESSOR_INDEX_OOB'],
    no_unwrap: [sheet(({ prim }) => prim.setAttribute('TEXCOORD_0', null)), 'never unwrapped'],
    empty: [sheet(({ node }) => node.setMesh(null)), 'nothing to draw'],
    weights_do_not_add_up: [sheet((k) => rigged(k, 'pelvis', [0.5, 0, 0, 0])), 'WEIGHTS_NON_NORMALIZED'],
    no_bone: [sheet((k) => rigged(k, 'neutral_bone')), 'follow no bone'],
  };
  for (const [name, [kit, words, after]] of Object.entries(cases)) {
    await t.test(name, async () => { const f = await save(name, kit); after?.(f); says((await check(f)).wrong, words); });
  }
  await t.test('needs_draco', async () => says((await check(await save('needs_draco', sheet(), (j) => { j.extensionsUsed = j.extensionsRequired = ['KHR_draco_mesh_compression']; }))).wrong, 'KHR_draco_mesh_compression, which Godot'));
  await t.test('picture_outside', async () => says((await check(await save('picture_outside', sheet(), (j) => { j.images = [{ uri: 'label.png' }]; }))).wrong, 'label.png'));
  await t.test('wrong size', async () => says((await check(await save('good', sheet()), { tall: 0.6, tris: 1 })).wrong, 'is 0.50 tall and should be 0.60', 'more than the 1 allowed'));
});

test('house rules are notes', async () => {
  const kit = sheet(({ mat, node }) => {
    mat.setName('poster').setAlphaMode('BLEND').setDoubleSided(true).setEmissiveFactor([1, 1, 1]);
    mat.getBaseColorTextureInfo().setMagFilter(9729).setMinFilter(9987);
    node.setScale([2, 2, 2]).setTranslation([0, -0.1, 0]);
  });
  const c = await check(await save('sloppy', kit));
  assert.deepEqual(c.wrong, []);
  says(c.note, '_glass or _cut', '_two', '_emit', 'smoothed', 'scale was not applied on sheet', '0.100 under the floor');
});

test('pixels a unit follow the size it is drawn at', async () => {
  says((await check(await save('coarse', sheet(({ node }) => node.setScale([4, 4, 4]))))).note, 'label at 32');
});

function turning({ doc, acc }, node, name, angles) {
  const s = doc.createAnimationSampler().setInput(acc('SCALAR', new Float32Array(angles.map((_, i) => i / 2)))).setOutput(acc('VEC4', new Float32Array(angles.flatMap((a) => [Math.sin((a * Math.PI) / 360), 0, 0, Math.cos((a * Math.PI) / 360)]))));
  doc.createAnimation(name).addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath('rotation').setSampler(s));
}

test('movement: loops, stops short, and does nothing', async () => {
  const kit = sheet((k) => {
    const bone = rigged(k);
    turning(k, bone, 'walk', [0, 30, 0]); turning(k, bone, 'sit', [0, 40, 90]); turning(k, bone, 'frozen', [10, 10, 10]);
  });
  const c = await check(await save('moves', kit));
  assert.deepEqual(c.wrong, []);
  says(c.say.map(String), 'walk: 1.00 s, ends as it began', 'sit: 1.00 s, ends 90 degrees', 'frozen: 1.00 s, nothing moves', 'bones,2, at most 4');
  says(c.note, 'nothing moves in "frozen"');
});

test('movement without a body is fine, unless a size was asked for', async () => {
  const f = await save('moves_only', sheet((k) => { k.node.setMesh(null); turning(k, k.node, 'nod', [0, 30, 0]); }));
  const c = await check(f);
  assert.deepEqual([c.wrong, c.note], [[], []]);
  says(c.say.map(String), 'only movement', 'nod: 1.00 s, ends as it began');
  says((await check(f, { tall: 1.6 })).wrong, 'nothing to draw');
});

test('from the command line: 1 for anything wrong, and for finding nothing', async () => {
  const run = (...a) => spawnSync(process.execPath, [path.join(import.meta.dirname, 'check.mjs'), ...a], { encoding: 'utf8' });
  const good = await save('good', sheet()), bad = await save('no_unwrap', sheet(({ prim }) => prim.setAttribute('TEXCOORD_0', null)));
  const none = path.join(DIR, 'nothing here'); fs.mkdirSync(none, { recursive: true });
  assert.equal(run(good).status, 0);
  assert.equal(run('--brief', good).status, 0);
  assert.equal(run('--brief', good, bad).status, 1);
  assert.doesNotMatch(run('--brief', await save('empty', sheet(({ node }) => node.setMesh(null)))).stdout, /undefined/);
  assert.equal(run(none).status, 1);
  assert.equal(run(path.join(DIR, 'no such file.glb')).status, 1);
  assert.equal(run().status, 1);
  assert.equal(run(good, '--tall').status, 1);
});
