"""What stands at and hangs on the west wall: the stockroom's doorway and its strips, the
clock, notices, posters, the extinguisher, the socket with too much in it, steel on corners."""
from room import *
from room import HIGH, PIER, STUB, WAS_D, WALL, Coat, H, Pix, T, bpy, fine, flat, lay, math, np, old_door, plate, weld
import signs
from front import ALU, GREEN

X90 = 90                                    # what hangs on the west wall looks east


def cut_edges(w, d):
    """Where the building is sliced so that we can look in: dark, clean, a thin line of plaster."""
    p = Pix(16, 64, '#0f1c20')
    p.rect(12, 0, 1, 64, '#2f4a46').rect(13, 0, 3, 64, '#8d9683')
    for y in range(0, 64, 4):
        p.rect(1, y, 10, 1, '#142529')
    q = Pix(16, 8, '#0f1c20')
    q.rect(12, 0, 1, 8, '#2f4a46').rect(13, 0, 3, 8, '#8d9683')
    m, t = H.mat('cut_side', p), H.mat('cut_top', q)
    o = []
    p0, p1, o_ = PIER
    top = lambda a, b, z0, z1: o.append(plate('cut', [(a, HIGH, z1), (b, HIGH, z1), (b, HIGH, z0), (a, HIGH, z0)], t))   # noqa: E731
    top(-.22, 0, -.2, d)
    top(0, o_, p0, p1)
    o.append(plate('cut', [(-.22, 0, d), (0, 0, d), (0, HIGH, d), (-.22, HIGH, d)], m))
    if d > WAS_D:
        top(0, STUB, WAS_D, WAS_D + .2)
    if w > 9:
        o.append(plate('cut', [(9, HIGH, .05), (9.24, HIGH, .05), (9.24, HIGH, -.17), (9, HIGH, -.17)], t, ((.0, 0), (.6, 0), (.6, 1), (0, 1))))
    # The two walls we look over, cut off at the floor.
    k = Pix(8, 8, '#16272a')
    k.rect(0, 0, 8, 1, '#6d8276').rect(0, 1, 8, 1, '#2f4a46')
    e, f = H.mat('cut_kerb', k), flat('cut_dark', '#0c171b')
    a, b = d, d + .16
    o.append(plate('kerb', [(-.22, .07, b), (w + .16, .07, b), (w + .02, .07, a), (0, .07, a)], e, ((0, 0), (1, 0), (1, 1), (0, 1))))
    o.append(plate('kerb', [(-.22, -.05, b), (w + .16, -.05, b), (w + .16, .07, b), (-.22, .07, b)], f))
    o.append(plate('kerb', [(w + .16, .07, b), (w + .16, .07, -.2), (w, .07, -.2), (w, .07, a)], e, ((0, 0), (1, 0), (1, 1), (0, 1))))
    o.append(plate('kerb', [(w + .16, -.05, b), (w + .16, -.05, -.2), (w + .16, .07, -.2), (w + .16, .07, b)], f))
    return o


def doorway(d):
    z = old_door(d)
    o = []
    for s in (-1, 1):
        o.append(T.slab('steel', (-.05, .034), (0, 2.08), (z + s * .53 - .035, z + s * .53 + .035), bevel=.008))
        o.append(T.slab('guard', (.034, .042), (.02, 1.1), (z + s * .53 - .03, z + s * .53 + .03)))
    o.append(T.slab('steel', (-.05, .034), (2.04, 2.1), (z - .565, z + .565), bevel=.008))
    o.append(T.slab('rod', (.036, .052), (1.975, 2.0), (z - .5, z + .5)))
    p = Pix(32, 64, '#0b1517')                        # what little of the stockroom shows between the strips
    for y in (14, 30, 46):
        p.rect(3, y, 26, 1, '#1d3032')
        for i, x in enumerate((4, 11, 19)):
            hgt = (7, 10, 5)[(i + y) % 3]
            p.rect(x, y - hgt, 6, hgt, ('#221a13', '#152425', '#2a2118')[(i + y // 7) % 3]).rect(x, y - hgt, 6, 1, '#30383a')
    p.rect(0, 58, 32, 6, '#101d1e')
    dark = plate('beyond', [(-.045, 0, z + .5), (-.045, 0, z - .5), (-.045, 2.05, z - .5), (-.045, 2.05, z + .5)], H.mat('beyond', p))
    return o, dark


def strips(d):
    """Seven lengths of freezer curtain. The outer ones are the amber you are meant to see."""
    z = old_door(d)
    arts = {}
    g = np.random.default_rng(4)
    for i in range(7):
        w, h = 9, 86
        p = Pix(w, h)
        y, x = np.mgrid[0:h, 0:w]
        base = np.array([[118, 146, 132], [131, 158, 143], [109, 137, 124]][i % 3] if 0 < i < 6 else [176, 118, 52], float)
        k = np.ones((h, w))
        k *= np.where(x == 0, 1.2, np.where(x == w - 1, .72, 1))
        k *= np.where((x == 3) | (x == 6), .93, 1)
        lowy = y / h
        dirty = (lowy > .72 + g.uniform(-.05, .06, w)[x]) * .22 + (lowy > .9) * .16
        k *= 1 - dirty
        scr = np.zeros((h, w), bool)
        for _ in range(3):
            y0, x0 = g.integers(48, 78), g.integers(0, 5)
            scr[y0, x0:x0 + 4] = True
        k = np.where(scr, k * 1.25, k)
        p.a[..., :3] = np.clip(base * k[..., None], 0, 255)
        p.a[..., 3] = np.where(lowy < .02, 255, 206 - 26 * (np.abs(x - 4) < 2) + 40 * (dirty > .3))
        arts[f's{i}'] = p
    S = Papers('strip_glass_two', arts)
    out = []
    long = [1.93, 1.9, 1.94, 1.92, 1.66, 1.93, 1.91]
    lean = [.9, -1.6, 1.2, 2.6, -.7, -2.2, 1.1]
    for i in range(7):
        w2, L = .084, long[i]
        u = S.uv(f's{i}')
        v, f, uv = [], [], []
        n = 4
        for j in range(n + 1):
            t = j / n
            bow = .012 * math.sin(t * 3 + i * 1.7) + .02 * t * t * math.sin(i * 2.4)
            v += [T.at(bow, -L * t, w2), T.at(bow + .006 * (-1) ** i, -L * t, -w2)]
        for j in range(n):
            f.append((2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j))
            a, b = u[3][1] + (u[0][1] - u[3][1]) * j / n, u[3][1] + (u[0][1] - u[3][1]) * (j + 1) / n
            uv += [(u[0][0], b), (u[1][0], b), (u[1][0], a), (u[0][0], a)]
        o = H.mesh(f'curtain_{i}', v, f, uvs=uv, mat=S.mat)
        o.location = T.at(.044 + (i % 2) * .014, 1.985, z - .42 + i * .14)
        o.rotation_euler = (math.radians(lean[i]), 0, 0)
        out.append(o)
    return out


def fittings(d):
    """Solid things on the wall."""
    p0, p1, out = PIER
    z = old_door(d)
    o = []
    # Steel on the pier's corners, one of them bent by the same trolley.
    for zz, s in ((p0, 1), (p1, -1)):
        o.append(T.slab('guard', (out, out + .006), (.125, 1.34), (min(zz, zz + s * .045), max(zz, zz + s * .045))))
        o.append(T.slab('guard', (out - .045, out + .006), (.125, 1.34), (min(zz, zz - s * .006), max(zz, zz - s * .006))))
    # The socket on the pier and everything in it.
    c = (p0 + p1) / 2
    X = out
    o.append(T.slab('pipe', (X, X + .022), (1.3, 2.49), (c - .012, c + .012)))
    o.append(T.slab('socket', (X, X + .03), (1.18, 1.3), (c - .1, c + .1), bevel=.006))
    o.append(T.slab('block', (X + .03, X + .085), (1.195, 1.285), (c - .02, c + .075), bevel=.006))
    for i, zz in enumerate((c - .062, c + .0, c + .052)):
        x = X + (.03 if i == 0 else .085)
        o.append(T.slab('plug', (x, x + .034), (1.215, 1.262), (zz - .02, zz + .02), bevel=.004))
    # The extinguisher, its bracket, its plate.
    ze = z - .78
    o.append(H.lathe('bottle', [(0, 0), (.066, .004), (.072, .02), (.072, .3), (.06, .345), (.024, .375), (.022, .4)], 12, at=T.at(.095, .5, ze)))
    o.append(T.slab('valve', (.07, .13), (.895, .925), (ze - .014, ze + .05), bevel=.004))
    o.append(T.slab('valve', (.07, .15), (.94, .955), (ze - .012, ze + .07), bevel=.003))
    o.append(H.tube('hose', [T.at(.1, .905, ze - .02), T.at(.13, .86, ze - .075), T.at(.14, .72, ze - .09), T.at(.12, .6, ze - .082)], .013, seg=5))
    o.append(T.slab('strap', (.0, .172), (.69, .72), (ze - .078, ze + .078), bevel=.004))
    # Board and clock frames.
    zb = (5.99, 7.32)[d > WAS_D]
    o += [T.slab('wood', (0, .03), (h0, h1), (z0, z1), bevel=.005) for h0, h1, z0, z1 in ((1.49, 1.525, zb - .47, zb + .47), (2.115, 2.15, zb - .47, zb + .47), (1.49, 2.15, zb - .47, zb - .44), (1.49, 2.15, zb + .44, zb + .47))]
    # The tile that came off, waiting where it was put.
    f = T.slab('fallen', (0, .012), (0, .245), (-.12, .12), bevel=.003)
    f.data.transform(Matrix.Translation(T.at(.11, .002, 5.88)) @ Matrix.Rotation(math.radians(-22), 4, 'Y') @ Matrix.Rotation(math.radians(5), 4, 'Z'))
    o.append(f)
    return o, dict(clock=(out + .002, 2.25, c), board=zb, ext=ze, pier=c)


def clock(at, art):
    """Hands are objects of their own, both up at twelve, turning about z."""
    e = H.empty('clock', T.at(*at))
    e.rotation_euler = (0, 0, math.radians(90))
    case = H.lathe('case', [(0, .0), (.215, .0), (.222, .012), (.222, .05), (.205, .064), (.198, .05), (0, .05)], 18)
    case.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    s = Coat([case], 64, rays=10, reach=.05)
    s.paint('slate', 1.2, form=1.2, contact=1, edge=1.4, dither=0)
    s.done('clock')
    face = art.upright('dial', 'dial', (0, -.052, 0), w=.4, h=.4)
    body = weld([case, face], 'clock_body', origin=(0, 0, 0))
    body.parent = e
    for n, w, l, y, c in (('clock_hour', .03, .1, -.058, '#1b2325'), ('clock_minute', .022, .155, -.064, '#1b2325')):
        o = H.mesh(n, [(-w / 2, 0, -.03), (w / 2, 0, -.03), (w / 3, 0, l), (-w / 3, 0, l)], [(0, 1, 2, 3)], uvs=[(0, 0)] * 4, mat=flat('hand', c))
        o.parent, o.location = e, (0, y, 0)
    return e


def build(w, d):
    solid, at = fittings(d)
    door, dark = doorway(d)
    s = Coat([*solid, *door], 64, T, rays=12, reach=.12)
    a, g = fine(ALU, 4), fine(GREEN, 4)
    s.paint(g, 11, s.of('steel'), form=2.4, contact=3, edge=3, dither=0)
    hit = s.of('steel', 'guard') & (np.abs(s.z - .4) < .16) & (s.blotch(.05, 3) > .5)
    s.paint(a, 13, s.of('guard', 'rod'), form=3, contact=3, edge=3, dither=0)
    s.line(a, 9, s.of('guard') & (s.blotch(.07, 5) > .66))
    s.line('slate', 3, hit & s.of('steel'))
    s.line('mint', 1, hit & (s.blotch(.03, 8) > .62))                                  # some of the trolley
    s.line(a, 5, s.of('guard') & (np.mod(s.z, .36) < .016) & (np.abs(s.z - .4) > .2))
    s.paint('bone', 2.5, s.of('pipe', 'socket'), form=.8, contact=1, edge=.8, dither=0)
    s.paint('bone', 3.1, s.of('block'), form=.8, contact=1, edge=.6, dither=0)
    s.paint('slate', 1.2, s.of('plug'), form=.8, edge=.8, dither=0)
    s.paint('red', 2.1, s.of('bottle'), form=1.2, contact=1, edge=.6, dither=0)
    s.line('bone', 3, s.of('bottle') & (np.abs(s.z - .66) < .05) & (s.nx > .3))
    s.paint('slate', 1.4, s.of('valve', 'hose', 'strap'), form=1, edge=.8, dither=0)
    s.paint('wood', 2.6, s.of('wood'), form=.9, contact=1, edge=.9, dither=0)
    s.paint(['#2c4a41', '#4d7768', '#6f9a88', '#8fb8a4', '#b3d2c2'], 2.7, s.of('fallen'), form=.6, edge=.8, dither=0)
    s.line('putty', 3, s.of('fallen') & (s.nz > .3) & (s.nx < .5))
    s.done('room')

    P_ = Papers('room_papers', {k: v for k, v in signs.sheet_room().items() if k not in ('fruit', 'dial', 'poster_2')})
    C = Papers('room_loose_cut', {k: signs.sheet_room()[k] for k in ('fruit', 'dial', 'poster_2')})
    z = old_door(d)
    up = lambda q, k, x, h, zz, ww, hh, **kw: q.upright(k, k, T.at(x, h, zz), face=X90, w=ww, h=hh, **kw)      # noqa: E731
    flatp = [up(P_, 'stock', .013, 2.29, z, 1.08, .3), up(P_, 'board', .012, 1.82, at['board'], .88, .6), up(P_, 'exting', .004, 1.2, at['ext'], .2, .2),
             up(P_, 'odd', .0025, .75, 4.625, .25, .25), up(P_, 'hole', .0025, .25, 5.885, .25, .25), up(C, 'fruit', .003, .75, 4.625, .75, .75),
             up(P_, 'calendar', .008, 1.92, 4.7, .42, .54, roll=-1.5), up(P_, 'licence', .012, 1.92, .42, .42, .28), up(P_, 'vent', .01, 2.28, .46, .5, .26)]
    if d > WAS_D:
        flatp += [up(P_, 'routes', .01, 1.92, 6.22, 1.0, .76, roll=.8), up(P_, 'aid', .118, 1.72, at['ext'] - .02, .34, .33)]
        solid_aid = T.slab('aidbox', (0, .117), (1.555, 1.885), (at['ext'] - .19, at['ext'] + .15))
        solid_aid.data.materials.append(flat('aid_side', '#8f958a'))
        flatp.append(solid_aid)
    # Cables of whatever is plugged in.
    c, x = at['pier'], PIER[2]
    cables = [cord('cable', [T.at(x + .1, 1.21, c), T.at(x + .09, .95, c + .03), T.at(x + .05, .5, c + .16), T.at(x + .03, .14, c + .2)], .009, 4, curly=False),
              cord('cable', [T.at(x + .1, 1.21, c + .05), T.at(x + .1, 1.0, c + .12), T.at(x + .06, .9, c + .2), T.at(.02, .98, c + .3), T.at(.012, 1.12, c + .36)], .009, 4, curly=False),
              cord('cable', [T.at(x + .05, 1.21, c - .06), T.at(x + .06, .9, c - .1), T.at(x + .02, .4, c - .24), T.at(.02, .1, c - .32)], .009, 4, curly=False)]
    still = weld(cut_edges(w, d) + [dark], 'building', origin=(0, 0, 0))
    things = weld([*solid, *door, *flatp, *cables], 'things', origin=(0, 0, 0))
    posters = []
    for i, (q, roll) in enumerate(((P_, 1.2), (P_, -1), (C, 1.8))):
        o = up(q, f'poster_{i}', 0, 0, 0, .75, .82, roll=roll)
        o.data.transform(Matrix.Translation(-T.at(0, 0, 0)))
        o.location = T.at(.013, 1.87, 1.6 + 1.12 * i)
        posters.append(o)
    return [still, things, *posters, clock(at['clock'], C)], strips(d)
