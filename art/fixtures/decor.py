"""What one buys to make it nicer.
    python tools/native/bl.py art/fixtures/decor.py [plant cactus bench lamp umbrellas gumball] [ship]

None of it is new. Each came from somewhere near: the depot, the platform, the roadworks."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)


def hoop(name, r, h, thick=.012, n=14, sides=5, at=(0, 0)):
    p = [T.at(at[0] + r * math.sin(math.tau * i / n), h, at[1] + r * math.cos(math.tau * i / n)) for i in range(n + 1)]
    return H.tube(name, p, thick, seg=sides, caps=False)


# ---------------------------------------------------------------- the rubber plant

def plant():
    """In a sand bucket from the depot. Tied to a cane, and it has let go of one leaf."""
    g = random.Random(11)
    pot = [H.lathe('pot', [(.165, .02), (.172, .035), (.222, .32), (.236, .326), (.238, .346), (.226, .35), (.216, .33), (.212, .305), (0, .312)], 14)]
    pot.append(hoop('bead', .195, .17, .008))
    pot.append(H.lathe('saucer', [(.2, 0), (.232, .024), (.226, .03), (.196, .012), (0, .012)], 14))
    # the handle, fallen over the back, clear of the word
    pot.append(H.tube('handle', [T.at(.232 * math.cos(a), .325 - .15 * math.sin(a), -.232 * math.sin(a) - .012) for a in np.linspace(0, math.pi, 9)], .009, seg=5))
    for x in (-.236, .236):
        pot.append(H.box('lug', .02, .044, .05, at=T.at(x, .295, 0), bevel=.004))

    stem = [(0, .3, 0), (.012, .5, .008), (-.006, .74, .012), (.012, .98, -.004), (.022, 1.17, .004)]
    grow = [H.tube('stem', [T.at(*q) for q in stem], [.021, .019, .016, .012, .008], seg=6)]
    grow.append(H.tube('cane', [T.at(-.03, .3, -.02), T.at(-.012, 1.05, -.012)], .008, seg=5))
    for h in (.52, .86):
        grow.append(hoop('tie', .024, h, .005, 7, 3, at=(-.006, 0)))

    def leaf(h, az, el, L, W, droop, name='leaf', at=None):
        """A big stiff leaf, folded a little along the middle, hanging the more the older it is."""
        x, z = at or [np.interp(h, [s[1] for s in stem], [s[i] for s in stem]) for i in (0, 2)]
        c, s = math.cos(az), math.sin(az)
        v, f = [], []
        N = 6
        for k in range(N + 1):
            t = k / N
            a = el - droop * t * 1.25
            d = L * (t + .12)
            y = h + d * math.sin(a) * (1 - .15 * t)
            r = d * math.cos(a)
            w = W * max(.02, math.sin(math.pi * min(1, .06 + t * .92)) ** .72) * (1 - .12 * t)
            for e, up in ((-1, .16), (-.5, .1), (0, 0), (.5, .1), (1, .16)):
                v.append(T.at(x + c * r - s * w * e, y + up * w, z + s * r + c * w * e))
        for k in range(N):
            for j in range(4):
                a = k * 5 + j
                f.append((a, a + 1, a + 6, a + 5))
        o = H.smoothed(H.mesh(name, v, f), 70)
        if sum(p.normal.z for p in o.data.polygons) < 0:
            o.data.flip_normals()
        if at is None:
            grow.append(H.tube('stalk', [T.at(x, h - .01, z), T.at(x + c * L * .14, h + L * .14 * math.sin(el), z + s * L * .14)], .0065, seg=4))
        return o
    leaves = []
    az = .6
    for i in range(12):
        k = i / 11
        leaves.append(leaf(.47 + i * .062, az + g.uniform(-.25, .25), .7 + .4 * k, .3 - .1 * k * k, .108 - .036 * k, .8 - .35 * k + g.uniform(-.12, .12)))
        az += 2.4
    grow.append(H.tube('sheath', [T.at(.022, 1.165, .004), T.at(.026, 1.26, .0), T.at(.03, 1.36, .004)], [.012, .015, .002], seg=5))
    fall = leaf(.012, 1.15, .1, .19, .06, .12, 'fallen', at=(.06, .1))      # one that let go last week

    s = Coat(pot, 72, T, near=leaves, rays=16, reach=.12)
    b = s.of('pot', 'bead', 'lug')
    f = fine('red', 4)
    s.paint(f, 9.8, b, form=3.4, contact=5, edge=3, dither=0)
    s.line('slate', 2.6, b & (s.blotch(.05, 4) > .8) & (s.z < .3))
    s.line(f, 14, s.of('pot') & (s.z > .326) & (s.blotch(.06, 2) > .4))
    s.paint('wood', .9, s.of('pot') & (s.nz > .8) & (s.z < .32) & (np.hypot(s.x, s.y) < .214), form=.4, contact=.8, edge=0, dither=.6)
    s.paint('putty', 2.4, s.of('saucer'), form=1, contact=1.4, edge=1, dither=0)
    s.line('petrol', 3.6, s.of('saucer') & (s.nz > .8) & (np.hypot(s.x, s.y) < .2))
    s.paint('slate', 2.8, s.of('handle'), form=1.4, contact=1, edge=0, dither=0)
    s.done('plant_pot')
    s = Coat(leaves + [fall] + grow, 72, T, rays=12, reach=.14)
    lf = fine(['#0c2a22', '#164434', '#226048', '#337d56', '#58a06a', '#93c684'], 4)
    tone = np.random.default_rng(3).uniform(-1.4, 1.4, 99)[np.maximum(s.ob, 0)]
    s.paint(lf, 8.6 + tone + np.clip(s.z - .6, 0, .7) * 5, s.of('leaf'), form=6.5, contact=4, edge=2.5, dither=0)
    s.paint('amber', 2.3, s.of('fallen'), form=1.4, contact=1, edge=.8, dither=0)
    s.line('amber', 1.2, s.of('fallen') & (s.blotch(.03, 5) > .65))
    for i, o in enumerate(leaves + [fall]):                 # the rib, painted where the fold is
        q = np.array([v.co for v in o.data.vertices]).reshape(-1, 5, 3)[:, 2]
        p = s.p[s.ob == i]
        d = np.full(len(p), 9.0)
        for a, b_ in zip(q, q[1:]):
            t = np.clip(((p - a) @ (b_ - a)) / max(1e-9, (b_ - a) @ (b_ - a)), 0, 1)
            d = np.minimum(d, np.linalg.norm(p - (a + t[:, None] * (b_ - a)), axis=1))
        m = np.zeros_like(s.on)
        m[s.ob == i] = d < .0075
        s.line(lf if o is not fall else 'amber', 17 if o is not fall else 3.4, m)
    s.paint('wood', 2.6, s.of('stem'), form=1.4, contact=1, edge=0, dither=0)
    s.paint('leaf', 3, s.of('stalk'), form=1, contact=1, edge=0, dither=0)
    s.paint('wood', 4.6, s.of('cane'), form=1, edge=0, dither=0)
    s.paint('bone', 3.4, s.of('tie'), form=.6, edge=0, dither=0)
    s.paint('orange', 2.2, s.of('sheath'), form=1.4, edge=0, dither=0)
    s.done('plant_leaf_two')
    # A flat sheet would stand off a round bucket, so the word is bent in six.
    cut = Papers('plant_stencil_cut', dict(fire=prints.fire()))
    c = cut.uv('fire')
    v, fc, uv = [], [], []
    for i in range(7):
        a = (i / 6 - .5) * 1.75 + .42
        for h in (.145, .262):
            r = .172 + (h - .035) / .285 * .05 + .0025
            v.append(T.at(r * math.sin(a), h, r * math.cos(a)))
        if i:
            m = 2 * i - 2
            fc.append((m, m + 2, m + 3, m + 1))
            u0, u1 = (c[0][0] + (c[1][0] - c[0][0]) * k / 6 for k in (i - 1, i))
            uv += [(u0, c[0][1]), (u1, c[0][1]), (u1, c[2][1]), (u0, c[2][1])]
    word = H.mesh('word', v, fc, uvs=uv, mat=cut.mat)
    return [weld(pot + [word, fall], 'plant'), weld(leaves + grow, 'leaves', origin=T.at(0, .3, 0))]


# ---------------------------------------------------------------- the cactus

def cactus():
    """Somebody walked past it with a balloon."""
    def column(name, pts, rad, seg):
        P_ = [Vector(T.at(*p)) for p in pts]
        v, f, side = [], [], None
        for i, p in enumerate(P_):
            d = ((P_[i + 1] - p) if i + 1 < len(P_) else Vector()) + ((p - P_[i - 1]) if i else Vector())
            d.normalize()
            side = side or Vector((0, 1, 0))
            side = (side - d * side.dot(d)).normalized()
            up = d.cross(side)
            for k in range(seg):
                a = math.tau * k / seg
                v.append(p + (side * math.cos(a) + up * math.sin(a)) * rad[i] * (1.1 if k % 2 == 0 else .84))
        for i in range(len(P_) - 1):
            f += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
        f.append(tuple(range(len(v) - seg, len(v))))
        return H.smoothed(H.mesh(name, v, f), 60)
    body = [column('body', [(0, .25, 0), (.0, .36, 0), (.004, .55, .0), (.0, .78, .004), (-.004, .92, .0), (-.004, .985, 0), (-.004, 1.01, 0)], [.1, .118, .132, .128, .104, .062, .02], 18)]
    body.append(column('arm', [(.09, .5, .02), (.185, .505, .03), (.25, .54, .034), (.268, .61, .036), (.266, .7, .036), (.262, .765, .034), (.26, .785, .034)], [.05, .058, .062, .062, .056, .036, .012], 12))
    body.append(column('arm', [(-.09, .64, -.01), (-.17, .64, -.012), (-.222, .67, -.014), (-.236, .73, -.014), (-.232, .81, -.012), (-.23, .85, -.012), (-.23, .866, -.012)], [.044, .05, .054, .054, .048, .03, .01], 12))
    pot = [H.lathe('pot', [(.13, 0), (.14, .01), (.176, .1), (.196, .2), (.204, .208), (.206, .262), (.196, .268), (.184, .262), (.18, .235), (0, .242)], 14)]
    pot.append(H.lathe('dish', [(.17, 0), (.2, .02), (.194, .026), (.166, .01), (0, .01)], 14))
    g = random.Random(4)
    pins = []

    def pin(c, d, l=.034):
        d = Vector(d).normalized()
        pins.append(H.tube('pin', [Vector(c), Vector(c) + d * l], [.0045, .002], seg=3, caps=False))
    for k in range(9):
        a = math.tau * k / 9
        for j in range(6):
            h = .34 + j * .105 + (k % 2) * .05
            r = np.interp(h, [.36, .55, .78, .92], [.118, .132, .128, .104]) * 1.08
            pin(T.at(r * math.cos(a), h, r * math.sin(a)), T.at(math.cos(a), .35 * g.uniform(-1, 1), math.sin(a)))
    for cx, cz, r, hs in ((.266, .036, .066, (.58, .65, .72)), (-.234, -.012, .056, (.7, .77, .83))):
        for h in hs:
            for k in range(5):
                a = math.tau * k / 5 + h * 9
                pin(T.at(cx + r * math.cos(a), h, cz + r * math.sin(a)), T.at(math.cos(a), .3, math.sin(a)), .028)
    flower = []
    for i in range(6):
        a = math.tau * i / 6
        flower.append(H.tube('petal', [T.at(-.004, 1.0, 0), T.at(-.004 + .03 * math.cos(a), 1.022, .03 * math.sin(a)), T.at(-.004 + .05 * math.cos(a), 1.035, .05 * math.sin(a))], [.008, .015, .004], seg=4))
    flower.append(H.lathe('eye', [(.014, 0), (.012, .012), (0, .016)], 6, at=T.at(-.004, 1.012, 0)))
    # what is left of the balloon, and its string
    rag = H.surface('rag', lambda u, v: T.at(.095 + .085 * u + .01 * math.sin(v * 9), .865 - .15 * v + .03 * math.sin(u * 5), .085 - .03 * u + .02 * math.sin(u * 7 + v * 6)), 5, 6)
    rag2 = H.surface('rag', lambda u, v: T.at(.13 + .05 * u, .77 - .09 * v * (1 - .5 * u), .085 + .02 * math.sin(v * 7 + u * 3)), 4, 4)
    string = H.tube('string', [T.at(.13, .71, .1), T.at(.15, .6, .135), T.at(.125, .45, .15), T.at(.16, .3, .2), T.at(.19, .2, .215), T.at(.175, .1, .225), T.at(.2, .04, .235)], .004, seg=3, caps=False)
    s = Coat(pot, 72, T, near=body, rays=16, reach=.12)
    s.paint(fine(['#10233d', '#1c4272', '#2f66a6', '#5590c8', '#93bfdf', '#d2e6ee'], 4), 8.4, s.of('pot'), form=4.4, contact=5, edge=3, dither=0)
    s.line('bone', 3.2, s.of('pot') & (np.abs(s.z - .235) < .01) & (np.abs(s.nz) < .6))
    s.paint('putty', 1.7 + s.blotch(.02, 3) * 1.4, s.of('pot') & (s.nz > .8) & (s.z < .25), form=0, contact=1, edge=0, dither=0)
    s.paint('wood', 3.4, s.of('dish'), form=1.2, contact=1.2, edge=1, dither=0)
    s.done('cactus_pot')
    s = Coat(body + pins + flower + [rag, rag2, string], 72, T, rays=12, reach=.1)
    c = fine(['#12331f', '#1f5530', '#357642', '#549653', '#7db66b', '#b0d58d'], 4)
    s.paint(c, 10.4 + (s.blotch(.12, 4) - .5) * 1.6, s.of('body', 'arm'), form=5.4, contact=5, edge=2.6, dither=0)
    s.line('wood', 3.3, s.of('body') & (s.z < .4) & (s.blotch(.05, 6) > .45 + (s.z - .3) * 4))      # corky at the foot, as old ones are
    s.paint('cream', 3.2, s.of('pin'), form=.4, edge=0, dither=0)
    s.paint('plum', 4.1, s.of('petal'), form=1.2, edge=0, dither=0)
    s.paint('amber', 4, s.of('eye'), form=.6, edge=0, dither=0)
    s.paint('red', 4.6, s.of('rag'), form=.6, contact=.6, edge=.5, dither=0)
    s.paint('bone', 3.2, s.of('string'), form=.5, edge=0, dither=0)
    s.done('cactus_two')
    return [weld(pot + body + pins + flower, 'cactus'), weld([rag, rag2, string], 'once_balloon', origin=(0, 0, 0))]


# ---------------------------------------------------------------- the bench

def bench():
    """Off the platform. The same three people have always sat in the same three places."""
    o, iron = [], []
    for i, z in enumerate((-.183, -.061, .061, .183)):
        o.append(T.slab(f'plank{i}', (-.9, .9), (.425, .468), (z - .047, z + .047), bevel=.008))
    for x in (-.68, 0, .68):
        for k in (-1, 1):                          # cast legs: a curl at the knee, a foot to screw down
            iron.append(H.tube('leg', [T.at(x, .41, k * .16), T.at(x, .33, k * .2), T.at(x, .2, k * .165), T.at(x, .09, k * .185), T.at(x, .02, k * .215)], [.022, .022, .018, .019, .024], seg=6))
            iron.append(T.slab('foot', (x - .035, x + .035), (0, .018), tuple(sorted((k * .18, k * .24))), bevel=.004))
        iron.append(T.slab('bearer', (x - .025, x + .025), (.395, .427), (-.23, .23), bevel=.005))
        iron.append(H.tube('stay', [T.at(x, .2, -.165), T.at(x, .235, 0), T.at(x, .2, .165)], .013, seg=5))
    iron.append(H.tube('stay', [T.at(-.68, .235, 0), T.at(.68, .235, 0)], .012, seg=5))
    for x in (-.3, .3):                            # arms between the places, so that nobody lies down
        iron.append(H.tube('arm', [T.at(x, h, z) for h, z in ((.46, -.18), (.56, -.185), (.6, -.15), (.605, 0), (.6, .15), (.56, .185), (.46, .18))], .0155, seg=6))
    iron += [H.lathe('bolt', [(.014, 0), (.012, .005), (0, .006)], 6, at=T.at(x, .467, z)) for x in (-.68, .68) for z in (-.183, -.061, .061, .183)]
    s = Coat(iron, 72, T, near=o, rays=14, reach=.1)
    f = fine('teal', 4)
    s.paint(f, 6.6, form=4.4, contact=5, edge=3, dither=0)
    s.line('slate', 3.3, s.of('arm') & (s.z > .585) & (s.blotch(.07, 3) > .3))                     # polished by hands
    s.line('wood', 2.4, s.of('foot', 'leg') & (s.z < .07) & (s.blotch(.04, 5) > .5))
    s.paint('slate', 3.2, s.of('bolt'), form=1, edge=.6, dither=0)
    s.done('bench_iron')
    s = Coat(o, BIG, T, near=iron, rays=16, reach=.1)
    w = fine(['#2e1b10', '#5a3820', '#7f5430', '#a37345', '#c6965f', '#e0bb86'], 4)
    grain = np.where(s.blotch(.2, 2) > .62, -.7, 0)
    s.paint(w, 9.6 + np.array([-.4, .5, -.2, .3])[np.clip(s.ob, 0, 3)] + grain, form=3.2, contact=6, edge=3.4, dither=0)
    s.paint(fine(['#3b2f22', '#6b5a44', '#94805f', '#b8a37c', '#d3c19a', '#e8dabc'], 4), 11.5 + grain, s.of('plank3') & (s.gx > .32), form=3, contact=6, edge=3, dither=0)       # a piece let in
    top = s.nz > .8
    for x in (-.6, 0, .6):
        d = np.hypot((s.gx - x) / .2, s.gz / .25)
        s.line(w, 13.4 + grain * .5, top & (d < .8 + .3 * s.blotch(.09, 4)))
        s.line(w, 15.4, top & (d < .45 + .25 * s.blotch(.06, 7)))
    s.line(w, 2, top & s.of('plank3') & (np.abs(s.gx - .32) < .009))
    s.done('bench')
    paper = Papers('bench_papers', prints.decor_sheet())
    return [weld(o + iron + [paper.sheet('brass', 'brass', w=.15, h=.06, at=T.at(0, .4695, -.183))], 'bench')]


# ---------------------------------------------------------------- the standing lamp

def lamp():
    """From somebody's front room. The shade has never sat straight."""
    o = [H.lathe('base', [(.165, 0), (.178, .008), (.178, .022), (.15, .034), (.07, .05), (.045, .075), (.03, .085), (.03, .1)], 16)]
    o.append(H.lathe('pole', [(.017, .1), (.017, .4), (.026, .41), (.034, .435), (.026, .46), (.0165, .47), (.0165, .92), (.024, .93), (.028, .945), (.024, .96), (.0155, .97), (.0155, 1.2)], 8))
    o.append(H.lathe('socket', [(.024, 1.19), (.028, 1.24), (.02, 1.25), (0, 1.25)], 8))
    o.append(H.tube('lead', [T.at(-.15, .012, -.05), T.at(-.21, .008, -.1), T.at(-.2, .008, -.19), T.at(-.1, .008, -.22), T.at(-.13, .008, -.16)], .008, seg=4))
    o += [H.lathe('bead', [(0, 0), (.007, .007), (0, .014)], 4, at=T.at(.09, .98 + i * .021, .06)) for i in range(9)]
    o.append(H.lathe('pull', [(0, 0), (.013, .008), (.009, .03), (0, .036)], 6, at=T.at(.09, .944, .06)))
    s = Coat(o, 80, T, rays=14, reach=.1)
    b = fine(['#3a2208', '#6b450f', '#99691c', '#c4922f', '#e4bd5c', '#fbe6a2'], 4)
    s.paint(b, 9.8, form=6, contact=4, edge=3, dither=0)
    s.line(b, 5.5, s.of('base') & (s.blotch(.07, 5) > .66))
    s.paint('bone', 2.6, s.of('lead'), form=1, contact=1, edge=0, dither=0)
    s.done('lamp_brass')
    n = 16

    def cone(name, rings, mat, inward=False):
        v, f, uv = [], [], []
        k_ = len(rings)
        for i in range(n + 1):
            a = math.tau * i / n
            v += [T.at(r * math.sin(a), h, r * math.cos(a)) for r, h in rings]
        for i in range(n):
            for k in range(k_ - 1):
                q = [(k_ * i + k, i, k), (k_ * (i + 1) + k, i + 1, k), (k_ * (i + 1) + k + 1, i + 1, k + 1), (k_ * i + k + 1, i, k + 1)]
                q = q[::-1] if inward else q
                f.append(tuple(j[0] for j in q))
                uv += [(j[1] / n, j[2] / (k_ - 1)) for j in q]
        return H.smoothed(H.mesh(name, v, f, uvs=uv, mat=mat), 60)
    top = [cone('shade', ((.238, 1.125), (.2, 1.285), (.148, 1.45)), H.mat('lamp_shade_emit', prints.shade_cloth()))]
    top.append(cone('inside', ((.232, 1.127), (.145, 1.446)), H.mat('lamp_inside_emit', Pix(4, 4, '#d99a48')), True))
    fr = H.mat('lamp_fringe_emit', color='#c07a26')
    for i in range(24):
        a = math.tau * i / 24
        l = .034 + .01 * (i % 3 == 0)
        q = H.box('fringe', .03, .006, l, at=(0, 0, 0), mat=fr)
        q.data.transform(Matrix.Translation(T.at(.237 * math.sin(a), 1.126 - l / 2, .237 * math.cos(a))) @ Matrix.Rotation(a, 4, 'Z'))
        top.append(q)
    for q in top:
        bent(q, (0, 1.2, 0), T, roll=3.2, tilt=-2)
    top.append(H.lathe('bulb', [(.018, 1.25), (.04, 1.29), (.036, 1.33), (0, 1.35)], 8, mat=H.mat('lamp_bulb_emit', color='#ffe9b0')))
    return [weld(o, 'lamp'), weld(top, 'shade'), H.empty('light_0', T.at(0, 1.3, 0))]


# ---------------------------------------------------------------- the umbrella stand

def umbrellas():
    """A length of glazed drain the road menders left behind, standing in a roasting tin."""
    o = [H.lathe('pipe', [(.148, .02), (.15, .03), (.15, .4), (.182, .425), (.184, .505), (.176, .512), (.158, .505), (.156, .43), (.132, .4), (.13, .06), (0, .06)], 16)]
    o.append(loft('tin', [(round_rect(.2, .19, .05), .0), (round_rect(.226, .214, .06), .05), (round_rect(.23, .218, .06), .054), (round_rect(.222, .21, .055), .05), (round_rect(.196, .186, .045), .014)], T, close=(True, True)))

    def brolly(name, x, z, lean, az, length, r, handle, fat=1.0):
        """Rolled, its point down inside the pipe."""
        n = 8
        v, f = [], []
        prof = [(r * .25, .07), (r * .8, .2), (r, .4), (r * .95 * fat, length - .16), (r * .55, length - .07), (.012, length - .055)]
        for q, h in prof:
            for k in range(n):
                a = math.tau * k / n + h * 1.5
                w = q * (1.16 if k % 2 == 0 else .8)
                v.append(Vector((w * math.sin(a), -w * math.cos(a), h)))
        for i in range(len(prof) - 1):
            f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        f.append(tuple(range(len(v) - n, len(v))))
        q = [H.smoothed(H.mesh(name, v, f), 30), H.tube(handle[0], [Vector((a, 0, length + b)) for a, b in handle[1]], handle[2], seg=6)]
        q.append(H.lathe('strap', [(r * 1.12, 0), (r * 1.12, .022)], 8, at=(0, 0, length - .2)))
        m = Matrix.Translation(T.at(x, 0, z)) @ Matrix.Rotation(math.radians(az), 4, 'Z') @ Matrix.Rotation(math.radians(lean), 4, 'Y')
        for k in q:
            k.data.transform(m)
        return q
    o += brolly('long', -.02, .03, 5, 20, .72, .04, ('crook', [(0, -.06), (0, .06), (.012, .1), (.04, .118), (.068, .102), (.076, .07)], .0125))
    o += brolly('check', .03, -.03, 8, -65, .73, .05, ('knob', [(0, -.06), (0, .02), (0, .05), (0, .075)], [.012, .012, .024, .014]), 1.1)
    o += brolly('small', -.03, -.03, 9, 170, .67, .042, ('duck', [(0, -.06), (0, .03), (.006, .06), (.03, .07), (.055, .06)], [.012, .013, .022, .018, .006]))
    o.append(H.tube('rib', [T.at(.075, .56, .045), T.at(.13, .63, .08), T.at(.2, .6, .09)], .0045, seg=3))      # the wind had one of them
    s = Coat(o, 80, T, rays=16, reach=.12)
    p = fine(['#1f100a', '#43200f', '#6d3819', '#955428', '#bd7a42', '#e2ac74'], 4)
    s.paint(p, 11.6 + (s.blotch(.1, 3) - .5) * 3, s.of('pipe'), form=6, contact=6, edge=3.4, dither=0)
    s.line('bone', 2.4, s.of('pipe') & (s.z > .43) & (s.blotch(.05, 9) > .84))                     # chipped
    s.line('slate', .3, s.of('pipe') & (np.hypot(s.x, s.y) < .14) & (s.z > .05) & (s.z < .41))
    m = fine('slate', 4)
    s.paint(m, 9.5, s.of('tin'), form=4, contact=5, edge=3, dither=0)
    s.line('wood', 1.7, s.of('tin') & (s.blotch(.05, 4) > .68))
    s.line('petrol', 3.7, s.of('tin') & (s.nz > .8) & (s.z < .02))
    s.paint('slate', 1.0, s.of('long'), form=1.6, contact=1, edge=.8, dither=0)
    s.paint('wood', 3.4, s.of('crook'), form=1.5, contact=.8, edge=0, dither=0)
    k = s.of('check')
    s.paint('red', 2.2, k, form=1.4, contact=1, edge=.6, dither=0)
    s.line('navy', 1.6, k & (np.mod(np.floor(s.px(s.z)), 7) < 2))
    s.line('cream', 2.8, k & (np.mod(np.floor(s.px(s.z)), 7) == 4))
    s.paint('wood', 1.3, s.of('knob'), form=1.4, edge=0, dither=0)
    k = s.of('small')
    s.paint('water', 3.0, k, form=1.4, contact=1, edge=.6, dither=0)
    s.line('bone', 4, k & (s.blotch(.022, 5) > .74))
    s.paint('amber', 3, s.of('duck'), form=1.2, edge=0, dither=0)
    s.paint('slate', 2.4, s.of('strap', 'rib'), form=1, edge=0, dither=0)
    s.done('umbrellas')
    return [weld(o, 'umbrellas')]


# ---------------------------------------------------------------- the gumball machine

def gumball():
    o = [H.lathe('foot', [(.18, 0), (.19, .01), (.186, .032), (.12, .055), (.06, .085), (.044, .12)], 14)]
    o.append(H.lathe('stem', [(.04, .12), (.034, .2), (.034, .33), (.052, .37), (.09, .4), (.115, .415)], 10))
    o.append(loft('body', [(round_rect(.115, .115, .02, 2), .41), (round_rect(.138, .138, .025, 2), .43), (round_rect(.138, .138, .025, 2), .6), (round_rect(.12, .12, .05, 2), .645), (round_rect(.11, .11, .09, 2), .665)], T, close=(True, True)))
    o.append(H.lathe('collar', [(.115, .655), (.122, .665), (.122, .685), (.105, .69)], 14))
    o.append(H.lathe('cap', [(.1, 1.02), (.108, 1.03), (.1, 1.055), (.045, 1.075), (.03, 1.08), (.026, 1.095), (0, 1.1)], 14))
    # the works: a plate, a handle, a flap
    o.append(T.slab('plate', (-.075, .075), (.44, .62), (.136, .148), bevel=.004))
    k = H.lathe('dial', [(.042, 0), (.042, .012), (.03, .018), (0, .018)], 12)
    k.data.transform(Matrix.Translation(T.at(0, .565, .147)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    o.append(k)
    o.append(bent(T.slab('grip', (-.034, .034), (.557, .573), (.162, .182), bevel=.004), (0, .565, .17), T, roll=24))
    o.append(bent(T.slab('flap', (-.035, .035), (.448, .505), (.15, .158), bevel=.003), (0, .505, .152), T, tilt=-16))
    g = random.Random(3)
    C = [('red', 3), ('amber', 3), ('water', 2), ('leaf', 3), ('plum', 4), ('bone', 4), ('orange', 3)]
    balls, hue = [], []
    for i in range(62):                    # only the outside of the heap is there, pressed against the glass
        t = (i + .5) / 62
        y = -.13 + .225 * t
        r = math.sqrt(max(0, .163 ** 2 - y * y)) * (1 if t < .8 else 1 - (t - .8) * 4.4)
        if t > .8:
            y = .05 + .012 * g.random() + .03 * (1 - r / .16)
        a = i * 2.39996
        balls.append(H.lathe('ball', [(0, -.031), (.027, -.0155), (.027, .0155), (0, .031)], 6, at=T.at(r * math.sin(a), .85 + y, r * math.cos(a)), turn=g.random() * 3, smooth=80))
        hue.append(g.randrange(7))
    n0 = len(o)
    parts = o + balls + [H.lathe('core', [(.06, .7), (.135, .78), (.14, .86), (.07, .9), (0, .91)], 10)]
    s = Coat(parts, 80, T, rays=12, reach=.08)
    f = fine(['#2c0b0d', '#5a1518', '#8d2424', '#b93a30', '#dc6650', '#f3a88c'], 4)
    s.paint(f, 10.2, s.of('foot', 'stem', 'body', 'cap'), form=5, contact=5, edge=4, dither=0)
    s.line('slate', 1.6, s.of('foot') & (s.blotch(.05, 6) > .74))
    m = fine('slate', 4)
    s.paint(m, 15, s.of('plate', 'dial', 'grip', 'flap', 'collar'), form=5, contact=4, edge=3.5, dither=0)
    d = np.hypot(s.gx, s.z - .565)
    s.line(m, 7, s.of('plate') & (d < .052) & (d > .043))
    which = np.array([-1] * n0 + hue + [-1])[np.maximum(s.ob, 0)]
    for c, (ramp, v) in enumerate(C):
        s.paint(ramp, v - .1, s.of('ball') & (which == c), form=1.3, contact=1.1, edge=0, dither=0)
    s.paint('red', .6, s.of('core'), form=.3, edge=0, dither=0)
    s.done('gumball')
    p = Pix(48, 32)
    p.a[:] = (205, 235, 220, 20)
    for y in range(6, 20):
        p.a[y, 9 + y // 4:12 + y // 4] = (245, 255, 250, 120)
    p.a[8:12, 15:17] = (245, 255, 250, 120)
    p.a[18:24, 38:40] = (235, 255, 245, 70)
    p.a[26:] = (210, 235, 220, 46)
    v, fc, uv = [], [], []
    n, rows = 14, 8
    for j in range(rows + 1):
        e = -1.22 + 2.4 * j / rows
        for i in range(n + 1):
            a = math.tau * i / n - 1.2
            v.append(T.at(.19 * math.cos(e) * math.sin(a), .853 + .19 * math.sin(e), .19 * math.cos(e) * math.cos(a)))
    for j in range(rows):
        for i in range(n):
            q = j * (n + 1) + i
            fc.append((q, q + 1, q + n + 2, q + n + 1))
            uv += [(i / n, j / rows), ((i + 1) / n, j / rows), ((i + 1) / n, (j + 1) / rows), (i / n, (j + 1) / rows)]
    globe = H.smoothed(H.mesh('globe', v, fc, uvs=uv, mat=H.mat('globe_glass', p)), 80)
    paper = Papers('gumball_papers', prints.decor_sheet())
    card = paper.upright('coin', 'coin', T.at(.075, .985, .145), face=26, w=.11, h=.11, lean=28)
    return [weld(parts + [card], 'gumball'), globe]


ALL = dict(plant=plant, cactus=cactus, bench=bench, lamp=lamp, umbrellas=umbrellas, gumball=gumball)

if __name__ == '__main__':
    for name in [a for a in ARGS if a in ALL] or list(ALL):
        H.begin()
        o = ALL[name]()
        bpy.context.view_layer.update()
        print('MADE', name, {k: v for k, v in H.stats(o).items() if k in ('tris', 'inside_out', 'zero_faces', 'size (w, h, d)', 'base')})
        h = max((q.matrix_world @ w.co).z for q in o if q.type == 'MESH' for w in q.data.vertices)
        peek(name, o, [Shot('play', k=6), Shot('turned', yaw=148, k=6), Shot('near', (0, 0, h * .55), 20, 25, h * 1.15, 4, 128, max(h, 2.0 if name == 'bench' else 0))])
        if 'ship' in ARGS:
            ship(name, o)
