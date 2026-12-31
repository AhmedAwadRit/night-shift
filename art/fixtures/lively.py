"""What one buys to make it nicer, and what does something.
    python tools/native/bl.py art/fixtures/lively.py [heater aquarium cat jukebox claw photobooth] [ship]

The game moves parts by name (native/view/room/doings.gd): heater `fan` · aquarium `fish_0` to
`fish_4`, nose towards the front · cat `body` with `head` inside it · jukebox `arc`, `disc` ·
claw `claw`. Each has its origin where it turns or hangs."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
S = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)      # noqa: E731
FRONT = Matrix.Rotation(math.pi / 2, 4, 'X')                      # what was up now looks at the camera side


def ball(name, at, r, seg=10, rows=6, smooth=80):
    """at and r in game axes: across, up, towards the camera."""
    p = [(math.cos(e), math.sin(e)) for e in np.linspace(-math.pi / 2, math.pi / 2, rows + 1)]
    p[0], p[-1] = (0, -1), (0, 1)
    o = H.lathe(name, p, seg, smooth=smooth)
    r = r if hasattr(r, '__len__') else (r, r, r)
    o.data.transform(Matrix.Translation(T.at(*at)) @ Matrix.Diagonal((r[0], r[2], r[1], 1)))
    return o


def facing(name, prof, seg, at, **kw):
    """A lathe whose top looks at the camera side."""
    o = H.lathe(name, prof, seg, **kw)
    o.data.transform(Matrix.Translation(T.at(*at)) @ FRONT)
    return o


# ---------------------------------------------------------------- the drying fan

def heater():
    """What the depot dried its seats with. One of the socks is somebody's own."""
    c = (0, .4, 0)
    drum = [facing('drum', [(.2, -.1), (.214, -.095), (.216, -.07), (.216, .06), (.226, .075), (.226, .09), (.214, .094), (.206, .08), (.202, -.05), (0, -.05)], 18, c)]
    drum.append(facing('motor', [(0, -.152), (.05, -.15), (.075, -.135), (.078, -.1), (0, -.1)][::1], 10, c))
    guard = []
    for r, z in ((.2, .1), (.118, .117)):
        guard.append(H.tube('guard', [T.at(r * math.sin(a), c[1] + r * math.cos(a), z) for a in np.linspace(0, math.tau, 19)], .007, seg=4, caps=False))
    for i in range(6):
        a = math.tau * (i + .5) / 6
        guard.append(H.tube('guard', [T.at(r * math.sin(a), c[1] + r * math.cos(a), z) for r, z in ((.212, .092), (.135, .118), (.03, .125))], .006, seg=4, caps=False))
    guard.append(facing('hub', [(.036, .118), (.03, .13), (0, .131)], 8, c))
    frame = []
    for x in (-1, 1):
        frame.append(H.tube('frame', [T.at(x * .243, .415, 0), T.at(x * .243, .06, 0), T.at(x * .236, .022, .03), T.at(x * .236, .018, .13)], .013, seg=6))
        frame.append(H.tube('frame', [T.at(x * .243, .06, 0), T.at(x * .236, .022, -.03), T.at(x * .236, .018, -.14)], .013, seg=6))
        k = H.lathe('knob', [(.03, 0), (.03, .014), (.018, .018), (0, .018)], 8)
        k.data.transform(Matrix.Translation(T.at(x * .218, c[1], 0)) @ Matrix.Rotation(x * math.pi / 2, 4, 'Y'))
        frame.append(k)
        for z in (-.13, .12):
            frame.append(S('foot', (x * .236 - .017, x * .236 + .017), (0, .022), (z - .02, z + .02), bevel=.004))
    frame.append(H.tube('frame', [T.at(-.243, .1, 0), T.at(.243, .1, 0)], .011, seg=5))
    frame.append(S('switch', (-.07, .07), (.075, .15), (-.03, .035), bevel=.006))
    frame.append(S('rocker', (-.02, .03), (.1, .128), (.034, .043)))
    frame.append(H.tube('handle', [T.at(x, h, 0) for x, h in ((-.095, .59), (-.09, .655), (-.07, .667), (.07, .667), (.09, .655), (.095, .59))], .013, seg=6))
    lead = [H.tube('lead', [T.at(.252 + .006 * math.sin(k * 2), .27 + .1 * math.cos(k * .8), .0 + .085 * math.sin(k * .8)) for k in range(17)], .009, seg=4)]
    sock = H.prism('sock', [(-.03, 0), (-.034, -.11), (-.028, -.15), (.004, -.172), (.05, -.176), (.066, -.158), (.056, -.14), (.03, -.128), (.026, -.1), (.03, 0)], .022, at=(0, 0, 0), bevel=.006)
    sock.data.transform(Matrix.Translation(T.at(.055, .662, .142)) @ Matrix.Rotation(math.radians(7), 4, 'Y') @ Matrix.Rotation(math.radians(5), 4, 'X'))
    cuff = S('sock', (.026, .086), (.655, .68), (-.018, .146), bevel=.006)
    peg = S('peg', (.05, .066), (.64, .7), (-.03, .03))
    coil = [H.tube('coil', [T.at(r * math.sin(a), c[1] + r * math.cos(a), -.02) for a in np.linspace(0, math.tau, 15)], .009, seg=4, caps=False, mat=H.mat('heater_coil_emit', Pix(4, 4, '#ff7a2a'))) for r in (.175,)]
    parts = drum + guard + frame + lead + [sock, cuff, peg]
    s = Coat(parts, 80, T, rays=14, reach=.1)
    f = fine(['#1b2b2c', '#33494a', '#567073', '#84a09f', '#b3cbc4', '#dcebe0'], 4)
    s.paint(f, 9.4, s.of('drum', 'motor'), form=5, contact=4, edge=4, dither=0)
    s.line('slate', .5, s.of('drum') & (np.hypot(s.gx, s.z - c[1]) < .204) & (s.gz < .085))
    s.line('wood', 2.2, s.of('drum') & (s.blotch(.05, 3) > .8) & (s.z < .36))
    s.line('amber', 3, s.of('drum') & (np.abs(s.gz + .01) < .018) & (np.hypot(s.gx, s.z - c[1]) > .21))
    s.paint('slate', 1.4, s.of('guard', 'hub'), form=1.2, contact=.6, edge=0, dither=0)
    s.line('red', 2.6, s.of('hub'))
    s.paint('slate', 1.3, s.of('frame', 'knob', 'foot', 'switch', 'handle'), form=1.6, contact=1, edge=1.2, dither=0)
    s.line('red', 3, s.of('rocker'))
    s.paint('orange', 2.4, s.of('lead'), form=1.2, contact=1, edge=0, dither=0)
    k = s.of('sock')
    s.paint('bone', 3.6, k, form=1, contact=.7, edge=.6, dither=0)
    s.line('red', 2.8, k & ((np.abs(s.z - .635) < .012) | (np.abs(s.z - .595) < .01) | (s.z < .525)))
    s.paint('wood', 4, s.of('peg'), form=.6, edge=0, dither=0)
    s.done('heater')
    fan = []
    for i in range(4):
        a = math.tau * i / 4
        q = H.surface('blade', lambda u, v: ((.024 + .044 * v + .06 * v * (1 - v)) * (u * 2 - 1) + .02 * v, (u - .5) * -.045, .03 + .155 * v), 4, 4, thick=.004)
        q.data.transform(Matrix.Rotation(a, 4, 'Y'))
        fan.append(q)
    fan.append(facing('boss', [(.045, -.02), (.045, .012), (.03, .026), (0, .027)], 10, (0, 0, 0)))
    s = Coat(fan, 80, T, rays=0)
    s.paint('bone', 3.3, s.of('blade'), form=1.4, edge=.6, dither=0)
    s.line('orange', 3, s.of('blade') & (np.hypot(s.x, s.z) > .155))                    # painted tips: this is how one sees it turn
    s.paint('slate', 2, s.of('boss'), form=1, edge=0, dither=0)
    s.done('heater_fan')
    w = weld(fan, 'fan', origin=(0, 0, 0))
    w.location = T.at(0, c[1], .055)
    return [weld(parts, 'heater'), weld(coil, 'coils'), w]


# ---------------------------------------------------------------- the fish tank

def fish(i, L, h, w, kind):
    """Nose towards the camera side. Built round its own middle."""
    rings = ((.5, .06), (.44, .42), (.28, .85), (.06, 1), (-.16, .74), (-.32, .34), (-.38, .22))
    v, f = [], []
    n = 8
    for t, k in rings:
        for j in range(n):
            a = math.tau * j / n
            v.append(T.at(w * k * math.sin(a), h * k * math.cos(a), L * t))
    for r in range(len(rings) - 1):
        f += [(r * n + j, r * n + (j + 1) % n, (r + 1) * n + (j + 1) % n, (r + 1) * n + j) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))]
    o = [H.smoothed(H.mesh('fish', v, f), 80)]
    if sum((p.normal.dot(p.center)) for p in o[0].data.polygons) < 0:
        o[0].data.flip_normals()
    tail = [(-.34, 0), (-.5, h * (1.25 if kind != 2 else .7)), (-.56 if kind != 2 else -.95, h * (1.05 if kind != 2 else 1.3)), (-.46 if kind != 2 else -.66, 0), (-.56 if kind != 2 else -.95, -h * (1.05 if kind != 2 else 1.3)), (-.5, -h * (1.25 if kind != 2 else .7))]
    fin = [(.2, h * .8), (-.02, h * (1.75 if kind == 1 else 1.4)), (-.26, h * (1.6 if kind == 1 else 1.1)), (-.2, h * .5)]
    for name, q in (('tail', tail), ('fin', fin)) + ((('fin', [(.08, -h * .8), (-.24, -h * 1.7), (-.2, -h * .5)][::-1]),) if kind == 1 else ()):
        o.append(H.mesh(name, [T.at(.002 * (1 if k % 2 else -1), y, L * z) for k, (z, y) in enumerate(q)], [tuple(range(len(q)))]))
    for x in (-1, 1):
        o.append(ball('eye', (x * w * .62, h * .22, L * .33), .0085, 5, 4))
    if kind == 4:
        for x in (-1, 1):
            o.append(H.tube('whisker', [T.at(x * .01, -.01, L * .46), T.at(x * .04, -.03, L * .56)], .003, seg=3))
    return o


def aquarium():
    """Somebody has built the stop in it, out of an ice lolly stick and patience."""
    cab = [S('carcass', (-.9, .9), (.05, .55), (-.33, .285), bevel=.006), S('plinth', (-.86, .86), (0, .055), (-.3, .25)), S('board', (-.9, .9), (.548, .58), (-.34, .34), bevel=.007)]
    cab.append(S('hole', (-.86, .86), (.09, .515), (.284, .287)))
    cab.append(S('door', (-.86, .02), (.085, .52), (.3, .318), bevel=.004))
    cab.append(S('door2', (-.2, .66), (.085, .52), (.284, .3), bevel=.004))
    for x, z in ((-.09, .318), (.56, .3)):
        cab.append(facing('grip', [(.03, 0), (.03, .004), (.02, .0045), (0, .001)], 10, (x, .31, z)))
    cab.append(H.lathe('tin', [(.045, 0), (.047, .004), (.047, .12), (.044, .125), (0, .125)], 10, at=T.at(.765, .09, .25)))
    s = Coat(cab, BIG, T, rays=18, reach=.12)
    w = fine(['#25130c', '#47271a', '#693c26', '#8b5636', '#ab7550', '#cc9b74'], 4)
    b = s.of('carcass', 'door', 'door2', 'board', 'plinth')
    grain = np.where(np.mod(np.floor(s.px(s.z) + 3 * s.blotch(.5, 2)), 7) == 0, -1.2, 0)
    s.paint(w, 9.6 + grain, b, form=3.4, contact=6, edge=3.4, dither=0)
    s.line(w, 12.4 + grain, s.of('door') & (s.ny < -.8))
    s.line(w, 10.6 + grain, s.of('door2') & (s.ny < -.8))
    s.paint(w, 12, s.of('board'), form=3, contact=5, edge=3, dither=0)
    for x, z in ((-.62, .31), (.3, .31)):                                        # water has stood here
        s.line(w, 15, s.of('board') & (s.nz > .8) & (np.hypot((s.gx - x) / 1.8, s.gz - z) < .03))
    s.line(w, 6, s.of('door', 'door2', 'carcass') & (s.z < .12 + .05 * s.blotch(.09, 5)))
    s.paint('slate', .2, s.of('hole'), form=0, edge=0, dither=0)
    s.paint('amber', 1.8, s.of('grip'), form=1, contact=.6, edge=.6, dither=0)
    s.paint('water', 2.6, s.of('tin'), form=1.2, contact=1, edge=.6, dither=0)
    s.line('amber', 3.4, s.of('tin') & (np.abs(s.z - .15) < .025))
    s.done('aquarium_wood')

    g = random.Random(8)
    nx, nz = 16, 6
    top = lambda x, z: .642 + .03 * math.sin(x * 4.1 + .5) - .05 * z + .012 * math.sin(x * 13 + z * 9)      # noqa: E731
    v = [T.at(-.85 + 1.7 * i / (nx - 1), top(-.85 + 1.7 * i / (nx - 1), -.28 + .56 * j / (nz - 1)), -.28 + .56 * j / (nz - 1)) for j in range(nz) for i in range(nx)]
    f = [(j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1) for j in range(nz - 1) for i in range(nx - 1)]
    rim = [i for i in range(nx)] + [j * nx + nx - 1 for j in range(1, nz)] + [(nz - 1) * nx + i for i in range(nx - 2, -1, -1)] + [j * nx for j in range(nz - 2, 0, -1)]
    k0 = len(v)
    v += [Vector((v[i].x, v[i].y, .598)) for i in rim]
    f += [(rim[i], rim[(i + 1) % len(rim)], k0 + (i + 1) % len(rim), k0 + i) for i in range(len(rim))]
    sand = H.smoothed(H.mesh('sand', v, f), 50)
    ins = [sand]
    for x, z, r in ((-.72, -.12, .075), (-.6, .06, .05), (.1, .17, .045), (.2, .13, .032), (.78, .1, .06)):
        ins.append(ball('stone', (x, top(x, z) + r * .3, z), (r * 1.25, r * .8, r), 7, 4, 30))
    # the stop outside, in small: a pole, a shelter, a bench
    ins.append(H.tube('pole', [T.at(-.4, .62, -.2), T.at(-.385, 1.0, -.205)], .008, seg=5))
    ins.append(S('roof', (-.3, .06), (.862, .884), (-.27, -.14), bevel=.004))
    for x in (-.28, .04):
        ins.append(S('pole', (x - .008, x + .008), (.63, .865), (-.258, -.242)))
    ins.append(S('seat', (-.25, .01), (.7, .715), (-.245, -.18)))
    for x in (-.22, -.02):
        ins.append(S('pole', (x - .007, x + .007), (.63, .7), (-.22, -.206)))
    for i, x in enumerate((.3, .38, .45, .55, .64, .7, -.8, -.86 + .04)):
        z = -.235 + .03 * (i % 2)
        h = (1.02, .9, 1.1, .96, 1.07, .84, .98, .82)[i]
        p = [T.at(x + .025 * math.sin(k * 1.3 + i), top(x, z) - .01 + (h - .64) * k / 5, z + .01 * math.cos(k + i)) for k in range(6)]
        ins.append(H.tube(f'weed{i % 2}', p, [.016, .02, .022, .02, .014, .003], seg=4, flat=.45))
    for i in range(7):                                 # low stuff in the near corner
        a = i * .9
        ins.append(H.tube('weed1', [T.at(.68 + .05 * math.cos(a), .65, .2 + .02 * math.sin(a)), T.at(.68 + .09 * math.cos(a), .72, .205 + .03 * math.sin(a)), T.at(.68 + .13 * math.cos(a), .73 + .015 * (i % 3), .21 + .035 * math.sin(a))], [.008, .014, .003], seg=3))
    s = Coat(ins, 80, T, rays=14, reach=.12)
    sd = fine(['#6f5426', '#9c7a3a', '#c4a055', '#dfc179', '#f1dda2', '#fdf2cb'], 4)
    s.paint(sd, 12 + (s.blotch(.03, 3) > .75) * -2.4, s.of('sand'), form=3, contact=5, edge=0, dither=0)
    s.paint('slate', 2.3, s.of('stone'), form=1.8, contact=1.2, edge=0, dither=.3)
    s.line('leaf', 1.8, s.of('stone') & (s.nz > .3) & (s.blotch(.05, 7) > .55))
    s.paint('slate', 3.4, s.of('pole'), form=1, contact=.6, edge=0, dither=0)
    s.paint('teal', 2.4, s.of('roof'), form=1.4, contact=1, edge=.9, dither=0)
    s.paint('orange', 2.3, s.of('seat'), form=1, contact=.8, edge=.6, dither=0)
    s.paint('leaf', 3, s.of('weed0'), form=1.6, contact=1, edge=.8, dither=0)
    s.paint('plum', 3.1, s.of('weed1'), form=1.6, contact=1, edge=.8, dither=0)
    s.line('leaf', 3.9, s.of('weed0') & (s.z > .95))
    s.done('aquarium_in')

    lid = [S('frame', (-.88, .88), (.578, .604), (-.3, .3)), S('frame', (-.88, .88), (1.198, 1.222), (.276, .3)), S('frame', (-.88, .88), (1.198, 1.222), (-.3, -.276))]
    for x in (-.88, .856):
        lid.append(S('frame', (x, x + .024), (1.198, 1.222), (-.3, .3)))
        for z in (-.3, .28):
            lid.append(S('frame', (x + .002, x + .022), (.6, 1.2), (z, z + .02)))
    lid.append(S('hood', (-.89, .89), (1.222, 1.272), (-.31, .03), bevel=.012))
    lid.append(S('flap', (-.36, .36), (1.27, 1.279), (-.24, -.04), bevel=.003))
    lid.append(H.lathe('food', [(.034, 0), (.034, .075), (.036, .078), (.036, .09), (0, .09)], 9, at=T.at(.62, 1.27, -.15)))
    lid.append(H.tube('net', [T.at(-.86, 1.282, -.21), T.at(-.5, 1.28, -.13)], .007, seg=4))
    lid.append(H.tube('net', [T.at(-.5 + .06 * math.cos(a) + .06, 1.28, -.115 + .05 * math.sin(a)) for a in np.linspace(math.pi, math.pi + math.tau, 9)], .006, seg=4, caps=False))
    lid.append(H.surface('mesh', lambda u, v: T.at(-.49 + .1 * u, 1.284 - .008 * math.sin(u * 3.14) * math.sin(v * 3.14), -.155 + .08 * v), 3, 3))
    lid.append(H.tube('hose', [T.at(.8, 1.265, .0), T.at(.85, 1.29, .08), T.at(.83, 1.2, .2), T.at(.8, 1.0, .25), T.at(.79, .7, .24)], .008, seg=4))
    lid.append(ball('snail', (-.28, .84, .298), (.022, .02, .012), 7, 5))
    lid.append(S('sole', (-.31, -.262), (.816, .826), (.29, .3), bevel=.003))
    s = Coat(lid, 72, T, rays=12, reach=.08)
    m = fine('slate', 4)
    s.paint(m, 5, s.of('frame', 'hood', 'flap'), form=3.6, contact=3, edge=4.4, dither=0)
    s.line(m, 8.4, s.of('hood') & (s.nz > .8) & (s.blotch(.12, 5) > .72))
    s.line('bone', 3, s.of('hood') & (s.nz > .5) & (s.blotch(.035, 9) > .86) & (s.gz > -.08))                   # lime, where it drips
    s.paint('red', 2.8, s.of('food'), form=1.2, contact=1, edge=.8, dither=0)
    s.line('bone', 3.6, s.of('food') & (s.z > 1.345))
    s.line('amber', 3.4, s.of('food') & (np.abs(s.z - 1.31) < .012))
    s.paint('leaf', 3, s.of('net', 'hose'), form=1, edge=0, dither=0)
    s.paint('leaf', 4, s.of('mesh'), form=.4, edge=0, dither=0)
    s.line('leaf', 2, s.of('mesh') & (np.mod(np.floor(s.px(s.gx)) + np.floor(s.px(s.gz)), 2) == 0))
    s.paint('amber', 2, s.of('snail'), form=1.2, edge=0, dither=0)
    s.line('wood', 1.4, s.of('snail') & (np.hypot(s.gx + .28, s.z - .84) < .009))
    s.paint('putty', 3.4, s.of('sole'), form=.6, edge=0, dither=0)
    s.done('aquarium_lid_two')

    paper = Papers('aquarium_papers', {k: q for k, q in prints.lively_sheet().items() if k in ('stop', 'struck', 'deep')})
    ps = [paper.upright('deep', 'deep', T.at(0, .9, -.283), w=1.71, h=.6)]
    ps.append(paper.upright('stop', 'stop', T.at(-.383, .98, -.194), w=.115, h=.13))
    ps.append(paper.upright('struck', 'struck', T.at(-.66, .7, .304), w=18 / SOUTH[0] * .8, h=11 / SOUTH[1] * .8, roll=-4))
    ps.append(S('sheetback', (-.855, .855), (.6, 1.2), (-.296, -.286), mat=H.mat('aquarium_roll', Pix(4, 4, ('putty', 2)))))
    glow = S('tube', (-.8, .8), (1.206, 1.22), (-.2, -.12), mat=H.mat('aquarium_tube_emit', Pix(4, 4, '#dffcff')))
    p = Pix(64, 24)
    p.a[:] = (70, 190, 214, 46)
    for y in range(24):
        for x in (12, 13, 14, 17, 44, 45):
            p.a[y, (x + y // 2) % 64] = (225, 252, 255, 92)
    p.a[2] = (235, 255, 255, 150)                                         # where the water ends, seen through the glass
    p.a[:2] = (200, 240, 240, 22)
    q = Pix(32, 12)
    q.a[:] = (120, 220, 232, 60)
    for i in range(9):
        x, y = g.randrange(28), g.randrange(12)
        q.a[y, x:x + 4] = (235, 255, 255, 130)
    gm, wm = H.mat('aquarium_glass', p), H.mat('aquarium_top_glass', q)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    pane = [H.mesh('pane', [T.at(*c) for c in ((-.86, .604, .292), (.86, .604, .292), (.86, 1.198, .292), (-.86, 1.198, .292))], [(0, 1, 2, 3)], uvs=uv, mat=gm)]
    for k in (1, -1):
        c = [T.at(k * .87, h, z) for h, z in ((.604, .28), (.604, -.28), (1.198, -.28), (1.198, .28))]
        pane.append(H.mesh('pane', c if k > 0 else [c[1], c[0], c[3], c[2]], [(0, 1, 2, 3)], uvs=[(0, 0), (.4, 0), (.4, 1), (0, 1)], mat=gm))
    pane.append(H.mesh('pane', [T.at(*c) for c in ((-.86, 1.15, .28), (.86, 1.15, .28), (.86, 1.15, .02), (-.86, 1.15, .02))], [(0, 1, 2, 3)], uvs=uv, mat=wm))

    shoal, all_ = [], []
    for i, (L, h, w_, kind) in enumerate(((.17, .042, .024, 0), (.14, .052, .018, 1), (.13, .034, .02, 2), (.15, .036, .022, 3), (.19, .032, .03, 4))):
        q = fish(i, L, h, w_, kind)
        for o in q:
            o.name = f'{o.name.split(".")[0]}{i}'
        shoal.append(q)
        all_ += q
    s = Coat(all_, 96, T, rays=0)
    on = lambda i: s.of(*[f'{n}{i}' for n in ('fish', 'tail', 'fin', 'whisker')])      # noqa: E731
    for i, (r, val) in enumerate((('orange', 3.2), ('amber', 3.5), ('plum', 4.2), ('bone', 3.9), ('putty', 2.4))):
        s.paint(r, val, on(i), form=1.1, edge=0, dither=0)
    s.line('bone', 4.4, s.of('fish0') & ((np.abs(s.gz - .035) < .009) | (np.abs(s.gz + .022) < .009)))
    s.line('slate', .8, s.of('fish1') & ((np.abs(s.gz - .03) < .008) | (np.abs(s.gz + .016) < .007)))
    s.line('red', 3.2, s.of('fish3') & (s.gz > .02) & (s.nz > .3))
    s.line('wood', 1.8, on(4) & (s.blotch(.02, 3) > .6))
    s.line('slate', .3, s.of(*[f'eye{i}' for i in range(5)]))
    s.done('aquarium_fish_two')
    out = []
    for i, q in enumerate(shoal):
        w_ = weld(q, f'fish_{i}', origin=(0, 0, 0))
        w_.location = T.at((-.6, -.1, .25, .55, .1)[i], .78 + .075 * i, (.1, 0, .12, .05, -.05)[i])
        w_.rotation_euler = (0, 0, math.pi / 2 * (1 if i % 2 else -1))
        out.append(w_)
    return [weld(cab + ins + lid + ps, 'aquarium'), glow, weld(pane, 'panes'), *out, H.empty('light_0', T.at(0, 1.1, .3))]


# ---------------------------------------------------------------- the cat

FUR = ['#5a2608', '#8c440f', '#b8621c', '#e8963c', '#f6b667', '#ffdfa6']
MILK = ['#8d7258', '#bfa283', '#e3cba8', '#fff0dc', '#fffaf0']


def melted(name, balls, tris, size=.013):
    """Balls run together into one skin."""
    o = H.join(balls, name)
    m = o.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', size
    m = o.modifiers.new('s', 'SMOOTH')
    m.factor, m.iterations = .5, 6
    H.bake_down(o)
    m = o.modifiers.new('d', 'DECIMATE')
    m.ratio = min(1, tris / sum(len(p.vertices) - 2 for p in o.data.polygons))
    H.bake_down(o)
    o.data.materials.clear()
    o.name = name
    return H.smoothed(o, 80)


def cat():
    """On the seat of a bus: the only cushion it has ever agreed to."""
    rr = lambda r, c: round_rect(r, r, c, 4)      # noqa: E731
    pad = [loft('pad', [(rr(.34, .1), .0), (rr(.368, .11), .012), (rr(.376, .12), .05), (rr(.376, .12), .085), (rr(.355, .13), .125), (rr(.29, .13), .142), (rr(.16, .12), .124), (rr(.05, .04), .116)], T, close=(True, True))]
    for h in (.022, .108):
        q = [T.at(x * (1.0 if h < .05 else .985), h, z * (1.0 if h < .05 else .985)) for x, z in round_rect(.374, .374, .12, 4)]
        pad.append(H.tube('piping', q + q[:1], .009, seg=4, caps=False))
    for x, z, r in ((.33, .3, .04), (.355, .262, .03), (.3, .335, .028)):                 # the stuffing, where a passenger picked at it
        pad.append(ball('foam', (x, .07, z), (r, r * .8, r), 6, 4, 30))
    s = Coat(pad, 72, T, rays=16, reach=.12)
    u, w = np.floor(s.px(s.gx)), np.floor(s.px(s.gz))
    side = np.abs(s.nz) < .5
    w = np.where(side, np.floor(s.px(s.z)), w)
    u = np.where(side & (np.abs(s.nx) > np.abs(s.ny)), np.floor(s.px(s.gz)), u)
    k = s.of('pad')
    s.paint('petrol', 2.0, k, form=1.3, contact=1.3, edge=.4, dither=0)
    zig = np.mod(u + np.abs(np.mod(w, 12) - 6), 14)
    s.line('teal', 3.4, k & (zig < 2))
    s.line('amber', 2.4, k & (zig >= 7) & (zig < 8.5))
    s.line('petrol', .8, k & (s.nz > .6) & (np.hypot(s.gx - .02, s.gz) > .235) & (np.hypot(s.gx - .02, s.gz) < .255))
    s.paint('red', 2.2, s.of('piping'), form=1.2, contact=.8, edge=0, dither=0)
    s.paint('amber', 3.5, s.of('foam'), form=1.2, contact=1, edge=0, dither=.4)
    s.done('cat_pad')

    B = [('t', (-.13, .205, .0), (.12, .105, .12)), ('t', (-.075, .22, -.085), (.12, .108, .105)), ('t', (.03, .222, -.1), (.125, .105, .1)), ('t', (.125, .215, -.045), (.11, .1, .105)),
         ('t', (.0, .185, .02), (.17, .08, .13)), ('t', (-.125, .2, .085), (.105, .095, .092)), ('t', (.16, .235, .02), (.085, .085, .085)),
         ('t', (-.05, .148, .16), (.09, .03, .035)), ('t', (.11, .152, .15), (.1, .034, .04)), ('t', (.18, .148, .172), (.045, .03, .036))]
    curl = [(-.215, .16, .1), (-.2, .155, .165), (-.15, .15, .21), (-.08, .148, .236), (0, .146, .246), (.075, .146, .24), (.14, .146, .225), (.19, .147, .2)]
    balls = [ball('t', at, r, 14, 9) for _, at, r in B]
    fat = H.tube('tail', [T.at(*q) for q in curl], [.05, .045, .043, .042, .04, .038, .034, .02], seg=8)
    body = melted('body', balls + [fat], 1500)
    c = (.178, .29, .112)
    turn = math.radians(24)
    hb = [ball('h', (0, 0, 0), (.104, .088, .092), 14, 9), ball('h', (-.052, -.024, .045), (.05, .042, .045), 10, 7), ball('h', (.052, -.024, .045), (.05, .042, .045), 10, 7), ball('h', (0, -.034, .078), (.036, .026, .03), 10, 7), ball('h', (0, .03, .05), (.06, .045, .035), 10, 7)]
    head = melted('head', hb, 460, .011)
    face = []
    for x in (-1, 1):
        e = H.mesh('ear', [T.at(x * .03, .066, .012), T.at(x * .094, .04, .012), T.at(x * .068, .055, -.03), T.at(x * .078, .138, -.004)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)])
        H.only([e])
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        face.append(e)
        face.append(H.tube('eye', [T.at(x * a, h, z) for a, h, z in ((.026, .012, .088), (.044, .003, .09), (.063, .014, .077))], .0085, seg=4))
        for k in (0, 1):
            face.append(H.tube('hair', [T.at(x * .04, -.03 - .008 * k, .088), T.at(x * .13, -.026 - .024 * k, .1)], .0026, seg=3, caps=False))
    face.append(ball('nose', (0, -.02, .107), (.012, .009, .007), 6, 4))
    m = Matrix.Translation(T.at(*c)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(math.radians(-10), 4, 'X') @ Matrix.Rotation(math.radians(9), 4, 'Y') @ Matrix.Scale(1.1, 4)
    inv = m.inverted()
    for o in [head] + face:
        o.data.transform(m)
        o.data.update()
    s = Coat([body, head] + face, 88, T, near=pad, rays=18, reach=.1)
    f, mk = fine(FUR, 4), fine(MILK, 4)
    b = s.of('body')
    s.paint(f, 11.6, b, form=4.6, contact=5.5, edge=0, dither=0)
    a = np.arctan2(s.gz - .02, s.gx - .01)
    r = np.hypot(s.gx - .01, s.gz - .02)
    st = np.cos(a * 12 + 1.4 * np.sin(s.z * 30) + 2.2 * (s.blotch(.09, 3) - .5)) > .52
    back = b & (s.z > .2) & (r > .06)
    s.line(f, 7.4, back & st & (s.nz < .97))
    s.line(f, 7.6, b & (r < .3) & (s.z > .2) & (np.abs(r - .105) < .012 + .012 * s.blotch(.06, 5)) & (a < 0))           # along the back
    ring = b & (r > .185) & (s.gz > .1) & (s.z < .205)
    s.line(f, 7.2, ring & (np.cos(a * 17) > .35))
    s.paint(mk, 12, b & (np.hypot(s.gx - .192, s.gz - .205) < .045) & (s.z < .19), form=3, contact=3, edge=0, dither=0)       # the end of the tail, and a paw
    s.line(f, 4.6, b & (np.hypot(np.hypot(s.gx - c[0], s.gz - c[2]), (s.z - c[1]) * .9) < .128))          # the dark under a chin, or the head is lost in the rest
    s.paint(mk, 11.4, b & (s.gz > .09) & (s.gz < .19) & (s.gx > .1) & (s.gx < .17) & (s.z < .2), form=3, contact=4, edge=0, dither=0)
    q = np.asarray(inv)[:3, :3] @ s.p.reshape(-1, 3).T + np.asarray(inv)[:3, 3:4]
    hx, hy, hz = (q[i].reshape(s.p.shape[:-1]) for i in (0, 1, 2))                                                    # the head's own axes
    h = s.of('head')
    s.paint(f, 13.6, h, form=3.4, contact=4, edge=0, dither=0)
    s.line(f, 7.4, h & (hz > .034) & (hy < .03) & (np.abs(np.abs(hx) - .021) < .0075))
    s.line(f, 7.4, h & (hz > .05) & (np.abs(hx) < .006) & (hy < .05))
    s.line(f, 7.4, h & (hz > .02) & (hy > .02) & (np.cos(hy * 150) > .3))
    s.line(f, 7.6, h & (np.abs(hx) > .076) & (np.abs(hz + .002) < .008) & (hy < .02))
    s.paint(mk, 12.6, h & (hz < -.012) & (hy < -.045), form=2.6, contact=2.6, edge=0, dither=0)
    s.paint(f, 9, s.of('ear'), form=2, contact=1, edge=2, dither=0)
    s.line('red', 3.6, s.of('ear') & (hy < -.012 + .0) & (np.abs(np.abs(hx) - .066) < .014) & (hz < .1))
    s.paint('wood', .4, s.of('eye'), form=0, edge=0, dither=0)
    s.paint('red', 3.7, s.of('nose'), form=.5, edge=0, dither=0)
    s.paint('bone', 4.2, s.of('hair'), form=0, edge=0, dither=0)
    s.done('cat_two')
    bo = weld([body], 'body', origin=T.at(0, .13, 0))
    he = weld([head] + face, 'head', origin=T.at(.16, .24, .08))
    hang(he, bo)
    return [weld(pad, 'cat'), bo, he]


# ---------------------------------------------------------------- the jukebox

def arch(x, y0, y1, top, n=12, k=2.3):
    """Straight sides up to y1, then round to the top. Counter-clockwise as you look at it."""
    p = [(-x, y0), (x, y0)]
    for i in range(n + 1):
        a = math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        p.append((x * math.copysign(abs(c) ** (2 / k), c), y1 + (top - y1) * abs(s) ** (2 / k)))
    return p


def jukebox():
    """Three records, two buttons that answer."""
    o = [H.prism('case', arch(.4, .06, .95, 1.42), .46, at=T.at(0, 0, -.095), bevel=.012)]
    o.append(H.prism('face', arch(.385, .07, .95, 1.4), .03, at=T.at(0, 0, .147), bevel=.006))
    o.append(S('plinth', (-.42, .42), (0, .085), (-.325, .25), bevel=.01))
    o.append(H.prism('pit', arch(.245, .8, 1.03, 1.275, 10), .004, at=T.at(0, 0, .1645)))
    q = [T.at(x, h, .172) for x, h in arch(.252, .794, 1.03, 1.283, 12)]
    o.append(H.tube('rim', q + q[:1], .012, seg=5, caps=False))
    o.append(S('cloth', (-.24, .24), (.13, .46), (.16, .165)))
    for i in range(5):                                   # ribs, fanned out from below like a hand of cards
        a = math.radians(-34 + 17 * i)
        x0 = .012 * (i - 2)
        l = .325 / math.cos(a) if abs(a) < .4 else .37
        o.append(bent(S('rib', (x0 - .011, x0 + .011), (.13, .13 + l), (.165, .19), bevel=.004), (x0, .13, .17), T, roll=math.degrees(a)))
    for q in ((-.255, .255, .112, .134), (-.255, .255, .452, .47)):
        o.append(S('bar', q[:2], q[2:], (.16, .196), bevel=.005))
    for x in (-.255, .235):
        o.append(S('bar', (x, x + .02), (.134, .452), (.16, .19), bevel=.004))
    desk = S('desk', (-.27, .27), (.6, .745), (.17, .215), bevel=.008)
    bent(desk, (0, .6, .17), T, tilt=-24)
    o.append(desk)
    for i, x in enumerate((-.2, -.05, .1)):
        k = S(f'key{i}', (x, x + .075), (.622, .656), (.21, .232), bevel=.005)
        o.append(bent(k, (0, .6, .17), T, tilt=-24))
    o.append(S('slot', (.292, .33), (.585, .665), (.16, .178), bevel=.004))
    # the arm that ought to come down on the record, and the rack it takes them from
    o.append(H.tube('arm', [T.at(.2, 1.2, .175), T.at(.2, 1.2, .215), T.at(.165, 1.1, .218), T.at(.1, 1.04, .212)], .009, seg=5))
    o.append(S('head', (.075, .11), (1.015, 1.05), (.2, .218), bevel=.003))
    for i in range(9):
        x = -.2 + i * .05
        o.append(S('rack' if i not in (1, 4, 5) else 'disc_', (x - .006, x + .006), (.805, .85 if i not in (1, 4, 5) else .895), (.168, .19)))
    for x in (-.345, .345):                              # chrome feet of the tubes, and clips
        o.append(S('bar', (x - .045, x + .045), (.085, .15), (.16, .25), bevel=.008))
        for h in (.42, .74):
            o.append(S('bar', (x - .041, x + .041), (h, h + .022), (.16, .245), bevel=.004))
    o.append(S('bar', (-.022, .022), (1.32, 1.405), (.16, .245), bevel=.005))
    s = Coat(o, 72, T, rays=18, reach=.12)
    w = fine(['#260f14', '#4a1b22', '#6f2a2e', '#94423c', '#b9644f', '#dd9a77'], 4)
    k = s.of('case')
    grain = np.where(np.mod(np.floor(s.px(s.gz) + 2.6 * s.blotch(.4, 3)), 6) == 0, -1.2, 0)
    s.paint(w, 9.4 + grain, k, form=5, contact=5, edge=3.4, dither=0)
    s.line('amber', 1.8, k & (np.abs(s.gz + .2) < .013) & (np.abs(s.ny) < .5))
    s.paint(fine('petrol', 4), 7, s.of('plinth'), form=3, contact=5, edge=3, dither=0)
    s.line('bone', 2.4, s.of('plinth') & (s.blotch(.045, 5) > .79))                       # shoes
    s.paint('bone', 2.7, s.of('face'), form=1.2, contact=1.5, edge=.8, dither=0)
    s.line('bone', 2.0, s.of('face') & (np.abs(np.mod(s.gx + s.z, .09) - .045) < .009) & (s.z > .5))
    s.line('amber', 1.9, s.of('face') & (s.blotch(.09, 6) > .74))                         # smoke, from when one could
    s.paint('amber', 2.6, s.of('pit'), form=.4, contact=1.4, edge=0, dither=0)
    s.line('amber', 1.7, s.of('pit') & (np.abs(np.mod(np.arctan2(s.z - 1.0, s.gx) * 7 / math.pi, 1) - .5) < .22))
    k = s.of('case') & (s.ny > .8) & (np.abs(s.gx) < .27)                                   # what one sees when it is turned round
    s.line(w, 5.4, k & (s.z > .2) & (s.z < .62) & (np.mod(np.floor(s.px(s.z)), 5) < 2))
    s.line('putty', 3, k & (np.abs(s.gx + .12) < .085) & (np.abs(s.z - .8) < .045))
    s.line('putty', 1, k & (np.abs(s.gx + .12) < .06) & (np.abs(s.z - .8) < .009))
    s.paint('amber', 1.3, s.of('cloth'), form=.5, contact=1, edge=0, dither=0)
    s.line('amber', 1.9, s.of('cloth') & (np.mod(np.floor(s.px(s.gx)) + np.floor(s.px(s.z)), 3) == 0))
    m = fine('slate', 4)
    s.paint(m, 15, s.of('rim', 'bar', 'rib', 'desk', 'arm', 'slot', 'rack', 'head'), form=5, contact=5, edge=4, dither=0)
    s.line('slate', 0, s.of('slot') & (np.abs(s.gx - .311) < .006) & (np.abs(s.z - .625) < .024))
    s.paint('slate', .6, s.of('disc_'), form=.6, edge=.8, dither=0)
    for i, (c, v) in enumerate((('red', 3.2), ('leaf', 3.2), ('water', 3))):
        s.paint(c, v, s.of(f'key{i}'), form=1.2, contact=1, edge=1, dither=0)
    s.line('red', .8, s.of('key0'))                                                         # the one that does not
    s.done('jukebox')
    paper = Papers('jukebox_papers', {k: q for k, q in prints.lively_sheet().items() if k in ('titles', 'lull')})
    t = paper.upright('titles', 'titles', T.at(0, .7, .2165), w=.48, h=.085)
    bent(t, (0, .6, .17), T, tilt=-24)
    ps = [t, paper.upright('lull', 'lull', T.at(0, .548, .1665), w=23 / SOUTH[0], h=7 / SOUTH[1])]
    r = facing('disc', [(.162, 0), (.165, .003), (.165, .007), (.162, .01), (.056, .0095), (.055, .012), (.008, .0125), (.007, .02), (0, .02)], 22, (0, 0, 0))
    s = Coat([r], 96, T, rays=0)
    d, a = np.hypot(s.x, s.z), np.arctan2(s.z, s.x)
    s.paint('slate', .6, form=.5, edge=0, dither=0)
    s.line('slate', 1.2, (np.mod(np.floor(s.px(d)), 3) == 0) & (d > .06))
    s.line('slate', 2.7, (d > .07) & (d < .155) & (np.abs(np.abs(a - .7) % math.pi) < .2))           # the light in the grooves, painted fast so that one sees it turn
    s.line('orange', 3, d < .055)
    s.line('cream', 3.4, (d < .046) & (d > .012) & (np.abs(a + 1.6) < .7))
    s.done('jukebox_disc')
    r.location = T.at(0, 1.0, .182)
    r.name = 'disc'
    mt = H.mat('jukebox_arc_emit', Pix(4, 4, '#ffb02e'))
    tubes = []
    for x, top, rr_, z in ((.348, 1.372, .027, .205), (.292, 1.318, .016, .198)):
        q = [T.at(a, h, z) for a, h in arch(x, .12, .95, top, 14)[1:]] + [T.at(-x, .12, z)]
        tubes.append(H.tube('t', q, rr_, seg=7, mat=mt))
    p = Pix(24, 24)
    p.a[:] = (200, 230, 235, 18)
    for y in range(24):
        p.a[y, max(0, 15 - y // 2):max(0, 18 - y // 2)] = (240, 250, 255, 84)
    glass = H.mesh('pane', [T.at(x, h, .218) for x, h in arch(.245, .8, 1.03, 1.275, 10)], [tuple(range(13))], uvs=[((x + .245) / .49, (h - .8) / .475) for x, h in arch(.245, .8, 1.03, 1.275, 10)], mat=H.mat('jukebox_glass', p))
    return [weld(o + ps, 'jukebox'), weld(tubes, 'arc', origin=(0, 0, 0)), r, glass]


# ---------------------------------------------------------------- the claw machine

def toy(kind, i, at, turn, r=.085):
    o = []
    x, h, z = at
    if kind == 'bear':
        o += [ball(f'fur{i % 3}', (0, 0, 0), (r, r * .95, r * .92), 9, 6), ball('snout', (0, -r * .22, r * .8), (r * .42, r * .32, r * .3), 6, 3)]
        o += [ball(f'fur{i % 3}', (s * r * .72, r * .74, 0), r * .34, 5, 3) for s in (-1, 1)]
        o += [ball('eye', (s * r * .36, r * .18, r * .84), .0105, 4, 2) for s in (-1, 1)]
        o.append(ball('eye', (0, -r * .12, r * 1.08), (.013, .01, .008), 4, 2))
    elif kind == 'duck':
        o += [ball('duck', (0, 0, 0), (r * .92, r, r * .92), 9, 6), ball('beak', (0, -r * .12, r * .98), (r * .4, r * .16, r * .34), 7, 4)]
        o += [ball('eye', (s * r * .42, r * .28, r * .76), .0105, 4, 2) for s in (-1, 1)]
    elif kind == 'octopus':
        o.append(ball('octo', (0, r * .15, 0), (r * .9, r * .95, r * .9), 9, 6))
        o += [H.tube('octo', [T.at(r * .5 * math.sin(a), -r * .4, r * .5 * math.cos(a)), T.at(r * 1.05 * math.sin(a), -r * .85, r * 1.05 * math.cos(a)), T.at(r * 1.35 * math.sin(a), -r * .6, r * 1.35 * math.cos(a))], [r * .3, r * .24, r * .1], seg=5) for a in np.linspace(0, math.tau, 7)[:-1]]
        o += [ball('eye', (s * r * .34, r * .2, r * .84), .012, 4, 2) for s in (-1, 1)]
    m = Matrix.Translation(T.at(x, h, z)) @ Euler((math.radians(turn[1]), math.radians(turn[2]), math.radians(turn[0]))).to_matrix().to_4x4()
    for q in o:
        q.data.transform(m)
        q.data.update()
    return o


def claw():
    """It is called NEARLY. The bus in the corner has been there since the machine was new."""
    o = [S('case', (-.44, .44), (.05, .73), (-.42, .4), bevel=.01), S('kick', (-.41, .41), (0, .055), (-.39, .36))]
    o.append(S('head', (-.45, .45), (1.66, 1.93), (-.43, .43), bevel=.014))
    o.append(S('hump', (-.2, .16), (1.93, 1.955), (-.25, .05), bevel=.008))
    for x in (-.44, .4):
        for z in (-.42, .38):
            o.append(S('post', (x, x + .04), (.73, 1.66), (z, z + .04), bevel=.006))
    desk = S('desk', (-.42, .42), (.7, .765), (.38, .475), bevel=.01)
    o.append(bent(desk, (0, .73, .4), T, tilt=7))
    o.append(S('desk', (-.42, .42), (.6, .7), (.39, .42), bevel=.006))
    o.append(H.tube('stick', [T.at(-.2, .76, .435), T.at(-.185, .85, .44)], .011, seg=5))
    o.append(ball('knob', (-.183, .872, .44), .033, 9, 6))
    o.append(H.lathe('collar', [(.035, 0), (.03, .012), (0, .013)], 9, at=T.at(-.2, .762, .433)))
    o.append(H.lathe('button', [(.036, 0), (.036, .014), (.03, .024), (0, .026)], 10, at=T.at(.12, .762, .433)))
    o.append(S('coinbox', (.15, .34), (.3, .56), (.4, .412), bevel=.006))
    o.append(S('lock', (.23, .26), (.33, .36), (.41, .418)))
    o.append(S('hole', (-.35, .02), (.14, .46), (.4, .4025)))
    for q in ((-.37, .04, .45, .475), (-.37, .04, .122, .147)):
        o.append(S('trim', q[:2], q[2:], (.4, .424), bevel=.004))
    for x in (-.37, .017):
        o.append(S('trim', (x, x + .023), (.147, .45), (.4, .422), bevel=.004))
    o.append(bent(S('flap', (-.345, .015), (.2, .45), (.404, .412), bevel=.002), (0, .45, .408), T, tilt=-9))
    o.append(S('bed', (-.4, .4), (.73, .748), (-.38, .38)))
    for x in (-.36, .34):
        o.append(S('rail', (x, x + .02), (1.63, 1.66), (-.38, .38)))
    s = Coat(o, BIG, T, rays=18, reach=.13)
    f = fine(['#1a1030', '#30205a', '#4b3588', '#6a52b0', '#957fd0', '#c8b8ee'], 4)
    k = s.of('case', 'head', 'hump')
    s.paint(f, 9, k, form=4, contact=5, edge=4, dither=0)
    e = s.of('case') & (np.abs(s.nx) > .8)
    zz = np.abs(np.mod(s.gz + .42, .28) - .14) * 1.1
    s.line('amber', 3, e & (np.abs(s.z - .3 - zz) < .032))
    s.line('red', 2.8, e & (np.abs(s.z - .375 - zz) < .022))
    t = s.of('head') & (s.nz > .8)
    s.line(f, 6.8, t & (s.blotch(.13, 4) > .66))                                             # dust, nobody is that tall
    s.line(f, 12.5, t & (np.abs(np.abs(s.gx) - .4) < .008) | t & (np.abs(np.abs(s.gz) - .38) < .008))
    s.line('amber', 3, s.of('head') & (np.abs(s.z - 1.685) < .012) & (np.abs(s.nz) < .5))
    s.line(f, 5, s.of('case') & (s.z < .11 + .04 * s.blotch(.08, 5)))
    s.paint('slate', .8, s.of('kick', 'rail'), form=.8, contact=1, edge=.6, dither=0)
    m = fine('slate', 4)
    s.paint(m, 14.5, s.of('post', 'coinbox', 'trim', 'collar', 'stick', 'lock'), form=5, contact=5, edge=4, dither=0)
    s.line('slate', .2, s.of('coinbox') & (np.abs(s.gx - .245) < .006) & (np.abs(s.z - .5) < .022))
    s.paint('cream', 2.8, s.of('desk'), form=1.2, contact=1.3, edge=.8, dither=0)
    s.line('putty', 2.4, s.of('desk') & (np.hypot(s.gx + .2, s.gz - .44) < .085) & (s.blotch(.03, 4) > .45))      # hands
    s.paint('red', 3, s.of('knob', 'button'), form=1.6, contact=.8, edge=0, dither=0)
    s.line('amber', 3.5, s.of('button'))
    s.paint('slate', .1, s.of('hole'), form=0, edge=0, dither=0)
    s.paint('slate', 1.6, s.of('flap'), form=.8, contact=.8, edge=1, dither=0)
    s.paint('plum', 1, s.of('bed'), form=.4, contact=.6, edge=0, dither=0)
    s.done('claw_case')

    toys = []
    heap = [('bear', -.28, .82, -.27, 20), ('duck', -.08, .82, -.28, -10), ('octopus', .12, .82, -.27, 5), ('bear', .3, .82, -.26, -25),
            ('duck', -.29, .82, -.07, 60), ('bear', -.1, .83, -.09, 25), ('duck', .1, .82, -.08, -40), ('octopus', .3, .82, -.05, 10),
            ('bear', .06, .82, .12, 15), ('bear', .26, .82, .14, -15), ('duck', .13, .815, .29, 20), ('bear', -.19, .93, -.18, 35), ('octopus', .02, .945, -.17, -10),
            ('duck', .2, .94, -.16, -15), ('bear', .19, .935, .04, 10), ('duck', .3, .82, .3, -30)]
    g = random.Random(12)
    for i, (kind, x, h, z, a) in enumerate(heap):
        toys += toy(kind, i, (x, h, z), (a, g.uniform(-16, 6), g.uniform(-14, 14)), .083)
    bus = [S('bus', (-.1, .1), (0, .1), (-.042, .042), bevel=.012), S('wheel', (-.066, -.03), (-.014, .014), (-.044, .044), bevel=.006), S('wheel', (.036, .072), (-.014, .014), (-.044, .044), bevel=.006)]
    m = Matrix.Translation(T.at(-.2, .94, -.02)) @ Euler((math.radians(12), math.radians(-24), math.radians(28))).to_matrix().to_4x4()
    for q in bus:
        q.data.transform(Matrix.Scale(1.25, 4))
        q.data.transform(m)
        q.data.update()
    toys += bus
    s = Coat(toys, 80, T, near=o[-3:], rays=12, reach=.09)
    for i, (r, v) in enumerate((('plum', 4), ('water', 3.2), ('cream', 3))):
        s.paint(r, v, s.of(f'fur{i}'), form=1.4, contact=1.5, edge=0, dither=0)
    s.paint('amber', 3.6, s.of('duck'), form=1.4, contact=1.4, edge=0, dither=0)
    s.paint('orange', 3, s.of('beak'), form=1, contact=.8, edge=0, dither=0)
    s.paint('leaf', 3.6, s.of('octo'), form=1.4, contact=1.4, edge=0, dither=0)
    s.paint('bone', 4, s.of('snout'), form=1, contact=1, edge=0, dither=0)
    s.line('slate', .2, s.of('eye'))
    q = np.asarray(m.inverted())[:3, :3] @ s.p.reshape(-1, 3).T + np.asarray(m.inverted())[:3, 3:4]
    by = (q[2] / 1.25).reshape(s.p.shape[:-1])
    bx = (q[0] / 1.25).reshape(s.p.shape[:-1])
    k = s.of('bus')
    s.paint('orange', 3, k, form=1.4, contact=1.2, edge=.8, dither=0)
    s.line('navy', 1.4, k & (by > .05) & (by < .082) & (np.mod(bx + .1, .05) > .012))
    s.line('cream', 3.4, k & (np.abs(by - .036) < .006))
    s.paint('slate', .5, s.of('wheel'), form=.6, edge=0, dither=0)
    s.done('claw_toys')

    c = [S('box', (-.055, .055), (.018, .06), (-.055, .055), bevel=.006), H.tube('cable', [T.at(0, .02, 0), T.at(0, -.27, 0)], .008, seg=5)]
    c.append(H.lathe('dome', [(.03, -.33), (.052, -.32), (.055, -.295), (.035, -.272), (.014, -.262), (0, -.262)], 9))
    for i in range(3):
        a = math.tau * i / 3 + .5
        p = lambda r, h: T.at(r * math.sin(a), h, r * math.cos(a))      # noqa: E731
        c.append(H.tube('finger', [p(.036, -.315), p(.1, -.345), p(.112, -.4), p(.075, -.455), p(.04, -.472)], [.012, .012, .012, .011, .006], seg=5))
    s = Coat(c, 80, T, rays=0)
    s.paint(m_ := fine('slate', 4), 16, form=5, edge=4, dither=0)
    s.paint('slate', .8, s.of('cable', 'box'), form=1, edge=.8, dither=0)
    s.paint('red', 2.8, s.of('dome'), form=1.4, edge=0, dither=0)
    s.done('claw_arm')
    arm = weld(c, 'claw', origin=(0, 0, 0))
    arm.location = T.at(.05, 1.6, -.02)

    sign = [H.mesh('sign', [T.at(*q) for q in ((-.42, 1.705, .4315), (.42, 1.705, .4315), (.42, 1.915, .4315), (-.42, 1.915, .4315))], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=H.mat('claw_sign_emit', prints.nearly()))]
    lamp = [S('tube', (-.38, .38), (1.64, 1.658), (z, z + .025), mat=H.mat('claw_tube_emit', Pix(4, 4, '#ffe6f4'))) for z in (.345, -.37)]
    p = Pix(40, 46)
    p.a[:] = (205, 225, 240, 12)
    for y in range(46):
        for x in (8, 9, 10, 11, 27):
            p.a[y, (x + (46 - y) // 3) % 40] = (240, 248, 255, 50)
    p.a[30:34, 5:9] = p.a[33:36, 8:12] = (235, 240, 240, 60)              # noses
    gm = H.mat('claw_glass', p)
    pane = []
    for a in (0, 90, 180, 270):
        ra, d = math.radians(a), .4 if a % 180 == 0 else .42
        c_, s_ = math.cos(ra), math.sin(ra)
        pane.append(H.mesh('pane', [T.at(d * s_ + u * c_, h, (d if a % 180 == 0 else d) * c_ - u * s_) for u, h in ((-.38, .735), (.38, .735), (.38, 1.655), (-.38, 1.655))], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=gm))
    # the shaft that anything won would fall down
    shaft = Pix(12, 10)
    shaft.a[:] = (200, 225, 240, 34)
    shaft.a[:4, :5] = (240, 250, 255, 150)                                 # its rim
    shaft.a[4:] = (200, 225, 240, 34)
    for q in (((-.38, .92, .15), (-.38, .735, .15), (-.1, .735, .15), (-.1, .92, .15)), ((-.1, .92, .15), (-.1, .735, .15), (-.1, .735, .38), (-.1, .92, .38))):
        pane.append(H.mesh('pane', [T.at(*c) for c in q], [(0, 1, 2, 3)], uvs=[(0, .3), (0, 0), (.4, 0), (.4, .3)], mat=H.mat('claw_shaft_glass', shaft)))
    paper = Papers('claw_papers', {k: q for k, q in prints.lively_sheet().items() if k in ('push', 'coin')})
    ps = [bent(paper.upright('push', 'push', T.at(-.165, .33, .4135), w=17 / SOUTH[0] * .8, h=7 / SOUTH[1] * .8), (0, .45, .408), T, tilt=-9)]
    ps.append(paper.upright('coin', 'coin', T.at(.245, .425, .4135), w=.12, h=.12))
    return [weld(o + toys + ps, 'claw_machine'), arm, weld(sign + lamp, 'lights'), weld(pane, 'panes')]


# ---------------------------------------------------------------- the photo booth

def photobooth():
    """Off a station that has closed. The samples outside are the last strip it made there."""
    o = [S('back', (-.93, .93), (.03, 1.9), (-.42, -.375), bevel=.006), S('side', (.885, .93), (.03, 1.9), (-.4, .4), bevel=.006), S('cabin', (-.93, -.24), (.03, 1.9), (-.4, .4), bevel=.008)]
    o.append(S('lintel', (-.26, .93), (1.72, 1.9), (.34, .4), bevel=.004))
    o.append(S('roof', (-.95, .95), (1.9, 1.965), (-.44, .425), bevel=.012))
    o.append(S('kick', (-.91, .91), (0, .035), (-.4, .37)))
    o.append(S('step', (-.24, .885), (.03, .06), (-.375, .4), bevel=.004))
    o.append(S('edge', (-.24, .885), (.03, .065), (.385, .405), bevel=.003))
    for i in range(4):
        o.append(S('vent', (.42, .78), (1.965, 1.977), (-.3 + .055 * i, -.27 + .055 * i)))
    o.append(S('vent', (.39, .81), (1.964, 1.97), (-.33, -.08)))
    # what somebody keeps up there because nobody can see it
    o.append(S('carton', (-.72, -.34), (1.965, 2.0), (-.3, -.02), bevel=.003))
    o.append(S('tape', (-.55, -.51), (1.998, 2.002), (-.301, -.019)))
    # the front of the machine
    o.append(S('frame', (-.875, -.555), (.6, 1.6), (.4, .41), bevel=.004))
    o.append(S('hood', (-.46, -.3), (.93, 1.24), (.4, .424), bevel=.008))
    o.append(S('gap', (-.43, -.33), (.96, 1.21), (.4235, .4255)))
    o.append(S('hood', (-.45, -.31), (.7, .84), (.4, .412), bevel=.005))
    o.append(S('gap', (-.386, -.374), (.745, .795), (.412, .414)))
    o.append(S('hood', (-.44, -.32), (.92, .945), (.4, .47), bevel=.006))
    # inside: a stool on a screw, the window it looks at, two flashes
    o += [H.lathe('stool', [(.12, 0), (.125, .012), (.05, .03), (.03, .04)], 12, at=T.at(.2, .06, .04)), H.lathe('screw', [(.022, .04), (.022, .34)], 7, at=T.at(.2, .06, .04)), H.lathe('seat', [(.03, .33), (.145, .345), (.155, .37), (.15, .395), (.1, .405), (0, .398)], 14, at=T.at(.2, .06, .04))]
    o.append(S('panel', (-.242, -.228), (.95, 1.62), (-.27, .27), bevel=.005))
    o.append(S('lens', (-.23, -.224), (1.12, 1.42), (-.11, .11)))
    o.append(H.tube('rod', [T.at(-.24, 1.69, .32), T.at(.89, 1.69, .32)], .011, seg=5))
    s = Coat(o, 56, T, rays=20, reach=.16)
    f = fine(['#3a2c26', '#6b5644', '#9a8468', '#c4ae8c', '#e0cfae', '#f4e9d0'], 4)
    k = s.of('back', 'side', 'cabin', 'lintel')
    s.paint(f, 11.6, k, form=4.2, contact=6, edge=3, dither=0)
    band = k & ((s.ny < -.8) & (s.gz > .3) | (s.nx > .8) & (s.gx > .9) | (s.nx < -.8) & (s.gx < -.9) | (s.ny > .8) & (s.gz < -.4))
    s.line('plum', 1.6, band & (s.z > .14) & (s.z < .46))
    s.line('amber', 2.4, band & (s.z > .49) & (s.z < .525))
    s.line(f, 7, band & (s.z < .14) & (s.z < .07 + .07 * s.blotch(.09, 4)))
    s.line('plum', 2.3, band & (s.z < .46) & (s.z > .14) & (s.blotch(.05, 7) > .82))
    for x in (.0,):                                                               # panels, and the screws that hold them
        s.line(f, 7.6, k & (np.abs(s.nx) > .8) & (s.gx > .9) & (np.abs(s.gz - x) < .008))
        s.line(f, 7.6, k & (s.ny > .8) & (s.gz < -.4) & (np.abs(np.abs(s.gx) - .31) < .008))
    s.line(f, 6, s.of('cabin') & (s.ny < -.8) & (np.abs(s.gx + .505) < .007) & (s.z > .53))
    ins = (s.of('back') & (s.ny < -.8) & (s.gx > -.24)) | (s.of('side') & (s.nx < -.8))
    s.paint('water', 1.6, ins & (s.z > .5), form=.7, contact=1.1, edge=0, dither=0)                  # the cloth behind the sitter
    s.line('water', 1.1, ins & (s.z > .5) & (np.mod(np.floor(s.px(s.gx + s.gz)), 5) == 0))
    s.paint('plum', 1.4, s.of('roof'), form=1.2, contact=1.3, edge=1, dither=0)
    r = s.of('roof') & (s.nz > .8)
    s.line('plum', 2.0, r & (s.blotch(.17, 5) > .6))
    s.line('plum', 2.6, r & (s.blotch(.06, 8) > .84))
    s.line('plum', .8, r & ((np.abs(s.gx - .1) < .009) | (np.abs(np.abs(s.gx - .0) - .9) < .008)))
    s.paint('slate', .7, s.of('kick', 'gap', 'lens'), form=.5, contact=.6, edge=.3, dither=0)
    s.line('water', 1.4, s.of('lens') & (np.abs(s.gz - s.z + 1.3) < .016))
    s.paint('slate', 1.5, s.of('step'), form=.8, contact=1.2, edge=.6, dither=0)
    s.line('slate', 2.1, s.of('step') & (np.mod(np.floor(s.px(s.gx)), 3) == 0))
    m = fine('slate', 4)
    s.paint(m, 14, s.of('edge', 'hood', 'frame', 'rod', 'screw', 'stool', 'panel'), form=5, contact=5, edge=4, dither=0)
    s.paint('slate', 1.6, s.of('vent'), form=1, contact=.8, edge=1, dither=0)
    s.paint('red', 2.3, s.of('seat'), form=1.5, contact=1.2, edge=.8, dither=0)
    s.paint('putty', 3, s.of('carton'), form=1.2, contact=1.2, edge=.8, dither=0)
    s.paint('amber', 2.2, s.of('tape'), form=.4, edge=0, dither=0)
    s.done('booth')

    n = 26
    def cloth(u, v):
        x = .3 + .565 * u + .008 * math.sin(v * 5)
        return T.at(x, .52 + .02 * math.sin(u * 9) + (1.675 - .52) * v, .325 + (.028 + .012 * (1 - v)) * math.sin(u * 46) + .012 * math.sin(u * 7 + v * 2))
    cur = H.surface('curtain', cloth, n * 2, 5, smooth=70)
    if sum(p.normal.y for p in cur.data.polygons) > 0:
        cur.data.flip_normals()
    s = Coat([cur], 56, T, near=o[:2], rays=14, reach=.07)
    c = fine(['#3d0f14', '#6b1c1f', '#9c302a', '#c74e36', '#e27a51', '#f7b088'], 4)
    s.paint(c, 10, form=3, contact=7, edge=0, dither=0)
    s.line(c, 6, s.z < .56)
    s.line(c, 13, (s.z > .56) & (s.z < .58))
    s.done('booth_curtain_two')
    sign = [H.mesh('sign', [T.at(*q) for q in ((-.93, 1.725, .4275), (.93, 1.725, .4275), (.93, 1.96, .4275), (-.93, 1.96, .4275))], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=H.mat('booth_sign_emit', prints.photos()))]
    box = [S('signbox', (-.94, .94), (1.715, 1.968), (.395, .4265), bevel=.004, mat=H.mat('booth_signbox', Pix(4, 4, ('plum', 1))))]
    fl = H.mat('booth_flash_emit', Pix(4, 4, '#c9d6c8'))
    for z in (-.2, .15):
        sign.append(S('flash', (-.229, -.222), (1.0, 1.58), (z, z + .06), mat=fl))
    ready = facing('ready', [(.017, 0), (.015, .01), (0, .013)], 8, (-.38, 1.33, .4), mat=H.mat('booth_ready_emit', Pix(4, 4, '#48e08a')))
    paper = Papers('booth_papers', {k: q for k, q in prints.lively_sheet().items() if k == 'strip'})
    ps = [paper.upright('strip', 'strip', T.at(-.715, 1.1, .4115), w=.285, h=.975)]
    ps.append(paper.upright('strip', 'strip', T.at(-.378, 1.05, .431), w=.075, h=.2, lean=9, roll=3))           # one that nobody waited for
    return [weld(o + box + ps + [cur], 'photobooth'), weld(sign + [ready], 'lights')]


ALL = dict(heater=heater, aquarium=aquarium, cat=cat, jukebox=jukebox, claw=claw, photobooth=photobooth)

if __name__ == '__main__':
    for name in [a for a in ARGS if a in ALL] or list(ALL):
        H.begin()
        o = ALL[name]()
        bpy.context.view_layer.update()
        print('MADE', name, {k: v for k, v in H.stats(o).items() if k in ('tris', 'inside_out', 'zero_faces', 'size (w, h, d)', 'base')})
        c = [q.matrix_world @ w.co for q in o if q.type == 'MESH' for w in q.data.vertices]
        h, w = max(v.z for v in c), max(v.x for v in c) - min(v.x for v in c)
        peek(name, o, [Shot('play', k=5), Shot('turned', yaw=148, k=5), Shot('near', (0, 0, h * .55), 20, 25, max(h, w) * 1.1, 4, 128, max(h, w * 1.05))])
        if 'ship' in ARGS:
            ship(name, o)
