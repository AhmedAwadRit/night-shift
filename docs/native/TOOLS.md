# Tools

What we use to make the native version, and how. Checked on 30 December 2026. **"Proven" means
it was run on this machine on something real.** Downloaded is never called working.

## Use these

| What | For | Licence, version | Proven by | How |
| --- | --- | --- | --- | --- |
| **Blender**, unseen | Every model and movement | GPL-3.0, 5.2.2 LTS. What it makes is ours | All the model work on this page ran in it | `python tools/native/bl.py [--mpfb] script.py [args]` |
| **Godot**, unseen | Import, tests, pictures, the finished program | MIT, 4.8 stable | The owner's desktop was watched through a whole 50 second run: 5,233 looks, none of its windows ever there | `python tools/native/gd.py` with `import` `headless` `check` `shot` `export` |
| **`check.mjs`** | Finding faults in a finished `.glb` | Ours, standing on [glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) 2.0.0-dev.3.10 (Apache-2.0) and [glTF-Transform](https://github.com/donmccurdy/glTF-Transform) 4.5.1 (MIT) | Its own 17 tests. Seven models broken on purpose: Godot refused five and spoiled two, and it calls all seven wrong | [Checking a .glb](#checking-a-glb) |
| **[MPFB](https://github.com/makehumancommunity/mpfb2)** and MakeHuman's wardrobe | Bodies, skeletons, clothes | GPLv3 code, CC0 shapes, 2.0.18 | People dressed, rigged and exported in 21 seconds, then seen in Godot | [People](#people-mpfb-and-its-wardrobe) |
| **[blender-image-to-3d](https://github.com/majidmanzarpour/blender-game-skills)** (a skill) | Measuring a model against a reference picture | MIT, `f5a1a73` | All eight of its scripts run here. The checking ones were also given models that should fail | [Measuring against a picture](#measuring-against-a-picture) |
| **Four [specialist skills](https://github.com/arjun988/blender-skills)** | Props, machines, vehicles, people | MIT, `7867ac6` | All 29 listed ones read, and what looked doubtful tried in Blender where it could be. These four are offered by name; one was loaded and read back | [Who reads what](#who-reads-what) |
| **Real people** (CMU) and **free clips** (Mesh2Motion) | Walks, waiting, mopping, sitting, lifting | CMU's own terms, allowed by the lead on conditions · CC0 | Opened in Blender, measured, drawn and looked at | [Movement](#movement-real-people-to-learn-from) |
| **Pillow** with `art/lib/pix.py` | Pixel art | MIT-CMU, 12.2.0 | The interface, the shop's labels and the faces are painted with it | Read `art/lib/pix.py`, then `art/lib/example_jar.py` |

## Left out, and why

| What | Licence, version | Why |
| --- | --- | --- |
| [mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | GPL-3.0, `b4b723b` | **The owner already has it**, so no second copy. It drives an open Blender window and nobody here opens one: asked today, it said it could not connect. Its picture, video, 3D-generating and cloud-render tools can cost the owner money. Never without asking |
| [mpfb-mcp](https://github.com/makehumancommunity/mpfb-mcp) | GPL-3.0-or-later, `e0656e3` | Read, not run. Careful but young, and its bridge has to go into the owner's own Blender settings. Our scripts call the same MPFB code without it |
| [OREBRON/godot-mcp](https://github.com/OREBRON/godot-mcp) | **None**, `ff65bf1` | Read, not run. Well made, but without a licence nobody may use it. It also has to be built with Go, which is not here, and it starts Godot by itself, on the owner's screen |
| [slangwald/godot-mcp](https://github.com/slangwald/godot-mcp) | MIT, `95532c4` | **Tried.** Installed as its page says, it cannot start: it needs `mcp` older than 2. With that put right, 3 of its 24 tools worked on a running game (node tree, click, picture). The one editor tool I tried failed for want of the editor's window. It also needs an open port with no password inside our game. `gd.py` and a script do the same |
| [godot-claude-skills](https://github.com/alexmeckes/godot-claude-skills) | MIT, `881ff9d` | **All five read, all 15 shaders tried.** 14 compile, but the vignette and the old-television one paint the screen white when used as shown, and one line sets the wrong collision layers without a word. Nothing on reflections or sharp pixels, which is what we need. `godot-interactive` and `godot-live-edit` want the author's other program and the editor open |
| The other 25 specialist skills | MIT, `7867ac6` | [Who reads what](#who-reads-what) |
| [meshoptimizer](https://github.com/zeux/meshoptimizer), `gltfpack` | MIT, 1.3.0 | **Tried.** Godot 4.8 refuses its files, both as they come and with `-c`. With `-noq` they open, but parts without a picture lose their unwrapping |
| [LibreSprite](https://github.com/LibreSprite/LibreSprite), [Krita](https://krita.org), [Pixelorama](https://github.com/Orama-Interactive/Pixelorama), Aseprite | GPL-2.0, GPL-3.0, MIT, paid | None is installed. They are for drawing by hand in a window. The day a person wants to do that, Pixelorama 1.2.5 or LibreSprite 1.3 |
| [Reaper-MCP](https://github.com/xDarkzx/Reaper-MCP) | Apache-2.0, 0.8.3 | Read, not run. It drives REAPER, which is not here and has to be bought after its trial |
| [freesound-mcp](https://github.com/MuShan-bit/freesound-mcp) | MIT, 1.3.2 | Read, not run. Does nothing without the key of a Freesound account |
| GhazaGG/Game-Sound-Effect-for-Claude | | The page does not exist, and nothing like it is in that account |
| [Sonniss bundles](https://sonniss.com/gdc-bundle-license/) | Their own | Free in games that are sold, no credit owed. Not on our approved list, forbids use with AI, 9 to 48 GB a year. We have not needed it |

**There is no `.mcp.json`.** No server passed and helped, so there is nothing to put in it.

## Who reads what

| You make | Read first |
| --- | --- |
| Products and small things | the `prop-artist` skill |
| Fridge, coffee machine, till, other fittings | `hard-surface` |
| The bus | `vehicle-artist`, then `hard-surface` |
| People | `character-artist`, then [People](#people-mpfb-and-its-wardrobe) |
| Any of these from a reference picture | `blender-image-to-3d`, but its scripts more than its budgets |
| Creatures, movement | [Movement](#movement-real-people-to-learn-from) and `REFERENCE_BOARD.md`. No outside skill |
| Light, shaders, the wet floor | `ART_DIRECTION.md` and `native/shaders`. No outside skill |
| Interface, sound, feel | `game-ui-ux`, `audio-design`, `game-feel`. They were here before me and I have not checked them |

**House rules win over all of them.** They are also written at the top of the four specialist pages:
the brief and `ART_DIRECTION.md` decide sizes, names and style. Build with `house.py` through `bl.py`,
and skip every step that says MCP. No LODs, no collision shapes, no `SM_` names, no bump, shine or
shade pictures. Finish undersides and backs, because the wet floor shows them. Bevels are one
step, 0.006 to 0.012 on big edges and 0.003 to 0.007 on small parts. A line that has to be read is painted,
two pixels or more, not cut: one pixel in play is 0.016.

The 25 we left out:

- **Wrong in Blender 5.2, tried:** `rendering` and `compositing` (settings that no longer exist),
  `blender-modeler` (bevels before it cuts, which spoils the edges), `cloth-sim` (its stiff
  coat is set the wrong way round), `export-pipeline` (Draco, which Godot refuses).
- **Wrong as far as I know, not tried:** `creature-artist` (how animals carry weight), `animation` (the
  contact pose), `materials` (worn edges), `rigging` (twist bones).
- **Against our art direction:** `blender-director`, `environment-artist`, `uv-workflow`, `texture-workflow`.
- **Fair, but for another way of working:** `sculpting`, `retopology`, `hair-groom`, `lighting`, `camera-cinematography`,
  `lookdev`, `geometry-nodes`, `vfx-fx`, `physics-sim`, `archviz`, `vegetation-artist`, `character-archetypes`.
- **Never:** `meshy-3d` from the same place, and the owner's own `image-to-3d` and `multi-image-to-3d`. They send pictures to a paid service.

## Checking a .glb

```
npm ci --ignore-scripts --prefix tools/native/gltf                          once on a new machine
node tools/native/gltf/check.mjs native/assets/models/products              a folder and all inside it
node tools/native/gltf/check.mjs moth.glb --tall 1.61 --tris 6000           with what it ought to be
node tools/native/gltf/check.mjs native/assets/models --brief               one line each
```

Prints size, triangles for each part, pixels a unit for each material, pictures, bones, how long
each movement is and whether it ends as it began. It only reads: nothing is ever shrunk,
squeezed or smoothed.

- **WRONG** (exit 1): any error by the official validator. A file cut short. Something Godot 4.8 cannot read
  (Draco, meshopt, quantized). A picture kept outside the file, or on a part that was never unwrapped.
  Points that follow no bone. Height more than 5% off `--tall`. More triangles than `--tris`.
- **NOTE**: worth a look. See-through, two-sided or glowing in Blender without `_glass` or `_cut`, `_two`,
  `_emit` in the material's name, which is all the game goes by. Not 64 or 128 pixels a unit. Under the
  floor. Smoothed pictures. A movement in which nothing moves.

## Measuring against a picture

The scripts of `blender-image-to-3d`, in `.claude/skills/blender-image-to-3d/scripts/`. All but `compose_review.py` run through
`bl.py`. **They only look in the collections you name**: on a file from our own kit, which has no `LOW`,
`validate.py` checks nothing and says it is fine. For that, use `check.mjs` on the `.glb`.

| Script | What you get | Call |
| --- | --- | --- |
| `init_master.py` | A new file with a ruler, a door, a person's outline and a camera | `--out F.blend --name PR_JAR --height 0.36` |
| `review_render.py` | The model from each side, as clay, outline, wire, checker or itself, and at game size | `--blend F --out DIR --collections LOW --views front,side,threequarter,top --ref-cam 28 35 0 --mode silhouette --gameplay-px 100` |
| `compose_review.py` | Reference and model side by side, and how much they overlap: 1.000 for the same shape, 0.729 for a wrong one. It evens out size, so it will not see a wrong height | `python …/compose_review.py --ref A.png --render B.png --out C.png --measure` |
| `world_gate.py` | The same at true size: 0.999 and 0.618. It always exits 0, so read the number | `--blend F --out DIR --matte outline.png --az 0 --m-per-px M --axis-col C --ground-row R --collections LOW --name N` |
| `validate.py` | Holes, loose points, missing unwrapping. Exit 1 when it fails | `--blend F --collections LOW --out x.json --budget-tris 6000 --require-uv` |
| `roundtrip.py` | Opens an exported file again and compares | `--file X.glb --out DIR --expect-height 1.61` |
| `bake_maps.py` | Runs, but we bake nothing, and its shade map came out mostly black on a dressed figure. I did not look into why | |
| `export_delivery.py` | Works, but it smooths pictures. **Export with `H.export()`** | |

`review_render.py` at `--res 700` writes the model's size in `render_info.json`. For `world_gate.py`: the span is the larger of width and height
times 1.15; `M` is the span over 700, `C` is 350 minus the middle's x over `M`, `R` is 350 plus the middle's z over `M`.
Its budgets (2k pictures, bump maps, 60,000 triangles) are not ours.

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

**Allowed on our rig, on three conditions** the lead set: only as a layer inside our own
finished actions, a credit line in the game, and every recording used listed by number in
[`ASSET_LICENSES.md`](ASSET_LICENSES.md) under *Movement*, where the exact line is. Studying and measuring
need none of that.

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

### Free clips: sitting down, lifting, reaching, a sleeping cat

[Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) gives away 250 human movements, and some for a
fox, a bird, a dinosaur, a snake and a spider. They are **CC0: no conditions and nothing owed**. They look
made by hand, not recorded, so for how a real body moves use the recordings above. About 60 KB each:

```
curl -L -o sit.glb https://raw.githubusercontent.com/Mesh2Motion/mesh2motion-app/342da14/static/assets/human/animations/sitting-enter.glb
```
```python
bpy.ops.import_scene.gltf(filepath=f)        # Blender opens them. Godot cannot: they are squeezed with meshopt
```

Drawn in `docs/native/evidence/tools/clips-people.jpg` and `clips-animals.jpg`. The white line from hips to floor is only their root bone.

| Ours | Theirs | What it does |
| --- | --- | --- |
| `sit` | `sitting-enter` `sitting-exit` | 1.6 s down, 1.3 s up. The chest tips well forward before the hips leave the seat |
| `lift` `take_low` | `pick-up` | 2.3 s. Squats, both hands, comes up holding it |
| `take` | `pickup-table` | 1.0 s. Leans in, and the other arm swings back to balance |
| `fridge` `pay` | `interact` `open-door` | One arm straight out and back, 2.5 s. A hand to the handle, then a lean and a step through, 4.5 s |
| `crate` | `walk-carry` | 2.0 s. Leans back under the load, short arms |
| `talk` `worry` `wave` | `idle-talking` `confused` `help-one-arm` | A hand that keeps moving. A hand up behind the head. An arm held high, waving |
| turning round | `turn-left-90` | 2.0 s, on the spot |
| the shop cat | `fox/animations/` `sit` `scratch-ear` `sleep` | Sits, tail moving. Scratches for 3.3 s. Lies flat for 7.5 s, hardly moving |
| the Fossil | `kaiju/animations/` `idle` `walk` | Upright, long tail, 3.1 s a stride |
| the Pigeons | `bird/animations/` `walk` `hop` | Usable legs, but **no head-bob**, and that is what makes a pigeon |

**52 of our 56 bones have the same names as theirs** (we alone have `Root`, `crown`, `grip_l`, `grip_r`). The resting pose is not
the same: their arms lie straight out, ours hang 48 degrees lower, and thighs, feet and hands are rolled
differently. So carry over places, the way `art/anim/real.py` does, never turns. I have not done one.

## Free sources

Nothing here is downloaded. Add a line to [`ASSET_LICENSES.md`](ASSET_LICENSES.md) the moment you use something.

**Movement**, besides the two above: [Quaternius](https://quaternius.com/packs/universalanimationlibrary.html) (CC0, 45 free clips, by its page), [KayKit](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0)
(CC0), [100STYLE](https://zenodo.org/records/8127870) (a hundred ways of walking, CC BY 4.0: ask the lead first). **Not allowed in a game that is sold:** Ubisoft's LaFAN1
(CC BY-NC-ND) and Bandai Namco's (CC BY-NC). Mixamo needs an Adobe account.

**Sound.** The game already has 172 clips from [FSD50K](https://zenodo.org/records/4060432). If something is missing:

| Where | Licence | What is there |
| --- | --- | --- |
| [BigSoundBank](https://bigsoundbank.com/licenses.html) | CC0. No account: `https://bigsoundbank.com/UPLOAD/flac/1579.flac`, with the number from the page | [Mop and bucket](https://bigsoundbank.com/mop-and-bucket-set-s1579.html), [fridge door](https://bigsoundbank.com/fridge-door-s1158.html), [fluorescent tube](https://bigsoundbank.com/neon-or-transformer-1-s2118.html) (2118 to 2120), [rain under an umbrella](https://bigsoundbank.com/rain-under-an-umbrella-s2679.html), [on a puddle](https://bigsoundbank.com/rain-on-puddle-s1290.html), [coins](https://bigsoundbank.com/coins-1-s0193.html), [a till's beep](https://bigsoundbank.com/beep-of-a-cash-register-s1417.html), [a coffee machine](https://bigsoundbank.com/electric-coffee-machine-s2446.html), [a bus](https://bigsoundbank.com/london-bus-s0644.html) |
| [US National Park Service](https://www.nps.gov/subjects/sound/gallery.htm) | Public domain | [Rain](https://www.nps.gov/subjects/sound/sounds-rain.htm), [thunder](https://www.nps.gov/subjects/sound/sounds-thunder.htm), [crickets](https://www.nps.gov/subjects/sound/sounds-crickets.htm) |
| Kenney | CC0 | [130 impacts](https://kenney.nl/assets/impact-sounds), [50 handling sounds](https://kenney.nl/assets/rpg-audio), [100 interface sounds](https://kenney.nl/assets/interface-sounds) |

I read the licences and did not listen to any of them.

**Pixel letters.** All OFL. "Exact" is the size at which one drawn pixel is one pixel on screen; use that or a whole number of times it.
Drawn side by side in `docs/native/evidence/tools/fonts.jpg`.

| Letters | Exact | Good to know |
| --- | --- | --- |
| **Departure Mono**, in `native/assets/fonts` but not used yet | 11 | Every alphabet I tried, Greek and Cyrillic too |
| **Galmuri 7, 9, 11, 14**, in the game | 8, 10, 12, 15 | As trimmed for us, no Greek or Cyrillic. The bold one also lacks Polish, Czech and Turkish letters |
| [Tiny5](https://fonts.google.com/specimen/Tiny5) | 8 | Capitals 5 pixels high. The smallest that still reads. Every alphabet |
| [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) | 8 | Wide and loud. Every alphabet |
| [Micro 5](https://fonts.google.com/specimen/Micro+5) | 11 | Capitals 5 pixels high, narrow |
| [Silkscreen](https://fonts.google.com/specimen/Silkscreen) | 8 | Capitals only |
| [Jersey 10, 15, 20, 25](https://fonts.google.com/specimen/Jersey+10) | 18.67, 27, 34, 41 | The browser version's. Jersey 10 has no exact whole size, so it greys |
| [Pixelify Sans](https://fonts.google.com/specimen/Pixelify+Sans) | about 11 | **Not for us.** It greys even there, and its 2, 5 and 8 look alike in a game of prices and clocks |
| [VT323](https://fonts.google.com/specimen/VT323) | 16 | **Not for us.** Made of round dots, so it greys |

## This machine

Windows 10 Pro 19045. 8 cores, 16 GB. AMD Radeon Pro 5500M, Vulkan 1.2. Screen 3072 × 1920. Blender 5.2.2 LTS, Godot 4.8 and
4.7.2, Python 3.11.5, Node 24.19, git 2.43. No ffmpeg, uv, Go, REAPER or drawing program. The browser version's own parts
(`three` `vite` `vitest` `tsx` `typescript`) are in the root `package.json`; nothing of ours is. Our branch is `native`. The browser
version is whole on `main` and under the tag `browser-1.0`; every branch was read back today without a fault.

**What Godot 4.8 can read in a `.glb`** besides the basics: WebP and Basis pictures, `KHR_texture_transform`, emissive strength, unlit, lights,
node visibility, animation pointers. Not Draco, not meshopt, not quantized.

## Getting it all again

`.claude/` and the downloads are not in git. The wardrobe has [its own steps](#getting-the-pack-again). For the rest, clone somewhere else and copy in:

```
npm ci --ignore-scripts --prefix tools/native/gltf

git clone https://github.com/majidmanzarpour/blender-game-skills      then: git checkout f5a1a73aad4a
    skills/blender-image-to-3d  ->  .claude/skills/                   without evals/, with the LICENSE

git clone https://github.com/arjun988/blender-skills                  then: git checkout 7867ac6d76b2
    .claude/skills/{prop-artist,hard-surface,vehicle-artist,character-artist}  ->  .claude/skills/, each with the LICENSE
```

Then put the house rules above at the top of those four. Do not use `npx skills`: it reports home. New skills are found
when a session starts, and here they were found within the session too.
