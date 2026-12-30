"""See somebody move: puts the animation library's actions on a finished person, for the viewer.

    python tools/native/bl.py --blend art/people/moth.blend art/people/try_on.py out.glb idle walk ...
    python tools/native/gd.py shot res://dev/viewer.tscn --model out.glb --anim walk --at 0 --at 0.2 --out look.png

The people in the game carry no actions: they are lent theirs from native/assets/anim/human.glb. So
this copy is only for looking at, and belongs in a scratch folder."""
import pathlib
import sys

import bpy

import house as H

sys.path.append(str(pathlib.Path(__file__).resolve().parent))

out, want = H.args[0], H.args[1:]
rig = bpy.data.objects['rig']
with bpy.data.libraries.load(str(H.ROOT / 'art/anim/human.blend')) as (src, dst):
    dst.actions = [a for a in src.actions if not want or a in want]
for b in rig.pose.bones:
    b.rotation_mode = 'QUATERNION'
rig.animation_data_create()
for a in dst.actions:
    t = rig.animation_data.nla_tracks.new()
    t.name = a.name
    s = t.strips.new(a.name, 0, a)
    s.action_slot = a.slots[0]
print('actions', [a.name for a in dst.actions])
H.only([o for o in bpy.data.objects if o.type in ('ARMATURE', 'MESH')])
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_yup=True)
if bpy.data.materials.get('tint_apron'):
    import dress
    dress.dyed(out, tint_apron='#e4572e')
