# How the native version is built

Godot 4.8, GDScript, Forward+ on Vulkan. One Windows program, no browser, no server, no
connection. The browser version (tag `browser-1.0`) stays as it is and settles every
question about what the game should do.

## The shape of it

```
sim      the rules. Knows nothing about pictures, sound or time of day on the wall.
  ↑ asked what is so, told what the player wants
game     modes and choreography. Reads the player, steps the rules, passes on what happened.
  ↓ tells
view     bodies, room, street, light, floor        ui     boards, tickets, notes        audio
```

Nothing below `game` talks to anything beside it. A view never changes the rules; the
interface never looks into the 3D world, it is given screen positions.

| Folder | Holds | Instead of |
| --- | --- | --- |
| `sim/` `data/` | `Night`, `Shop`, `Save`, `Grime`, `Nav`, `Bot`, `Coach`; data as JSON | `src/sim`, `src/coach.ts` |
| `game/app.gd` | The running game: which mode is on, the save, fades, `--quiet-window` and test switches | `src/game.ts` |
| `game/modes/` | `title`, `night`, `day`, `ending`, each `enter`, `tick(real)`, `leave` | `openTitle`, `startNight`, `openDay`, `ending` |
| `game/director.gd` | What each rule event looks and sounds like, and the camera's moves | `handle`, `wantShot`, `closeUp`, `reveal` |
| `game/input.gd` | Keys, mouse, pad and touch turned into the rules' `Input`; remapping | `src/core/input.ts`, `lead`, `tap`, `under` |
| `game/settings.gd` | Everything in the settings screen, kept in `user://settings.cfg` | `src/core/settings.ts` |
| `view/stage/` | Low-resolution picture, camera, mirror, light, weather | `pipeline`, `stage`, `lighting`, `floor` |
| `view/room/` | Shell, fittings, goods on shelves, counter, till, tubes | `shell`, `fittings`, `goods`, `world` |
| `view/bodies/` | `BodyView` (one skeleton, actions, face, things in hand); a guest is two: coat above, truth below | `actor`, `people`, `creatures`, `cast` |
| `view/street/` | Road, stop, shelter, bus, passing cars | `street` |
| `view/fx/` | Coins, splashes, footprints, dust, steam | `fx` |
| `ui/` | Everything flat | `src/ui` |
| `audio/` | `Sound`, an autoload | `src/audio` |

## Time

The rules step at a fixed length, as in the browser version, however fast the picture is
drawn. Views move smoothly between steps. Bodies are posed in steps of about 15 a second
while their place in the world stays smooth. Pausing stops the rules, not the picture.

## Models that are not there yet

`view/` loads `assets/models/<group>/<id>.glb` if it exists, else
`assets/models/stand_in/<group>/<id>.glb`, a copy of the browser version's own model. The
game is therefore always complete, and gets better by itself as artists deliver. No
stand-in may be left at release; a test counts them.

## Order

1. Rules, proven identical. 2. Stand-ins for every model. 3. A whole night playable with
the bots, in the native program. 4. Day screen, saves, story, endings: parity. 5. The
visual benchmark joins. 6. Everything else replaces its stand-in.

## Testing without a player

`--night 14 --seed 4 --bot good --fast` and similar switches play the real program. The same
three bots that proved the browser version prove this one. `--shot <file> --after <seconds>`
takes a picture and leaves.
