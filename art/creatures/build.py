"""Takes a creature into Blender and out again as a .glb.

    python tools/native/bl.py art/creatures/build.py moth            build and export
    python tools/native/bl.py art/creatures/build.py moth review     and draw the review sheets
    python tools/native/bl.py art/creatures/build.py moth review walk 6   ... in a pose of an action

Makes native/assets/models/creatures/<name>.glb and art/creatures/blend/<name>.blend."""
import importlib
import json
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import house as H

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import motion  # noqa: E402

OUT = 'native/assets/models/creatures'


def picture(name, a):
    """An array (rows from the top, 0..1, as painted) as a packed image."""
    h, w = a.shape[:2]
    if a.shape[2] == 3:
        a = np.dstack([a, np.ones((h, w))])
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set((np.round(np.clip(a[::-1], 0, 1) * 255) / 255).astype(np.float32).ravel())
    im.update()
    im.pack()
    return im


def material(name, color, glow):
    """A house material with a light of its own beside its colour."""
    m = H.mat(name, color)
    if glow is not None:
        n, l = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
        t = n.new('ShaderNodeTexImage')
        t.image, t.interpolation = glow, 'Closest'
        l.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 1.0
    return m


def bones(rig):
    """The armature. Every bone keeps its own length; its Z looks as far forward as it can."""
    arm = bpy.data.armatures.new('rig')
    o = H.link(bpy.data.objects.new('rig', arm))
    H.only([o])
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for n, p, h, t in zip(rig.names, rig.parent, rig.head, rig.tail):
        b = eb[n] = arm.edit_bones.new(n)
        b.head, b.tail = h, t
        d = Vector(t - h).normalized()
        b.align_roll(Vector((0, -1, 0)) if abs(d.y) < .9 else Vector((0, 0, 1)))
        if p >= 0:
            b.parent = eb[rig.names[p]]
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in o.pose.bones:
        b.rotation_mode = 'QUATERNION'
    arm.display_type = 'STICK'
    o.show_in_front = True
    return o


def body(name, piece, fl, m, mats, rig):
    """One object of the creature: its faces, its corner of the sheet, how it shades, what moves it."""
    mine = [i for i, p in enumerate(fl.piece) if p == piece]
    used = sorted({v for i in mine for v in fl.f[i]})
    new = {v: k for k, v in enumerate(used)}
    me = bpy.data.meshes.new(piece or name)
    me.from_pydata([tuple(m['v'][v]) for v in used], [], [tuple(new[v] for v in fl.f[i]) for i in mine])
    W, Hh = fl.size
    uv = np.concatenate([(np.array(fl.fuv[i]) + fl.patches[fl.fp[i]]['at']) / (W, Hh) for i in mine])
    uv[:, 1] = 1 - uv[:, 1]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
    slots = sorted({fl.fm[i] for i in mine})
    for x in slots:
        me.materials.append(mats[x])
    me.polygons.foreach_set('material_index', np.array([slots.index(fl.fm[i]) for i in mine], np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.normals_split_custom_set_from_vertices([tuple(m['n'][v]) for v in used])
    me.update()
    o = H.link(bpy.data.objects.new(piece or name, me))
    g = {}
    for k, v in enumerate(used):
        top = sorted(fl.w[v].items(), key=lambda t: -t[1])[:4]
        s = sum(x for _, x in top)
        for b, x in top:
            g.setdefault(b, None)
            g[b] = g[b] or o.vertex_groups.new(name=b)
            g[b].add([k], x / s, 'REPLACE')
    o.modifiers.new('rig', 'ARMATURE').object = rig
    o.parent = rig
    return o


def action(rig_ob, rig, name, a):
    """One action: every frame of every bone that moves. A loop gets its first frame again at the end."""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    slot = act.slots.new(id_type='OBJECT', name='rig')
    bag = act.layers.new('Layer').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
    n = a.frames + (1 if a.loop else 0)
    t = np.arange(n, dtype=np.float32)

    def curves(path, values, group):
        for k in range(values.shape[1]):
            fc = bag.fcurves.new(path, index=k)
            fc.keyframe_points.add(n)
            fc.keyframe_points.foreach_set('co', np.stack([t, values[:, k]], 1).astype(np.float32).ravel())
            fc.keyframe_points.foreach_set('interpolation', np.full(n, 1, np.int32))
            fc.update()

    for b in rig.names:
        r = rig_ob.data.bones[b].matrix_local.to_quaternion()
        r = np.array([r.w, r.x, r.y, r.z])
        inv = r * (1, -1, -1, -1)
        if b in a.pose:
            q = motion.mul(inv, a.pose[b], r)
            q = q * np.sign(q[:1, :1] + 1e-12)
            for i in range(1, len(q)):
                if q[i] @ q[i - 1] < 0:
                    q[i] *= -1
            if a.loop:
                q = np.vstack([q, q[:1]])
            curves(f'pose.bones["{b}"].rotation_quaternion', q, b)
        if b in a.shift and np.abs(a.shift[b]).max() > 1e-6:
            s = np.einsum('ba,fb->fa', motion.matrix(r), a.shift[b])
            if a.loop:
                s = np.vstack([s, s[:1]])
            curves(f'pose.bones["{b}"].location', s, b)
        if b in a.sizes:
            s = rig.own_size(b, a.sizes[b])
            if a.loop:
                s = np.vstack([s, s[:1]])
            curves(f'pose.bones["{b}"].scale', s, b)
    act.use_frame_range, act.frame_start, act.frame_end = True, 0, n - 1
    act.use_cyclic = a.loop
    for k, at in a.marks.items():
        for s in at if isinstance(at, list) else [at]:
            act.pose_markers.new(k).frame = round(s * 30)
    return act, slot


def main(name, *how):
    c = importlib.import_module({"signal": "mast"}.get(name, name))      # signal is one of Python's own
    H.begin()
    fl = c.build()
    fl.pack()
    coat = c.paint(fl)
    color, glow = coat.done()
    m = coat.m
    im, lit = picture(name, color), picture(f'{name}_light', glow)
    mats = [material(f'{name}_{n}', im, lit) for n in c.MATERIALS]
    # Others of its kind: the same sheets painted differently, for the game to put in their place.
    from coat import png
    for k in getattr(c, 'LOOKS', ()):
        if k > 1:
            other = c.paint(fl, look=k).done()
            for what, a in (('', other[0]), ('_light', other[1])):
                png(f'{H.ROOT}/{OUT}/{name}_{k}{what}.png', a)
    rig = bones(c.RIG)
    parts = [body(name, p, fl, m, mats, rig) for p in dict.fromkeys(fl.piece)]
    marks, first = {}, None
    rig.animation_data_create()
    for n, f in c.ACTIONS.items():
        a = f()
        act, slot = action(rig, c.RIG, n, a)
        marks[n] = dict(seconds=round((a.frames - (0 if a.loop else 1)) / 30, 3), loop=a.loop, marks=a.marks, **a.notes)
        first = first or (act, slot)
        print(f'  {n}: {a.frames} frames' + (f', loop, seam {a.seam():.2f}' if a.loop else ''))
    rig['actions'] = json.dumps(marks)
    for k, v in getattr(c, 'NOTES', {}).items():
        rig[k] = v
    rig.animation_data.action, rig.animation_data.action_slot = first
    rig.data.pose_position = 'POSE'
    H.export(f'{OUT}/{name}.glb', [rig], anims=True)
    H.keep(f'art/creatures/blend/{name}.blend')
    if 'review' in how:
        rest = list(how[how.index('review') + 1:])
        if rest:
            act = bpy.data.actions[rest[0]]
            rig.animation_data.action, rig.animation_data.action_slot = act, act.slots[0]
            bpy.context.scene.frame_set(int(rest[1]) if len(rest) > 1 else 0)
        else:
            rig.data.pose_position = 'REST'
        H.review(f'art/creatures/review/{name}{"-" + rest[0] if rest else ""}.jpg', parts, views='front three left back right rear top under game', extra='clay wire', close=getattr(c, 'REVIEW', None))


main(*H.args)
