"""The sandwich counter.   python tools/native/bl.py art/fixtures/deli.py [ship]

It was the serving hatch of a school kitchen. The block on it is older than the school. Two loaves, four tins with what
goes in between, paper, and a knife that can be picked up (`knife`). What is finished stands on the glass."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
X, Z = .44, .38
CRUST = ['#4a2410', '#7a4518', '#a5652a', '#cb8b46', '#e2ad6a', '#f2cf98']
RYE = ['#1f100a', '#3a1f12', '#5a341d', '#7c4d2c', '#a06f45', '#c49a6c']
TINS = (-.315, -.105, .105, .315)
TOP = .9


def slab(name, x, h, z, **kw):
    return T.slab(name, x, h, z, **kw)


def base():
    o = [slab('body', (-X, X), (.09, .8), (-Z, Z - .02), bevel=.014), slab('kick', (-X + .05, X - .05), (0, .1), (-Z + .04, Z - .07))]
    for a, b in ((-.41, -.012), (.012, .41)):
        o.append(slab('door', (a, b), (.14, .62), (Z - .022, Z - .004), bevel=.007))
    o.append(slab('drawer', (-.41, .41), (.645, .77), (Z - .022, Z - .004), bevel=.007))
    for x0, x1, h in ((-.12, .12, .72),):
        o.append(H.tube('bar', [T.at(x0, h, Z - .004), T.at(x0, h, Z + .024), T.at(x1, h, Z + .024), T.at(x1, h, Z - .004)], .009, seg=6))
    for x in (-.055, .055):
        o.append(H.tube('bar', [T.at(x, .44, Z - .004), T.at(x, .44, Z + .02), T.at(x, .56, Z + .02), T.at(x, .56, Z - .004)], .008, seg=6))
    # a cloth over the drawer's bar, as there is in every kitchen
    o.append(slab('cloth', (.15, .27), (.5, .8), (Z + .002, Z + .014), bevel=.004))
    return o


def block():
    """The worktop: thick, glued from strips, hollow in the middle from a hundred years of this."""
    o = [slab('block', (-.47, .47), (.8, TOP), (-.42, .43), bevel=.016, seg=2)]
    o.append(slab('board', (-.15, .15), (TOP, TOP + .016), (.1, .37), bevel=.006))
    return o


def steel():
    o = [slab('rail', (-.45, .45), (TOP, TOP + .012), (-.4, -.08))]
    for z0, z1 in ((-.41, -.395), (-.095, -.08)):
        o.append(slab('rail', (-.45, .45), (TOP, TOP + .062), (z0, z1), bevel=.004))
    for x in (-.45, *(-.21, 0, .21), .437):
        o.append(slab('rail', (x - (.006 if abs(x) < .4 else 0), x + (.006 if abs(x) < .4 else .013)), (TOP, TOP + .062), (-.395, -.095), bevel=.003))
    for x in (-.437, .437):                                                    # what carries the glass
        o.append(run('post', [T.at(x, TOP + .05, -.385), T.at(x, 1.25, -.385), T.at(x, 1.25, -.19)], .011))
    o.append(slab('lip', (-.45, .45), (1.24, 1.262), (-.2, -.186), bevel=.004))
    # paper on a roll at the right-hand end
    for z in (.02, .2):
        o.append(slab('bracket', (.4, .44), (TOP, TOP + .1), (z - .006, z + .006), bevel=.003))
    return o


def knife():
    o = [H.prism('blade', [(-.085, 0), (.045, 0), (.052, .008), (.045, .03), (-.06, .03), (-.085, .012)], .004, at=(0, 0, 0), bevel=.0)]
    o.append(H.box('grip', .085, .014, .024, at=(.092, 0, .004), bevel=.005))
    return o


def loaf(x, z, n, seed, sliced=.1):
    """A tin loaf lying along z, with its front end cut: flat sides and a top that has come over the edge."""
    g = random.Random(seed)
    prof = [(-.058, 0), (.058, 0), (.06, .062), (.07, .078), (.06, .108), (.03, .122), (-.03, .122), (-.06, .108), (-.07, .078), (-.06, .062)]
    L = .2
    v, f = [], []
    m = len(prof)
    for i in range(5):
        t = i / 4
        k = 1.0 if 0 < i else .94
        for a, b in prof:
            v.append(T.at(x + a * k + g.uniform(-.001, .001), TOP + .004 + b * k, z - L / 2 + L * t))
    for i in range(4):
        f += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
    f += [tuple(range(m)), tuple(range(5 * m - 1, 4 * m - 1, -1))]
    o = H.mesh(n, v, f)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    out = [H.smoothed(o, 40)]
    for i in range(2):                                                      # slices already off, leaning
        s = H.prism(n + 's', [(a * .97, b * .97) for a, b in prof], .014, at=(0, 0, 0), bevel=.0)
        s.data.transform(Matrix.Translation(T.at(x + .004 * i, TOP + .004, z + L / 2 + .022 + i * .021)) @ Matrix.Rotation(math.radians(9 + 5 * i), 4, 'X'))
        out.append(s)
    return out


def fillings():
    g = random.Random(5)
    o = []
    for i in range(7):                                                      # cheese, in slices
        b = H.box('cheese', .13, .15, .011, at=(0, 0, 0), bevel=.002)
        b.data.transform(Matrix.Translation(T.at(TINS[0] + g.uniform(-.008, .008), TOP + .014 + i * .0085, -.245 + g.uniform(-.012, .012))) @ Matrix.Rotation(math.radians(g.uniform(-7, 7)), 4, 'Z'))
        o.append(b)
    o += [slab('pickle', (TINS[1] - .088, TINS[1] + .088), (TOP + .012, TOP + .03), (-.38, -.11)), slab('crisp', (TINS[3] - .088, TINS[3] + .088), (TOP + .012, TOP + .034), (-.38, -.11)),
          slab('leaf', (TINS[2] - .088, TINS[2] + .088), (TOP + .012, TOP + .034), (-.38, -.11))]
    for i in range(44):                                                     # pickles
        b = H.lathe('pickle', [(.0, 0), (.022, 0), (.024, .004), (.022, .008), (0, .008)], 8)
        b.data.transform(Matrix.Translation(T.at(TINS[1] + g.uniform(-.06, .06), TOP + .03 + g.uniform(0, .034), -.245 + g.uniform(-.1, .1))) @ Euler((g.uniform(-.7, .7), g.uniform(-.7, .7), 0)).to_matrix().to_4x4())
        o.append(b)
    for i in range(20):                                                     # leaves
        w = g.uniform(.035, .055)
        pts = [(w * math.cos(math.tau * k / 7) * g.uniform(.75, 1.1), w * math.sin(math.tau * k / 7) * g.uniform(.75, 1.1), .012 * (1 if k % 2 else -1)) for k in range(7)]
        b = H.mesh('leaf', pts + [(0, 0, .004)], [(k, (k + 1) % 7, 7) for k in range(7)])
        b.data.transform(Matrix.Translation(T.at(TINS[2] + g.uniform(-.05, .05), TOP + .04 + i * .0022, -.245 + g.uniform(-.095, .095))) @ Euler((g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(0, 6))).to_matrix().to_4x4())
        o.append(b)
    for i in range(30):                                                     # crisps
        w = .03
        pts = [(w * math.cos(math.tau * k / 8), w * .8 * math.sin(math.tau * k / 8), .01 * math.cos(2 * math.tau * k / 8)) for k in range(8)]
        b = H.mesh('crisp', pts + [(0, 0, 0)], [(k, (k + 1) % 8, 8) for k in range(8)])
        b.data.transform(Matrix.Translation(T.at(TINS[3] + g.uniform(-.055, .055), TOP + .035 + i * .0016, -.245 + g.uniform(-.1, .1))) @ Euler((g.uniform(-.7, .7), g.uniform(-.7, .7), g.uniform(0, 6))).to_matrix().to_4x4())
        o.append(b)
    return o


def sign():
    """Cut to the camera: 46 across a unit and 43 up, or the word is noise."""
    p = Pix(38, 7, '#1d3f34')
    p.rect(0, 0, 38, 1, '#3e7561').rect(0, 6, 38, 1, '#10261f')
    p.text((38 - wide('FRESH')) // 2, 1, 'FRESH', '#f0e4c0')
    for x in (3, 5, 32, 34):
        p.px(x, 3, '#d98a2c')
    return p


def glass():
    p = Pix(48, 12)
    p.a[:] = (205, 232, 232, 30)
    for x in (9, 10, 12, 31, 32):
        p.a[:, x] = (240, 255, 255, 60)
    p.a[-1:] = (225, 245, 245, 150)
    p.a[:1] = (225, 245, 245, 110)
    return p


def build():
    H.begin()
    st, bl, ba = steel(), block(), base()
    s = Coat(ba, BIG, T, near=bl, rays=18, reach=.13)
    m = fine('bone', 4)
    s.paint(m, 11.6, form=4, contact=6, edge=3.2, dither=0)
    s.paint(fine('teal', 4), 8.6, s.of('door', 'drawer'), form=3, contact=5, edge=4, dither=0)
    s.line(fine('teal', 4), 5.4, s.of('door') & (s.z < .2 + .03 * s.blotch(.07, 5)))
    s.line('slate', 3, s.of('door') & (s.blotch(.05, 9) > .83) & (s.z < .36))                # trolleys
    s.paint('slate', 1.2, s.of('kick'), form=1, dither=0)
    s.paint(fine('slate', 4), 15, s.of('bar'), form=4.5, contact=3, edge=0, dither=0)
    c = s.of('cloth')
    s.paint('bone', 3.5, c, form=1, contact=1, edge=.5, dither=0)
    s.line('red', 2.4, c & ((np.abs(s.z - .53) < .012) | (np.abs(s.z - .57) < .012)))
    s.done('deli_base')
    s = Coat(bl, 96, T, near=st, rays=16, reach=.1)
    w = fine('wood', 4)
    k = np.floor((s.gz + 3) / .058).astype(int)
    shade = np.random.default_rng(3).uniform(-1.6, 1.6, 200)[k % 200]
    s.paint(w, 13.4 + shade, s.of('block'), form=4, contact=5, edge=3.4, dither=0)
    s.line(w, 9, s.of('block') & (np.mod(s.gz + 3, .058) < .006) & (s.nz > .6))
    joint = np.mod(s.gx + 3 + k * .37, .5) < .006
    s.line(w, 9, s.of('block') & joint & (s.nz > .6))
    s.line(w, 16, s.of('block') & (s.nz > .8) & (np.hypot(s.gx * .8, s.gz - .24) < .26) & (s.blotch(.06, 4) > .5))
    s.paint(['#8a5a2b', '#b98548', '#d6a868', '#e7c48c', '#f3dcae'], 2.6, s.of('board'), form=1.2, contact=1.2, edge=.8, dither=0)
    s.scratches(26, s.of('board') & (s.nz > .8), s.gx, s.gz, ['#8a5a2b', '#b98548', '#d6a868', '#e7c48c', '#f3dcae'], 1.5, length=(.04, .16), lean=.5, seed=6)
    s.done('deli_block')
    s = Coat(st, 96, T, rays=12, reach=.07)
    g = fine('slate', 4)
    s.paint(g, 14.5, form=4.4, contact=6, edge=3.6, dither=0)
    s.line(g, 16.6, s.of('rail') & (s.nz > .8) & (s.blotch(.1, 4) > .6))
    s.done('deli_steel')
    bread = {n: loaf(x, z, n, sd) for n, x, z, sd in (('white', -.335, .11, 1), ('brown', -.2, .085, 2))}
    for n, ramp in (('white', CRUST), ('brown', RYE)):
        s = Coat(bread[n], 128, T, rays=8, reach=.05)
        s.paint(ramp, 2.7, form=1.3, contact=1.3, edge=0, dither=.3)
        cut = (np.abs(s.ny) > .75)
        s.paint(['#d9b877', '#ecd6a2', '#f7e9c6'] if n == 'white' else ['#8f6238', '#ad7d4c', '#c49a6c'], 1.3, cut, form=.5, contact=.6, edge=0, dither=.5)
        s.line(ramp, 2.2, cut & (s.edge > .5) if hasattr(s, 'edge') and not callable(getattr(s, 'edge')) else cut & False)
        s.done(f'deli_{n}')
    fil = fillings()
    s = Coat(fil, 96, T, rays=6, reach=.05)
    s.paint(['#b8791a', '#dca02c', '#f0c04a', '#f9dc82'], 1.9, s.of('cheese'), form=1, contact=.8, edge=.4, dither=0)
    s.paint(['#26401a', '#47692a', '#6f9440', '#a5bf66'], 1.9, s.of('pickle'), form=1.2, contact=1, edge=.8, dither=0)
    s.paint(['#1f5a2c', '#3a8a3c', '#6bb552', '#aedd7a'], 1.9, s.of('leaf'), form=1.4, contact=1, edge=.5, dither=.3)
    s.paint(['#a8671c', '#d3932f', '#edba55', '#fadb8e'], 2.0, s.of('crisp'), form=1.3, contact=1, edge=.4, dither=.3)
    s.done('deli_fillings')
    kn = knife()
    s = Coat(kn, 160, T, rays=0)
    s.paint(fine('slate', 4), 16, s.of('blade'), form=3, edge=0, dither=0)
    s.paint('wood', 1.6, s.of('grip'), form=1.3, edge=.7, dither=0)
    s.done('deli_knife')
    k = weld(kn, 'knife', origin=(0, 0, 0))
    k.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))                 # lying on its side
    k.data.update()
    k.location = T.at(.225, TOP + .012, .3)
    k.rotation_euler = (0, 0, math.radians(68))
    roll = H.tube('roll', [T.at(.42, TOP + .085, .018), T.at(.42, TOP + .085, .202)], .042, seg=10)
    s = Coat([roll], 96, T, rays=8, reach=.06)
    s.paint('bone', 3.5, form=1.2, contact=1, edge=0, dither=0)
    s.line('orange', 2.6, np.abs(np.mod(s.gz, .06) - .03) < .007)
    s.done('deli_roll')
    sheets = Papers('deli_sheet', dict(s=Pix(12, 14, '#f3ecd9')))
    stack = [sheets.sheet('sheet', 's', w=.14, h=.17, at=T.at(.335, TOP + .0015 + i * .002, .22 + i * .003), turn=i * 3 - 4) for i in range(4)]
    paper = Papers('deli_sign', dict(s=sign()))
    board = paper.upright('sign', 's', T.at(0, 1.161, -.187), w=38 / SOUTH[0], h=7 / SOUTH[1])
    back = H.mesh('back', [T.at(-.413, 1.08, -.188), T.at(.413, 1.08, -.188), T.at(.413, 1.242, -.188), T.at(-.413, 1.242, -.188)], [(3, 2, 1, 0)], mat=H.mat('deli_dark', color='#10261f'))
    pane = H.mesh('pane', [T.at(-.45, 1.262, -.19), T.at(.45, 1.262, -.19), T.at(.45, 1.262, -.41), T.at(-.45, 1.262, -.41)], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=H.mat('deli_pane_glass_two', glass()))
    card = Papers('deli_gone', dict(c=_empty())).upright('empty_0', 'c', T.at(0, 1.32, -.3), w=.3, h=.15, lean=14)
    card.name = card.data.name = 'empty_0'
    marks = []
    for i, x in enumerate((-.27, 0, .27)):
        e = H.empty(f'slot_0_{i:02d}', T.at(x, 1.264, -.3))
        e.rotation_euler = (0, 0, math.radians((-8, 5, -3)[i]))
        marks.append(e)
    fixed = [weld(ba + bl + st + bread['white'] + bread['brown'] + fil + [roll] + stack + [board, back], 'body', origin=(0, 0, 0)), k, pane]
    return fixed, [card], marks


def _empty(w=26, h=13):
    p = paper_(w, h)
    p.text((w - wide('EMPTY')) // 2, 4, 'EMPTY', ('red', 2))
    return p


def paper_(w, h):
    return prints.paper(w, h, 'bone', 3)


if __name__ == '__main__':
    fixed, gone, marks = build()
    bpy.context.view_layer.update()
    print('MADE deli', {k: v for k, v in H.stats(fixed + gone + marks).items() if k in ('tris', 'inside_out', 'zero_faces', 'size (w, h, d)', 'base')})
    peek('deli', fixed, [Shot('play', k=6), Shot('near', at=(0, 0, .98), yaw=14, pitch=33, view=.95, k=3, density=300)])
    if 'ship' in ARGS:
        ship('deli', fixed + gone + marks)
