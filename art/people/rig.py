"""The shared skeleton in Blender: building it, putting things on it, posing it.

    import rig as R
    r = R.make_rig()                       # armature object 'rig', identical for everybody
    R.bind(obj, weights, r)                # weights: (points, bones) in flesh.BONES order
    R.pose(r, 'sit')                       # one of the test poses below, or {'bone': (x, y, z)}

One rule covers every joint: turning a bone about its own X, positively, bends the joint
the way that joint bends. Left and right take the same X; Y and Z change sign."""
import math

import bpy
import numpy as np
from mathutils import Euler, Quaternion, Vector

import flesh
import house as H

FRONT, BACK, UP = (0, -1, 0), (0, 1, 0), (0, 0, 1)


def _bend_towards():
    """For each bone, the way its far end goes when the joint bends."""
    side, palm, along = flesh.HAND_AXES.T
    z = {n: FRONT for n in flesh.BONES}
    z['Root'] = UP
    for n in flesh.BONES:
        if not n.endswith('_l'):
            continue
        b = n[:-2]
        z[n] = {'clavicle': UP, 'calf': BACK, 'foot': UP, 'ball': UP, 'hand': tuple(palm)}.get(b, FRONT)
        if b[:5] in ('index', 'middl', 'ring_', 'pinky'):
            z[n] = tuple(palm)
        if b.startswith('thumb'):
            z[n] = tuple(palm * .75 - side * .66)
        r = b + '_r'
        z[r] = (-z[n][0], z[n][1], z[n][2])
    return z


# Extra bones that carry nothing: where held things and hats go.
GRIP = flesh.on_hand(.004, .024, .066)


def extras():
    side, palm, along = flesh.HAND_AXES.T
    m = lambda v: np.array([-v[0], v[1], v[2]])
    return {'grip_l': ('hand_l', GRIP, GRIP + side * .06, along), 'grip_r': ('hand_r', m(GRIP), m(GRIP + side * .06), m(along)),
            'crown': ('head', np.array([0, -.012, flesh.CROWN]), np.array([0, -.012, flesh.CROWN + .06]), np.array(FRONT, float))}


def make_rig(name='rig'):
    a = bpy.data.armatures.new(name)
    o = H.link(bpy.data.objects.new(name, a))
    H.only([o])
    bpy.ops.object.mode_set(mode='EDIT')
    z, eb = _bend_towards(), {}
    for n in flesh.BONES:
        b = eb[n] = a.edit_bones.new(n)
        b.head, b.tail = flesh.JOINTS[n]
        if n in flesh.PARENT:
            b.parent = eb[flesh.PARENT[n]]
        b.align_roll(Vector(z[n]))
    for n, (parent, h, t, up) in extras().items():
        b = a.edit_bones.new(n)
        b.head, b.tail, b.parent, b.use_deform = h, t, eb[parent], False
        b.align_roll(Vector(up))
    bpy.ops.object.mode_set(mode='OBJECT')
    a.display_type = 'OCTAHEDRAL'
    o.show_in_front = True
    for b in o.pose.bones:
        b.rotation_mode = 'XYZ'
    return o


def bind(o, w, rig, limit=4, names=None):
    """Weights table onto an object, strongest four kept, and the armature modifier."""
    names = names or flesh.BONES
    w = np.asarray(w, float).copy()
    if w.shape[1] > limit:
        low = np.sort(w, axis=1)[:, -limit][:, None]
        w[w < low] = 0
    w[w < .015] = 0
    w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
    o.vertex_groups.clear()
    for j in np.nonzero(w.sum(0))[0]:
        g = o.vertex_groups.new(name=names[j])
        for i in np.nonzero(w[:, j])[0]:
            g.add([int(i)], float(w[i, j]), 'REPLACE')
    for m in [m for m in o.modifiers if m.type == 'ARMATURE']:
        o.modifiers.remove(m)
    o.modifiers.new('rig', 'ARMATURE').object = rig
    o.parent = rig
    return o


def both(**k):
    out = {}
    for n, (x, y, z) in k.items():
        out[n + '_l'], out[n + '_r'] = (x, y, z), (x, -y, -z)
    return out


def _hands(curl=0.0, thumb=0.0):
    out = {}
    for s in 'lr':
        for f in ('index', 'middle', 'ring', 'pinky'):
            for i, k in ((1, .85), (2, 1.0), (3, .7)):
                out[f'{f}_0{i}_{s}'] = (curl * k, 0, 0)
        for i, k in ((1, .5), (2, .6), (3, .7)):
            out[f'thumb_0{i}_{s}'] = (thumb * k, 0, 0)
    return out


# Degrees about each bone's own axes. 'at' moves the pelvis (metres: right, back, up).
POSES = {
    'rest': {},
    'stand': {**both(upperarm=(4, 0, -31), lowerarm=(14, 0, 0), hand=(4, 0, 0)), **_hands(12, 8), 'spine_02': (2, 0, 0), 'head': (3, 0, 0)},
    'arms_up': {**both(clavicle=(24, 0, 0), upperarm=(10, 0, 108), lowerarm=(10, 0, 0)), **_hands(5)},
    'reach': {**both(clavicle=(10, 0, 0), upperarm=(92, 0, -34), lowerarm=(12, 0, 0)), **_hands(15), 'spine_02': (8, 0, 0)},
    'bend': {'pelvis': (34, 0, 0), 'spine_01': (18, 0, 0), 'spine_02': (18, 0, 0), 'spine_03': (14, 0, 0), 'neck_01': (-14, 0, 0), 'head': (-12, 0, 0),
             **both(upperarm=(78, 0, -30), lowerarm=(18, 0, 0), thigh=(48, 0, 0), calf=(28, 0, 0), foot=(14, 0, 0)), **_hands(20), 'at': (0, .10, -.05)},
    'sit': {**both(thigh=(88, 0, 5), calf=(86, 0, 0), upperarm=(22, 0, -30), lowerarm=(58, 0, 0)), **_hands(18), 'spine_01': (4, 0, 0), 'at': (0, .10, -.335)},
    'step': {'thigh_l': (32, 0, 0), 'calf_l': (14, 0, 0), 'thigh_r': (-22, 0, 0), 'calf_r': (34, 0, 0), 'foot_r': (-14, 0, 0), 'ball_r': (24, 0, 0),
             'upperarm_l': (-24, 0, -31), 'lowerarm_l': (18, 0, 0), 'upperarm_r': (28, 0, 31), 'lowerarm_r': (26, 0, 0), 'spine_02': (4, 6, 0), **_hands(14), 'at': (0, 0, -.022)},
    'crouch': {**both(thigh=(112, 0, 10), calf=(128, 0, 0), foot=(22, 0, 0), upperarm=(60, 0, -26), lowerarm=(40, 0, 0)), 'pelvis': (24, 0, 0), 'spine_02': (18, 0, 0), 'at': (0, .10, -.42), **_hands(20)},
    'look_down': {'neck_01': (24, 0, 0), 'head': (26, 0, 0), **both(upperarm=(4, 0, -31), lowerarm=(14, 0, 0))},
    'look_side': {'neck_01': (0, 28, 0), 'head': (4, 38, 6), **both(upperarm=(4, 0, -31), lowerarm=(14, 0, 0))},
}


def pose(rig, what='rest'):
    p = POSES[what] if isinstance(what, str) else what
    for b in rig.pose.bones:
        b.rotation_mode = 'XYZ'
        b.rotation_euler = Euler([math.radians(v) for v in p.get(b.name, (0, 0, 0))], 'XYZ')
        b.location = (0, 0, 0)
    if 'at' in p:
        b = rig.pose.bones['pelvis']
        b.location = b.bone.matrix_local.to_3x3().inverted() @ Vector(p['at'])
    bpy.context.view_layer.update()


def reach(rig, side, target, aim, along, elbow=(0, .6, -1), curl=62, thumb=40):
    """Put a hand round something: the grip to `target`, its Y along `aim`, fingers pointing `along`."""
    P = rig.pose.bones
    s = side
    M = rig.matrix_world
    up, lo, ha, gr = (P[f'{n}_{s}'] for n in ('upperarm', 'lowerarm', 'hand', 'grip'))
    y = Vector(aim).normalized()
    z = Vector(along)
    z = (z - y * z.dot(y)).normalized()
    x = y.cross(z)
    from mathutils import Matrix
    G = Matrix((x, y, z)).transposed()
    # the hand's turn follows from the grip's
    rel = ha.bone.matrix_local.to_3x3().inverted() @ gr.bone.matrix_local.to_3x3()
    HR = G @ rel.inverted()
    off = ha.bone.matrix_local.inverted() @ gr.bone.head_local
    wrist = Vector(target) - HR @ off
    a = up.head.copy()
    l1, l2 = up.bone.length, lo.bone.length
    d = wrist - a
    L = min(d.length, (l1 + l2) * .999)
    d.normalize()
    k = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    e = Vector(elbow)
    e = (e - d * e.dot(d)).normalized()
    el = a + d * k + e * math.sqrt(max(l1 * l1 - k * k, 0))

    def turn(pb, to, bend):
        yy = (to - pb.head).normalized()
        zz = (bend - yy * bend.dot(yy)).normalized()
        R3 = Matrix((yy.cross(zz), yy, zz)).transposed().to_4x4()
        R3.translation = pb.head
        pb.matrix = R3
        bpy.context.view_layer.update()
    w = a + d * L
    turn(up, el, (w - el))
    turn(lo, w, (w - el) - (el - a))
    R4 = HR.to_4x4()
    R4.translation = ha.head
    ha.matrix = R4
    bpy.context.view_layer.update()
    for f in ('index', 'middle', 'ring', 'pinky'):
        for i, k2 in ((1, .9), (2, 1.15), (3, .8)):
            P[f'{f}_0{i}_{s}'].rotation_euler = (math.radians(curl * k2), 0, 0)
    for i, k2 in ((1, .5), (2, .8), (3, .8)):
        P[f'thumb_0{i}_{s}'].rotation_euler = (math.radians(thumb * k2), 0, 0)
    bpy.context.view_layer.update()


def grip_pole(rig):
    """Both hands on a mop. Returns the pole's two ends."""
    pose(rig, {'spine_01': (6, 0, 0), 'spine_02': (8, 0, 0), 'spine_03': (6, 0, 0), 'head': (12, 0, 0), 'thigh_l': (16, 0, 0), 'calf_l': (16, 0, 0), 'thigh_r': (-6, 0, 0), 'calf_r': (10, 0, 0), 'at': (0, 0, -.02)})
    a, b = Vector((.05, -.62, .02)), Vector((-.10, -.14, 1.28))
    d = (b - a).normalized()
    reach(rig, 'r', a + d * 1.18, -d, (.9, -.35, 0), elbow=(-.8, .5, -.7))
    reach(rig, 'l', a + d * .82, d, (-.9, -.35, 0), elbow=(.8, .5, -.7))
    return a, b


def sheet(out, rig, objs, poses, view='three', px=360, cols=6, clay=True, centre=(0, 0, .8), span=1.95, note=''):
    """Clay pictures of many poses. poses: (name, None) for a named one or (name, function(rig))."""
    import os
    import subprocess
    import tempfile
    s = bpy.context.scene
    keep = set(H.tree(objs))
    hid = [o for o in s.objects if o.type == 'MESH' and o not in keep and not o.hide_render]
    for o in hid:
        o.hide_render = True
    cd = bpy.data.cameras.new('_c')
    cam = H.link(bpy.data.objects.new('_c', cd))
    s.camera, cd.type, cd.ortho_scale = cam, 'ORTHO', span
    s.render.engine = 'BLENDER_WORKBENCH'
    q = s.display.shading
    q.light, q.show_cavity, q.cavity_type, q.show_backface_culling = 'STUDIO', True, 'BOTH', True
    q.color_type = 'SINGLE' if clay else 'TEXTURE'
    q.single_color = H.lin('#b5b1a2')
    q.background_type, q.background_color = 'VIEWPORT', H.lin('#1f4b49')
    s.display.render_aa, s.render.film_transparent = '8', False
    s.render.resolution_x = s.render.resolution_y = px
    dirs = {'front': (0, -1, .1), 'three': (.62, -.8, .3), 'left': (-1, 0, .1), 'rear': (-.62, .8, .35), 'three_l': (-.62, -.8, .3)}
    tmp, shots, props = tempfile.mkdtemp(), [], []
    for name, how in poses:
        pole = None
        if how is None:
            pose(rig, name)
        else:
            pole = how(rig)
        if pole:
            props.append(H.tube('_pole', pole, .013, 8))
        for v in ([view] if isinstance(view, str) else view):
            d = Vector(dirs[v]).normalized()
            cam.location = Vector(centre) + d * 30
            cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            f = f'{tmp}/{len(shots)}.png'
            s.render.filepath = f
            bpy.ops.render.render(write_still=True)
            shots.append((name if isinstance(view, str) else f'{name} {v}', f))
        for p in props:
            bpy.data.objects.remove(p)
        props = []
    pose(rig, 'rest')
    bpy.data.objects.remove(cam)
    for o in hid:
        o.hide_render = False
    p = H.ROOT / out if not os.path.isabs(out) else out
    os.makedirs(os.path.dirname(p), exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}
    subprocess.run([H.PYTHON, str(flesh.HERE / 'lay.py'), str(p), str(cols), note or os.path.basename(str(out)), *[x for t in shots for x in t]], check=True, env=env)
    print('SHEET', out)
