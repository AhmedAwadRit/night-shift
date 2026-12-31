"""The coffee machine on its cabinet.   python tools/native/bl.py art/fixtures/coffee.py [ship]

From the depot's canteen, which closed. It used to make six things; all the buttons but one are
taped over. `lamp` and `bar` are coloured by the game (doings.gd): red, amber, green, and how far
the cup is. `bar` grows from its left end."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
TOP = .91
FRONT = .19                          # the head's face, and the button column's
BROWN = ['#24140d', '#3d2316', '#5a3522', '#784a2f', '#96633f', '#b98657']


def cabinet():
    s = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)
    o = [s('plinth', (-.4, .4), (.0, .09), (-.37, .33))]
    o.append(s('carcass', (-.43, .43), (.08, .86), (-.39, .355), bevel=.008))
    o.append(s('dark', (.02, .4), (.12, .83), (.354, .3565)))
    top = [s('worktop', (-.46, .46), (.864, TOP), (-.42, .42), bevel=.012)]

    def door(x0, x1):
        q = [s('door', (x0, x1), (.115, .84), (.36, .378), bevel=.004)]
        for a, b, c, d in ((x0, x0 + .062, .115, .84), (x1 - .062, x1, .115, .84), (x0 + .062, x1 - .062, .115, .185), (x0 + .062, x1 - .062, .77, .84)):
            q.append(s('stile', (a, b), (c, d), (.376, .392), bevel=.004))
        return q
    left, right = door(-.415, -.004), door(.004, .415)
    for q in left:
        o.append(q)
    for q in right:                                             # it does not shut: the hinge has pulled
        o.append(bent(q, (.415, .4, .36), T, turn=11, roll=1.2))
    h = [s('handle', (-.062, -.04), (.5, .62), (.402, .418), bevel=.005)]
    h += [s('handle', (-.058, -.044), (a, a + .016), (.388, .406)) for a in (.51, .594)]
    g = [s('handle', (.04, .062), (.5, .62), (.402, .418), bevel=.005)] + [s('handle', (.044, .058), (a, a + .016), (.388, .406)) for a in (.51, .594)]
    return o, top, h + [bent(q, (.415, .4, .36), T, turn=11, roll=1.2) for q in g]


def machine():
    s = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)
    o = [s('body', (-.315, .315), (TOP + .012, 1.32), (-.33, .09), bevel=.01)]
    o.append(s('recess', (-.13, .3), (.955, 1.3), (.088, .094)))
    o.append(s('column', (-.325, -.135), (TOP + .012, 1.31), (.05, FRONT - .006), bevel=.012))
    o.append(H.prism('head', [(-FRONT, 1.3), (.335, 1.3), (.335, 1.47), (.3, 1.5), (-.11, 1.5), (-.165, 1.488), (-FRONT, 1.462)], .664, face='side', bevel=.006))
    for x in (-.29, .29):
        for z in (-.29, .05):
            o.append(H.lathe('foot', [(.024, 0), (.024, .016)], 8, at=T.at(x, TOP, z)))
    # the tray under the spouts, and what drips through it
    o.append(s('tray', (-.13, .325), (TOP, .938), (.06, .36), bevel=.006))
    for i in range(7):
        z = .098 + i * .037
        o.append(s('grid', (-.115, .31), (.938, .9495), (z, z + .017)))
    # the group the coffee comes out of
    o.append(s('group', (-.055, .055), (1.255, 1.305), (.1, .24), bevel=.008))
    for x in (-.024, .024):
        o.append(H.tube('spout', [T.at(x, 1.27, .2), T.at(x, 1.245, .2), T.at(x * .8, 1.236, .2)], .011, seg=6))
    o.append(H.tube('lever', [T.at(0, 1.283, .235), T.at(-.01, 1.279, .29), T.at(-.02, 1.262, .35)], [.012, .013, .017], seg=6))
    # steam for the milk, and the cloth that is always round it
    o.append(H.tube('wand', [T.at(.29, 1.31, .15), T.at(.297, 1.26, .2), T.at(.303, 1.13, .275), T.at(.296, 1.03, .3)], .0105, seg=5))
    o.append(H.lathe('cloth', [(.012, 0), (.034, .01), (.026, .045), (.032, .075), (.012, .095)], 7, at=T.at(.301, 1.09, .285), squash=.75))
    # louvres on the side the customers see
    for i in range(4):
        o.append(s('louvre', (.312, .324), (1.0 + i * .06, 1.024 + i * .06), (-.27, -.04), bevel=.003))
    # beans
    o.append(H.lathe('collar', [(.135, 0), (.135, .02), (.122, .026)], 12, at=T.at(-.15, 1.498, -.14)))
    o.append(H.lathe('beans', [(.115, 0), (.128, .05), (.09, .066), (0, .078)], 10, at=T.at(-.15, 1.522, -.14)))
    o.append(H.lathe('lid', [(.05, 0), (.143, .004), (.143, .016), (.03, .024), (.03, .036), (0, .038)], 12, at=T.at(-.15, 1.606, -.14)))
    # cups on the warm top, mouths down
    for x, z, n in ((.1, -.18, 4), (.215, -.12, 3), (.21, -.245, 5)):
        p = [(.05, 0), (.052, .014)]
        for k in range(n):
            p += [(.049, .014 + k * .021), (.0515, .018 + k * .021), (.0515, .03 + k * .021)]
        e = .03 + (n - 1) * .021
        p += [(.036, e + .05), (.032, e + .052), (0, e + .046)]
        o.append(H.lathe('cups', p, 9, at=T.at(x, 1.5, z)))
    # on the cabinet, either side
    o.append(H.lathe('tin', [(.047, 0), (.047, .1), (.05, .103), (.05, .115), (.042, .115), (.042, .06), (0, .06)], 10, at=T.at(.4, TOP, .02)))
    for i, (a, b) in enumerate(((.5, .02), (2.2, .024), (3.7, .018), (5.2, .025))):
        o.append(H.tube('stick', [T.at(.4, TOP + .07, .02), T.at(.4 + math.cos(a) * b, TOP + .175 + i * .006, .02 + math.sin(a) * b)], .006, seg=4))
    o.append(H.lathe('jar', [(.046, 0), (.05, .01), (.05, .1), (.036, .115), (.036, .13), (0, .133)], 10, at=T.at(.4, TOP, .2)))
    return o


def coat_wood(o, near):
    s = Coat(o, BIG, T, near=near, rays=20, reach=.12)
    f = fine(BROWN, 4)
    w = s.of('carcass', 'door', 'stile')
    i, k, _ = s.boards(.055, seed=5)
    grain = (s.blotch(.02, 3) - .5) * .0 + np.where(np.mod(np.floor(s.px(s.along) + 5 * s.blotch(.25, 2)), 5) == 0, -1.2, 0)
    s.paint(f, 10.4 + k * .9 + grain, w, form=3.0, contact=6, edge=3, dither=0)
    s.paint(f, 11.6 + grain, s.of('stile'), form=3.0, contact=5, edge=3.4, dither=0)
    s.line(f, 6.5, w & (s.z < .15) & (s.blotch(.07, 4) > .4))                                       # the mop
    # milk, down the left door, since before the canteen closed
    d = s.of('door', 'stile') & (s.ny < -.7) & (np.abs(s.gx + .2 + .012 * np.sin(s.z * 22)) < .014) & (s.z > .3 + .1 * s.blotch(.03, 6))
    s.line('putty', 2.4, d)
    s.wear(f, 17, .4, s.of('stile'), scale=.06, seed=4)
    s.paint('slate', .6, s.of('plinth', 'dark'), form=.4, dither=0)
    s.done('coffee_cabinet')


def coat_top(o, near):
    s = Coat(o, BIG, T, near=near, rays=20, reach=.12)
    e = np.minimum(.46 - np.abs(s.gx), .42 - np.abs(s.gz))
    lam = s.on & (s.nz > .8) & (e > .03)
    s.paint('wood', 3.6, form=1.0, contact=1.6, edge=1.2, dither=0)
    s.paint(['#4a4438', '#8a8371', '#b1aa94', '#d2ccb4', '#ebe6d2'], 2.0 + (s.blotch(.2, 3) - .5) * .5, lam, form=0, contact=2.0, edge=0, dither=.5)
    for x, z, r in ((-.24, .3, .05), (-.37, .24, .047), (-.34, .33, .05)):
        s.ring(s.gx - x, s.gz - z, r, lam, 'wood', 2.5, w=1.6, seed=x * 9)
    s.line('wood', 1.8, lam & (np.hypot(s.gx + .02, (s.gz - .385) * 1.6) < .05 + .03 * s.blotch(.03, 6)))
    s.done('coffee_top')


def coat_machine(o):
    s = Coat(o, SMALL, T, rays=16, reach=.08, density_=None) if False else Coat(o, SMALL, T, rays=16, reach=.08)
    m = fine('slate', 4)
    b = s.of('body')
    s.paint(m, 15.5, b, form=4.2, contact=6, edge=3.5, dither=0)
    s.line(m, 13.6, b & (np.abs(s.nx) > .8) & (np.mod(np.floor(s.px(s.z)), 7) == 0) & (s.blotch(.2, 3) > .5))
    s.paint(m, 5, s.of('recess'), form=1, contact=4, edge=0, dither=.4)
    s.line(m, 8.5, s.of('recess') & (s.z > 1.05) & (s.blotch(.05, 5) > .68))                          # splashed
    c = s.of('column')
    s.paint(m, 9.5, c, form=3, contact=4, edge=3.5, dither=0)
    h = s.of('head')
    s.paint('orange', 3.0, h, form=.9, contact=1.4, edge=.9, dither=0)
    s.line('orange', 3.95, h & (s.nz > .7) & (s.blotch(.12, 4) > .62))
    s.line('orange', 1.2, h & (s.nz > .7) & (np.hypot(s.gx + .15, s.gz + .14) < .15))
    s.wear('orange', 5, .3, h, scale=.05, seed=6)
    s.line('slate', 3, h & (s.ny < -.7) & (np.hypot(s.gx - .3, s.z - 1.31) < .022))                   # chipped to the metal
    s.paint('slate', 1.2, s.of('foot', 'lever'), form=1, edge=1, dither=0)
    s.paint(m, 12.5, s.of('tray'), form=3, contact=5, edge=3.5, dither=0)
    s.line('wood', 1.2, s.of('tray') & (s.nz > .8) & (np.abs(s.gx - .1) < .19) & (s.gz > .08) & (s.gz < .34))
    s.paint(m, 13.5, s.of('grid'), form=2.4, contact=2, edge=2.5, dither=0)
    s.paint(m, 7.5, s.of('group'), form=3, contact=3, edge=4, dither=0)
    s.paint(m, 16.5, s.of('spout', 'wand', 'collar'), form=4.5, contact=3, edge=0, dither=0)
    s.line('wood', 1.5, s.of('spout') & (s.z < 1.25))
    s.paint('bone', 3, s.of('cloth'), form=1.2, contact=1.4, edge=.6, dither=.4)
    s.line('red', 3, s.of('cloth') & (np.mod(np.floor(s.px(s.z)), 5) == 0))
    s.paint(m, 12, s.of('louvre'), form=5, contact=3, edge=2, dither=0)
    k = s.of('beans')
    s.paint('wood', 1.6 + (s.blotch(.022, 5) - .5) * 2.6, k, form=1.2, contact=.6, edge=0, dither=0)
    s.paint('slate', 1.4, s.of('lid'), form=1.4, contact=.8, edge=1.2, dither=0)
    p = s.of('cups')
    s.paint('cream', 2.9, p, form=1.3, contact=1.3, edge=.5, dither=0)
    s.line('cream', 1.5, p & (np.abs(s.nz) < .5) & (np.mod(np.floor((s.z - 1.514) / .021 * 2), 2) == 0) & (s.z < 1.5 + .1) & (s.blotch(.5, 1) >= 0) & (s.hi < 1.2))
    t = s.of('tin')
    s.paint('water', 1.4, t, form=1.4, contact=1, edge=1, dither=0)
    s.line('bone', 3, t & (np.abs(s.z - .965) < .018) & (np.abs(s.nz) < .5))
    s.paint('wood', 5, s.of('stick'), form=.7, edge=0, dither=0)
    j = s.of('jar')
    s.paint('bone', 3.2, j, form=1.2, contact=1, edge=.8, dither=0)
    s.line('slate', 3.4, j & (s.z > 1.012))
    s.line('water', 2.4, j & (np.abs(s.z - .955) < .012))
    s.done('coffee_machine')


def hopper():
    p = Pix(24, 12)
    p.a[:] = (190, 220, 205, 26)
    p.a[:, 3:5] = p.a[:, 14:15] = (235, 255, 240, 90)
    p.a[:2] = (220, 245, 230, 70)
    v, f, uv = [], [], []
    n = 12
    for i in range(n + 1):
        a = math.tau * i / n
        for r, h in ((.127, 1.522), (.139, 1.606)):
            v.append(T.at(-.15 + r * math.sin(a), h, -.14 + r * math.cos(a)))
    for i in range(n):
        f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        uv += [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)]
    return H.mesh('hopper', v, f, uvs=uv, mat=H.mat('hopper_glass', p))


def build():
    H.begin()
    wood, top, handles = cabinet()
    m = machine() + handles
    for q in handles:
        q.name = 'lid'
    coat_machine(m)
    coat_top(top, m)
    coat_wood(wood, top)
    face = Papers('coffee_fascia', dict(fascia=prints.fascia()))
    paper = Papers('coffee_papers', prints.coffee_sheet())
    ps = [face.upright('fascia', 'fascia', T.at(0, 1.381, FRONT + .001), w=.648, h=.156)]
    ps.append(paper.upright('buttons', 'buttons', T.at(-.23, 1.12, FRONT - .005), w=.176, h=.3))
    ps.append(paper.upright('plate', 'plate', T.at(.3155, .97, -.15), face=90, w=.13, h=.05))
    ps.append(paper.carton('lids', .1, .14, .13, 'cups', 'cups_top', at=T.at(-.4, TOP, .12)))
    ps.append(paper.carton('sugar', .1, .09, .07, 'sugar', at=T.at(-.4, TOP, -.12)))
    note = weld([paper.upright('only', 'only', T.at(-.205, .5, .394), w=27 / SOUTH[0] * .72, h=19 / SOUTH[1] * .86, roll=1.5)], 'once_only', origin=(0, 0, 0))
    glow = H.mat('coffee_lamp_emit', color='#d98a1c')
    lamp = weld([H.lathe('lamp', [(.03, 0), (.027, .012), (.014, .02), (0, .022)], 8, mat=glow)], 'lamp')
    lamp.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    lamp.location = T.at(.235, 1.405, FRONT + .001)
    bar = H.mesh('bar', [(0, 0, -.017), (.3, 0, -.017), (.3, 0, .017), (0, 0, .017)], [(0, 1, 2, 3)], mat=glow)
    bar.location = T.at(-.12, 1.405, FRONT + .003)
    return [weld(wood + top + m + ps, 'coffee'), note, weld([hopper()], 'hopper'), lamp, bar, H.empty('light_0', T.at(.02, 1.2, .34))], slots('coffee')


if __name__ == '__main__':
    fixed, marks = build()
    bpy.context.view_layer.update()
    print(H.stats(fixed + marks))
    cup = stock('coffee', [('coffee', 1)])
    peek('coffee', fixed + cup, [Shot('play', k=6), Shot('turned', yaw=118, k=6), Shot('front', (0, 0, 1.25), 16, 18, .95, 4, 128, 1.15), Shot('side', (0, 0, 1.2), 60, 25, .95, 4, 128, 1.15)])
    for q in cup:
        bpy.data.objects.remove(q)
    (ship if 'ship' in ARGS else trial)('coffee', fixed + marks)
