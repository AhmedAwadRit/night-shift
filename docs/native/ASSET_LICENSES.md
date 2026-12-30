# Licences

Everything in the native version that somebody outside this project made. **Add a line
the moment you use something**, not at the end. CC0, public domain, MIT, BSD, Apache and
OFL are fine. Anything else goes to the lead first.

"Credit" says what we owe. CC0 owes nothing, and we thank people anyway.

## In the game

These travel inside `NightShift.exe`, so their terms apply to the game we hand out.

| What | Who made it | Licence | Version | Where it is used | Credit |
| --- | --- | --- | --- | --- | --- |
| [Godot Engine](https://godotengine.org/license) | Godot contributors | MIT | 4.8 stable | The engine itself | **Required.** The licence text has to be readable in the game. `Engine.get_license_text()` and `Engine.get_copyright_info()` return all of it, with the engine's own parts, so the credits screen can print them |

## Used to make it

These help build the game. What they produce is ours. Their code is not in the game.

| What | Who made it | Licence | Version | Used for | Credit |
| --- | --- | --- | --- | --- | --- |
| [Blender](https://www.blender.org/about/license/) | Blender Foundation | GPL-3.0-or-later. Work made with it is ours | 5.2.2 LTS | All models and animation | None owed |
| [MPFB](https://extensions.blender.org/add-ons/mpfb/) | Joel Palmius | GPLv3 for the add-on's code, CC0 for its data. Its licence says what you make with it is yours | 2.0.18 | Bodies, skeletons, skin weights | None owed |
| [MakeHuman system assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) | Data Collection AB, Joel Palmius, Jonas Hauquier | CC0. Every file says "explicitly released as CC0 in september 2020" | 14 April 2024 | Low bodies, clothes, shoes, hair to build people from. If a shape reaches the game, list it above too | None owed |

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
