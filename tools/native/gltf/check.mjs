// Checks .glb models before they go into the game. It only reads: no file is changed, and no
// picture is ever resized, compressed or filtered.
//
//   node tools/native/gltf/check.mjs native/assets/models/products        a folder and all inside it
//   node tools/native/gltf/check.mjs moth.glb --tall 1.61 --tris 6000     with what it ought to be
//   node tools/native/gltf/check.mjs native/assets/models --brief         one line each
//
// WRONG makes it exit 1. NOTE is worth a look and does not. Finding no files at all is WRONG.
// Once on a new machine: npm ci --ignore-scripts --prefix tools/native/gltf
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import validator from 'gltf-validator';

// What Godot 4.8 answers to GLTFDocument.get_supported_gltf_extensions().
const GODOT_READS = new Set(['EXT_texture_webp', 'GODOT_single_root', 'KHR_animation_pointer', 'KHR_lights_punctual',
  'KHR_materials_emissive_strength', 'KHR_materials_pbrSpecularGlossiness', 'KHR_materials_unlit', 'KHR_node_visibility',
  'KHR_texture_basisu', 'KHR_texture_transform', 'OMI_collider', 'OMI_physics_body', 'OMI_physics_shape']);

// Pixels a unit: 64 for the building and big fittings, 128 for people, products and anything held.
const DENSITY = [64, 128];

const NEAREST = 9728, NEAREST_SMALL = new Set([9728, 9984, 9986]);

// True of every good file we export, so not worth saying.
const NORMAL_HERE = new Set(['NODE_SKINNED_MESH_NON_ROOT', 'NODE_EMPTY', 'UNUSED_OBJECT', 'IMAGE_NPOT_DIMENSIONS',
  'UNSUPPORTED_EXTENSION', 'MESH_PRIMITIVE_GENERATED_TANGENT_SPACE']);

// Said again below in plainer words.
const SAID_BELOW = new Set(['IO_ERROR', 'MESH_PRIMITIVE_TOO_FEW_TEXCOORDS']);

const n = (x) => x.toLocaleString('en-US');
const r = (x, d = 2) => (Math.abs(x) < 0.5 * 10 ** -d ? 0 : x).toFixed(d);
const few = (a, k = 8) => a.slice(0, k).join(', ') + (a.length > k ? ` and ${a.length - k} more` : '');

function header(bytes) {
  const v = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (bytes.length < 20 || v.getUint32(0, true) !== 0x46546c67) throw new Error('this is not a .glb file');
  if (v.getUint32(8, true) !== bytes.length) throw new Error(`the file is cut short: it says ${n(v.getUint32(8, true))} bytes and has ${n(bytes.length)}`);
  return JSON.parse(new TextDecoder().decode(bytes.subarray(20, 20 + v.getUint32(12, true))));
}

/** Walks one mesh as it is drawn: its triangles, how far it reaches, and how finely its picture is laid on. */
function walk(prim, matrix, reach, picture, uvSet) {
  const pos = prim.getAttribute('POSITION'), ix = prim.getIndices();
  const uv = picture && prim.getAttribute(`TEXCOORD_${uvSet}`);
  const count = Math.floor((ix ? ix.getCount() : pos.getCount()) / 3), fine = [];
  const p = [[], [], []], t = [[], [], []], e = [];
  for (let i = 0; i < count; i++) {
    for (let k = 0; k < 3; k++) {
      const j = ix ? ix.getScalar(i * 3 + k) : i * 3 + k;
      const [x, y, z] = pos.getElement(j, e);
      for (let a = 0; a < 3; a++) {
        p[k][a] = matrix[a] * x + matrix[4 + a] * y + matrix[8 + a] * z + matrix[12 + a];
        reach.lo[a] = Math.min(reach.lo[a], p[k][a]);
        reach.hi[a] = Math.max(reach.hi[a], p[k][a]);
      }
      if (uv) uv.getElement(j, t[k]);
    }
    if (!uv) continue;
    const [A, B, C] = p, u = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], v = [C[0] - A[0], C[1] - A[1], C[2] - A[2]];
    const area = Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]);
    const flat = Math.abs((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1]));
    if (area > 1e-10) fine.push([Math.sqrt((flat * picture[0] * picture[1]) / area), area]);
  }
  return { count, fine };
}

/** The middle value, counting big triangles for more than small ones. */
function middle(fine) {
  fine.sort((a, b) => a[0] - b[0]);
  let half = fine.reduce((s, f) => s + f[1], 0) / 2;
  for (const [value, area] of fine) if ((half -= area) <= 0) return value;
  return 0;
}

/** How far the last picture of a movement is from the first: degrees turned, units moved. */
function gap(anim) {
  let turn = 0, move = 0, still = true, length = 0;
  for (const c of anim.listChannels()) {
    const s = c.getSampler(), out = s?.getOutput(), time = s?.getInput();
    if (!out || !time || !out.getCount()) continue;
    length = Math.max(length, time.getScalar(time.getCount() - 1));
    const first = out.getElement(0, []), last = out.getElement(out.getCount() - 1, []), e = [];
    for (let i = 1; still && i < out.getCount(); i++) still = out.getElement(i, e).every((x, k) => Math.abs(x - first[k]) < 1e-4);
    if (c.getTargetPath() === 'rotation') turn = Math.max(turn, (2 * Math.acos(Math.min(1, Math.abs(first.reduce((q, x, i) => q + x * last[i], 0)))) * 180) / Math.PI);
    else if (c.getTargetPath() === 'translation') move = Math.max(move, Math.hypot(...first.map((x, i) => x - last[i])));
  }
  return { turn, move, still, length };
}

export async function check(file, want = {}) {
  const wrong = [], note = [], say = [], row = {}, shared = new Map();
  const also = (fault, name) => shared.set(fault, [...(shared.get(fault) ?? []), name]);
  const done = () => ({ file, wrong, note: [...note, ...[...shared].map(([fault, names]) => `${fault}: ${few([...new Set(names)])}`)], say, row });
  const bytes = new Uint8Array(fs.readFileSync(file));
  say.push(['file', `${n(Math.ceil(bytes.length / 1024))} KB`]);

  let json;
  try { json = header(bytes); } catch (e) { wrong.push(e.message); return done(); }

  // What the people who keep the format say.
  const seen = new Map();
  const report = await validator.validateBytes(bytes, { maxIssues: 0, format: 'glb', writeTimestamp: false }).catch((e) => ({ issues: { messages: [{ severity: 0, code: 'UNREADABLE', message: String(e) }] } }));
  for (const m of report.issues.messages) if (!SAID_BELOW.has(m.code) && (m.severity === 0 || !NORMAL_HERE.has(m.code))) seen.set(m.code, [...(seen.get(m.code) ?? []), m]);
  for (const [code, all] of seen) (all[0].severity === 0 ? wrong : note).push(`${all[0].message} (${code}${all.length > 1 ? `, ${n(all.length)} times` : ''}, first at ${all[0].pointer ?? 'the file'})`);

  // What Godot will do with it.
  const strange = (json.extensionsRequired ?? []).filter((x) => !GODOT_READS.has(x));
  if (strange.length) wrong.push(`needs ${few(strange)}, which Godot 4.8 cannot read. Export it again without compression`);
  const outside = [...(json.images ?? []), ...(json.buffers ?? [])].filter((x) => x.uri && !x.uri.startsWith('data:'));
  if (outside.length) wrong.push(`leans on files next to it: ${few(outside.map((x) => x.uri))}. Everything goes inside the .glb`);
  if (strange.length || outside.length || seen.has('UNREADABLE') || seen.has('ACCESSOR_INDEX_OOB')) return done(); // too broken to measure

  let doc;
  try { doc = await new NodeIO().setLogger({ debug() {}, info() {}, warn() {}, error() {} }).readBinary(bytes); } catch (e) { wrong.push(`cannot be opened: ${e.message}`); return done(); }
  const root = doc.getRoot(), scene = root.getDefaultScene() ?? root.listScenes()[0];
  if (!scene) { wrong.push('has no scene in it'); return done(); }

  // Shapes.
  const reach = { lo: [9e9, 9e9, 9e9], hi: [-9e9, -9e9, -9e9] }, parts = [], fine = new Map(), joints = new Set(root.listSkins().flatMap((s) => s.listJoints()));
  const places = [], scaled = [], nodes = [];
  let tris = 0;
  scene.traverse((node) => {
    nodes.push(node);
    const mesh = node.getMesh();
    if (!mesh) { if (!joints.has(node) && !node.listChildren().length) places.push(node.getName() || '(no name)'); return; }
    if (node.getWorldScale().some((s) => Math.abs(s - 1) > 0.001) && !node.getSkin()) scaled.push(node.getName());
    const matrix = node.getSkin() ? [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] : node.getWorldMatrix();
    let own = 0;
    for (const prim of mesh.listPrimitives()) {
      if (prim.getMode() !== 4) { also('has loose lines or points, which are not a surface', node.getName()); continue; }
      const m = prim.getMaterial(), pic = m?.getBaseColorTexture() ?? m?.getEmissiveTexture();
      const info = m?.getBaseColorTexture() ? m.getBaseColorTextureInfo() : m?.getEmissiveTextureInfo();
      if (!m) also('has no material', node.getName());
      if (pic && !prim.getAttribute(`TEXCOORD_${info.getTexCoord()}`)) wrong.push(`"${node.getName()}" wears the picture "${m.getName()}" but was never unwrapped, so it will show one flat colour`);
      const w = walk(prim, matrix, reach, pic?.getSize(), info?.getTexCoord() ?? 0);
      own += w.count;
      if (w.fine.length) fine.set(m, [...(fine.get(m) ?? []), ...w.fine]);
    }
    tris += own;
    parts.push([node.getName() || '(no name)', own]);
  });
  if (!tris && (want.tall || want.tris || !root.listAnimations().length)) wrong.push('has nothing to draw in it');
  else if (!tris) say.push(['size', 'nothing to draw, only movement']);
  else {
    const [w, tall, d] = reach.hi.map((x, i) => x - reach.lo[i]);
    row.tall = r(tall);
    say.push(['size', `${r(w)} wide, ${r(tall)} tall, ${r(d)} deep. Lowest point ${r(reach.lo[1], 3)}`]);
    say.push(['triangles', `${n(tris)} in ${parts.length} part${parts.length > 1 ? 's' : ''}: ${few(parts.sort((a, b) => b[1] - a[1]).map(([name, k]) => `${name} ${n(k)}`))}`]);
    if (Math.abs(reach.lo[1]) > 0.01) note.push(`its lowest point is ${r(Math.abs(reach.lo[1]), 3)} ${reach.lo[1] < 0 ? 'under' : 'above'} the floor. Right for something that hangs or is held, wrong for something that stands`);
    if (want.tall && Math.abs(tall / want.tall - 1) > 0.05) wrong.push(`is ${r(tall)} tall and should be ${r(want.tall)}, give or take 5%`);
    if (want.tris && tris > want.tris) wrong.push(`has ${n(tris)} triangles, more than the ${n(want.tris)} allowed`);
  }
  if (scaled.length) note.push(`scale was not applied on ${few(scaled)}`);

  // Materials and pictures. Godot only goes by the end of the name: see native/view/house_material.gd.
  const pictures = root.listTextures();
  for (const m of root.listMaterials()) {
    const name = m.getName(), tags = name.toLowerCase().split('_'), pic = m.getBaseColorTexture() ?? m.getEmissiveTexture();
    const px = fine.has(m) ? middle(fine.get(m)) : 0, size = pic?.getSize();
    say.push(['material', `${name || '(no name)'}${pic ? `: ${size ? size.join('x') : 'a picture'}${px ? `, ${px.toFixed(0)} pixels a unit` : ''}` : ', plain colour'}`]);
    const has = (x) => tags.includes(x), alpha = m.getAlphaMode(), info = m.getBaseColorTexture() ? m.getBaseColorTextureInfo() : m.getEmissiveTextureInfo();
    if (alpha !== 'OPAQUE' && !has('glass') && !has('cut')) also('see-through in Blender but solid in the game, for want of _glass or _cut in its name', name);
    if (m.getDoubleSided() && !has('two')) also('two-sided in Blender but one-sided in the game, for want of _two in its name', name);
    if (m.getEmissiveFactor().some((x) => x > 0) && !has('emit')) also('glows in Blender but not in the game, for want of _emit in its name', name);
    if (pic && !(info.getMagFilter() === NEAREST && NEAREST_SMALL.has(info.getMinFilter()))) also('asks for its picture to be smoothed (set the image to Closest)', name);
    if (px && !DENSITY.some((d) => Math.abs(px / d - 1) < 0.12)) also(`not painted at ${DENSITY.join(' or ')} pixels a unit`, `${name} at ${px.toFixed(0)}`);
    if (m.getNormalTexture() || m.getMetallicRoughnessTexture() || m.getOcclusionTexture()) also('carries bump, shine or shade pictures, which the house shader never looks at', name);
  }
  if (pictures.length) say.push(['pictures', pictures.map((t) => `${t.getSize()?.join('x') ?? '?'} ${t.getMimeType().split('/')[1]} ${n(Math.ceil((t.getImage()?.byteLength ?? 0) / 1024))} KB`).join(', ')]);

  // Skeletons and movement.
  for (const s of root.listSkins()) {
    const bones = s.listJoints();
    const more = root.listMeshes().some((m) => m.listPrimitives().some((p) => p.getAttribute('JOINTS_1')));
    say.push(['bones', `${bones.length}, ${more ? 'more than 4' : 'at most 4'} to a point`]);
    if (bones.some((b) => b.getName().startsWith('neutral_bone'))) wrong.push('some points follow no bone at all, and will stay behind when the figure moves (Blender ties them to "neutral_bone")');
  }
  if (joints.size && !nodes.some((x) => x.getName() === 'rig')) note.push('the skeleton is not called "rig"');
  for (const a of root.listAnimations()) {
    const g = gap(a);
    say.push(['animation', `${a.getName()}: ${r(g.length)} s, ${g.still ? 'nothing moves' : g.turn < 1 && g.move < 0.005 ? 'ends as it began' : `ends ${r(g.turn, 0)} degrees and ${r(g.move)} units from where it began`}`]);
    if (g.still) note.push(`nothing moves in "${a.getName()}"`);
  }
  if (places.length) say.push(['empties', few(places, 12)]);
  Object.assign(row, { tris, materials: root.listMaterials().length, pictures: pictures.map((t) => t.getSize()?.join('x')), bones: joints.size, moves: root.listAnimations().length });
  return done();
}

function find(p) {
  if (!fs.statSync(p).isDirectory()) return [p];
  return fs.readdirSync(p, { recursive: true }).filter((f) => f.toLowerCase().endsWith('.glb')).map((f) => path.join(p, f)).sort();
}

async function main(args) {
  const want = {}, paths = [];
  let brief = false;
  while (args.length) {
    const a = args.shift();
    if (a === '--brief') brief = true;
    else if (a === '--tall' || a === '--tris') { want[a.slice(2)] = Number(args.shift()); if (!(want[a.slice(2)] > 0)) return console.error(`${a} needs a number`), 1; }
    else if (a.startsWith('--')) return console.error(`I do not know ${a}`), 1;
    else paths.push(a);
  }
  const files = [];
  for (const p of paths) { try { files.push(...find(p)); } catch (e) { return console.error(`cannot read ${p}: ${e.code ?? e.message}`), 1; } }
  if (!files.length) return console.error(paths.length ? `WRONG  no .glb files in ${paths.join(', ')}` : 'say which .glb files or folders to check'), 1;
  let bad = 0, notes = 0;
  for (const f of files) {
    const c = await check(f, want).catch((e) => ({ file: f, wrong: [`the check itself failed: ${e.message}`], note: [], say: [], row: {} }));
    bad += c.wrong.length > 0;
    notes += c.note.length;
    const name = path.relative('.', f).replaceAll('\\', '/'), short = name.startsWith('..') ? f.replaceAll('\\', '/') : name;
    if (brief) {
      const w = c.row;
      console.log(`${c.wrong.length ? 'WRONG' : 'ok   '} ${short}${w.tris === undefined ? '' : `  ${w.tris ? `${n(w.tris)} tris, ${w.tall} tall, ${w.materials} materials, ${w.pictures.length ? w.pictures.join(' ') : 'no pictures'}` : 'nothing to draw'}${w.bones ? `, ${w.bones} bones` : ''}${w.moves ? `, ${w.moves} moves` : ''}`}${c.note.length ? `  (${c.note.length} notes)` : ''}`);
      for (const x of c.wrong) console.log(`      ${x}`);
      continue;
    }
    console.log(`\n${short}`);
    for (const [k, v] of c.say) console.log(`  ${k.padEnd(10)} ${v}`);
    for (const x of c.wrong) console.log(`  WRONG      ${x}`);
    for (const x of c.note) console.log(`  NOTE       ${x}`);
  }
  console.log(`\n${files.length} checked, ${bad} wrong, ${notes} notes`);
  return bad ? 1 : 0;
}

if (import.meta.main) {
  process.stdout.on('error', () => process.exit(1)); // the reader went away, as with "| head", so this was not a full check
  process.exitCode = await main(process.argv.slice(2));
}
