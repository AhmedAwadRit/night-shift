"""The three walls you have to pay for.   python tools/native/bl.py art/shop/styles.py [metro azulejo panel] [ship]

wall_<style>_<size>.glb takes the place of `wall` in shell_<size>, back_<style>_<size>.glb that
of `back_wall` in front_<size>. Same origin, same three materials. See native/view/room/shell.gd."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
from room import OUT, SIZES, H, trial
import walls

for style in [a for a in H.args if a in walls.STYLES] or ['metro', 'azulejo', 'panel']:
    for size, (w, d) in SIZES.items():
        for name, back in (('wall', False), ('back', True)):
            H.begin()
            o, _ = walls.skin(style, w, d, back=back)
            s = H.export(f'{OUT}/{name}_{style}_{size}.glb', [o]) if 'ship' in H.args else trial(f'{name}_{style}_{size}', [o])
            print('WALL', style, size, name, s['tris'], s['inside_out'])
