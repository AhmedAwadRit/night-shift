"""The shared Blender kit: clean start, house materials, export, and a review sheet.

    import house as H
    H.begin()
    o = H.mesh('body', verts, faces, mat=H.mat('counter_top', pix=p))
    H.review('art/products/review/sandwich.jpg', [o])     # look at it, every time
    H.export('native/assets/models/products/sandwich.glb', [o])
    H.keep('art/products/blend/sandwich.blend')           # the editable source

Run through tools/native/bl.py. Front faces -Y, Z is up, one unit is one floor tile."""
import json
import math
import os
import pathlib
import subprocess
import sys
import tempfile

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from pix import PALETTE, RAMP, Pix, rgb  # noqa: F401  (re-exported)

ROOT = pathlib.Path(__file__).resolve().parents[2]
PYTHON = r'C:\Users\ghost\miniconda3\python.exe'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def lin(c):
    return tuple((v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in rgb(c))


def begin():
    """An empty file with colours shown as they are."""
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras, bpy.data.armatures, bpy.data.actions):
        for x in list(c):
            c.remove(x)
    if 'cycles' not in bpy.context.preferences.addons:
        bpy.ops.preferences.addon_enable(module='cycles')
    s = bpy.context.scene
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    s.render.fps = 30
    return s


# ---------------------------------------------------------------- making things

def image(name, pix):
    """A Pix as a packed Blender image."""
    im = bpy.data.images.new(name, pix.w, pix.h, alpha=True)
    im.pixels.foreach_set((pix.a[::-1].astype(np.float32) / 255).ravel())
    im.update()
    im.pack()
    return im


def mat(name, pix=None, color='#b6e4c5', alpha=1.0, emit=1.0):
    """A house material. The end of the name says what it needs: _glass _emit _cut _two _wet."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    tags = name.lower().split('_')
    b.inputs['Roughness'].default_value = 0.12 if 'glass' in tags else 0.25 if 'wet' in tags else 0.9
    b.inputs['Specular IOR Level'].default_value = 0.25
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Alpha'].default_value = alpha
    if pix is not None:
        t = n.new('ShaderNodeTexImage')
        t.image = pix if isinstance(pix, bpy.types.Image) else image(name, pix)
        t.interpolation = 'Closest'
        l.new(t.outputs['Color'], b.inputs['Base Color'])
        if 'cut' in tags or 'glass' in tags:
            l.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if 'emit' in tags:
        b.inputs['Emission Strength'].default_value = emit
        if pix is not None:
            l.new(t.outputs['Color'], b.inputs['Emission Color'])
        else:
            b.inputs['Emission Color'].default_value = (*lin(color), 1)
    m.use_backface_culling = 'two' not in tags
    return m


def link(o, parent=None):
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def mesh(name, verts, faces, uvs=None, mat=None, parent=None, smooth=False):
    """uvs: one (u, v) per corner, in face order."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    if uvs is not None:
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uvs, np.float32).ravel())
    if mat:
        me.materials.append(mat)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    me.validate()
    return link(bpy.data.objects.new(name, me), parent)


def box(name, w, d, h, at=(0, 0, 0), bevel=0.0, seg=1, top=(1, 1), mat=None, parent=None):
    """Stands on `at` (middle of its base). top: how much narrower the top is, across and deep."""
    x, y, a, b = w / 2, d / 2, w / 2 * top[0], d / 2 * top[1]
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]
    v = [(p[0] + at[0], p[1] + at[1], p[2] + at[2]) for p in v]
    o = mesh(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat=mat, parent=parent)
    return bevelled(o, bevel, seg) if bevel else o


def lathe(name, profile, seg=12, at=(0, 0, 0), mat=None, parent=None, smooth=40, turn=0.0, squash=1.0):
    """Turn (radius, height) pairs, bottom to top, about the vertical. Radius 0 closes an end."""
    v, f, rings = [], [], []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([len(v)])
            v.append((at[0], at[1], at[2] + z))
        else:
            rings.append(list(range(len(v), len(v) + seg)))
            v += [(at[0] + r * math.sin(turn + math.tau * i / seg), at[1] - r * math.cos(turn + math.tau * i / seg) * squash, at[2] + z) for i in range(seg)]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            q = list(dict.fromkeys(q))
            if len(q) > 2:
                f.append(q)
    if len(rings[0]) > 1:
        f.append(rings[0][::-1])
    if len(rings[-1]) > 1:
        f.append(rings[-1])
    return smoothed(mesh(name, v, f, mat=mat, parent=parent), smooth)


def prism(name, outline, depth, at=(0, 0, 0), face='front', bevel=0.0, seg=1, mat=None, parent=None):
    """Push a flat outline (counter-clockwise as you look at it) through a thickness.
    face: 'front' (x across, z up, front at y = -depth/2), 'top' (x, y seen from above), 'side' (y back, z up, seen from the right)."""
    n, h = len(outline), depth / 2
    put = {'front': lambda a, b, t: (a, -t, b), 'top': lambda a, b, t: (a, b, t), 'side': lambda a, b, t: (t, a, b)}[face]
    v = [put(a, b, t) for t in (h, -h) for a, b in outline]
    v = [(p[0] + at[0], p[1] + at[1], p[2] + at[2]) for p in v]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = mesh(name, v, f, mat=mat, parent=parent)
    return bevelled(o, bevel, seg) if bevel else o


def tube(name, pts, r, seg=6, caps=True, mat=None, parent=None, smooth=50, flat=1.0):
    """A pipe, cable, strap or limb along points. r: one radius, or one per point."""
    P = [Vector(p) for p in pts]
    R = r if hasattr(r, '__len__') else [r] * len(P)
    v, f, side = [], [], None
    for i, p in enumerate(P):
        d = ((P[i + 1] - p).normalized() if i + 1 < len(P) else Vector()) + ((p - P[i - 1]).normalized() if i else Vector())
        d.normalize()
        side = d.orthogonal().normalized() if side is None else (side - d * side.dot(d)).normalized()
        up = d.cross(side)
        v += [p + (side * math.cos(math.tau * k / seg) + up * math.sin(math.tau * k / seg) * flat) * R[i] for k in range(seg)]
        if i:
            a, b = (i - 1) * seg, i * seg
            f += [(a + k, a + (k + 1) % seg, b + (k + 1) % seg, b + k) for k in range(seg)]
    if caps:
        f += [tuple(range(seg))[::-1], tuple(range(len(v) - seg, len(v)))]
    return smoothed(mesh(name, v, f, mat=mat, parent=parent), smooth)


def surface(name, fn, nu, nv, loop=False, thick=0.0, mat=None, parent=None, smooth=50):
    """A sheet from fn(u, v) -> (x, y, z), u and v 0..1. loop joins u round (a skirt, a sleeve).
    thick gives it a real thickness, inwards."""
    v = [fn(i / (nu if loop else nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)]
    f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu if loop else nu - 1)]
    o = mesh(name, v, f, mat=mat, parent=parent)
    if thick:
        m = o.modifiers.new('thick', 'SOLIDIFY')
        m.thickness, m.offset, m.use_even_offset = thick, -1, True
        bake_down(o)
    return smoothed(o, smooth)


def smoothed(o, angle=40):
    """Soft shading, hard where faces turn by more than `angle` degrees."""
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    o.data.set_sharp_from_angle(angle=math.radians(angle))
    o.data.update()
    return o


def bevelled(o, width, seg=1, angle=30):
    m = o.modifiers.new('bevel', 'BEVEL')
    m.width, m.segments, m.limit_method, m.angle_limit = width, seg, 'ANGLE', math.radians(angle)
    m.use_clamp_overlap = True
    return bake_down(o)


def cut(o, tool, keep=False):
    """Take one solid out of another."""
    m = o.modifiers.new('cut', 'BOOLEAN')
    m.object, m.operation, m.solver = tool, 'DIFFERENCE', 'EXACT'
    bake_down(o)
    if not keep:
        bpy.data.objects.remove(tool)
    return o


def mirrored(o, axis=0, name=None, about=0.0):
    """A copy on the other side."""
    c = o.copy()
    c.data = o.data.copy()
    link(c, o.parent)
    c.name = name or o.name + '_b'
    for v in c.data.vertices:
        v.co[axis] = 2 * about - v.co[axis]
    c.data.flip_normals()
    return c


def empty(name, at=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.05
    o.location = at
    return link(o, parent)


def only(objs, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]


def bake_down(o):
    """Apply every modifier, keeping the object."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    o.data = me
    return o


def join(objs, name=None):
    only(objs)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    if name:
        o.name = o.data.name = name
    return o


def tree(objs):
    out = []
    for o in objs:
        out += [o] + [c for c in o.children_recursive if c not in out]
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- checking and saving

def _volumes(bm):
    """Signed volume of every closed piece. Negative means its faces point inwards."""
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        part, todo, closed = [], [f], True
        seen.add(f)
        while todo:
            g = todo.pop()
            part.append(g)
            for e in g.edges:
                closed &= len(e.link_faces) == 2
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        todo.append(h)
        if closed:
            v = 0.0
            for g in part:
                c = [x.co for x in g.verts]
                v += sum(c[0].dot(c[i].cross(c[i + 1])) for i in range(1, len(c) - 1)) / 6
            out.append(v if abs(v) > 1e-9 else 0.0)
    return out


def stats(objs):
    """Triangles, materials, textures, and the faults that show up later in Godot."""
    dg = bpy.context.evaluated_depsgraph_get()
    r = dict(tris=0, meshes=0, materials=set(), textures={}, no_uv=[], open_edges=0, zero_faces=0, loose=0, inside_out=[], bones=0)
    lo, hi = Vector((9e9,) * 3), Vector((-9e9,) * 3)
    for o in tree(objs):
        if o.type == 'ARMATURE':
            r['bones'] = len(o.data.bones)
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        r['meshes'] += 1
        r['tris'] += len(me.loop_triangles)
        bm = bmesh.new()
        bm.from_mesh(me)
        r['open_edges'] += sum(len(e.link_faces) == 1 for e in bm.edges)
        r['loose'] += sum(not v.link_faces for v in bm.verts)
        r['zero_faces'] += sum(f.calc_area() < 1e-9 for f in bm.faces)
        if any(v < 0 for v in _volumes(bm)):
            r['inside_out'].append(o.name)
        bm.free()
        for v in me.vertices:
            w = o.matrix_world @ v.co
            lo, hi = Vector(map(min, lo, w)), Vector(map(max, hi, w))
        for m in me.materials:
            if m:
                r['materials'].add(m.name)
                for n in m.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image:
                        r['textures'][n.image.name] = tuple(n.image.size)
                        if not me.uv_layers:
                            r['no_uv'].append(o.name)
        o.evaluated_get(dg).to_mesh_clear()
    r['materials'] = sorted(r['materials'])
    r['size (w, h, d)'] = tuple(round(v, 3) for v in (hi.x - lo.x, hi.z - lo.z, hi.y - lo.y)) if r['meshes'] else None
    r['base'] = round(lo.z, 3)
    return r


def export(path, objs, anims=False):
    """Write a .glb the way Godot wants it. Children come along."""
    p = ROOT / path if not os.path.isabs(path) else pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    only(tree(objs))
    bpy.ops.export_scene.gltf(
        filepath=str(p), export_format='GLB', use_selection=True, export_yup=True, export_apply=not anims,
        export_animations=anims, export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=True,
        export_skins=True, export_def_bones=False, export_morph=True, export_image_format='AUTO', export_tangents=False,
        export_extras=True, export_cameras=False, export_lights=False)
    s = stats(objs)
    print('EXPORT', path, f'{p.stat().st_size >> 10} KB', json.dumps(s, default=str))
    return s


def keep(path):
    p = ROOT / path if not os.path.isabs(path) else pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(p), compress=True)


# ---------------------------------------------------------------- looking

def _light(name, kind, at, to, energy, color, size=2.0):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, lin(color)
    if kind == 'AREA':
        d.size = size
    o = link(bpy.data.objects.new(name, d))
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return o


def review(out, objs, views='front three left back right top game', extra='clay wire', close=None, pose=None, size=420, k=None):
    """One labelled sheet: textured from every side, clay, wireframe, close up, and `game`:
    the real camera at the real 64 pixels a unit, enlarged k times without smoothing.
    close: {'face': ((x, y, z), height)} adds close-ups. pose: a function called before rendering.
    Clay views leave out faces seen from behind, as Godot does, so holes show."""
    s = bpy.context.scene
    if pose:
        pose()
    st = stats(objs)
    w, h, d = st['size (w, h, d)']
    k = k or max(3, min(10, int(size / 64 / max(w, h, d))))
    mid, reach = Vector((0, 0, st['base'] + h / 2)), max(h, w, d) * 1.18
    boxes = [o for o in tree(objs) if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in boxes for c in o.bound_box]
    mid.x, mid.y = sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts)
    hidden = [o for o in s.objects if o.type == 'MESH' and o not in boxes and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    s.render.film_transparent = False
    s.render.threads_mode, s.render.threads = 'FIXED', 6
    s.world = s.world or bpy.data.worlds.new('w')
    s.world.use_nodes = True
    s.world.color = lin('#17393a')
    bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (*lin('#1f4b49'), 1)
    bg.inputs[1].default_value = 0.55
    z = reach * 1.6
    kit = [_light('_key', 'AREA', mid + Vector((-z * .7, -z * .8, z)), mid, 42 * reach * reach, '#d6f3de', reach),
           _light('_fill', 'AREA', mid + Vector((z, -z * .5, z * .35)), mid, 12 * reach * reach, '#7590a8', reach),
           _light('_rim', 'AREA', mid + Vector((z * .3, z, z * .6)), mid, 26 * reach * reach, '#ffb84a', reach)]
    fm = mat('_floor', color='#17393a')
    fm.diffuse_color = (*lin('#17393a'), 1)
    fl = mesh('_floor', [(-40, -40, st['base'] - .001), (40, -40, st['base'] - .001), (40, 40, st['base'] - .001), (-40, 40, st['base'] - .001)], [(0, 1, 2, 3)], mat=fm)
    cd = bpy.data.cameras.new('_cam')
    cam = link(bpy.data.objects.new('_cam', cd))
    kit += [fl, cam]
    s.camera = cam
    dirs = {'front': (0, -1, .12), 'back': (0, 1, .12), 'left': (-1, 0, .12), 'right': (1, 0, .12), 'three': (.62, -.8, .42), 'rear': (-.62, .8, .42), 'top': (0, -.35, 1), 'under': (.3, -.8, -.5)}
    tmp, shots = tempfile.mkdtemp(), []

    def shot(label, direction, at, span, px, how='CYCLES', crisp=False):
        v = Vector(direction).normalized()
        cd.type, cd.ortho_scale = 'ORTHO', span
        cam.location = at + v * 30
        cam.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        fl.hide_render = v.z < 0
        s.render.resolution_x = s.render.resolution_y = px
        s.render.engine = 'CYCLES' if how == 'CYCLES' else 'BLENDER_WORKBENCH'
        if how == 'CYCLES':
            c = s.cycles
            # Drawn at half size and doubled: quick, and nearer to how it will look in play.
            c.device, c.samples, c.use_adaptive_sampling, c.use_denoising = 'CPU', 40, False, False
            c.max_bounces, c.transparent_max_bounces = 3, 8
            c.pixel_filter_type, c.filter_width = 'BOX', 0.01
            if not crisp:
                s.render.resolution_x = s.render.resolution_y = px // 2
        else:
            q = s.display.shading
            q.light, q.show_cavity, q.cavity_type, q.show_shadows = 'STUDIO', True, 'BOTH', False
            q.color_type, q.single_color = ('SINGLE', lin('#b5b1a2')) if how == 'CLAY' else ('MATERIAL', q.single_color)
            q.show_backface_culling, q.background_type = True, 'WORLD'
            s.display.render_aa = '8'
        f = f'{tmp}/{len(shots)}.png'
        s.render.filepath = f
        bpy.ops.render.render(write_still=True)
        shots.append((label, f))

    def fit(direction):
        v = Vector(direction).normalized()
        q = v.to_track_quat('Z', 'Y')
        r, u = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        a, b = [p.dot(r) for p in pts], [p.dot(u) for p in pts]
        return r * (min(a) + max(a)) / 2 + u * (min(b) + max(b)) / 2 + v * mid.dot(v), max(max(a) - min(a), max(b) - min(b)) * 1.1

    names = views.split()
    for v in names:
        if v != 'game':
            shot(v, dirs[v], *fit(dirs[v]), size)
    for name, (at, span) in (close or {}).items():
        shot(name, (.25, -1, .12) if 'face' in name else dirs['three'], Vector(at), span, size)
    if 'game' in names:
        y, p = math.radians(28), math.radians(35)
        for name, turn in (('game', 0), ('game, turned', 2.2)):
            a = y + turn
            v = (math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))
            at, span = fit(v)
            px = max(24, math.ceil(span * 64))
            shot(f'{name} x{k}', v, at, px / 64, px, crisp=True)
    if 'clay' in extra:
        for v in ('front', 'three', 'rear'):
            shot(f'clay {v}', dirs[v], *fit(dirs[v]), size, 'CLAY')
    if 'wire' in extra:
        wires, olds = [], []
        gold, dark = bpy.data.materials.new('_gold'), bpy.data.materials.new('_dark')
        gold.diffuse_color, dark.diffuse_color = (*lin('#ffb84a'), 1), (*lin('#35495f'), 1)
        for o in boxes:
            olds.append((o, list(o.data.materials)))
            c = o.copy()
            c.data = o.data.copy()
            c.data.materials.clear()
            c.data.materials.append(gold)
            link(c)
            for i in range(len(o.data.materials)):
                o.data.materials[i] = dark
            mo = c.modifiers.new('w', 'WIREFRAME')
            mo.thickness, mo.use_replace = reach * 0.002, True
            wires.append(c)
        for v in ('front', 'three'):
            shot(f'wire {v}', dirs[v], *fit(dirs[v]), size, 'WIRE')
        for c in wires:
            bpy.data.objects.remove(c)
        for o, ms in olds:
            for i, m in enumerate(ms):
                o.data.materials[i] = m
    for o in kit:
        bpy.data.objects.remove(o)
    for o in hidden:
        o.hide_render = False
    p = ROOT / out if not os.path.isabs(out) else pathlib.Path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    faults = {n: st[n] for n in ('no_uv', 'open_edges', 'zero_faces', 'loose', 'inside_out') if st[n]}
    note = f"{pathlib.Path(out).stem}: {st['tris']} triangles, {len(st['materials'])} materials, {st['size (w, h, d)']}, base {st['base']}, textures {list(st['textures'].values())}, {faults or 'no faults'}"
    env = {k2: v for k2, v in os.environ.items() if not k2.startswith('PYTHON')}
    subprocess.run([PYTHON, str(ROOT / 'art/lib/sheet.py'), str(p), note, str(size), str(k), *[x for t in shots for x in t]], check=True, env=env)
    print('REVIEW', out, json.dumps(st, default=str))
