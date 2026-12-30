"""Takes bodies out of MakeHuman once, so that nothing else here needs the add-on.

    python tools/native/bl.py --mpfb art/people/get_builds.py [name ...]

Writes art/people/builds/<name>.npz: the full body, the two low bodies, their skin weights
and where MakeHuman put the joints, all still at MakeHuman's own proportions. flesh.py moves
them to ours. Everything is CC0."""
import sys

import bpy
import numpy as np

import house as H
from bl_ext.blender_org.mpfb.services import AssetService, HumanService, LocationService, TargetService

LocationService._second_root = str(H.ROOT / 'art/makehuman')

# gender 0 woman to 1 man; age .5 is 25 years, .65 is 45, .8 is 65, 1 is 90
BUILDS = {
    'plain': dict(gender=.62, age=.60, muscle=.48, weight=.50, cupsize=.0),
    'slight': dict(gender=.25, age=.55, muscle=.42, weight=.38, cupsize=.2),
    'heavy': dict(gender=.62, age=.66, muscle=.42, weight=.95, cupsize=.2),
    'broad': dict(gender=.95, age=.58, muscle=.78, weight=.66),
    'old': dict(gender=.50, age=.93, muscle=.35, weight=.52, cupsize=.1),
}
# feature targets, as (folder/name, amount); used on top of a build for a particular face
DETAIL = {}


def wear(kind, name, body):
    path = AssetService.find_asset_absolute_path(name, kind)
    return HumanService.add_mhclo_asset(path, body, asset_type=kind.capitalize(), subdiv_levels=0, material_type='NONE')


def arrays(o, only=None):
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.data
    if me.shape_keys:
        k = o.shape_key_add(name='_now', from_mix=True)
        co = np.array([p.co for p in k.data])
        o.shape_key_remove(k)
    else:
        co = np.array([v.co for v in me.vertices])
    names = [g.name for g in o.vertex_groups]
    keep = np.ones(len(co), bool)
    if only:
        gi = names.index(only)
        keep = np.array([any(g.group == gi and g.weight > .5 for g in v.groups) for v in me.vertices])
    new = np.cumsum(keep) - 1
    faces = [[new[i] for i in p.vertices] for p in me.polygons if all(keep[i] for i in p.vertices)]
    quad = np.array([f if len(f) == 4 else [*f, -1] for f in faces], np.int32)
    wi, wv = np.zeros((keep.sum(), 5), np.int16) - 1, np.zeros((keep.sum(), 5), np.float32)
    for v in me.vertices:
        if keep[v.index]:
            g = sorted(((g.weight, BONES.index(names[g.group])) for g in v.groups if names[g.group] in BONES), reverse=True)[:5]
            for j, (w, b) in enumerate(g):
                wi[new[v.index], j], wv[new[v.index], j] = b, w
    return dict(co=co[keep].astype(np.float32), quad=quad, wi=wi, wv=wv)


for name in H.args or BUILDS:
    H.begin()
    shape = TargetService.get_default_macro_info_dict()
    shape.update(height=.5, **BUILDS[name])
    body = HumanService.create_human(macro_detail_dict=shape)
    rig = HumanService.add_builtin_rig(body, 'game_engine')
    BONES = [b.name for b in rig.data.bones]
    out = dict(bones=np.array(BONES), head=np.array([b.head_local for b in rig.data.bones]), tail=np.array([b.tail_local for b in rig.data.bones]))
    for k, a in {'full': arrays(body, 'body'), 'm1591': arrays(wear('proxymeshes', 'male1591.proxy', body)), 'p741': arrays(wear('proxymeshes', 'proxy741.proxy', body))}.items():
        for q, v in a.items():
            out[f'{k}_{q}'] = v
        print(name, k, a['co'].shape, a['quad'].shape, 'z', a['co'][:, 2].min(), a['co'][:, 2].max())
    np.savez_compressed(H.ROOT / f'art/people/builds/{name}.npz', **out)
