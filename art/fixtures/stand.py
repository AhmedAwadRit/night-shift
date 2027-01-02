"""The crate stand.   python tools/native/bl.py art/fixtures/stand.py [ship]

Two crates that fruit came in, one on its head and one on top of it, with wood wool under
whatever is for sale. Slats are thin, split and nailed; no two of them are one length."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
X, Z = .4, .375
PALE = ['#3d2a17', '#6d4a26', '#96693a', '#b98a52', '#d2a96f', '#e8c993']
DEEP = ['#2f1f14', '#573a22', '#7c5734', '#9c7549', '#b8935f', '#d3b17d']


def crate(y0, rows, seed, broken=None):
    """Posts in the corners, slats on the outside. rows: (height, how high) from the bottom."""
    g = random.Random(seed)
    o = []
    for x in (-1, 1):
        for z in (-1, 1):
            o.append(T.slab('post', (x * (X - .056) - .024, x * (X - .056) + .024), (y0 + .004, y0 + rows[-1][0] + rows[-1][1] - g.uniform(.0, .012)), (z * (Z - .042) - .02, z * (Z - .042) + .02), bevel=.004))
    for i, (h, t) in enumerate(rows):
        for side in range(4):
            j = lambda k: g.uniform(-k, k)                      # noqa: E731
            a, b = y0 + h + j(.003), y0 + h + t + j(.003)
            if side < 2:
                k = 1 if side else -1
                q = T.slab('slat', (-X + .002 + j(.004) + .004, X - .006 + j(.004)), (a, b), tuple(sorted((k * (Z - .02), k * (Z - .004)))), bevel=.003)
            else:
                k = 1 if side == 3 else -1
                q = T.slab('slat', tuple(sorted((k * (X - .032), k * (X - .016)))), (a, b), (-Z + .022, Z - .022), bevel=.003)
            bent(q, (0, a, 0), T, roll=j(.7) if side < 2 else 0, tilt=0 if side < 2 else j(.7))
            if broken == (i, side):
                # A foot went through it. The two halves are still nailed at their ends.
                H.bpy.data.objects.remove(q)
                for s, w in ((-1, .33), (1, .36)):
                    q = T.slab('slat', tuple(sorted((s * (X - .004), s * (X - w)))), (a, b), tuple(sorted((k * (Z - .02), k * (Z - .004)))), bevel=.003)
                    o.append(bent(q, (s * (X - .03), (a + b) / 2, k * Z), T, roll=s * 5.5))
                continue
            o.append(q)
            for e in (-1, 1):
                p = T.at(e * (X - .05), (a + b) / 2, k * (Z - .002)) if side < 2 else T.at(k * (X - .014), (a + b) / 2, e * (Z - .05))
                o.append(H.box('nail', .014, .014, .012, at=p - Vector((0, 0, .006))))
    return o


def build():
    H.begin()
    low = crate(0, [(.004, .066), (.092, .07), (.184, .088)], 3, broken=(1, 1))
    low.append(T.slab('board', (-X + .03, X - .03), (.262, .276), (-Z + .02, Z - .02)))
    up = crate(.28, [(.004, .084), (.108, .078), (.206, .108)], 8)
    up.append(T.slab('bed', (-X + .034, X - .034), (.4, .428), (-Z + .022, Z - .022)))
    o = low + up
    for q in low:
        q.name = 'low_' + q.name.split('.')[0]
    s = Coat(o, BIG, T, rays=20, reach=.12)
    tone = np.random.default_rng(4).uniform(-1, 1, 400)[np.maximum(s.ob, 0)]
    for names, ramp, v in ((('slat', 'post', 'bed'), PALE, 10.6), (('low_slat', 'low_post', 'low_board'), DEEP, 10.2)):
        f, w = fine(ramp, 4), s.of(*names)
        grain = np.where(s.blotch(.018, 5) * .5 + .5 * np.mod(np.floor(s.px(s.z) + 2.5 * s.blotch(.3, 3)), 4) / 3 > .8, -1.6, 0)
        s.paint(f, v + tone * 1.5 + grain * .6, w, form=3.2, contact=7, edge=3.2, dither=0)
        s.wear(f, v + 5, .2, w, scale=.08, seed=2, width=1.0)
        s.line(f, 3, w & (s.z < .02 + .03 * s.blotch(.06, 8)))
    for x, h, r in ((-.21, .55, .02), (.27, .42, .016), (.1, .23, .017)):                  # knots
        s.line('wood', 1.6, s.of('slat', 'low_slat') & (np.hypot((s.along - x) * .7, s.z - h) < r))
    s.paint('slate', 1.6, s.of('nail', 'low_nail'), form=.8, edge=0, dither=0)
    s.done('stand')
    for q in low:                          # weld() wants no more of the names
        q.name = 'slat'
    cut = Papers('stand_stencil_cut', dict(up=prints.this_way_up(), mark=prints.fruit_mark()))
    paper = Papers('stand_papers', prints.stand_sheet())
    ps = []
    for face, d in ((0, Z), (90, X - .012), (180, Z), (-90, X - .012)):
        a = math.radians(face)
        at = lambda u, h, e=0: T.at((d + e) * math.sin(a) + u * math.cos(a), h, (d + e) * math.cos(a) - u * math.sin(a))      # noqa: E731
        k = 1 if face in (0, 180) else SOUTH[0] / EAST[0]
        ps.append(cut.upright('mark', 'mark', at(-.02, .539, .0005), face=face, w=.53, h=.104))
        ps.append(cut.upright('up', 'up', at(.24, .228, -.0025), face=face, w=.13, h=.085))
    ps.append(paper.sheet('straw', 'straw', w=2 * X - .1, h=2 * Z - .08, at=T.at(0, .436, 0)))
    g = random.Random(5)
    curls = []
    for _ in range(26):                    # some of it sticks up, and some has got out
        x, z = g.uniform(-.32, .32), g.choice((-1, 1)) * g.uniform(.22, .32)
        if g.random() < .5:
            x, z = g.choice((-1, 1)) * g.uniform(.28, .34), g.uniform(-.3, .3)
        b, r = g.uniform(0, 6.3), g.uniform(.02, .04)
        p = [T.at(x + r * math.cos(b + k * 1.1), .436 + .014 * k * (3 - k) + .004, z + r * math.sin(b + k * 1.1)) for k in range(4)]
        curls.append(H.tube('curl', p, .006, seg=3, caps=False))
    m = H.mat('straw', color='#c9a263')
    for q in curls:
        q.data.materials.append(m)
    # the price, on a peg
    card = [paper.upright('price', 'price', T.at(-.2, .655, Z + .012), w=18 / SOUTH[0] * .62, h=11 / SOUTH[1] * .62, lean=6)]
    peg = T.slab('peg', (-.212, -.188), (.55, .63), (Z - .004, Z + .012), mat=m)
    gone = weld(gone_cards(paper, 'gone', (.0, .56, -.02), None, T) + [paper.upright('gone', 'gone', T.at(0, .56, -.13), face=180, w=25 / SOUTH[0], h=12 / SOUTH[1], lean=8)], 'empty_0', origin=(0, 0, 0))
    return [weld(o + ps + curls + card + [peg], 'stand')], [gone], slots('stand')


if __name__ == '__main__':
    fixed, gone, marks = build()
    bpy.context.view_layer.update()
    print(H.stats(fixed + gone + marks))
    peek('stand', fixed + gone, [Shot('play', k=7), Shot('turned', yaw=118, k=7), Shot('front', (0, 0, .35), 14, 20, .95, 5, 128, 1.1)])
    (ship if 'ship' in ARGS else trial)('stand', fixed + gone + marks)
