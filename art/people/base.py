"""The shared body: skeleton, a plain body to animate, test poses, export.

    python tools/native/bl.py art/people/base.py [build ...]      # plain, and any others to prove"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bpy
import numpy as np

import flesh
import heads
import house as H
import rig as R


def body(build, r, name=None):
    b = flesh.body(build, 'm1591')
    co, quad, w = heads.sealed(b.co, b.quad, b.w)
    o = H.mesh(name or 'body', co, [[i for i in f if i >= 0] for f in quad], mat=H.mat(f'skin_{build}', color='#d9a47a'))
    H.smoothed(o, 60)
    return R.bind(o, w, r)


if __name__ == '__main__':
    H.begin()
    bpy.context.preferences.filepaths.save_version = 0
    r = R.make_rig()
    o = body('plain', r)
    H.export('native/assets/models/people/base.glb', [r])
    H.keep('art/people/base.blend')
    V = [(n, None) for n in ('rest', 'stand', 'arms_up', 'reach', 'bend', 'sit', 'step', 'crouch', 'look_down', 'look_side')]
    R.sheet('docs/native/evidence/people/base_poses.jpg', r, [r], V + [('pole', R.grip_pole)])
