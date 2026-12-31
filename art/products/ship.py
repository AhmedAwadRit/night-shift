"""Write the finished products: one .glb for the game and one .blend to open and change, each.

    python tools/native/bl.py art/products/ship.py [id ...]"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import first  # noqa: E402
import bpy  # noqa: E402
import house as H  # noqa: E402
from kit import D  # noqa: E402

MAKE = dict(first.MAKE)
try:
    import more
    MAKE.update(more.MAKE)
except ImportError:
    pass

for name in H.args or MAKE:
    bpy.context.preferences.filepaths.save_version = 0      # git keeps the old ones
    H.begin()
    c = MAKE[name]()
    T = c.T
    im = H.image(name, c.pix)
    glass = [f[3] for f in T.F]
    uv = [((u + c.at[k][0]) / c.w, 1 - (v + c.at[k][1]) / c.h) for ids, t, k, g in T.F for u, v in t]
    used = sorted({i for ids, *_ in T.F for i in ids})
    new = {v: i for i, v in enumerate(used)}
    o = H.mesh(name, [T.V[i] for i in used], [[new[i] for i in f[0]] for f in T.F], uv, H.mat(name, im))
    if any(glass):
        o.data.materials.append(H.mat(name + '_glass', im))
        o.data.polygons.foreach_set('material_index', [int(g) for g in glass])
    if len(o.data.polygons) != len(T.F):
        print('WRONG', name, 'Blender threw faces away', len(T.F), len(o.data.polygons))
    H.smoothed(o, T.smooth)
    if T.label:                                         # its front looks out of the barcode
        at, turn, tilt = T.label
        e = H.empty('label', at, o)
        e.rotation_euler = (math.radians(tilt), 0, math.radians(turn))
    s = H.export(f'native/assets/models/products/{name}.glb', [o])
    H.keep(f'art/products/blend/{name}.blend')
    print(T.report())
    for k in ('no_uv', 'zero_faces', 'loose', 'inside_out'):
        if s[k]:
            print('WRONG', name, k, s[k])
