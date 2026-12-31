"""What only the road sees: the title picture, and the shop between nights.
    python tools/native/bl.py art/shop/road.py [9x8 11x8 11x10] [ship]

The fascia with the sign box (`sign`: 5.2 x .8, the shape of the picture the game puts on it),
tiles under the windows, the shutter's box and rails, gas bottles, the outer walls, the two
inner walls the play view leaves out. Up to nine tiles wide, the dry cleaner's stands next
door, to let. In the wide shops it is ours, and one can still see whose it was."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
from room import DOOR, HALF, HIGH, LOW, SIZES, WAS_W, Coat, H, Matrix, Pix, T, flat, fine, lay, math, np, plate, ship, trial, weld
import signs
import walls
from front import ALU, GREEN

ROOF, CEIL = 3.74, 3.1
NEXT = 11.1


def fascia(w):
    o = [T.slab('board', (-.25, w + .25), (2.67, 3.6), (-.3, -.05), bevel=.01)]
    o.append(T.slab('coping', (-.32, w + .32), (3.6, ROOF), (-.42, .3), bevel=.012))
    o.append(T.slab('soffit', (-.25, w + .25), (2.63, 2.675), (-.36, -.05), bevel=.006))
    o.append(T.slab('case', (1.86, 7.14), (2.75, 3.58), (-.44, -.3), bevel=.014))
    for x in (2.5, 6.5):
        o.append(T.slab('strut', (x - .02, x + .02), (3.56, 3.64), (-.4, -.3)))
    # The shutter's box, its rails, and a wedge that has held it since before Odete.
    o.append(T.slab('hood', (DOOR - 1.16, DOOR + 1.16), (2.36, 2.64), (-.43, -.18), bevel=.02))
    for s in (-1, 1):
        o.append(T.slab('guide', (DOOR + s * 1.06 - .035, DOOR + s * 1.06 + .035), (0, 2.38), (-.26, -.185), bevel=.006))
    # Rain goes down this.
    x = w + .12
    o.append(H.tube('drain', [T.at(x, 3.55, -.2), T.at(x, 3.35, -.27), T.at(x, .2, -.27), T.at(x, .08, -.36)], .036, seg=6))
    for h in (.7, 1.9, 3.0):
        o.append(T.slab('clip', (x - .05, x + .05), (h, h + .03), (-.31, -.16)))
    # An old burglar alarm: nobody has the code.
    o.append(T.slab('alarm', (.24, .5), (2.98, 3.3), (-.38, -.3), bevel=.016))
    return o


def bottles(w):
    o = []
    for i in range(3):
        o.append(H.lathe(f'gas{i}', [(0, .02), (.15, .02), (.16, .05), (.16, .46), (.13, .54), (.07, .575), (.07, .64), (0, .64)], 10, at=T.at(w - .5 - i * .37, 0, -.5)))
    a, b = w - 1.44, w - .3
    for h in (.06, .42, .78):
        o.append(T.slab('cage', (a, b), (h, h + .026), (-.73, -.704)))
        for x in (a, b):
            o.append(T.slab('cage', (x - .013, x + .013), (h, h + .026), (-.72, -.18)))
    for i in range(9):
        x = a + (b - a) * i / 8
        o.append(T.slab('cage', (x - .009, x + .009), (0, .8), (-.728, -.71)))
    return o


def neighbour():
    """The dry cleaner's, x 9.25 to 11.1: shut, stripped and to let."""
    o = [T.slab('house', (WAS_W + .27, NEXT), (0, 3.2), (-.1, 7.9)), T.slab('house2', (WAS_W + .27, NEXT + .06), (3.2, 3.3), (-.22, 7.95), bevel=.01)]
    o.append(T.slab('name', (WAS_W + .3, NEXT), (2.5, 3.12), (-.2, -.1), bevel=.008))
    o.append(T.slab('frame2', (WAS_W + .27, WAS_W + .37), (0, 2.5), (-.2, -.1), bevel=.008))
    o.append(T.slab('frame2', (NEXT - .1, NEXT), (0, 2.5), (-.2, -.1), bevel=.008))
    return o


def outside(w, d):
    """Walls as the road knows them: rendered, painted once, wet at the foot."""
    p = Pix(64, 64, '#4a5a54')
    y, x = np.mgrid[0:64, 0:64]
    n = P.noise(np.dstack([x / 64, y / 64, 0 * x]), .22, 3)
    for k, c in ((.62, '#43524d'), (.75, '#3d4b46')):
        p.a[n > k, :3] = H.rgb(c)
    p.a[(y > 54) & (n + (y - 54) / 14 > .8), :3] = H.rgb('#2e3b38')
    p.rect(0, 60, 64, 4, '#28322f')
    m = H.mat('render', p)
    o = []
    hi = 3.62
    for q, L in (([(w + .22, 0, -.05), (w + .22, 0, d + .2), (w + .22, hi, d + .2), (w + .22, hi, -.05)], d), ([(-.22, 0, d + .2), (-.22, 0, -.05), (-.22, hi, -.05), (-.22, hi, d + .2)], d), ([(w + .22, 0, d + .2), (-.22, 0, d + .2), (-.22, hi, d + .2), (w + .22, hi, d + .2)], w)):
        o.append(plate('outer', [q[1], q[0], q[3], q[2]] if False else q, m, ((0, 0), (L / 1.5, 0), (L / 1.5, 1), (0, 1))))
    # The ceiling as the road and its puddles see it. Above the lamps (3.05), or it would shut them out.
    c = Pix(16, 16, '#66796f')
    c.rect(0, 0, 16, 1, '#4d5f56').rect(0, 0, 1, 16, '#4d5f56')
    o.append(plate('over', [(0, CEIL, 0), (w, CEIL, 0), (w, CEIL, d), (0, CEIL, d)], H.mat('over_emit', c), ((0, 0), (w / .6, 0), (w / .6, d / .6), (0, d / .6))))
    m = flat('above', '#8d9b8c')
    o.append(plate('above', [(w, HIGH, d), (0, HIGH, d), (0, CEIL, d), (w, CEIL, d)], m))
    o.append(plate('above', [(w, HIGH, 0), (w, HIGH, d), (w, CEIL, d), (w, CEIL, 0)], m))
    o.append(plate('above', [(0, HIGH, d), (0, HIGH, 0), (0, CEIL, 0), (0, CEIL, d)], m))
    return o


def under_windows(w):
    a, b = H.mat('riser', signs.riser()), H.mat('riser_old', signs.riser_cleaner())
    o = []
    for x0, x1, m, L in ((-.2, 3.1, a, 16 / 42), (5.3, min(w, WAS_W) + .2, a, 16 / 42)) + (((WAS_W + .2, 11.2, b, 12 / 42),) if w > WAS_W else ()):
        o.append(plate('riser', [(x1, 0, -.172), (x0, 0, -.172), (x0, LOW, -.172), (x1, LOW, -.172)], m, ((0, 0), ((x1 - x0) / L, 0), ((x1 - x0) / L, 1), (0, 1))))
    return o


def build(w, d):
    solid = fascia(w) + bottles(w) + (neighbour() if w <= WAS_W else [])
    s = Coat(solid, 40, T, rays=10, reach=.2)
    g, a = fine(GREEN, 4), fine(ALU, 4)
    s.paint(g, 10, s.of('board', 'coping', 'soffit', 'strut'), form=2.4, contact=3, edge=3, dither=0)
    ribs = s.of('board') & (s.ny > .5)
    s.line(g, 7.5, ribs & (np.mod(np.floor(s.px(s.gx)), 8) == 0))
    s.line(g, 11.6, ribs & (np.mod(np.floor(s.px(s.gx)), 8) == 1))
    s.line(g, 6.8, ribs & (np.mod(np.floor(s.px(s.gx)), 8) > 1) & (s.blotch(.35, 4) > .66) & (s.z < 3.1))        # what runs down from the letters' feet
    s.paint(a, 10, s.of('case', 'hood', 'guide'), form=3, contact=3, edge=3, dither=0)
    s.line(a, 7, s.of('hood') & (s.ny > .5) & (np.abs(s.z - 2.5) < .014))
    s.line('wood', 3, s.of('hood') & (s.ny > .5) & (s.z < 2.42) & (s.blotch(.08, 5) > .6))
    s.paint(g, 14, s.of('drain', 'clip'), form=2.6, contact=2, edge=1, dither=0)
    s.paint('bone', 2, s.of('alarm'), form=.8, contact=.8, edge=.7, dither=0)
    s.line('red', 3, s.of('alarm') & (np.abs(s.z - 3.06) < .025) & (np.abs(s.gx - .37) < .05))
    for i, c in enumerate(('navy', 'amber', 'navy')):
        s.paint(c, (3.2, 1.7, 3.2)[i], s.of(f'gas{i}'), form=1.2, contact=1, edge=.4, dither=0)
        s.paint('slate', 3, s.of(f'gas{i}') & (s.z > .57), form=.8, dither=0)
    s.paint(a, 11, s.of('cage'), form=2, contact=2, edge=0, dither=0)
    if w <= WAS_W:
        r = ['#141b1b', '#202a29', '#2d3937', '#3b4845', '#4a5753', '#5d6a65']
        s.paint(r, 2.8, s.of('house', 'house2', 'name', 'frame2'), form=.8, contact=1, edge=.7, dither=0)
        brick = s.of('house') & (np.abs(s.nx) > .5)
        s.line(r, 1.4, brick & ((np.mod(np.floor(s.px(s.z)), 4) == 0) | (np.mod(np.floor(s.px(s.gz)) + 5 * (np.floor(s.px(s.z) / 4) % 2), 10) == 0)))
    s.done('road')
    out = solid + under_windows(w)
    R = Papers('road_papers', signs.sheet_road())
    out.append(R.upright('gas_sign', 'gas', T.at(w - .87, .62, -.735), face=180, w=.42, h=.22))
    if w <= WAS_W:
        q = Pix(8, 8, '#39443f')
        for y in (0, 4):
            q.rect(0, y, 8, 1, '#56635d').rect(0, y + 3, 8, 1, '#252e2b')
        out.append(plate('slats', [(NEXT - .1, 0, -.13), (WAS_W + .37, 0, -.13), (WAS_W + .37, 2.5, -.13), (NEXT - .1, 2.5, -.13)], H.mat('slats', q), ((0, 0), (8, 0), (8, 13), (0, 13))))
        out.append(R.upright('ghost', 'ghost', T.at((WAS_W + .3 + NEXT) / 2, 2.81, -.205), face=180, w=1.76, h=.56))
        out.append(R.upright('to_let', 'to_let', T.at(10.3, 1.55, -.14), face=180, w=.72, h=.58, roll=2))
    else:
        out.append(R.upright('ghost', 'ghost', T.at(10.1, 3.12, -.305), face=180, w=1.9, h=.62))
    back, _ = walls.skin('dado', w, d, back=True)
    face = plate('sign', [(7.1, 2.79, -.446), (1.9, 2.79, -.446), (1.9, 3.54, -.446), (7.1, 3.54, -.446)], H.mat('board_emit', color='#e8dcc0'))
    return [weld(out, 'street_side', origin=(0, 0, 0)), weld(outside(w, d), 'outer', origin=(0, 0, 0)), back, face]


for size in [a for a in H.args if a in SIZES] or ['9x8']:
    H.begin()
    print('ROAD', size, (ship if 'ship' in H.args else trial)('front_' + size, build(*SIZES[size])))
