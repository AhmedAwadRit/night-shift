"""The first customer: somebody in a parka too big for them.

    python art/people/moth.py            # cut and hang the clothes, then paint and export
    python art/people/moth.py paint      # only the second half"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]
MADE = ROOT / 'artifacts/people/moth.npz'


def cut_out():
    import numpy as np
    import cloth as C
    import cut
    import flesh
    import hair
    import heads
    import sew
    import shoes
    M = flesh.stance(flesh.EASY)
    b = flesh.body('plain')
    parts = []
    # ---- shoes and trousers
    sh = shoes.pair(shoes.shoe(sole=.022, lip=.004, wide=1.02, front=.128, side=.108, back=.118, box=.064, laces=3, laced=(.44, .66), loop=False, puff=.007))
    parts += sh
    form = C.Form(b)
    stand = C.Form(flesh.posed(flesh.mitten(b), M), over=[(p.P, p.F) for p in sh if p.name in ('sole', 'upper')], barefoot=False)
    legs = cut.Legs(form, thigh=.086, knee=.070, hem=.070, long=1.10, bottom=.125)
    W = C.weigh(form, legs.P, legs.F, rounds=4)
    pin = np.zeros(len(legs.P))
    pin[legs.ring(0)], pin[legs.ring(1)] = .9, .3
    h = C.drape(legs, stand, M, W, pin, gap=.012, stiff=.6, rub=.6, floor=.014, grow=legs.grow)
    t = sew.Part('trousers', h.P, h.F, W, lines=legs.seams(h.P))
    t.fine = h.fine
    legs.lay_flat(t)
    lc = legs.charts(h.P, h.N, W)
    under = (h.P, h.F)
    parts.append(t.drop(t.middle()[:, 2] > .665))
    for k in ('leg_l', 'leg_r'):
        parts.append(sew.lining('hem_in', lc[k], 1, thick=.006))
    # ---- the parka, over something folded away behind
    lumps = [((.050, .070, .80), (.085, .085, .36)), ((-.050, .070, .80), (.085, .085, .36))]
    form = C.Form(b, lumps)
    stand = C.Form(flesh.posed(flesh.mitten(b), M), lumps, over=[under])
    top = cut.Top(form, ease=.052, shoulder=.024, neck=(.090, .094), hem=.57, tail=(0, 0, .01, .05, .12, .14, .08), flare=.035, wide=.018, sleeve=(.092, .082, .066), past=.075, oval=(1.18, .80), rows=12)
    body = np.ones(len(top.P), bool)
    body[np.unique(top.F[top.arm])] = False
    body[top.sleeves[:, 0].ravel()] = True
    W = C.skirt(C.weigh(form, top.P, top.F), top.P, only=body)
    grow = np.ones((len(top.F), 2))
    grow[~top.arm], grow[top.arm] = (1.05, 1.05), (1.02, 1.17)
    grow[top.arm & (top.at[:, 0] >= 10)] = 1
    pin = np.zeros(len(top.P))
    pin[top.ring(0)], pin[top.ring(1)] = .6, .1
    for r, k in ((-1, 1.0), (-2, 1.0), (-3, .9), (-4, .25)):
        pin[top.sleeves[:, r].ravel()] = k
    h = C.drape(top, stand, M, W, pin, cords=[(top.ring(9), .92, (1, 1, 0))], gap=.020, stiff=.8, squash=.6, grow=grow, near=.010)
    t.W = C.follow(t.W, t.P, h.P, W, .57, .635)                      # the trousers go with the coat where it hides them
    coat = sew.Part('coat', h.P, h.F, W, lines=top.seams(h.P))
    coat.fine = h.fine
    parts.append(top.lay_flat(coat))
    ch = top.charts(h.P, h.N, W)
    tr = ch['trunk']
    parts.append(sew.lining('lining', tr, 8, thick=.014, step=2))
    parts.append(sew.band('storm', tr, .4, top.rows - 1.12, -1.1, 1.5, thick=.011, rows=16, cols=2))
    for s in (-1, 1):
        r, c = tr.near((s * .105, 0, .70), 'front')
        parts.append(sew.patch('pocket', tr, r, c, .125, .145, thick=.014, n=(4, 4), chamfer=.12))
        r, c = tr.walk(r, c, 0, .066)
        parts.append(sew.patch('flap', tr, r, c, .137, .055, thick=.020, lift=.008, n=(4, 2), chamfer=.25))
    for k in ('sleeve_l', 'sleeve_r'):
        parts.append(sew.lining('cuff_in', ch[k], 2, thick=.010, step=2))
        parts.append(sew.band('cuff', ch[k], ch[k].rows - 1.45, ch[k].rows - .12, thick=.008, rows=1))
    P, F = sew.disc(.015, .006, 6)
    for r in (3.4, 6.6, 9.4, 12.2, 15.0):
        parts.append(sew.solid('button', tr, r, .95, P, F, out=.011, uv=sew.flat_uv(P, F)))
    # ---- the hood, let down, and the fur round its edge
    a = np.radians(np.linspace(62, 298, 15))
    base = np.stack([.098 * np.sin(a), .012 - .098 * np.cos(a), 1.215 + .020 * (1 - np.cos(a)) / 2], 1)
    w = tr.weights(np.full(15, .6), np.interp(np.degrees(a), [0, 180, 360], [0, 16, 32]))
    parts.append(sew.pouch('hood', base, w, base - [0, .012, 0], .165, bulge=.070, up=.030))
    a = np.radians(np.arange(0, 360, 18))
    k = (1 - np.cos(a)) / 2                                          # 0 under the chin, 1 behind
    ring = np.stack([.142 * np.sin(a), .006 - (.130 + .022 * k) * np.cos(a) + .012 * k, 1.206 + .056 * k + .012 * np.sin(a) ** 2], 1)
    w = tr.weights(np.full(20, .3), np.interp(np.degrees(a), [0, 360], [0, 32]))
    parts.append(hair.fur('fur', ring, .054 + .006 * k, w, long=.082, wide=.044, around=30, lie=.66))
    # ---- cords at the neck, of two lengths
    for s, ln in ((-1, .075), (1, .058)):
        r, c = tr.near((s * .034, 0, 1.130), 'front')
        q = np.array([tr.at(r - .5, c - s * .2, .022), tr.at(r, c, .018), tr.at(*tr.walk(r, c, s * .004, -ln * .5), .015), tr.at(*tr.walk(r, c, s * .006, -ln), .014)])
        parts.append(sew.tube('cord', q, .0055, np.repeat(tr.weights(r, c), 4, 0), sides=4))
        P, F = sew.block(.019, .032, .014, .8)
        r2, c2 = tr.walk(r, c, s * .006, -ln - .010)
        parts.append(sew.solid('toggle', tr, r2, c2, P, F, out=.010, uv=sew.flat_uv(P, F)))
    # ---- head and hands
    P, F, W = heads.head('plain', dict(brow=-3, bridge=-2, tip=-4, cheek=3, cheekbone=-2, jaw=-3, chin=-2, socket=0))
    P = flesh.move(P, W, M)
    parts.append(sew.Part('head', P, F, W, heads.lay_flat(P, F), angle=48))
    for n, mid, size in (('eyes_cut', heads.EYES, heads.EYES_SIZE), ('mouth_cut', heads.MOUTH, heads.MOUTH_SIZE)):
        q, f, w, uv = heads.decal(P, F, W, mid, size)
        parts.append(sew.Part(n, q, f, w, np.concatenate([uv, uv[:, 2:]], 1), mat=n, angle=60))
    sk = hair.Skull(P, F)
    parts.append(hair.comb('hair', sk, [
        dict(n=8, round=(105, 255), up=(12, -10, -34), w=.060, thick=.018, lift=.014, wild=8),
        dict(n=8, round=(95, 265), up=(40, 16, -8), w=.066, thick=.020, lift=.012),
        dict(n=4, round=(52, 108), up=(40, 14, -14), w=.058, thick=.018, lift=.010, sweep=8),
        dict(n=4, round=(252, 308), up=(40, 14, -14), w=.058, thick=.018, lift=.010, sweep=-8),
        dict(n=9, round=(70, 290), up=(74, 50, 24), w=.070, thick=.024, lift=.014),
        dict(n=8, round=(-62, 62), up=(84, 58, 31), w=.056, thick=.024, lift=.012, sweep=10, wild=8, ragged=7),
        dict(n=5, round=(-40, 50), up=(88, 68, 46), w=.056, thick=.026, lift=.020, sweep=18, wild=12),
    ], seed=4))
    for s in 'lr':
        P, F, W = heads.hand('plain', s)
        parts.append(sew.Part('hand', flesh.move(P, W, M), F, W, heads.hand_flat(P, F, s), angle=50))
    MADE.parent.mkdir(parents=True, exist_ok=True)
    sew.save(MADE, parts, M)
    print('cut', sum(p.tris() for p in parts), 'triangles:', {n: sum(p.tris() for p in parts if p.name == n) for n in dict.fromkeys(p.name for p in parts)})
    return parts


OLIVE = '#1d1f15 #2f3120 #45492b #5d5e38 #787647 #97925e #b8b080'.split()
RUST = '#2e160c #4f2712 #77401d #a05f2e #c08447'.split()
CREAM = '#6d5c42 #97845f #c0ad84 #e6d9b8 #f6eed8'.split()
SKIN = '#7a4635 #a86f54 #d09b79 #e8bb96 #f5d6b4'.split()
HAIR = '#120e0e #221917 #352722 #4b3930 #665042'.split()
DRAB = '#1c1916 #2f2a25 #453d35 #5e5348 #7a6d5e #978a78'.split()
SUEDE = '#2a1a10 #452c1b #64432a #86603f #a98159'.split()
RUBBER = '#2b2721 #463f35 #6a6051 #8d8270'.split()
# what repaint.py may change, and which step of each run is its own colour
RUNS = dict(coat=OLIVE, lining=RUST, trim=CREAM, skin=SKIN, hair=HAIR, trousers=DRAB, shoes=SUEDE)
MIDDLE = dict(coat=3, trim=3, skin=2, hair=2, trousers=2, shoes=2)
FACE = dict(iris=('#2a1a12', '#7a4a22'), white='#ded8c6', big=1, thick=1, lip='#b8705a')


def paint():
    import bpy
    import numpy as np
    import dress as D
    import house as H
    import rig as R
    H.begin()
    bpy.context.preferences.filepaths.save_version = 0
    w = D.Wardrobe(MADE)
    skin = [o for o in w.objs if not o.name.split('.')[0].endswith('_cut')]
    s = D.Cloth(w, skin, density=128, rays=32, reach=.15)
    print('texture', s.w, s.h, round(s.used, 2))
    of, rise = s.of, np.clip((s.z - .45) / .75, 0, 1)
    coat, trims = of('coat'), of('storm', 'pocket', 'flap', 'cuff')
    # the parka: washed olive, paler where rain and lamps have been at it
    nap = .42 * s.nap()                                              # a brushed, shaggy wool
    s.cloth(OLIVE, 2.9 + .6 * rise + nap, coat, form=.9, folds=1.25, dither=0)
    s.cloth(OLIVE, 3.2 + .6 * rise + nap, trims, form=.9, folds=.9, edge=1.0, dither=0)
    s.cloth(OLIVE, 3.2 + nap, of('hood'), form=1.1, folds=0, dither=0)
    s.cloth(RUST, 1.8, of('lining', 'cuff_in'), folds=0, contact=1.5, dither=.12)
    for kind, dark in (('seam', -1), ('arm', -1.3)):
        d, a = s.run(w.line('coat', kind), within=coat)
        s.seam(OLIVE, d, coat, dark=dark)
        s.nudge(OLIVE, .7, coat & (np.abs(d - .020) < .0035) & (np.floor(a * 128) % 3 < 2), 0)
    d, a = s.run(w.line('coat', 'hem'), within=coat)
    s.nudge(OLIVE, -1, coat & (np.abs(d - .034) < .004), 0).nudge(OLIVE, .6, coat & (d < .030), 0)
    for n in ('pocket', 'flap', 'storm', 'cuff'):
        d, a = s.run(w.line(n, 'edge'), within=of(n))
        s.nudge(OLIVE, .8, of(n) & (np.abs(d - .012) < .004) & (np.floor(a * 128) % 3 < 2), 0)
    # things that have happened to it: a hem that has met puddles, rubbed elbows
    d, a = s.run(w.line('coat', 'hem'), within=coat)
    s.nudge(OLIVE, -.8, coat & (d < .03 + .06 * s.blotch(.07, 5)), .3)
    s.nudge(OLIVE, 1, coat & (np.abs(np.abs(s.x) - .275) < .05) & (np.abs(s.z - .985) < .05) & (s.ny > .1) & (s.blotch(.03, 9) > .45), 0)
    s.wear(OLIVE, 5.2, amount=.35, where=trims)
    # an elbow somebody has mended, once, with what they had
    d2 = np.maximum(np.abs(s.x - .285) / .030, np.abs(s.z - .975) / .034)
    s.nudge(OLIVE, 1.4, coat & (d2 < 1) & (s.ny > 0), 0).nudge(OLIVE, -1.6, coat & (np.abs(d2 - 1.06) < .13) & (s.ny > 0) & (np.floor((s.x + s.z) * 128) % 2 == 0), 0)
    # pale dust on the shoulders, for whoever looks twice
    s.nudge(['#7a7848', '#98945f', '#b5ae80'], .9, coat & (s.z > 1.09) & (s.nz > .5) & (s.blotch(.013, 12) > .79), 0)
    s.paint(CREAM, 2.7, of('button', 'toggle'), form=.8, dither=0)
    s.paint(CREAM, 2.4, of('cord'), form=.6, dither=0)
    # fur: dark at the root, light at the tip
    s.paint(CREAM, 2.9 + 1.15 * s.fold + .7 * (s.blotch(.05, 3) - .5), of('fur'), form=.7, contact=1.1, edge=0, dither=.12)
    # trousers and shoes
    s.cloth(DRAB, 2.4, of('trousers'), form=.9, folds=1.2, dither=.12)
    s.cloth(DRAB, 1.0, of('hem_in'), folds=0)
    d, a = s.run(w.line('trousers', 'seam') + w.line('trousers', 'fly'), within=of('trousers'))
    s.seam(DRAB, d, of('trousers'))
    d, a = s.run(w.line('trousers', 'hem'), within=of('trousers'))
    s.nudge(DRAB, -1, of('trousers') & (np.abs(d - .024) < .004), 0)
    s.nudge(DRAB, 1, of('trousers') & (d < .035) & (s.blotch(.02, 4) > .55), .3)
    s.cloth(SUEDE, 2.5, of('upper', 'tongue'), folds=0, mottle=.4, scale=.06, dither=.12)
    s.cloth(RUBBER, 2.0, of('sole'), folds=0, dither=.1)
    s.line(RUBBER, 0, of('sole') & (s.nz < -.8) & ((np.floor(s.y / .016) % 2) == 0))
    s.paint(CREAM, 2.4, of('laces'), form=.6, dither=0)
    s.grime(SUEDE, 1, .35, of('upper'))
    D.skin(s, SKIN, HAIR, blush='#dd9478', value=2.9, bags=.35)
    s.paint(HAIR, 2.0 + 1.6 * np.clip((s.z - 1.50) / .10, 0, 1) * (s.nz > .1) + .9 * (s.blotch(.02, 8) - .5), of('hair'), form=1.0, contact=1.1, edge=.7, dither=.12)
    s.done('moth')
    D.face(w, SKIN, HAIR[3], **FACE)
    rig = R.make_rig()
    w.finish(rig, {'moth': list(dict.fromkeys(w.names))})
    H.export('native/assets/models/people/moth.glb', [rig])
    H.keep('art/people/moth.blend')
    if 'look' in H.args:
        H.review('art/people/review/moth.jpg', [rig], close={'face': ((0, -.05, 1.42), .42), 'collar': ((0, -.1, 1.15), .5), 'pockets': ((.05, -.15, .72), .5), 'shoes': ((.05, -.1, .12), .45)}, pose=lambda: R.pose(rig, 'stand'))


if __name__ == '__main__':
    try:
        import bpy
    except ImportError:
        bpy = None
    if bpy is None:
        if 'paint' not in sys.argv:
            cut_out()
        elif not MADE.exists():
            sys.exit('nothing cut yet: run without paint first')
        if 'cut' not in sys.argv:
            sys.exit(subprocess.run([sys.executable, str(ROOT / 'tools/native/bl.py'), str(HERE / 'moth.py'), *[a for a in sys.argv[1:] if a != 'paint']]).returncode)
    else:
        paint()
