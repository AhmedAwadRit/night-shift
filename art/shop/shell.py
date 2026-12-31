"""The room itself.   python tools/native/bl.py art/shop/shell.py [9x8 11x8 11x10] [ship]

Names the game looks for are in native/view/room/shell.gd: door_l, door_r, clock_hour,
clock_minute, curtain_*, poster_*, and the materials wall_paint, wall_tile, wall_trim. All of
those that move are the root's own children. `wall` is the starting style; the other three are
models of their own, made by styles.py, and take its place."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
from room import SIZES, H, T, ship, trial
from peek import Shot, peek
import front
import hang
import walls

for size in [a for a in H.args if a in SIZES] or ['9x8']:
    H.begin()
    w, d = SIZES[size]
    wall, _ = walls.skin('dado', w, d)
    still, leaves = front.build(w)
    more, strips = hang.build(w, d)
    everything = [wall, *still, *more, *leaves, *strips]
    print('ROOM', size, (ship if 'ship' in H.args else trial)('shell_' + size, everything))
    if 'look' in H.args:
        t = [(x, -z, 2.68, 11) for x in (3.0, 7.1) for z in (2, 6)]
        peek(size, everything, [Shot('play', T.at(w / 2 - .25, .6, d / 2 - .55), k=2, view=8.3, wide=14.7)], lights=t, out=os.environ.get('LOOK') or None)
