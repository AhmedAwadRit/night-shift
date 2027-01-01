# Licences

Everything in the native version that somebody outside this project made. **Add a line
the moment you use something**, not at the end. CC0, public domain, MIT, BSD, Apache and
OFL are fine. Anything else goes to the lead first.

"Credit" says what we owe. CC0 owes nothing, and we thank people anyway.

## In the game

These travel inside `NightShift.exe`, so their terms apply to the game we hand out.

| What | Who made it | Licence | Version | Where it is used | Credit |
| --- | --- | --- | --- | --- | --- |
| [Godot Engine](https://godotengine.org/license) | Godot contributors | MIT | 4.8 stable | The engine itself | **Required.** Its licence has to be readable in the game, along with those of the parts inside it. `Engine.get_license_text()`, `Engine.get_copyright_info()` (104 entries) and `Engine.get_license_info()` (19 whole licences) return all of it for the credits screen |
| [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next) | Its project authors | OFL 1.1 | 2.001 | `native/assets/fonts` | **Required**, see below |
| [Galmuri](https://github.com/quiple/galmuri) 7, 9, 11, 11 Bold, 14 | Lee Minseo (quiple) | OFL 1.1. Trimmed by us to the letters we need, which it allows: it reserves no name | 2.404 | `native/assets/fonts` | **Required**, see below |
| [Kalam](https://fonts.google.com/specimen/Kalam) | Indian Type Foundry | OFL 1.1 | 2.001 | `native/assets/fonts` | **Required**, see below |
| [Playwrite PT](https://github.com/TypeTogether/Playwrite) | The Playwrite project authors | OFL 1.1 | 1.003 | `native/assets/fonts` | **Required**, see below |
| 172 recorded sounds, out of [FSD50K](https://zenodo.org/records/4060432) | 110 people of freesound.org | CC0 1.0, every one of them | | Cut and mixed into `native/assets/audio`. Each clip with its maker, link and use: `audio/outside/sources.json` | None owed. The names to thank are under `by` in that file |
| [MakeHuman](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) low body `male1591`, and the full body as the dummy our clothes are fitted on | Data Collection AB, Joel Palmius, Jonas Hauquier | CC0 | 14 April 2024 | Under our people, moved bone by bone to our own proportions: `art/people/flesh.py` | None owed |

**What the credits screen owes.** The OFL wants its text and the copyright line to go wherever the letters go, where a
player can read them. The texts are whole, in `native/assets/fonts/licences/`, and the export takes `*.txt` along. So
the screen has to let a player read those texts and Godot's own, not only the names. When I looked (30 December,
`native/ui/screens/credits.json`, still being made) it named four families and showed no licence text. The fifth,
Departure Mono, is in the folder but no script or scene uses it: take the file out of the game and its line out of here, or name it.

## Used to make it

These help build the game. What they produce is ours. Their code is not in the game.

| What | Who made it | Licence | Version | Used for | Credit |
| --- | --- | --- | --- | --- | --- |
| [Blender](https://www.blender.org/about/license/) | Blender Foundation | GPL-3.0-or-later. Work made with it is ours | 5.2.2 LTS | All models and animation | None owed |
| [MPFB](https://extensions.blender.org/add-ons/mpfb/) | Joel Palmius | GPLv3 for the add-on's code, CC0 for its data. Its licence says what you make with it is yours | 2.0.18 | Bodies, skeletons, skin weights | None owed |
| [MakeHuman system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) | Data Collection AB, Joel Palmius, Jonas Hauquier | CC0. Every file says "explicitly released as CC0 in september 2020" | 14 April 2024 | Clothes, shoes and hair to measure and learn from. If another shape of theirs reaches the game, list it above too | None owed |
| [glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) | The Khronos Group | Apache-2.0 | 2.0.0-dev.3.10 | `tools/native/gltf/check.mjs` | None owed |
| [glTF-Transform](https://github.com/donmccurdy/glTF-Transform) core, with property-graph 4.1.0 | Don McCurdy | MIT | 4.5.1 | The same | None owed |
| [Pillow](https://github.com/python-pillow/Pillow), [NumPy](https://github.com/numpy/numpy), [SciPy](https://github.com/scipy/scipy), [fontTools](https://github.com/fonttools/fonttools) | Their contributors | MIT-CMU, BSD-3-Clause, BSD-3-Clause, MIT | 12.2.0, 2.4.6, 1.17.1, 4.66.0 | Pixel art, shapes, sound, letters | None owed |
| [soundfile](https://github.com/bastibe/python-soundfile) with [libsndfile](https://github.com/libsndfile/libsndfile), [Matplotlib](https://github.com/matplotlib/matplotlib) | Their contributors | BSD-3-Clause, LGPL-2.1-or-later, Matplotlib licence (BSD-style) | 0.14.0, 1.2.2, 3.11.2 | Reading and writing sound files, and drawing them, while the sounds are made. None of it is in the game | None owed |
| The QOA sound format, after its [public description](https://qoaformat.org/) | Dominic Szablewski | Format open to all. The encoder in `audio/lib/qoa.py` is our own | | How the sounds are packed | None owed |
| [blender-image-to-3d](https://github.com/majidmanzarpour/blender-game-skills) | Majid Manzarpour | MIT | `f5a1a73` | Measuring models against pictures. `.claude/skills`, not in git | None owed |
| [prop-artist, hard-surface, vehicle-artist, character-artist](https://github.com/arjun988/blender-skills) | blender-skills contributors | MIT | `7867ac6` | Reading for the modellers. `.claude/skills`, not in git. Our rules added on top | None owed |

## Movement

**CMU motion library** ([recordings](https://github.com/una-dinosauria/cmu-mocap), made at Carnegie
Mellon University, `mocap.cs.cmu.edu`). Their own terms, not one of the usual licences: free to
copy, change and redistribute, and to include in products that are sold; the data itself
may not be resold, even converted. **The lead has allowed it for our rig (30 December 2026), on these
conditions:**

1. Only as a layer inside our own finished actions. A recording is never shipped as a
   motion file of its own.
2. This line goes in the game's credits, word for word:

   > The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

3. Every recording used is listed here by its number, before the action is committed.

Measuring or studying a recording is not "using" it and needs no line.

| Recording | Its title | Our action | What was taken from it |
| --- | --- | --- | --- |
| *none yet* | | | |
