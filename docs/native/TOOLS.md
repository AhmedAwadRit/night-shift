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
| **Low bodies** `male1591` `female1605` `proxy741` | 3,140 / 3,168 / 1,460 | Use these. About 2,300 are left once clothes hide the rest. The full body is 16,768 |
| `male_casualsuit01` | 16,672 | Shirt, belt, trousers. Heavy: nearly all of it is folds |
| `male_casualsuit02`, `04` | 4,120, 3,240 | Long and short sleeved T-shirt with jeans |
| `male_casualsuit03` | 4,800 | Striped shirt and jeans |
| `male_casualsuit05` | 5,996 | **Field jacket** over a shirt, jeans. The nearest thing to a coat |
| `male_casualsuit06` | 7,168 | Loose T-shirt and jeans |
| `male_elegantsuit01` | 14,956 | Two-piece suit and tie |
| `male_worksuit01` | 6,986 | Dungarees over a T-shirt |
| `female_casualsuit01`, `02` | 4,236, 5,488 | T-shirt with jeans, and with shorts |
| `female_elegantsuit01` | 4,192 | Blouse and knee-length skirt |
| `female_sportsuit01` | 3,436 | Crop top and leggings |
| `shoes01` to `shoes06` | 3,064 to 4,128 | Lace-ups and brogues, all with socks |
| `fedora01`, `fedora_cocked` | 1,244 | The same hat, straight and tilted |
| Hair `short01` to `04` | 3,678, 3,344, 1,922, 1,050 | |
| Hair `bob01` `bob02` `long01` `ponytail01` `braid01` `afro01` | 8,474, 2,248, 4,108, 5,352, 5,518, 2,192 | |
| Eyes `low-poly`, `high-poly` | 172, 2,040 | |
| `eyebrow001` to `012`, `eyelashes01` to `04` | 192, 368 | Flat cards. Our faces paint these instead |
| Teeth, tongue | 7,120, 448 | Not worth it at our size |

**There is no raincoat, long coat, scarf, bag or umbrella.** Those have to be modelled.
Fit them on the same body and copy its weights (`transfer` below).

### Things that will catch you out

- **Each outfit is one mesh.** Shirt and trousers come together. Separate by loose parts
  if you want only one.
- **Never ship MPFB's own materials.** `material_type='GAMEENGINE'` marks everything
  see-through (`BLEND`), shoes included, which draws in the wrong order in Godot. Its
  pictures are up to 4096 square and filtered. Use `material_type='NONE'` and house materials.
- **Hair is cards** with up to half its edges open. Its material needs `_cut_two`, and in a
  grey clay view it can look bald because it lies on the scalp.
- **Shoes push through the floor** by about 0.017. Lift the figure by its lowest point
  before you apply transforms.
- **Exporting with animation does not cut the skin** unless the `bake_modifiers_remove_helpers`
  line has run. It must come after the last garment.
- "More than 4 joint influences" on export is only a note. The strongest four are kept.

### Getting the pack again

```
curl -L -o mh.zip https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
python -m zipfile -e mh.zip art/makehuman
```

280,737,770 bytes, sha256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107`,
dated 14 April 2024. It is kept in the project instead of the owner's Blender folder, so
nothing about their own Blender has changed.
