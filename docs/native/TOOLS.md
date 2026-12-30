# Tools

What we use to make the native version, and how. Everything here was run on this machine
before it was written down. *This page is still being filled in: the human-body section
came first because people are waiting for it.*

## People: MPFB and its wardrobe

**Ready to use.** MPFB 2.0.18 builds the body, skeleton and skin weights. The official
MakeHuman system assets (CC0, 94 pieces) are unpacked in `art/makehuman/`, outside git.
Proven by dressing, rigging and exporting people in the background: 21 seconds, 13,492
triangles, 53 bones, 0.5 MB before textures.

Run with `python tools/native/bl.py --mpfb your_script.py`. This exact code works:

```python
import bpy
import house as H
from bl_ext.blender_org.mpfb.services import (
    AssetService, ExportService, HumanService, LocationService, TargetService)

LocationService._second_root = str(H.ROOT / 'art/makehuman')      # this is how MPFB finds the pack


def wear(kind, name, body):      # kind: clothes hair eyes eyebrows eyelashes proxymeshes
    path = AssetService.find_asset_absolute_path(name, kind)
    return HumanService.add_mhclo_asset(path, body, asset_type=kind.capitalize(), subdiv_levels=0, material_type='NONE')


H.begin()
shape = TargetService.get_default_macro_info_dict()               # every value runs 0 to 1
shape.update(gender=1.0, age=0.62, muscle=0.45, weight=0.62, height=0.42)
body = HumanService.create_human(macro_detail_dict=shape)
rig = HumanService.add_builtin_rig(body, 'game_engine')
low = wear('proxymeshes', 'male1591.proxy', body)                 # before the clothes, or skin pokes through
worn = [wear(k, n, body) for k, n in (
    ('clothes', 'male_worksuit01.mhclo'), ('clothes', 'shoes02.mhclo'),
    ('hair', 'short04.mhclo'), ('eyes', 'low-poly.mhclo'))]
ExportService.bake_modifiers_remove_helpers(body, bake_masks=True)  # cuts away the skin under the clothes
bpy.data.objects.remove(body)                                     # the game only gets the low body
rig.name = rig.data.name = 'rig'
```

Give each part a house material (`o.data.materials.append(H.mat(...))`), then `H.export`.

### What is in it

| Piece | Triangles | What it is |
| --- | --- | --- |
| **Low bodies** `male1591` `female1605` `proxy741` | 3,140 / 3,168 / 1,460 | Use these. 2,256 to 2,652 are left once clothes hide the rest. The full-detail body still leaves 16,768 under dungarees |
| `male_casualsuit01` | 16,672 | Creased shirt tucked into belted jeans. Three times the triangles of the others |
| `male_casualsuit02`, `04` | 4,120, 3,240 | T-shirt and jeans, long sleeves and short |
| `male_casualsuit03` | 4,800 | Striped shirt and jeans |
| `male_casualsuit05` | 5,996 | **Field jacket** over a shirt, jeans. The nearest thing to a coat |
| `male_casualsuit06` | 7,168 | Short sleeved T-shirt and jeans |
| `male_elegantsuit01` | 14,956 | Two-piece suit and tie |
| `male_worksuit01` | 6,986 | Dungarees over a T-shirt |
| `female_casualsuit01`, `02` | 4,236, 5,488 | T-shirt with jeans, and with shorts |
| `female_elegantsuit01` | 4,192 | Blouse and knee-length skirt |
| `female_sportsuit01` | 3,436 | Crop top and leggings |
| `shoes01` to `shoes06` | 3,064 to 4,128 | `01` `03` `04` leather lace-ups, `02` `05` `06` trainers. All with socks |
| `fedora01`, `fedora_cocked` | 1,244 | The same hat, straight and tilted |
| Hair `short01` to `04` | 3,678, 3,344, 1,922, 1,050 | |
| Hair `bob01` `bob02` `long01` `ponytail01` `braid01` `afro01` | 8,474, 2,248, 4,108, 5,352, 5,518, 2,192 | |
| Eyes `low-poly`, `high-poly` | 172, 2,040 | |
| `eyebrow001` to `012`, `eyelashes01` to `04` | 192, 368 | Flat cards. Our faces paint these instead |
| Teeth, tongue | 7,120, 448 | Not worth it at our size |

Pictures of all of it: `docs/native/evidence/tools/wardrobe.jpg`.

**There is no raincoat, long coat, scarf, bag or umbrella.** Those have to be modelled:
see the next part.

### A coat we model ourselves

Model it around the low body in its rest pose, then call these two. `follow` copies the
body's skin weights and makes a long skirt swing in one piece. `cut_under` deletes what the
coat hides, or legs come through it in a stride.

```python
import bmesh
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def follow(garment, body, rig, skirt=0, limit=4):
    H.only([body, garment], body)                                 # copies from the active one to the other
    bpy.ops.object.data_transfer(data_type='VGROUP_WEIGHTS', use_create=True, vert_mapping='POLYINTERP_NEAREST',
                                 layers_select_src='ALL', layers_select_dst='NAME')
    H.only([garment])
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=limit)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    if skirt:                                                     # below the waist both legs share the pull
        joint = lambda n: (rig.matrix_world @ rig.data.bones[n].head_local).z
        waist, hip, knee = joint('spine_02'), joint('thigh_l'), joint('calf_l')
        g = {n: garment.vertex_groups.get(n) or garment.vertex_groups.new(name=n) for n in ('pelvis', 'thigh_l', 'thigh_r')}
        for v in garment.data.vertices:
            p = garment.matrix_world @ v.co
            if p.z < waist and abs(p.x) < skirt:                  # skirt: half its width, so sleeves are left alone
                pull = 0.7 * min(1, max(0, (hip - p.z) / (hip - knee)))
                left = min(1, max(0, 0.5 + p.x / 0.3))            # +x is the figure's left
                for x in list(v.groups):
                    garment.vertex_groups[x.group].remove([v.index])
                for n, w in (('pelvis', 1 - pull), ('thigh_l', pull * left), ('thigh_r', pull * (1 - left))):
                    g[n].add([v.index], w, 'REPLACE')
    garment.modifiers.new('rig', 'ARMATURE').object = rig
    garment.parent = rig


def cut_under(hidden, cover, reach=0.12, keep=0.04):              # keep: this much still shows at hems and cuffs
    M = cover.matrix_world
    tree = BVHTree.FromPolygons([M @ v.co for v in cover.data.vertices], [tuple(p.vertices) for p in cover.data.polygons])
    uses = {}
    for p in cover.data.polygons:
        for e in p.edge_keys:
            uses[e] = uses.get(e, 0) + 1
    hem = [M @ ((cover.data.vertices[a].co + cover.data.vertices[b].co) / 2) for (a, b), n in uses.items() if n == 1]
    near = KDTree(len(hem))
    for i, p in enumerate(hem):
        near.insert(p, i)
    near.balance()
    bm = bmesh.new()
    bm.from_mesh(hidden.data)
    gone = set()
    for v in bm.verts:
        w = hidden.matrix_world @ v.co
        far = tree.find_nearest(w)[3]
        if far is not None and far < reach and (not hem or near.find(w)[2] > keep):
            gone.add(v)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in gone for v in f.verts)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(hidden.data)
    bm.free()


# follow(coat, low, rig, skirt=0.35)
# for under in (low, worn[0]): cut_under(under, coat)             # the skin and the outfit, not shoes or hair
```

Proven in Godot, mid-stride: `docs/native/evidence/tools/coat-in-godot.jpg`. The coat there is a
rough stand-in made to test the weights. Its spiky shoulders and dark chest are mine, not the method's.

### Things that will catch you out

- **Each outfit is one mesh.** Shirt and trousers come together. Separate by loose parts
  if you want only one.
- **Never ship MPFB's own materials.** `material_type='GAMEENGINE'` marks everything
  see-through (`BLEND`), shoes included, and its pictures are up to 4096 square and filtered.
  Use `material_type='NONE'` and house materials.
- **Never use the pack's own pictures.** The T-shirts carry the MakeHuman logo and `shoes05`
  has side stripes much like a sports brand's.
- **Hair is cards** with up to half its edges open. Its material needs `_cut_two`, and in a
  grey clay view it can look bald because it lies on the scalp.
- **Shoes push through the floor** by about 0.017. Lift the figure by its lowest point
  before you apply transforms.
- `bake_modifiers_remove_helpers` must come after the last garment. Clothes added later do
  not cut the skin beneath them.
- "More than 4 joint influences" on export is only a note. The strongest four are kept.

### Getting the pack again

```
curl -L -o mh.zip https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
python -m zipfile -e mh.zip art/makehuman
```

280,737,770 bytes, sha256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107`,
dated 14 April 2024. It is kept in the project instead of the owner's Blender folder, so
nothing about their own Blender has changed.

## Movement: real people to learn from

The [CMU motion library](https://github.com/una-dinosauria/cmu-mocap) holds 2,435 recordings of
real people, and it has this game's night in it: mopping, waiting for a bus, picking
something up and putting it down, opening an umbrella. Subject 137 does *Walk*, *Wait*,
*Pick Up* and *Coffee Mug* ten times over: as an old man, a drunk, a gangly teen, a graceful
lady, a strong man, a chicken, a cat and a dinosaur among others.

**Licence, for the lead to decide.** Not one of our pre-approved ones, but friendly: it may be
copied, changed and put inside a product that is sold, and may not be resold as motion data.
They ask for a line of credit (in `ASSET_LICENSES.md`). Measuring and studying it, as below,
puts nothing of theirs in the game. Copying a recording onto our rig would.

One file at a time, please, not the whole gigabyte:

```
curl -L -o old_man.bvh https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/137/137_33.bvh
```
```python
bpy.ops.import_anim.bvh(filepath=f, global_scale=0.056444, update_scene_fps=False)   # metres. 120 a second. Frame 1 is a T pose
```

Proven: loaded in background Blender in under a second. Hips, foot and head were where a reader
of my own put them, to the millimetre, at three moments.

### Which recording for which action

Looked at, drawn in `docs/native/evidence/tools/real-waiting-and-mopping.jpg`:

| Our action | Recording | What the real person does |
| --- | --- | --- |
| `mop` `mop_walk` | `14_13` `14_15` | Head right down over the floor. One hand high, one low. The feet keep shuffling |
| `wait` `look_bus` `watch` | `40_10` `40_11` | Looks at a wrist, hands on hips, a hand up to the eyes, leans out to look down the road. A new pose every few seconds |
| `wait` | `137_28` normal, `137_32` old man | Paces a step or two and comes back. The old man stays put, one hand on his back |
| `pick` | `137_31` old man | Knees and hips fold together, one hand stays behind him |

By their titles only, not looked at: sweeping `13_23` to `13_25` `14_16`, sitting on a stool
`13_01` to `13_06`, picking up and putting down elsewhere `69_70` to `69_75`, umbrella `62_14` to
`62_17`, yawn and stretch `56_05`, the rest of the *Wait*s, *Pick Up*s and *Coffee Mug*s in `137`.
The folder is the first number, three digits: `data/014/14_13.bvh`.

### Eleven walks, measured

The same quantities `art/anim/gait.py` takes. Lengths are parts of the leg from hip joint to
ankle; ours is 0.68, so multiply. Drawn in `docs/native/evidence/tools/real-walks.jpg`.

| Walk | Steps a minute | `stride` | `down` | `front` | `lift` | `strike` | `push` | `out` | Knee, least to most | Hips up and down | Body leans | Arms swing | Measured over |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal `137_29` | 108 | 1.68 | .61 | .45 | .22 | 29 | 65 | 10 | 0 to 71 | .033 | −4 | .26 | 12 steps |
| Plain `07_01` | 112 | 1.81 | .60 | .41 | .23 | 30 | 68 | −7 | 0 to 68 | .057 | −3 | .47 | 4 steps |
| Old man `137_33` | 147 | 0.37 | .75 | .19 | .08 | 4 | 16 | 27 | 52 to 77 | .013 | 49 | .22 | 51 steps |
| Hobble `17_05` | 96 | 0.91 | .65 | .29 | .09 | 3 | 19 | −2 | 21 to 57 | .046 | 4 | .23 | 67 steps |
| Heavy `17_08` | 81 | 0.94 | .65 | .39 | .14 | 12 | 35 | 5 | 23 to 60 | .050 | 3 | .49 | 37 steps |
| Strong man `137_42` | 65 | 1.29 | .70 | .38 | .21 | 24 | 57 | 6 | 0 to 72 | .035 | −2 | .34 | 14 steps |
| Gangly teen `137_20` | 106 | 1.19 | .66 | .32 | .24 | 18 | 54 | 11 | 0 to 84 | .040 | 3 | .51 | 16 steps |
| Graceful lady `137_24` | 136 | 1.60 | .61 | .38 | .20 | 13 | 66 | 7 | 0 to 71 | .017 | −8 | .44 | 14 steps |
| Drunk `137_16` | 121 | 1.38 | .58 | .25 | .22 | 30 | 47 | −2 | 0 to 83 | .053 | 6 | .72 | 14 steps |
| Chicken `137_08` | 176 | 1.14 | .60 | .38 | .23 | 25 | 55 | 3 | 20 to 96 | .030 | 43 | .16 | 18 steps |
| Dinosaur `137_12` | 67 | 1.42 | .63 | .48 | .36 | 32 | 49 | 12 | 27 to 114 | .077 | 24 | .08 | 13 steps |

`stride` is two steps. `down` is the share of the time a foot is on the floor. `front` is how
far ahead of the hips it lands. `lift` is how high the ankle rises. Angles are in degrees: `strike` toes up
at landing, `push` heel up on leaving, `out` toes turned outwards. Middle values, so a step's length and the
speed agree only within about a fifth for the unsteady ones. Old age here is not slowness:
the steps are quick, tiny and flat, the knees never straighten and the body stays bent.

Other libraries, checked and not needed yet: see *Free sources*.
