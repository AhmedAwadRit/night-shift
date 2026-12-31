"""The stop: shelter, pole with the orange 4, ticket machine, bin, street lamps, railings.
    python tools/native/bl.py art/street/stop.py [ship]

Everything stands where it stands in the game. The stage draws road, pavement, kerb and lines, and
its lamps burn at the heads of the three posts here (HEADS in native/view/stage/lamps.gd), so the
posts must not move. People walk from x 4.2 to 7.85: nothing may stand there but the pole."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from street import *
from street import Skinned as Coat
from street import ARGS, Faces, H, P, Papers, Pix, T, bpy, drop_faces, face_x, face_z, fine, hang, lay, math, np, plate, random, shift, ship, swatch, trial, wears, weld
import wording
from prints import dim

W0, W1, BACK, FACE = 9.05, 12.45, -.86, -2.0     # the shelter's posts
ROOF = 2.32
POLE = (7.5, -2.55)
MACHINE = (8.4, -1.9)              # just clear of the shop's corner as the play camera sees it, and of the door leaf
CASE = (5.62, -.66)                 # by the door, under the window: seen through it from the shop
HEADS = [(-3.2, -2.5, -1), (13.2, -2.5, -1), (4.6, -10.6, 1)]
BAYS = [W0, 10.18, 11.31, W1]


def shelter():
    o = []
    for x in BAYS:
        o.append(T.slab('post', (x - .035, x + .035), (0, ROOF), (BACK - .035, BACK + .035)))
        o.append(T.slab('foot', (x - .07, x + .07), (0, .03), (BACK - .07, BACK + .07)))
    for x in (W0, W1):
        o.append(T.slab('post', (x - .035, x + .035), (0, ROOF + .02), (FACE - .035, FACE + .035)))
        o.append(T.slab('foot', (x - .07, x + .07), (0, .03), (FACE - .07, FACE + .07)))
        for h in (.36, 2.02):
            o.append(T.slab('bar', (x - .02, x + .02), (h, h + .045), (FACE + .03, BACK - .03)))
    for a, b in zip(BAYS, BAYS[1:]):
        for h in (.36, 2.02):
            o.append(T.slab('bar', (a + .03, b - .03), (h, h + .045), (BACK - .02, BACK + .02)))
    # A thin roof on two beams, hanging over towards the kerb, falling back to a gutter.
    F = Faces()
    x0, x1, z0, z1 = W0 - .2, W1 + .2, -2.32, -.66
    top = lambda z: ROOF + .13 - (z - z0) / (z1 - z0) * .07
    for a, b in ((0, 1), (1, 0)):
        pass
    F.add([(x0, top(z0), z0), (x1, top(z0), z0), (x1, top(z1), z1), (x0, top(z1), z1)], (0, 1, 0))
    F.add([(x0, ROOF + .02, z0), (x1, ROOF + .02, z0), (x1, ROOF + .02, z1), (x0, ROOF + .02, z1)], (0, -1, 0))
    for z, s in ((z0, -1), (z1, 1)):
        F.add([(x0, ROOF + .02, z), (x1, ROOF + .02, z), (x1, top(z), z), (x0, top(z), z)], (0, 0, s))
    for x, s in ((x0, -1), (x1, 1)):
        F.add([(x, ROOF + .02, z0), (x, ROOF + .02, z1), (x, top(z1), z1), (x, top(z0), z0)], (s, 0, 0))
    o.append(F.done('roof'))
    for x in BAYS:
        o.append(T.slab('rib', (x - .02, x + .02), (ROOF + .055, ROOF + .15), (z0 - .012, z1 + .012)))
    o.append(T.slab('band', (x0 - .01, x1 + .01), (ROOF - .03, ROOF + .15), (z0 - .03, z0 + .005)))
    o.append(T.slab('trough', (x0, x1), (ROOF - .01, ROOF + .075), (z1 - .005, z1 + .07)))
    o.append(T.slab('trough', (W1 + .1, W1 + .15), (.1, ROOF), (z1, z1 + .05)))
    # A bench of three slats on arms from the back posts. The middle one has been replaced.
    for x in BAYS[1:]:
        o.append(T.slab('arm', (x - .025, x + .025), (.38, .43), (BACK - .44, BACK)))
    for i, z in enumerate((-1.27, -1.145, -1.02)):
        o.append(T.slab(('slat', 'slat_new', 'slat')[i], (BAYS[1] - .06, W1 + .02), (.43, .465), (z - .052, z + .052), bevel=.006))
    # The box the advertisement shines in, back to back, in the first bay.
    o.append(T.slab('case', (W0 + .06, BAYS[1] - .06), (.3, 2.06), (BACK - .1, BACK + .1), bevel=.012))
    o.append(T.slab('case', (W0 + .3, BAYS[1] - .3), (0, .3), (BACK - .06, BACK + .06)))
    # Frame for map and times in the second.
    o.append(T.slab('frame', (BAYS[1] + .1, BAYS[2] - .1), (.98, 1.86), (BACK - .06, BACK - .02), bevel=.008))
    return o


def pole():
    x, z = POLE
    o = [H.lathe('mast', [(.11, 0), (.11, .03), (.05, .06), (.04, .1), (.036, 2.8), (0, 2.84)], 7, at=T.at(x, 0, z), smooth=40)]
    o.append(T.slab('flag', (x - .27, x + .27), (2.27, 2.75), (z - .046, z + .046), bevel=.012))
    o.append(T.slab('flap', (x - .2, x + .2), (1.98, 2.23), (z - .042, z + .042)))
    o.append(T.slab('times', (x - .19, x + .19), (1.12, 1.72), (z - .046, z + .046), bevel=.01))
    for h in (1.93, 2.245, 1.09, 1.735):
        o.append(T.slab('clamp', (x - .05, x + .05), (h, h + .025), (z - .05, z + .05)))
    return o


def machine():
    """Sells tickets when it feels like it. Its face is towards the shop."""
    x, z = MACHINE
    o = [T.slab('plinth', (x - .2, x + .2), (0, .1), (z - .17, z + .17))]
    F = Faces()
    side = [(z - .19, .1), (z + .19, .1), (z + .19, 1.12), (z + .11, 1.52), (z + .11, 1.6), (z - .19, 1.66)]
    for s in (1, -1):
        F.add([(x + s * .22, h, w) for w, h in side], (s, 0, 0))
    for i in range(len(side)):
        a, b = side[i], side[(i + 1) % len(side)]
        d = np.array([(a[0] + b[0]) / 2 - z, (a[1] + b[1]) / 2 - .85])
        n = np.array([b[1] - a[1], -(b[0] - a[0])])
        n = n if n @ d > 0 else -n
        F.add([(x - .22, a[1], a[0]), (x + .22, a[1], a[0]), (x + .22, b[1], b[0]), (x - .22, b[1], b[0])], (0, n[1], n[0]))
    o.append(F.done('body'))
    o.append(T.slab('cap', (x - .25, x + .25), (1.6, 1.67), (z - .22, z + .17), bevel=.012))
    o.append(T.slab('tray', (x - .13, x + .05), (.56, .7), (z + .17, z + .225), bevel=.01))
    return o


def bin_():
    x, z = -1.4, -2.45
    o = [H.lathe('bin', [(.17, .04), (.2, .1), (.215, .74), (.235, .76), (.235, .8), (.2, .81), (.18, .6), (0, .58)], 10, at=T.at(x, 0, z), smooth=40)]
    o.append(H.lathe('lid', [(.26, 1.0), (.25, 1.03), (.12, 1.1), (0, 1.115)], 10, at=T.at(x, 0, z), smooth=40))
    for s in (1, -1):
        o.append(T.slab('stay', (x + s * .2 - .014, x + s * .2 + .014), (.76, 1.02), (z - .02, z + .02)))
    o.append(T.slab('stay', (x - .06, x + .06), (0, .06), (z - .06, z + .06)))
    o.append(H.box('rubbish', .13, .11, .1, at=T.at(x + .04, .58, z + .03), top=(.7, .5)))
    return o


def lamp_post():
    """One of three, standing at zero, its arm towards the road (z -)."""
    o = [H.lathe('stem', [(.13, 0), (.13, .06), (.1, .1), (.095, .95), (.07, 1.02), (.05, 4.1)], 8, smooth=40)]
    o.append(H.tube('stem', [T.at(0, 4.08, 0), T.at(0, 4.52, -.07), T.at(0, 4.74, -.3), T.at(0, 4.82, -.66)], (.05, .045, .04, .036), seg=6, smooth=60))
    o.append(T.slab('door', (-.05, .05), (.3, .75), (.075, .108), bevel=.006))
    F = Faces()
    for s in (1, -1):
        F.add([(s * .06, 4.86, -.6), (s * .05, 4.87, -1.38), (s * .11, 4.74, -1.44), (s * .12, 4.73, -.58)], (s, .5, 0))
    F.add([(-.06, 4.86, -.6), (.06, 4.86, -.6), (.05, 4.87, -1.38), (-.05, 4.87, -1.38)], (0, 1, 0))
    F.add([(-.06, 4.86, -.6), (.06, 4.86, -.6), (.12, 4.73, -.58), (-.12, 4.73, -.58)], (0, 0, 1))
    F.add([(-.05, 4.87, -1.38), (.05, 4.87, -1.38), (.11, 4.74, -1.44), (-.11, 4.74, -1.44)], (0, 0, -1))
    F.add([(-.12, 4.73, -.58), (.12, 4.73, -.58), (.11, 4.74, -1.44), (-.11, 4.74, -1.44)], (0, -1, 0))
    o.append(F.done('hood'))
    G = Faces()
    a, b, h0, h1 = -.84, -1.37, 4.735, 4.675
    for s in (1, -1):
        G.add([(s * .09, h0, a), (s * .09, h0, b), (s * .06, h1, b + .03), (s * .06, h1, a - .03)], (s, 0, 0))
    for z, w, s in ((a, a - .03, 1), (b, b + .03, -1)):
        G.add([(-.09, h0, z), (.09, h0, z), (.06, h1, w), (-.06, h1, w)], (0, 0, s))
    G.add([(-.06, h1, a - .03), (.06, h1, a - .03), (.06, h1, b + .03), (-.06, h1, b + .03)], (0, -1, 0))
    o.append(wears(G.done('bulb'), 'bulb_emit'))
    return o


def suitcase():
    """Somebody's. It was here yesterday as well."""
    o = [T.slab('trunk', (-.3, .3), (.02, .44), (-.1, .1), bevel=.025)]
    for x in (-.17, .17):
        o.append(T.slab('strap', (x - .022, x + .022), (.012, .448), (-.108, .108)))
    o.append(H.tube('grip', [T.at(-.09, .43, 0), T.at(-.07, .5, 0), T.at(.07, .5, 0), T.at(.09, .43, 0)], .014, seg=4, smooth=1))
    o.append(T.slab('label', (.09, .15), (.3, .43), (.1, .112)))
    for o_ in o:
        o_.data.transform(Matrix.Translation(T.at(CASE[0], 0, CASE[1])) @ Matrix.Rotation(math.radians(-12), 4, 'Z'))
    return o


def across():
    """The far kerb and its railing: one stretch was hit once and never straightened."""
    o = [swatch(T.slab('kerb', (-26, 34), (-.12, .02), (-9.55, -9.25)), 'slate', 7, 4)]
    F = Faces()
    bent = lambda x: max(0.0, 1 - abs(x - 9.4) / 1.6) * .22
    xs = [-11 + 1.0 * i for i in range(31)]
    box = lambda x, h0, h1, r, z=-9.9: [F.add([(x + a * r, h0, z + b * r), (x + c * r, h0, z + d * r), (x + c * r, h1, z + d * r - bent(x) * h1), (x + a * r, h1, z + b * r - bent(x) * h1)], out) for a, b, c, d, out in ((-1, 1, 1, 1, (0, 0, 1)), (1, 1, 1, -1, (1, 0, 0)), (1, -1, -1, -1, (0, 0, -1)), (-1, -1, -1, 1, (-1, 0, 0)))]
    for x in xs:
        box(x, -.1, 1.0, .026)
    for h, r in ((1.0, .034), (.52, .02)):
        for a, b in zip(xs, xs[1:]):
            if h < .9 and a == 9.0:
                continue                                                       # this one is gone
            for (p, q), (s, t), out in (((-1, 1), (1, 1), (0, 1, 0)), ((-1, -1), (-1, 1), (0, 0, 1)), ((1, -1), (1, 1), (0, 0, -1)), ((-1, -1), (1, -1), (0, -1, 0))):
                g = lambda x, u, v: (x, h + v * r, -9.9 - u * r - bent(x) * h)
                F.add([g(a, p, q), g(b, p, q), g(b, s, t), g(a, s, t)], out)
    o.append(swatch(F.done('railing'), 'petrol', 8, 9))
    return o


GREEN = fine('teal', 4)
SL = fine('slate', 4)
CREAM = fine('cream', 4)


def paint(o):
    s = Coat(o, 64, T, rays=10, reach=.2)
    x, h, z = s.gx, s.z, s.gz
    n, m = s.blotch(.45, 3), s.blotch(.1, 8)
    up = s.nz > .5
    s.paint(GREEN, 9, form=3, contact=4, edge=3, dither=0)
    s.line('wood', 1.6, s.of('post') & (h < .12 + (m - .5) * .2))
    s.paint(SL, 6, s.of('foot', 'clamp', 'stay', 'arm'), form=4, contact=3, edge=3, dither=0)
    r = s.of('roof') & up
    s.paint(GREEN, 7.5 + (n - .5) * 2.4, r, form=0, contact=3, edge=0, dither=0)
    rib = np.mod(np.floor(s.px(x)), 8)
    s.line(GREEN, 5.2, r & (rib == 0))
    s.line(GREEN, 10.5, r & (rib == 1))
    s.line(GREEN, 4, r & (z > -.95 + (m - .5) * .4) & (n > .35))                                   # water that never quite leaves
    g = random.Random(4)
    for _ in range(26):                                                                            # leaves off a tree nobody can find
        a, b = g.uniform(W0 - .1, W1 + .1), min(-.72, g.gauss(-1.0, .32))
        s.line(('wood', 'amber')[g.random() < .3], g.choice((1, 2, 3)), r & (np.abs(x - a) < .032) & (np.abs(z - b) < .024))
    s.paint(SL, 5, s.of('roof') & ~up & (s.nz < -.5), form=0, contact=3, dither=0)
    s.paint(fine('orange', 4), 6.2, s.of('band'), form=3, contact=1, edge=2, dither=0)
    s.paint(SL, 5, s.of('trough', 'case', 'frame'), form=3.4, contact=3, edge=4, dither=0)
    w = fine('wood', 4)
    s.paint(w, 11 + (n - .5) * 3, s.of('slat'), form=4, contact=4, edge=4, dither=0)
    s.line(w, 7, s.of('slat') & (np.mod(np.floor(s.px(z)), 3) == 0) & (s.blotch(.2, 5) > .5))
    s.paint(w, 16, s.of('slat_new'), form=4, contact=4, edge=3, dither=0)
    s.scratches(5, s.of('slat') & up, x, z, w, 5, length=(.05, .16), seed=2)
    # The pole.
    s.paint(SL, 15, s.of('mast'), form=4, contact=3, edge=1, dither=0)
    s.line(SL, 4, s.of('mast') & (h < .16 + (m - .5) * .1))
    s.paint(fine('orange', 4), 11, s.of('flag'), form=2, contact=1, edge=3, dither=0)
    s.paint(fine('navy', 4), 9, s.of('flap', 'times'), form=3, contact=2, edge=3, dither=0)
    # The machine: the bus's orange, and worn where hands and boots go.
    s.paint(fine('orange', 4), 9.5 + (n - .5) * 2, s.of('body', 'cap'), form=3.4, contact=4, edge=3, dither=0)
    b = s.of('body')
    s.paint(fine(['#170f12', '#2b1518', '#47201b', '#6b3019', '#94451f'], 4), 7, b & (h < .34), form=3, contact=3, edge=1, dither=0)
    s.line(SL, 9, b & (h < .5) & (h > .12) & (m > .74) & (s.ny < -.5))
    # Its back is what the road sees: a door with a lock, slots to breathe through, tape where one was forced.
    k = b & (s.ny > .7)
    mx = MACHINE[0]
    skin = fine('orange', 4)
    s.paint(skin, 6.5 + (n - .5) * 2, k & (h > .34), form=1, contact=3, edge=2, dither=0)
    s.line(skin, 2.5, k & (h > .4) & (h < 1.5) & ((np.floor(s.px(np.abs(x - mx) - .17)) == 0) | (np.abs(h - 1.49) < .01) | (np.abs(h - .41) < .01)) & (np.abs(x - mx) < .19))
    s.line(skin, 2, k & (h > 1.16) & (h < 1.4) & (np.mod(np.floor(s.px(h)), 4) < 2) & (np.abs(x - mx) < .11))
    s.line(SL, 14, k & (np.abs(x - mx + .12) < .02) & (np.abs(h - .92) < .034))
    s.line(CREAM, 5, k & (np.abs(x - mx - .04) < .1) & (np.abs(h - .68) < .05) & (m > .3))
    s.paint(SL, 6, s.of('plinth', 'tray'), form=3, contact=3, edge=3, dither=0)
    # The bin.
    s.paint(GREEN, 10, s.of('bin', 'lid'), form=5, contact=4, edge=3, dither=0)
    s.line(GREEN, 6, s.of('bin') & (h < .7) & (h > .14) & (np.mod(np.degrees(np.arctan2(s.y - 2.45, s.x + 1.4)), 24) < 8))
    s.paint(['#0a0f11', '#0f1618', '#161f22'], .6, s.of('bin') & (np.hypot(s.x + 1.4, s.y - 2.45) < .19) & (h > .3), form=.5, dither=0)
    s.paint(CREAM, 9, s.of('rubbish'), form=4, dither=0)
    s.line(CREAM, 4, s.of('lid') & up & (m > .72))
    # Posts for the lamps: old green, bills torn off at the height people reach.
    g2 = fine('petrol', 4)
    s.paint(g2, 9, s.of('stem', 'door', 'hood'), form=5, contact=3, edge=2, dither=0)
    bill = s.of('stem') & (h > 1.3) & (h < 1.75) & (np.hypot(s.x, s.y) < .2)
    s.line(CREAM, 3, bill & (n > .45) & (m > .3))
    s.line(CREAM, 5.5, bill & (n > .55) & (m > .5))
    s.line('wood', 2, s.of('stem') & (h < .2) & (m > .5))
    s.flat('#ffd587', s.of('bulb_emit')).flat('#ffb84a', s.of('bulb_emit') & (h > 4.72))
    # The suitcase: brown card, corners rubbed, one label too many.
    s.paint(w, 8.5 + (n - .5) * 2, s.of('trunk'), form=5, contact=4, edge=4, dither=0)
    s.wear(w, 15, .45, s.of('trunk'))
    s.paint(w, 4, s.of('strap', 'grip'), form=5, contact=2, edge=3, dither=0)
    s.paint(CREAM, 12, s.of('label'), form=1, dither=0)
    s.done('stop')


def pane(w, h, seed):
    """Shelter glass: rain on it, a scratch or two, and the wet that rises from the ground."""
    W, Hh = round(w * 64), round(h * 64)
    p = Pix(W, Hh)
    y, x = np.mgrid[0:Hh, 0:W].astype(float)
    n = P.noise(np.dstack([x / 64 + seed * 5.1, y / 64, 0 * x]), .2, seed)
    c, a = np.zeros((Hh, W, 3)) + rgb('#8fc3aa'), np.full((Hh, W), 16.0)
    s = (x + y * .6 + seed * 17) % (W * 1.1)
    a = np.where((s > W * .2) & (s < W * .32) | (s > W * .38) & (s < W * .42), 40, a)
    a = np.where(y > Hh * (.86 - n * .3), 58, a)
    g = random.Random(seed)
    for _ in range(W * Hh // 170):
        u, v, l = g.randrange(W), g.randrange(Hh), g.choice((0, 1, 3, 7))
        a[max(0, v - l):v + 1, u] = 66
        c[v, u] = rgb('#d6f3de')
    p.a[..., :3], p.a[..., 3] = c, a
    p.frame(0, 0, W, Hh, '#2e3639')
    return p


def flats():
    """Everything flat: sheets on glass and wall, the 4, the advertisement."""
    A = Papers('stop_papers', wording.sheets())
    x, z = POLE
    o = []
    # The shop's side of the pole gets no light but the night's, which is blue: what the 4 throws on
    # the two plates under it is painted into them, and they shine with it.
    L = Papers('flag_emit', {'four': wording.four(), 'screen': wording.screen(), 'numbers': dim(wording.numbers(), .46), 'times': dim(wording.times(), .34)})
    lit = []
    for s, face in ((1, 0), (-1, 180)):
        lit.append(L.upright('numbers', 'numbers', T.at(x, 2.105, z + s * .0435), face=face, w=.38, h=.23))
        lit.append(L.upright('times', 'times', T.at(x, 1.42, z + s * .0475), face=face, w=.34, h=.54))
    for z1, face in ((BACK - .0615, 180), (BACK - .0185, 0)):
        o.append(A.upright('map', 'map', T.at((BAYS[1] + BAYS[2]) / 2, 1.42, z1), face=face, w=.87, h=.82))
    o.append(A.upright('band', 'band', T.at((W0 + W1) / 2, ROOF + .06, -2.3515), face=180, w=1.7, h=.15))
    mx, mz = MACHINE
    lean_ = math.degrees(math.atan2(.08, .4))
    o.append(A.upright('sells', 'sells', T.at(mx, 1.32, mz + .1515), face=0, lean=lean_, w=.38, h=.36))
    o.append(A.upright('slots', 'slots', T.at(mx, .9, mz + .1915), face=0, w=.38, h=.36))
    o.append(A.upright('sorry', 'sorry', T.at(mx + .03, 1.03, mz + .194), face=0, w=.2, h=.12, roll=-4))
    o.append(A.upright('bin_', 'litter', T.at(-1.4, .47, -2.236), face=0, w=.17, h=.17))
    for x0 in (1.25, 10.9):                                                       # drains in the gutter
        o.append(A.sheet('drain', 'drain', w=.62, h=.3, at=T.at(x0, -.1165, -3.17)))
    for s, face in ((1, 0), (-1, 180)):
        lit.append(L.upright('four', 'four', T.at(x, 2.51, z + s * .0475), face=face, w=.5, h=.44))
    lit.append(L.upright('screen', 'screen', T.at(mx - .035, 1.41, mz + .1385), face=0, lean=lean_, w=.2, h=.07))
    D = Papers('ad_emit', {'ad': wording.advert()})
    ad = [D.upright('ad', 'ad', T.at((W0 + BAYS[1]) / 2, 1.18, BACK + s * .1015), face=f, w=.93, h=1.64) for s, f in ((1, 0), (-1, 180))]
    G = Papers('shelter_glass_two', {'back': pane(1.03, 1.6, 1), 'last': pane(1.03, 1.6, 2), 'end': pane(1.05, 1.6, 3)})
    glass = [G.upright('g', 'back', T.at((BAYS[1] + BAYS[2]) / 2, 1.2, BACK), w=1.03, h=1.6), G.upright('g', 'last', T.at((BAYS[2] + W1) / 2, 1.2, BACK), w=1.03, h=1.6)]
    glass += [G.upright('g', 'end', T.at(q, 1.2, (BACK + FACE) / 2), face=90, w=1.05, h=1.6) for q in (W0, W1)]
    return o, lit, ad, glass


def build():
    post = lamp_post()
    solid = shelter() + pole() + machine() + bin_() + suitcase()
    paint(solid + post)
    posts = []
    for x, z, way in HEADS:
        for p in post:
            q = lay(p, T.at(x, 0, z), turn=0 if way < 0 else 180)
            posts.append(q)
    for p in post:
        bpy.data.objects.remove(p)
    papers, lit, ad, glass = flats()
    root = H.empty('stop')
    for n, parts in (('fixed', solid + posts + across() + papers), ('lit', lit), ('ad', ad), ('glass', glass)):
        hang(weld(parts, n, origin=(0, 0, 0)), root)
    return [root]


if __name__ == '__main__':
    H.begin()
    (ship if 'ship' in ARGS else trial)('stop', build())
