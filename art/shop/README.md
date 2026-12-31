# The building

Everything stands where it stands in the game: x right, h up, z towards the camera, the room's
north-west corner on the floor at zero. `room.py` says how and holds the sizes; it stands on
`art/fixtures/kit.py`.

    python tools/native/bl.py art/shop/shell.py   [9x8 11x8 11x10] ship    shell_<size>.glb
    python tools/native/bl.py art/shop/road.py    [sizes] ship             front_<size>.glb
    python tools/native/bl.py art/shop/styles.py  [metro azulejo panel] ship
    python tools/native/bl.py art/shop/ceiling.py [sizes] ship             ceiling_<size>.glb
    python native/assets/textures/make_floors.py  [kind ...]               floor_<kind>.png
    python tools/native/gd.py import               the game reads imported copies: without this it shows the old ones

Without `ship` a model goes to `review/`. The dado is the wall inside `shell_` and `front_`;
the three walls one pays for are files of their own that take its place.

| File | Draws |
| --- | --- |
| `walls.py` | all four walls, inside and from the road; the tile that does not match, the one that fell |
| `front.py` | shopfront from both sides, leaves, header box, papers in the window, shutter |
| `hang.py` | stock doorway, strips, socket and leads, clock, extinguisher, noticeboard, posters |
| `road.py` | fascia, sign box, gutter, gas bottles, outer walls, the dry cleaner's next door |
| `signs.py` | every flat drawing |
| `ceiling.py` | tiles, tube housings, fan: seen only in the floor |

## Names the game looks for

- `wall`, `back_wall`: changed for `wall_<style>_<size>` and `back_<style>_<size>`.
- `wall_paint`, `wall_tile`, `wall_trim`: the player's three colours. Paint them in greys.
- `door_l`, `door_r` slide along x. `curtain_0` to `curtain_6` swing from the top (rotation z).
- `clock_hour`, `clock_minute` turn on the dial. `shutter` scales along y from its top; it is rolled up at .07.
- `poster_0` hides behind the first back bar, `poster_1` behind the second, `poster_2` the third.
- `sign…`: any mesh so called gets the sign the player made. 5.2 x .75.
- `eye_emit`: the red light of the door's sensor.
- `fan`: turns about its own upright axis.

## Things that cost an hour

- A wall is 32 texels a unit along and 48 up: about one drawn pixel. In the two bigger rooms the
  camera is further off and the engine takes the half-size copy, so lettering there is large or gone.
- Whatever stands still throws shadows. Anything flat below 3.05 in `front_` shuts out the tubes.
- `_emit` never gets darker than full: dim the picture (`signs.lit`).
- The shader takes most of the colour out of a floor and leaves its tone. A shape that has to be
  seen goes into blue (lighter, darker), not into the third colour.
- A thing on the ceiling shows on the floor 1.9 to the right and 3.6 nearer. Nothing beyond z 4.4 is seen.

## Whose it was

Nine by eight is the first shop. Two tiles east were the dry cleaner's: other tiles under the
window, slats overhead, the letters still legible on the board. Two tiles south were built on
later: a stub of the old back wall, the old stock doorway tiled over with what was left, plain
board overhead. The doormat is something one buys, so the room has none.
