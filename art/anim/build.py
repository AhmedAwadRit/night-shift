"""Every action into Blender, and out as the library the whole cast shares.

    python tools/native/bl.py --blend art/people/base.blend art/anim/build.py

Makes art/anim/human.blend (the plain body with every action on it, to open and scrub through) and
native/assets/anim/human.glb. What a player needs beside the bones goes along as the rig's own
property `actions`, the same way the creatures carry theirs:

    {"walk": {"seconds": .8, "loop": true, "marks": {"step_l": 0, "step_r": .4}, "stride": 1.4, "down": {...}}, ...}

(what each word means is in docs/native/ANIMATION_LIBRARY.md)

Run `python art/anim/check.py file` afterwards: it reads the .glb back and compares it with what was solved."""
import json
import pathlib
import sys
import time

import bpy
import numpy as np

import house as H

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]
import acts  # noqa: E402
import kit as K  # noqa: E402


def action(name, a):
    """One action, a key on every frame. A loop gets its first pose again at the end."""
    q, at = a.own()
    if a.loop:
        last = q[:1] * np.where((q[:1] * q[-1:]).sum(-1, keepdims=True) < 0, -1, 1)
        q, at = np.vstack([q, last]), np.vstack([at, at[:1]])
    n = len(q)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    slot = act.slots.new(id_type='OBJECT', name='rig')
    bag = act.layers.new('Layer').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
    t = np.arange(n, dtype=np.float32)

    def curves(path, values, group):
        for k in range(values.shape[1]):
            fc = bag.fcurves.new(path, index=k)
            fc.keyframe_points.add(n)
            fc.keyframe_points.foreach_set('co', np.stack([t, values[:, k]], 1).astype(np.float32).ravel())
            fc.keyframe_points.foreach_set('interpolation', np.full(n, 1, np.int32))
            fc.update()

    for i, b in enumerate(K.RIG.names):
        if b == 'Root' or b.startswith(('grip', 'crown')):
            continue
        curves(f'pose.bones["{b}"].rotation_quaternion', q[:, i], b)
    curves('pose.bones["pelvis"].location', at, 'pelvis')
    act.use_frame_range, act.frame_start, act.frame_end, act.use_cyclic = True, 0, n - 1, a.loop
    for k, s in a.marks.items():
        for x in s if isinstance(s, list) else [s]:
            act.pose_markers.new(k).frame = round(x * K.FPS)
    return act, slot


rig = bpy.data.objects['rig']
bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = K.FPS, 1
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
    b.rotation_quaternion, b.location = (1, 0, 0, 0), (0, 0, 0)
rig.animation_data_clear()
rig.animation_data_create()
for x in list(bpy.data.actions):
    bpy.data.actions.remove(x)
table, first = {}, None
for name, f in acts.ALL.items():
    a = f().solve()
    made = action(name, a)
    first = first or made
    table[name] = dict(seconds=round(a.T, 4), loop=a.loop, marks=a.marks, **a.notes, **a.carry())
    print(f'  {name}: {a.frames} frames' + (', loop' if a.loop else ''))
rig['actions'] = json.dumps(table)
rig.animation_data.action, rig.animation_data.action_slot = first
rig.data.pose_position = 'POSE'
bpy.context.scene.frame_set(0)
H.export('native/assets/anim/human.glb', [rig], anims=True)
for tries in range(6):                                       # another program may be reading the old one just now
    try:
        H.keep('art/anim/human.blend')
        break
    except RuntimeError as e:
        print('not saved yet:', e)
        time.sleep(5)
else:
    sys.exit('art/anim/human.blend could not be saved')
