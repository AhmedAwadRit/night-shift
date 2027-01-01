"""The clerk: whoever is on nights. Shirt, apron, visor, trainers.

    python art/people/clerk.py            # cut and hang the clothes, then paint and export
    python art/people/clerk.py paint      # only the second half

The apron is an object of its own, called `apron`, because in the floor it walks about with nobody
in it. Its cloth is painted in greys on the material `tint_apron`, which is orange as it comes: the
colour the player picks goes on that material alone, set_shader_parameter("albedo", colour). What is
in its pockets, the badge and the shop's mark are on `things_cut` and keep their own colours."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]
MADE = ROOT / 'artifacts/people/clerk.npz'

CUT = [
    dict(n=7, round=(118, 242), up=(8, -10, -30), w=.050, thick=.012, lift=.010, wild=5),
    dict(n=8, round=(105, 255), up=(34, 14, -4), w=.055, thick=.014, lift=.008),
    dict(n=3, round=(62, 112), up=(26, 10, -6), w=.045, thick=.011, lift=.004, sweep=10),
    dict(n=3, round=(248, 298), up=(26, 10, -6), w=.045, thick=.011, lift=.004, sweep=-10),
    dict(n=9, round=(75, 285), up=(66, 44, 24), w=.060, thick=.018, lift=.012),
    dict(n=8, round=(-72, 72), up=(80, 56, 27), w=.056, thick=.022, lift=.010, sweep=12, wild=8, ragged=4),
    dict(n=6, round=(-55, 60), up=(88, 70, 44), w=.054, thick=.028, lift=.026, sweep=24, wild=14, ragged=8),
]


def cut_out():
    import numpy as np
    import cloth as C
    import cut
    import flesh
    import hair
    import hats
    import heads
    import sew
    import shoes
    M = flesh.stance(flesh.EASY)
    b = flesh.body('plain')
    fists = flesh.posed(flesh.mitten(b), M)
    form = C.Form(b)
    parts = []
    # ---- trainers and trousers
    sh = shoes.pair(shoes.shoe(laces=0, tongue=False, loop=False))
    parts += sh
    on = [(p.P, p.F) for p in sh if p.name in ('sole', 'upper')]
    legs = cut.Legs(form, long=1.10, bottom=.112, hem=.076)
    W = C.weigh(form, legs.P, legs.F, rounds=4)
    pin = np.zeros(len(legs.P))
    pin[legs.ring(0)], pin[legs.ring(1)] = .9, .3
    h = C.drape(legs, C.Form(fists, over=on, barefoot=False), M, W, pin, gap=.009, stiff=.6, rub=.6, floor=.012, grow=legs.grow)
    t = sew.Part('trousers', h.P, h.F, W, lines=legs.seams(h.P))
    t.fine = h.fine
    parts.append(legs.lay_flat(t))
    C.tuck_in(sh, h.P, W, h.P[legs.cuffs().ravel()])
    lc = legs.charts(h.P, h.N, W)
    for k in ('leg_l', 'leg_r'):
        parts.append(sew.lining('hem_in', lc[k], 1, thick=.006))
    parts.append(sew.band('belt', lc['hips'], .02, .90, thick=.013, rows=1))
    for c in (-9.5, 9.5):
        parts.append(sew.patch('loop', lc['hips'], .46, c, .016, .050, thick=.018, n=(1, 1)))
    for s in (-1, 1):
        r, c = lc['hips'].near((s * .064, 0, .775), 'back')
        parts.append(sew.patch('back_pocket', lc['hips'], r, c, .078, .080, thick=.007, n=(2, 3), shape=lambda a, q: (a * np.where(q < -.5, .82, 1), q - .10 * (1 - np.abs(a)) * (q < -.5))))
    on.append((h.P, h.F))
    low = (h.P, W)
    # ---- the apron comes first: it is pulled tight, and what is under it gives way
    ap = cut.Apron(form, wide=((1.085, .080), (1.0, .088), (.965, .108), (.932, .158), (.905, .222), (.70, .262), (.38, .285)), waist=.905, ease=.026, down=11)
    apW = C.skirt(C.weigh(form, ap.P, ap.F, rounds=4), ap.P, waist=.88, full=.68, front=.98, width=.05, knee=.55)
    apP = flesh.move(ap.P, apW, M)
    i = ap.ids
    bib = ap.chart(apP, C.point_normals(apP, ap.F), apW)
    ties = []
    for s in (-1, 1):
        e = bib.at(ap.at_waist, s * ap.cols / 2, 0)
        a0 = np.arctan2(e[0], -(e[1] - form.axis(e[2])))
        a = np.linspace(a0, s * np.pi, 12)
        z = np.linspace(e[2], .918, 12)
        r = form.reach(z, a) + np.r_[.014, np.full(11, .020)]
        q = np.stack([r * np.sin(a), form.axis(z) - r * np.cos(a), z], 1)
        q[0] = e - C.unit(q[1] - e) * .018
        ties.append((q, C.unit(np.stack([np.sin(a), -np.cos(a), a * 0], 1))))
    g = np.stack(np.meshgrid(np.arange(0, ap.at_waist + 1.6, .5), np.arange(0, ap.cols + .1, .5) - ap.cols / 2, indexing='ij'), -1).reshape(-1, 2)
    tight = [(bib.at(g[:, 0], g[:, 1]), bib.normal(g[:, 0], g[:, 1]))]
    for q, n in ties:
        q = sew.finer_line(q, 44)
        n = np.repeat(n, 4, 0)[:45]
        tight += [(q + [0, 0, up], n) for up in (-.016, 0, .016)]
    tight = [np.vstack(k) for k in zip(*tight)]
    # ---- the shirt, tucked in, its sleeves rolled
    top = cut.Top(form, ease=.026, shoulder=.013, neck=(.068, .068), neck_z=(1.156, 1.232, 1.238), hem=.884, rows=7, wide=.012, taper=.35, sleeve=(.078, .068, .062), past=-.122, sleeve_rows=9)
    W = C.weigh(form, top.P, top.F)
    P1 = flesh.move(top.P, W, M)
    q = top.ring(top.rows - 1)
    a = np.arctan2(top.P[q, 0], -(top.P[q, 1] - form.axis(.884)))
    r = form.reach(np.full(len(q), .884), a) + .006                  # inside the belt
    P1[q] = np.stack([r * np.sin(a), form.axis(.884) - r * np.cos(a), np.full(len(q), .884)], 1)
    room = np.full(len(top.P), .010)
    room[q] = 0
    grow = np.ones((len(top.F), 2))
    grow[~top.arm], grow[top.arm] = (1.03, 1.09), (1.02, 1.10)
    grow[~top.arm & (top.at[:, 0] < 6)] = 1.02
    grow[top.arm & (top.at[:, 0] >= 7)] = 1
    pin = np.zeros(len(top.P))
    pin[top.ring(0)], pin[top.ring(1)], pin[q] = .8, .15, 1
    for j, k in ((-1, 1.0), (-2, .9), (-3, .3)):
        pin[top.sleeves[:, j].ravel()] = k
    h = C.drape(top, C.Form(fists, over=on), M, W, pin, start=P1, gap=room, stiff=.75, squash=.6, grow=grow, near=.006, keep=q)
    h.P = C.press(h.P, *tight, gap=.007)
    h.N = C.point_normals(h.P, h.F)
    shirt = sew.Part('shirt', h.P, h.F, W, lines=top.seams(h.P))
    shirt.fine = h.fine
    parts.append(top.lay_flat(shirt))
    ch = top.charts(h.P, h.N, W)
    tr = ch['trunk']
    for k in ('sleeve_l', 'sleeve_r'):
        n = ch[k].rows
        parts.append(sew.lining('cuff_in', ch[k], 1, thick=.008))
        parts.append(sew.band('roll', ch[k], n - 1.75, n - .75, thick=.008, rows=1))
        parts.append(sew.band('roll', ch[k], n - 1.15, n - .06, thick=.015, rows=1))
    parts.append(sew.band('placket', tr, .15, 6.5, -.55, .55, thick=.005, rows=6, cols=1))
    P, F = sew.disc(.010, .004, 6)
    for r in (1.2, 3.1):
        parts.append(sew.solid('button', tr, r, 0, P, F, out=.005, uv=sew.flat_uv(P, F)))
    col = sew.collar('collar', tr, gap=.9)
    parts.append(col)
    on += [(h.P, h.F), (col.P, col.F)]
    # ---- the apron's skirt hangs from the ties
    hem = ap.ids[:ap.at_waist + 1].ravel()
    pin, room = np.zeros(len(ap.P)), np.full(len(ap.P), .012)
    pin[hem], room[hem] = 1, -1
    pin[i[ap.at_waist + 1]] = .3
    grow = np.ones((len(ap.F), 2))
    grow[ap.cols * ap.at_waist:, 0] = 1.06
    W = apW
    h = C.drape(ap, C.Form(fists, over=on[:-2] + [(h.P, h.F)]), M, W, pin, start=apP, gap=room, stiff=.75, squash=.6, grow=grow, near=.009, keep=hem)
    h.P[hem] = apP[hem]
    h.N = C.point_normals(h.P, h.F)
    c = ap.chart(h.P, h.N, W)
    cloth = sew.slab('apron', c, thick=.007)
    cloth.fine = h.fine
    parts.append(cloth)
    r, k = c.near((0, 0, .728), 'front')
    parts.append(sew.patch('ap_pocket', c, r, k, .226, .116, thick=.011, n=(8, 3), chamfer=.10, sink=.001))
    pen_at, rag_at = c.walk(r, k, .078, .062), c.walk(r, k, -.066, .034)
    P, F = sew.block(.011, .052, .009, .7)
    parts.append(sew.solid('pen', c, *pen_at, P, F, out=.012, turn=6, uv=sew.flat_uv(P, F)))
    parts.append(sew.patch('rag', c, *rag_at, .058, .085, thick=.017, n=(3, 4), lift=.006, turn=-8, shape=lambda a, q: (a * (1 + .18 * (q < 0)) + .10 * np.sin(q * 4), q - .12 * a * (q < -.4)), sink=-.006))
    r, k = c.near((-.038, 0, 1.056), 'front')
    parts.append(sew.patch('badge', c, r, k, .055, .032, thick=.010, n=(1, 1), turn=-4, sink=0, slope=.1))
    r, k = c.near((0, 0, .966), 'front')
    parts.append(sew.patch('mark', c, r, k, len(MARK[0]) / 128, len(MARK) / 128, thick=.0068, n=(4, 4), sink=0, slope=.05))
    # its straps
    field = C.Form(fists, over=on).skin
    under = np.vstack([low[0], shirt.P, h.P]), np.vstack([low[1], shirt.W, W])
    for s in (-1, 1):
        A = c.at(0, s * (ap.cols / 2 - 1.3), .004)
        q = np.array([[s * abs(A[0]), A[1], A[2] - .012], [s * abs(A[0]), A[1] + .004, A[2] + .010], (s * .080, -.085, 1.150), (s * .096, -.035, 1.215), (s * .102, .015, 1.235), (s * .094, .070, 1.205), (s * .060, .110, 1.115), (0, .122, 1.030), (s * -.062, .118, .970), (s * -.104, .105, .926)])
        q, n = sew.snug(sew.finer_line(q, 24), field, gap=.005 if s < 0 else .0085, hold=(0, 1, -1))
        parts.append(sew.ribbon('strap', q, n, .034, .005, C.borrow(q, *under)))
    ties = [sew.ribbon('tie', q, n, .042, .005, C.borrow(q, *under)) for q, n in ties]
    parts += ties
    k = np.array([0, max(t.P[:, 1].max() for t in ties) + .001, .914])
    parts += sew.bow('bow', k, (0, 1, .05), (0, 0, 1), C.borrow(k[None], *under)[0], w=.042, loops=(.135, .120), ends=(.275, .225), field=field)
    # ---- head, neck, forearms and hands
    P, F, W = heads.head('plain', dict(brow=-2, chin=1))
    P = flesh.move(P, W, M)
    parts.append(sew.Part('head', P, F, W, heads.lay_flat(P, F), angle=48))
    for n, mid, size in (('eyes_cut', heads.EYES, heads.EYES_SIZE), ('mouth_cut', heads.MOUTH, heads.MOUTH_SIZE)):
        q, f, w, uv = heads.decal(P, F, W, mid, size)
        parts.append(sew.Part(n, q, f, w, np.concatenate([uv, uv[:, 2:]], 1), mat=n, angle=60))
    sk = hair.Skull(P, F)
    rise = lambda a: 25 - 14 * (1 - np.cos(np.radians(a))) / 2       # pushed back a little: the camera is above
    parts.append(hats.press(hair.comb('hair', sk, CUT, seed=4), sk, rise, 8))
    parts += hats.visor(sk, rise, brim=.062, tilt=.017)
    P, F, W = heads.chest('plain')
    parts.append(sew.Part('chest', flesh.move(P, W, M), F, W, heads.one_piece(P, F), angle=60))
    for s in 'lr':
        P, F, W = heads.hand('plain', s, arm=.80)
        parts.append(sew.Part('hand', flesh.move(P, W, M), F, W, heads.hand_flat(P, F, s), angle=50))
    MADE.parent.mkdir(parents=True, exist_ok=True)
    sew.save(MADE, parts, M)
    print('cut', sum(p.tris() for p in parts), 'triangles:', {n: sum(p.tris() for p in parts if p.name == n) for n in dict.fromkeys(p.name for p in parts)})
    return parts


SHIRT = '#6f7f84 #98a6a5 #c2ccc4 #e6ebe0 #f9f9ef'.split()
SLATE = '#0f161b #1b262d #2d3b44 #43535c #5d6d74 #7a888c'.split()
CANVAS = '#77736a #a39f92 #cac6b7 #e9e6da #faf8ef'.split()
RUBBER = '#5e5a52 #8b877c #b7b3a7 #d6d3c7'.split()
LEATHER = '#1a100b #33201a #523628 #7a563c #a07a55'.split()
ORANGE = '#6a1e12 #98301a #c4431f #e4572e #f47c4a #ffa678'.split()
GREY = '#666666 #7e7e7e #979797 #b0b0b0 #c6c6c6 #dadada #eaeaea #f6f6f6 #ffffff'.split()
SKIN = '#8a5238 #b57c58 #d9a47a #ecbf95 #f6d5b0'.split()
HAIR = '#0f0b0a #1e1613 #33261f #4b392f #69523f'.split()
APRON = ('apron', 'ap_pocket', 'strap', 'tie', 'bow')
THINGS = ('pen', 'rag', 'badge', 'mark')
# the shop's mark: a moon coming up over a wet floor
MARK = ['......####......', '....########....', '..############..', '..############..', '.##############.', '.##############.', '################', '################', '................', '................', '..############..', '..############..', '................', '.....######.....']
FACE = dict(iris=('#241712', '#5f4029'), thick=2, lip='#b06a52', mild=1)


def paint_apron(w, ap, bits, own, pattern=None, name=''):
    """The apron in greys, to be tinted, and what is on it in its own colours. pattern(s): what is woven into it."""
    import numpy as np
    import dress as D
    # ---- the apron, in greys
    s = D.Cloth(w, ap, near=own)
    of = s.of
    print('apron texture', s.w, s.h, round(s.used, 2))
    s.cloth(GREY, 5.9, of('apron'), form=1.4, folds=1.7, mottle=.3, contact=2.0, dither=0)
    if pattern:
        pattern(s)
    s.cloth(GREY, 5.0, of('waistband'), form=1.2, folds=0, mottle=.2, edge=1.0, dither=0)
    s.cloth(GREY, 4.1, of('ap_pocket'), form=1.0, folds=.8, mottle=.2, edge=1.0, dither=0)
    s.cloth(GREY, 4.2, of('strap', 'tie', 'bow'), form=1.4, folds=0, mottle=.2, edge=1.0, dither=0)
    front = of('apron') & (s.ny < 0)
    # paler where hands are wiped, all night, and where the counter's edge rubs
    hand = np.hypot((np.abs(s.x) - .165) / .055, (s.z - .640) / .085) + 1.1 * (s.blotch(.035, 6) - .5)
    s.nudge(GREY, 1, front & (hand < 1.05), 0).nudge(GREY, 1, front & (hand < .6), 0)
    s.nudge(GREY, 1, front & (np.abs(s.z - .895 - .01 * s.blotch(.03, 2)) < .013) & (s.blotch(.04, 11) > .42), 0)
    d, a = s.run(w.line('apron', 'edge'), within=of('apron'))
    s.nudge(GREY, -2, of('apron') & (np.abs(d - .018) < .004), 0).nudge(GREY, 1, of('apron') & (d < .009), 0)
    d, a = s.run(w.line('ap_pocket', 'edge'), within=of('ap_pocket'))
    m = of('ap_pocket')
    top = m & (s.z > s.z[m].max() - .012)
    s.nudge(GREY, 2, top, 0).nudge(GREY, -1, m & ~top & (np.abs(d - .010) < .004) & (np.floor(a * 128) % 3 < 2), 0)
    s.nudge(GREY, -2, m & ~top & (np.abs(s.x - .020) < .004), 0)
    s.done('tint_apron' + name)
    # ---- what is in its pockets and on it
    s = D.Cloth(w, bits, reach=.05, near=ap)
    of = s.of
    s.paint(['#16324a', '#2a5a86', '#3f7fb4', '#7fb2d8'], 1.8, of('pen'), form=.7, dither=0)
    s.cloth(['#7d8f98', '#aebcc0', '#d9e0dc', '#f2f4ec'], 2.2, of('rag'), folds=.8, dither=0)
    s.nudge(['#2f5f8a', '#5f8fb4'], 0, of('rag') & (np.floor((s.x * .98 + s.z * .15) / .0085) % 4 == 0), 0)
    m = of('badge')                                                 # it has nothing written on it
    if m.any():
        s.flat('#fffbe8', m).flat('#d8cfb8', m & (s.lo < .95))
        s.flat('#c9c0a8', m & (s.z < s.z[m].min() + .010))
    m = of('mark')
    if not m.any():
        s.done('things_cut' + name)
        return
    cx, cz = (s.x[m].min() + s.x[m].max()) / 2, (s.z[m].min() + s.z[m].max()) / 2
    mh, mw = len(MARK), len(MARK[0])
    col, row = np.floor((s.x - cx) * 128 + mw / 2).astype(int), np.floor((cz - s.z) * 128 + mh / 2).astype(int)
    art = np.array([[c == '#' for c in r] for r in MARK])
    ink = art[np.clip(row, 0, mh - 1), np.clip(col, 0, mw - 1)] & (row >= 0) & (row < mh) & (col >= 0) & (col < mw)
    s.flat('#f3ebd5', m)
    s.clear = m & ~ink
    s.done('things_cut' + name)


def paint_shirt(s, w):
    import numpy as np
    of = s.of
    s.cloth(SHIRT, 2.75, of('shirt'), form=.95, folds=1.2, mottle=.15, dither=.1)
    s.cloth(SHIRT, 3.1, of('collar', 'roll', 'placket'), form=.8, folds=.6, mottle=.1, dither=.1)
    s.cloth(SHIRT, 1.7, of('cuff_in'), folds=0, dither=0)
    for k in ('seam', 'arm'):
        d, a = s.run(w.line('shirt', k), within=of('shirt'))
        s.seam(SHIRT, d, of('shirt'), dark=-.9, light=.3)
    for n in ('collar', 'placket'):
        d, a = s.run(w.line(n, 'edge'), within=of(n))
        s.flat('#d6ddd3', of(n) & (np.abs(d - .009) < .004) & (np.floor(a * 128) % 3 < 2))
    s.paint(['#8b8a80', '#b9b7aa', '#dedbcb'], 1.4, of('button'), form=.6, dither=0)


def paint_trousers(s, w):
    import numpy as np
    of = s.of
    s.cloth(SLATE, 2.15, of('trousers'), form=.95, folds=1.25, mottle=.25, dither=.1)
    s.cloth(SLATE, 1.0, of('hem_in'), folds=0)
    s.cloth(SLATE, 2.5, of('back_pocket', 'loop'), folds=.5, dither=.1)
    d, a = s.run(w.line('trousers', 'seam') + w.line('trousers', 'fly'), within=of('trousers'))
    s.seam(SLATE, d, of('trousers'))
    d, a = s.run(w.line('trousers', 'hem'), within=of('trousers'))
    s.nudge(SLATE, -1, of('trousers') & (np.abs(d - .026) < .004), 0).nudge(SLATE, .8, of('trousers') & (d < .022) & (s.blotch(.03, 4) > .4), 0)
    d, a = s.run(w.line('back_pocket', 'edge'), within=of('back_pocket'))
    s.nudge(SLATE, 1, of('back_pocket') & (np.abs(d - .009) < .004) & (np.floor(a * 128) % 3 < 2), 0)
    s.nudge(SLATE, .8, of('trousers') & (s.ny < -.3) & (np.abs(s.z - .435) < .05) & (np.abs(np.abs(s.x) - .10) < .045) & (s.blotch(.035, 9) > .5), .2)
    s.paint(LEATHER, 2.0, of('belt'), form=.8, dither=0)


def paint_trainers(s, w):
    """Pale, looked after, but they have done a lot of nights."""
    import numpy as np
    of = s.of
    s.cloth(CANVAS, 2.8, of('upper'), form=.8, folds=0, mottle=.2, scale=.05, contact=.9, dither=.1)
    toe = of('upper') & (s.y < -.150) & (s.z < .075)
    s.nudge(CANVAS, -.8, toe & (s.blotch(.022, 3) > .56), 0)
    s.line(ORANGE, 3, of('upper') & (np.abs(s.z - .062 - .20 * (s.y + .02)) < .0065) & (s.y > -.075) & (s.y < .055) & (np.abs(s.nx) > .5))
    s.cloth(RUBBER, 2.2, of('sole'), folds=0, dither=.1)
    s.line(RUBBER, .4, of('sole') & (np.abs(s.nz) < .6) & (np.abs(s.z - .010) < .004))
    s.line(RUBBER, 0, of('sole') & (s.nz < -.8) & ((np.floor(s.y / .016) % 2) == 0))
    s.grime(CANVAS, .6, .30, of('upper'))
    tie = of('upper') & (s.nz > .2) & (s.y < -.040) & (s.y > -.112)
    row_ = ((s.y + .112) * 128) % 3                                  # laces: a bar of two pixels, a dark one between
    mid = np.abs(np.abs(s.x) - .1105 - .02 * (s.y + .08)) < .021
    s.flat('#77736a', tie & mid & (row_ < 1)).flat('#fbf9f0', tie & mid & (row_ >= 1))


def paint_visor(s, w):
    import numpy as np
    of = s.of
    s.cloth(ORANGE, 3.0, of('visor'), form=.8, folds=0, mottle=.1, dither=0)
    s.cloth(ORANGE, 3.1, of('brim'), form=.9, folds=0, mottle=.1, dither=.1)
    s.cloth(ORANGE, 1.6, of('brim') & (s.nz < 0), form=.5, folds=0, mottle=0, dither=.1)
    d, a = s.run(w.line('brim', 'edge'), within=of('brim'))
    s.nudge(ORANGE, 1, of('brim') & (d < .006), 0).nudge(ORANGE, -.8, of('brim') & (np.abs(d - .014) < .004) & (s.nz > 0), 0)


def paint_hair(s, names=('hair',)):
    import numpy as np
    s.paint(HAIR, 1.9 + 1.7 * np.clip((s.z - 1.50) / .10, 0, 1) * (s.nz > .1) + .9 * (s.blotch(.02, 8) - .5), s.of(*names), form=1.0, contact=1.0, edge=.7, dither=.1)


def paint():
    import dress as D
    w = D.Wardrobe(MADE)
    ap, bits = w.of(*APRON), w.of(*THINGS)
    own = [o for o in w.objs if o not in ap and o not in bits and not o.name.endswith('_cut')]
    # ---- the person
    s = D.Cloth(w, own, density=128, near=ap)
    print('texture', s.w, s.h, round(s.used, 2))
    paint_shirt(s, w)
    paint_trousers(s, w)
    paint_trainers(s, w)
    paint_visor(s, w)
    D.skin(s, SKIN, HAIR, value=2.6, bags=.9, parts=('head', 'hand', 'chest'))
    paint_hair(s)
    s.done('clerk')
    D.face(w, SKIN, HAIR[3], **FACE)
    paint_apron(w, ap, bits, own)
    w.write('native/assets/models/people/clerk.glb', {'apron': [*APRON, *THINGS], 'clerk': [n for n in dict.fromkeys(w.names) if n not in APRON + THINGS]}, tint={'tint_apron': '#e4572e'})


if __name__ == '__main__':
    if 'paint' not in sys.argv:
        cut_out()
    if 'cut' not in sys.argv:
        paint()
