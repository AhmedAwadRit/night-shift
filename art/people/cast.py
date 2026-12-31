"""Who comes into the shop: every regular with three faces, cut by tailor.py and painted by colour.py.

    python art/people/cast.py reservoir            # reservoir.glb, reservoir_2.glb, reservoir_3.glb
    python art/people/cast.py frost:2 statue       # one face of one, every face of another
    python art/people/cast.py all look=C:/x        # cut only, and draw a quick sheet of each into that folder

What says who somebody is stays the same in all three: the garment, its cut, its colour. What could
be different about a person on another night changes: head, hair, skin, glasses, height, the
things nobody looks at twice. The rules are in docs/native/CHARACTER_ROSTER.md; nothing here may
say more than they do."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]
import numpy as np

import dress as D
import hats
import sew
import tailor as T
from faces import mix

WET, COLD = dict(damp=1.0, worn=.15), dict(cold=True)


# ---------------------------------------------------------------- Reservoir: a bell of a raincoat, hood up, wet through

def reservoir(v):
    k = [dict(head='long', skin='#e3b088', hair='#33241a', trim='#90979a', trousers='#2c313a', shoes='#2d3034', tall=1.0, seed=4),
         dict(head='round', skin='#7d4e32', hair='#15151a', trim='#2a2b2e', trousers='#3b3733', shoes='#231f1e', tall=.955, seed=9),
         dict(head='worn', skin='#f0cba4', hair='#5e5a58', trim='#a89870', trousers='#454b4f', shoes='#3a2a20', tall=1.045, seed=13, lines=.8)][v - 1]
    p = T.Somebody('plain')
    p.shoes('boot')
    p.trousers(hidden=.46, hem=.072, long=1.05, bottom=.130)
    p.top('coat', ease=.036, shoulder=.018, wide=.024, neck=(.090, .094), hem=.33, flare=.120, taper=.03, tail=(0, 0, .01, .02, .03, .03), sleeve=(.096, .090, .080), past=.070, oval=(1.12, .84), rows=13,
          gap=.018, stiff=.92, squash=.5, grow=(1.02, 1.02), arm=(1.02, 1.12), near=.010)
    p.inside(rows=8, step=2)
    p.storm(c0=-1.0, c1=1.4, thick=.012)
    p.flaps(x=.125, z=.70, w=.135, h=.052, turn=6, thick=.012, lift=.009)
    p.cuffs(long=1.6, thick=.009)
    p.buttons((3.2, 7.0, 10.6, 14.2), across=.95, r=.013)
    p.head(k['head'], chest=True)
    p.hair('wet', seed=k['seed'])
    p.hat('hood', tr=p.tr, droop=.022)
    p.hands()

    def extra(s, w, R):
        C = R['coat']
        m = s.of('coat', 'hood_up', 'hood_neck', 'storm')
        run = D.noise(s.p * [1, 1, .09], .020, 40)                    # water finds its way down
        s.nudge(C, -1.1, m & (run > .70) & (np.abs(s.nz) < .75), 0).nudge(C, 1.3, m & (np.abs(run - .69) < .012) & (np.abs(s.nz) < .6) & (s.blotch(.05, 44) > .45), 0)
        s.nudge(C, 2.0, m & (s.nz > .15) & (s.blotch(.0085, 41) > .885), 0)
        d, _ = s.run(w.line('coat', 'hem') + w.line('cuff', 'edge'), within=s.of('coat', 'cuff'))
        s.nudge(C, 2.6, s.of('coat', 'cuff') & (d < .010) & (s.blotch(.012, 43) > .66), 0)
        s.nudge(R['hair'], 1.6, s.of('hair') & (s.blotch(.010, 45) > .80), 0)
    return p, dict(coat='#3d5560', weave='oilskin', lining='#22323a', hair=k['hair'], shoe_kind='slip', wet=True, value=2.75, bags=.8, **{q: k[q] for q in ('skin', 'trim', 'trousers', 'shoes')}, **WET, lines=k.get('lines', 0)), k['tall'], extra


# ---------------------------------------------------------------- Beetroot: a cardigan as wide as it is long, a hat pulled down over leaves, earth

def beetroot(v):
    k = [dict(head='round', hair='#6e4a2c', cut='bob', trim='#cbbf9f', trousers='#51493d', inner='#a9a08a', tall=.919, hat=dict(), band=None),
         dict(head='soft', hair='#8f8b88', cut='curly', trim='#a89870', trousers='#454b4f', inner='#8b9089', tall=.910, glasses='round', band='#5b4a3f'),
         dict(head='button', hair='#2a211d', cut='short', trim='#2a2b2e', trousers='#3b3733', inner='#b0a48e', tall=.928, band='#4d5a4c')][v - 1]
    p = T.Somebody('heavy', lumps=[((0, -.060, .80), (.215, .175, .200)), ((0, .030, .755), (.235, .170, .165)), ((0, -.020, 1.00), (.205, .150, .16))], more=1.5)
    p.wellingtons(high=.335, wide=1.14)
    p.trousers(hidden=.66, thigh=.112, knee=.096, hem=.066, bottom=.300, long=1.16, tucked=True, rows=11)
    p.top('coat', ease=.030, shoulder=.020, wide=.034, neck=(.090, .098), hem=.575, flare=.012, taper=.20, tail=(.012, 0, 0, .005, .01), sleeve=(.108, .096, .072), past=.035, oval=(1.10, .84), rows=10,
          gap=.016, stiff=.72, squash=.6, grow=(1.04, 1.05), arm=(1.04, 1.16), near=.010)
    p.inside(rows=4, step=2)
    p.vneck(to=5.0, wide=.032, thick=.012)
    p.storm(r0=4.8, c0=-.55, c1=.95, thick=.012, name='ribbing')
    p.ribbed(hem=1.25, cuff=1.7, thick=.009)
    p.buttons((6.2, 8.9, 11.6), across=.20, r=.018, h=.008)
    p.patch_pockets(x=.130, z=.735, w=.125, h=.110, flap=0, thick=.013)
    p.fold_collar(gap=1.6, stand=.016, fall=.040, point=.052, spread=.024, thick=.006, cols=18, name='inner')
    p.head(k['head'], build='heavy', width=1.04, chest=True)
    if k['cut'] == 'curly':
        p.curls('short', r=.036, n=58)
    else:
        p.hair(k['cut'])
    ps = p.hat('bucket', rise=hats.slope(20, -5), brim=.074, dip=.046, tall=.088)
    top = ps[0].P[:, 2].max()
    p.leaves((.012, .006, top - .012), {1: ((.205, .080, -28, .55), (.150, .066, 96, .75), (.120, .055, 205, .85)), 2: ((.160, .070, 60, .7), (.215, .078, 190, .35), (.105, .050, -70, .9)), 3: ((.225, .074, 20, .30), (.140, .062, -100, .80), (.150, .060, 140, .75))}[v], seed=v)
    if k['band']:
        a = np.arange(24) * 2 * np.pi / 24
        P, o, _, _ = hats.ring(p.sk, hats.slope(20, -5), .018)
        up = np.array([0, 0, 1.0])
        p.add(hats.turned('hatband', [P + o * .003 + up * .004, P + o * .006 + up * .006, P + o * .006 + up * .026, P + o * .001 + up * .030], end=False))
    if k.get('glasses'):
        p.add(hats.glasses(p.of('head')[0], k['glasses']))
    p.hands()

    def extra(s, w, R):
        G = D.ramp('#4c9f48', 3, 3)
        m = s.of('leaf')
        d, a = s.run(w.line('leaf', 'rib'), within=m)
        s.paint(G, 3.0 + .9 * (s.blotch(.030, 51) - .5), m, form=1.0, dither=0)
        s.nudge(G, -1.0, m & (np.abs(d - .012 - (a % .022) * .5) < .0035), 0)
        s.paint(D.ramp('#a3384e'), 3.2, m & (d < .0055), form=.5, dither=0)
        E = D.ramp('#4a3527')                                         # hands that have been in a bed all day
        s.tinge('#6a4438', .55, s.of('hand') & (s.blotch(.014, 52) > .56) & (s.z < .72))
        s.nudge(R['coat'], -1, s.of('coat', 'pocket') & (s.z < .76) & (s.ny < -.2) & (s.blotch(.045, 53) > .60), 0)
    return p, dict(coat='#6b4a3c', weave='knit', trim=k['trim'], inner=k['inner'], hat='#77705f', hat_kind='bucket', hatband=k['band'] or '#5b4a3f', trousers=k['trousers'], trouser_weave='cord', shoes='#2f4a35', sole='#1c2420', shoe_kind='wellingtons', mud='#4d3829', mud_to=.17,
                   skin='#d9959a', blush='#c04c64', hair=k['hair'], bags=.3, damp=.35, worn=.8, face=dict(mild=2, big=1, iris=('#2a1216', '#6a2a34'), lip='#a84a58', white='#e9dfd2')), k['tall'], extra


# ---------------------------------------------------------------- Pigeons: a decent long city coat that does not hang the way it would on a person

def pigeons(v):
    k = [dict(head='sharp', skin='#e3b088', trim='#2a2b2e', trousers='#2c313a', shoes='#2d3034', tall=1.0, feather=(-1, .10)),
         dict(head='worn', skin='#a96f47', trim='#90979a', trousers='#33302f', shoes='#231f1e', tall=.965, feather=(1, .02), lines=.7),
         dict(head='long', skin='#f0cba4', trim='#a89870', trousers='#454b4f', shoes='#3a2a20', tall=1.03, feather=(-1, -.02), glasses='half')][v - 1]
    p = T.Somebody('plain', lumps=[((.120, .015, .56), (.115, .125, .130)), ((-.135, .035, .47), (.110, .115, .135)), ((.030, .105, .64), (.145, .105, .130)), ((-.020, -.095, .53), (.125, .090, .120)),
                                   ((.090, .080, .42), (.110, .090, .110)), ((.130, -.02, 1.075), (.095, .080, .070)), ((-.135, -.01, 1.065), (.095, .080, .070)), ((-.070, .075, .80), (.110, .090, .120))])
    p.shoes('laced')
    p.trousers(hidden=.37, hem=.070, long=1.06, bottom=.125, lumps=False)
    p.top('coat', ease=.040, shoulder=.026, wide=.034, neck=(.092, .096), hem=.255, flare=.045, taper=.10, tail=(.02, 0, .01, .02, .0), sleeve=(.098, .090, .074), past=.045, oval=(1.12, .84), rows=14,
          gap=.018, stiff=.80, squash=.6, grow=(1.05, 1.04), arm=(1.03, 1.14), near=.010, calm=5)
    p.inside(rows=8, step=2)
    p.storm(r0=6.4, c0=-.9, c1=1.3, thick=.011)
    p.lapels(to=6.6, wide=.090)
    p.fold_collar(gap=2.6, stand=.034, fall=.070, point=.082, spread=.034)
    p.flaps(x=.130, z=.70, w=.128, h=.052, turn=5)
    p.cuffs(long=1.5)
    p.buttons((7.6, 10.2, 12.8, 15.4), across=.85, r=.015)
    p.head(k['head'], width=.95, chest=True)
    p.hair('slick', seed=v + 2)
    if k.get('glasses'):
        p.add(hats.glasses(p.of('head')[0], k['glasses']))
    # paper is warm: it shows at the edge of the front, at the neck and out of a pocket
    q = p.tr
    r, c = q.near((.030, 0, .40), 'front')
    p.lies('paper', q.at(r, c, .010), q.normal(r, c), (.085, .110), turn=24, bow=.10)
    r, c = q.near((-.125, 0, .735), 'front')
    p.lies('paper', q.at(r, c, .012), q.normal(r, c), (.070, .060), turn=-16)
    s_, y = k['feather']
    r, c = q.near((s_ * .165, 0, 1.115), 'front' if y < .05 else 'back')
    n = np.asarray(q.normal(r, c)) + [0, 0, .5]
    p.lies('feather', q.at(r, c, .010), n, (.026, .105), turn=38 * s_, curl=.3, bow=.22)
    r, c = q.near((.110, 0, .50), 'back')
    p.lies('feather', q.at(r, c, .008), q.normal(r, c), (.022, .080), turn=-30, curl=.3, bow=.2)
    p.claws([(.045, -.135, 8), (.170, -.040, 40), (-.050, -.120, -14), (-.168, .010, -52), (.040, .085, 150), (-.085, .110, 200), (.150, .095, 120)][:7 if v != 2 else 6])
    p.hands()

    def extra(s, w, R):
        m = s.of('paper')
        W_ = ['#8f8a7c', '#b5afa0', '#d3cebf', '#e6e2d4', '#f1eee3']
        s.paint(W_, 2.8, m, form=.8, contact=1.2, dither=0)
        for i, part in enumerate(s.objs):                              # columns of print, too small to read
            if part.name == 'paper':
                q = s.ob == i
                Y, X = np.mgrid[:s.h, :s.w]
                y0, x0 = np.nonzero(q)[0].min(), np.nonzero(q)[1].min()
                s.nudge(W_, -1.6, q & ((Y - y0) % 2 == 1) & ((X - x0) % 6 > 0) & ((X * 7 + Y * 3) % 5 > 0) & (Y - y0 > 2), 0)
        f = s.of('feather')
        for i, part in enumerate(s.objs):
            if part.name == 'feather':
                q = s.ob == i
                Y, X = np.mgrid[:s.h, :s.w]
                xs, ys = X[q], Y[q]
                s.paint(['#5a6478', '#7c88a0', '#9aa8c0', '#c4cedd', '#eef0f2'], 2.4 + 1.4 * (Y - ys.min()) / max(1, np.ptp(ys)), q, form=.4, dither=0)
                s.flat('#eef0f2', q & (X == int(np.median(xs))))
        K = ['#160d0e', '#241314', '#371c1c', '#4f2826']
        s.paint(K, 1.5, s.of('claw'), form=1.0, contact=.6, dither=0)
    return p, dict(coat='#62666f', weave='wool', lining='#33313a', skin=k['skin'], hair='#5a6076', trim=k['trim'], trousers=k['trousers'], shoes=k['shoes'], damp=.4, worn=.6, lines=k.get('lines', 0), bags=.5,
                   face=dict(iris=('#2a1410', '#b05526'), big=0)), k['tall'], extra


# ---------------------------------------------------------------- Frost: dressed for a hot day, very big and very pale

def frost(v):
    k = [dict(head='square', cut='short', shoes='#7f8d90', tall=1.081, beard=False),
         dict(head='worn', cut='long', shoes='#4c4440', tall=1.075, beard=False, lines=.8),
         dict(head='round', cut='receding', shoes='#6a6258', tall=1.090, beard=True)][v - 1]
    big = {'spine_03': (1.34, 1.24), 'spine_02': (1.30, 1.24), 'spine_01': (1.28, 1.24), 'pelvis': (1.20, 1.20), 'upperarm_l': (1.32, 1.32), 'lowerarm_l': (1.55, 1.55), 'hand_l': (1.38, 1.30), 'thigh_l': (1.26, 1.26), 'calf_l': (1.36, 1.36), 'foot_l': (1.36, 1.18), 'ball_l': (1.36, 1.18), 'neck_01': (1.62, 1.55)}
    p = T.Somebody('plain', girth=big, lumps=[((0, -.045, .84), (.175, .140, .15)), ((.150, .010, 1.090), (.085, .080, .065)), ((-.150, .010, 1.090), (.085, .080, .065))])
    p.shoes('slim', wide=1.12, front=.070, side=.056, back=.074)
    p.trousers(hidden=None, thigh=.128, hem=.126, bottom=.530, rows=6, hips=5, ease=.024, long=1.0, cuffs=True)
    p.top('tee', ease=.022, shoulder=.016, wide=.024, neck=(.078, .082), hem=.640, flare=.014, taper=.16, tail=(0, 0, .01, .015), sleeve=(.108, .104, .100), past=-.250, sleeve_rows=6, rows=9,
          gap=.012, stiff=.55, squash=.6, grow=(1.06, 1.05), arm=(1.06, 1.05), near=.008, pins=())
    p.inside(rows=3, step=1, thick=.008, cuffs=1)
    p.add(sew.band('ribbing', p.tr, .05, .55, thick=.006, rows=1))
    p.legs_bare(low=.052, high=.60)
    p.head(k['head'], width=1.05, chest=True)
    p.hair(k['cut'], seed=v + 5)
    if k['beard']:
        p.beard(thick=.016, chin=.018)
    p.hands(arm=1.62)
    # a bandage on the knee that is spared
    L = p.of('leg')[1 if p.of('leg')[1].P[:, 0].mean() < 0 else 0]
    m = np.abs(L.P[:, 2] - .425) < .11
    a = np.arange(14) * 2 * np.pi / 14
    rows = []
    for z in (.378, .386, .425, .464, .472):
        q = L.P[np.abs(L.P[:, 2] - z) < .060]
        c = np.array([(q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2])
        o = np.stack([np.sin(a), -np.cos(a)], 1)
        r = ((q[:, :2] - c) @ o.T).max(0) + (.007 if .38 < z < .47 else -.004)
        rows.append(np.c_[c + o * r[:, None], np.full(14, z)])
    b = hats.turned('bandage', rows, end=False)
    from cloth import borrow
    b.W = borrow(b.P, L.P, L.W)
    p.add(b)

    def extra(s, w, R):
        C = R['tee']
        m = s.of('tee')
        band = lambda z0, z1: m & (s.z > z0) & (s.z < z1)
        s.nudge(C, 1.0, band(.985, 1.020), 0).nudge(C, -1.0, band(.945, .975), 0)       # a stripe from some old summer
        s.cloth(C, 3.7, s.of('ribbing'), form=.8, folds=0, dither=0)
        s.nudge(C, .9, m & (s.blotch(.060, 61) > .64), 0)                               # washed too often
        B = D.ramp('#c9bda2')
        s.cloth(B, 3.1 + np.where(np.floor(s.z * 128) % 3 == 0, -.8, 0), s.of('bandage'), form=.9, folds=0, dither=0)
        S = R['skin']
        s.tinge('#a99fd0', .35, s.of('leg', 'hand') & (s.blotch(.030, 62) > .66))        # knees, elbows, knuckles
        s.nudge(['#c4d4e0', '#dce8f0', '#f4fafc'], .8, s.of('hair', 'beard') & (s.blotch(.009, 63) > .84), 0)
    return p, dict(tee='#8f9ba6', main='tee', weave='cotton', lining='#66717c', trousers='#6b7360', skin='#e2dcd8', cold=True, hair='#d9dadb', shoes=k['shoes'], shoe_kind='slip', damp=.15, worn=.3, bags=.3, lines=k.get('lines', 0),
                   face=dict(iris=('#2b3a4c', '#5f86a6'), brow='#9fabb8', lash='#4a5566', white='#f2f4f2', lip='#a994b4')), k['tall'], extra


# ---------------------------------------------------------------- Statue: one long plain coat with few deep folds

def statue(v):
    k = [dict(head='carved', trim='#90979a', trousers='#454b4f', shoes='#5c5c58', tall=1.05, more={}),
         dict(head='carved', trim='#2a2b2e', trousers='#33302f', shoes='#4c4440', tall=1.045, more=dict(cheek=6, jaw=5, chin=-3, lips=2)),
         dict(head='carved', trim='#cbbf9f', trousers='#2c313a', shoes='#2d3034', tall=1.058, more=dict(cheekbone=5, cheek=-4, temple=-3, bridge=4, tip=4))][v - 1]
    p = T.Somebody('plain')
    p.shoes('square')
    p.trousers(hidden=.37, hem=.070, long=1.04, bottom=.122)
    p.top('coat', ease=.032, shoulder=.020, wide=.026, neck=(.086, .090), hem=.245, flare=.050, taper=.05, tail=(0, 0, 0, .012, .015), sleeve=(.086, .078, .066), past=.030, oval=(1.10, .86), rows=15,
          gap=.016, stiff=.97, squash=.40, grow=(1.015, 1.0), arm=(1.0, 1.03), near=.010, calm=6)
    p.inside(rows=8, step=2)
    p.storm(r0=.5, c0=-1.0, c1=1.5, thick=.012)
    p.tall_collar(high=.058, gap=.8, lean=.004, thick=.010, dip=.15)
    p.cuffs(long=1.9, thick=.009)
    p.buttons((3.0, 7.4, 11.8, 16.0), across=1.0, r=.016)
    p.head(k['head'], **k['more'])
    p.hands()

    def extra(s, w, R):
        C = R['coat']
        m = s.of('coat')
        S = R['skin']
        vein = np.abs(D.noise(s.p * [1, 1, .55], .110, 71) - .5) < .012                # a faint vein, for the title screen
        s.nudge(S, -.8, s.of('head', 'hand') & vein & (s.z < 1.40), 0).nudge(S, -.8, s.of('head') & vein & (np.abs(s.x) > .06), 0)
    return p, dict(coat='#70736f', weave='stone', lining='#4c4e4c', skin='#b3aea2', hair=None, trim=k['trim'], trousers=k['trousers'], shoes=k['shoes'], laces='#8a8a84', damp=.30, worn=0, bags=.4, blush='#a89f94',
                   face=dict(iris=('#3c3d3a', '#7c7e78'), brow='#6b6a62', lash='#3e3d39', white='#dcdad0', lip='#8f887c')), k['tall'], extra


# ---------------------------------------------------------------- Fossil: a small body in a big person's trench coat, and everything else a person might wear

def _fossil(v):
    return [dict(head='worn', skin='#c98f63', trim='#3a2a20', trousers='#3b3733', shoes='#3a2a20', tall=.90, beard=False, lines=.9, glasses='round'),
            dict(head='long', skin='#5b3826', trim='#2a2b2e', trousers='#454b4f', shoes='#4c4440', tall=.892, beard=True, beard_hair='#8f8b88', glasses='square'),
            dict(head='button', skin='#f4d8bd', trim='#a89870', trousers='#51493d', shoes='#231f1e', tall=.908, beard=False, glasses='round', lines=.5)][v - 1]


def fossil(v):
    k = _fossil(v)
    p = T.Somebody('slight', lumps=[((0, .130, .800), (.130, .115, .155)), ((0, .095, .660), (.115, .100, .150))], more=1.0)
    p.shoes('wide')
    p.trousers(hidden=.35, hem=.078, long=1.14, bottom=.120)
    p.top('coat', ease=.050, shoulder=.026, wide=.046, neck=(.094, .098), hem=.235, flare=.060, taper=.12, tail=(0, 0, .01, .04, .06, .05), sleeve=(.104, .094, .082), past=.150, oval=(1.12, .82), rows=14,
          gap=.018, stiff=.84, squash=.6, grow=(1.05, 1.06), arm=(1.03, 1.20), near=.010, pins=((-1, .9), (-2, .5), (-3, .1)), calm=3)
    p.inside(rows=8, step=2, cuffs=2)
    p.storm(r0=.5, c0=-2.4, c1=2.6, thick=.015)
    p.buttons((8.8, 11.6, 14.2), across=(-1.6, 1.8), r=.014)
    p.buttons((5.4,), across=(-2.0, 2.3), r=.014)
    p.belt(z=.945, wide=.042, thick=.010, tie=False)
    p.flaps(x=.125, z=.690, w=.125, h=.055, turn=14)
    r, c = p.tr.near((-.105, 0, 1.060), 'front')                       # the flap over one shoulder
    p.add(sew.patch('yoke', p.tr, r, c, .150, .150, thick=.012, lift=.006, n=(4, 4), chamfer=.2, turn=-6))
    for q in p.sleeves:
        p.add(sew.band('tab', q, q.rows - 3.6, q.rows - 2.7, thick=.009, rows=1))
    p.scarf(end=.24, r=(.027, .022), ring=(.088, .084), z=1.222, side=1)
    p.tall_collar(high=.090, gap=2.4, lean=.034, thick=.012, dip=.25, wide=1.06)
    p.head(k['head'])
    if k['beard']:
        p.beard(thick=.014, chin=.016)
    p.hat('wide')
    p.add(hats.glasses(p.of('head')[0], k['glasses']))
    p.hands()

    def extra(s, w, R):
        if k['beard']:
            H = D.ramp(k['beard_hair'])
            s.paint(H, 2.9 + .5 * s.nap(5, 3), s.of('beard'), form=1.0, dither=0)
        C = R['coat']
        s.nudge(C, -1.0, s.of('coat') & (s.blotch(.085, 81) > .74) & (s.z < .62), 0)    # old rings where it has been wet before
    return p, dict(coat='#9a7f55', weave='twill', lining='#5b4335', scarf='#5b4a3f', hat='#6b5639', hat_kind='wide', hatband='#1e1c1c', skin=k['skin'], hair=None, trim=k['trim'], trousers=k['trousers'], shoes=k['shoes'], damp=.55, worn=1.0, bags=.9, lines=k.get('lines', 0),
                   face=dict(brow=k.get('beard_hair') or mix(k['skin'], '#1a1210', .55), heavy=1)), k['tall'], extra


def fossil_shirt(v):
    """The coat has gone back to whoever it belongs to (DECISIONS F-23)."""
    k = _fossil(v)
    p = T.Somebody('slight', lumps=[((0, .125, .845), (.125, .110, .150)), ((0, .085, .690), (.120, .090, .110))], more=1.0)
    p.shoes('wide')
    p.trousers(waist=.945, thigh=.104, knee=.090, hem=.082, long=1.14, bottom=.118, lumps=True, ease=.020)
    p.top('shirt', ease=.030, shoulder=.016, wide=.024, neck=(.082, .084), hem=.86, flare=.0, taper=.3, sleeve=(.080, .074, .060), past=.055, oval=(1.10, .84), rows=6,
          gap=.012, stiff=.6, squash=.6, grow=(1.08, 1.10), arm=(1.05, 1.20), near=.008, cords=[(-1, .90, (1, 1, 0))])
    low = p.of('trousers')[0]
    # the shirt is tucked in: it ends inside the waistband
    p.add(sew.band('waistband', p.hips, -.10, .75, thick=.012, rows=1))
    p.cuffs(long=1.5, thick=.006)
    p.add(sew.band('placket', p.tr, .15, p.tr.rows - 1.0, -.55, .55, thick=.005, rows=6, cols=1))
    p.buttons((1.4, 3.6, 5.8, 8.0), across=0, r=.009, h=.004)
    p.fold_collar(gap=.9, stand=.026, fall=.044, point=.060, spread=.020, thick=.006)
    f = p.field()
    for s in (-1, 1):                                                  # braces, crossed behind
        L = np.array([(s * .070, -.150, .925), (s * .074, -.130, 1.04), (s * .088, -.070, 1.165), (s * .100, .010, 1.215), (s * .082, .110, 1.150), (s * .025, .210, 1.04), (s * -.045, .270, .960), (s * -.070, .280, .925)])
        q, n = sew.snug(sew.finer_line(L, 20), f, gap=.011 if s < 0 else .014, rounds=50, hold=(), smooth=.3)
        p.add(sew.ribbon('braces', q, n, .030, .005, p.carried(q)))
    p.scarf(end=.20, r=(.026, .021), ring=(.092, .088), z=1.226, side=1)
    p.head(k['head'], chest=True)
    if k['beard']:
        p.beard(thick=.014, chin=.016)
    p.hat('wide')
    p.add(hats.glasses(p.of('head')[0], k['glasses']))
    p.hands()

    def extra(s, w, R):
        C = R['shirt']
        X = np.floor(s.x / .0235) % 2 == 0
        s.nudge(C, -.7, s.of('shirt') & (np.abs((s.x % .030) - .015) < .0042), 0)       # a thin stripe
        s.cloth(C, 3.3, s.of('placket', 'collar', 'cuff'), form=.8, folds=.5, dither=0)
        s.cloth(R['trousers'], 3.3, s.of('waistband'), form=.8, folds=0, dither=0)
        B = D.ramp('#6b2f2a')
        s.paint(B, 3.0, s.of('braces'), form=.9, dither=0)
        s.paint(D.ramp('#cbbf9f'), 3.0, s.of('button'), form=.7, dither=0)
        if k['beard']:
            s.paint(D.ramp(k['beard_hair']), 2.9 + .5 * s.nap(5, 3), s.of('beard'), form=1.0, dither=0)
    return p, dict(shirt='#b9b3a0', scarf='#5b4a3f', hat='#6b5639', hat_kind='wide', hatband='#1e1c1c', main='shirt', weave='cotton', skin=k['skin'], hair=None, trim='#cbbf9f', trousers=k['trousers'], shoes=k['shoes'], damp=0, worn=.4, bags=.9, lines=k.get('lines', 0),
                   face=dict(brow=k.get('beard_hair') or mix(k['skin'], '#1a1210', .55), heavy=1)), k['tall'], extra


# ---------------------------------------------------------------- Signal: a short plain jacket on long legs, listening to something

def signal(v):
    k = [dict(head='long', cut='short', skin='#d39e74', hair='#2a211d', coat='#3b4757', trim='#90979a', trousers='#2c313a', shoes='#4c4440', tall=1.0625, side=1),
         dict(head='sharp', cut='crop', skin='#5b3826', hair='#1d1c22', coat='#77705f', trim='#2a2b2e', trousers='#454b4f', shoes='#2d3034', tall=1.055, side=1, stubble=.7),
         dict(head='plain', cut='parted', skin='#f0cba4', hair='#7a3d25', coat='#4d5a4c', trim='#a89870', trousers='#33302f', shoes='#3a2a20', tall=1.070, side=1, glasses='square')][v - 1]
    p = T.Somebody('slight', more=1.2)
    p.shoes('trainer')
    p.trousers(hidden=.72, thigh=.082, knee=.066, hem=.066, long=1.16, bottom=.120)
    p.top('coat', ease=.026, shoulder=.016, wide=.020, neck=(.084, .088), hem=.650, flare=.010, taper=.16, tail=(0, 0, .005, .01), sleeve=(.082, .076, .060), past=.040, oval=(1.10, .86), rows=9,
          gap=.014, stiff=.78, squash=.6, grow=(1.05, 1.07), arm=(1.03, 1.16), near=.009, cords=[(-1, .93, (1, 1, 0))])
    p.inside(rows=3, step=1)
    p.ribbed(hem=1.15, cuff=1.5, thick=.007)
    p.add(sew.band('storm', p.tr, .3, p.tr.rows - 1.2, -.42, .42, thick=.007, rows=11, cols=1))
    p.flaps(x=.112, z=.755, w=.105, h=.024, turn=22, thick=.008, lift=.003, name='tab')
    p.tall_collar(high=.056, gap=.7, lean=.010, thick=.009, dip=.10)
    p.head(k['head'], width=.98, chest=True)
    p.hair(k['cut'], seed=v + 7)
    p.hat('phones')
    p.cable(side=k['side'])
    if k.get('glasses'):
        p.add(hats.glasses(p.of('head')[0], k['glasses']))
    p.hands()

    def extra(s, w, R):
        s.paint(D.ramp('#2b2f36'), 3.6, s.of('cable'), form=.6, dither=0)
        m = s.of('storm')
        s.paint(R['trim'], 3.0, m & (np.abs(s.x) < .006) & (np.floor(s.z * 128) % 2 == 0), form=.4, dither=0)     # a zip
        d, a = s.run(w.line('coat', 'arm'), within=s.of('coat'))
        s.nudge(R['trousers'], .8, s.of('trousers') & (s.ny < -.2) & (np.abs(s.z - .44) < .055) & (s.blotch(.030, 91) > .5), 0)
    return p, dict(coat=k['coat'], weave='twill', phones='#c8462f', skin=k['skin'], hair=k['hair'], trim=k['trim'], trousers=k['trousers'], trouser_weave='denim', shoes=k['shoes'], sole='#8f8b80', damp=.6, worn=.5, stubble=k.get('stubble', 0), bags=.9), k['tall'], extra


EVERYBODY = dict(reservoir=reservoir, beetroot=beetroot, pigeons=pigeons, frost=frost, statue=statue, fossil=fossil, fossil_shirt=fossil_shirt, signal=signal)
FACES = 3


def file_of(who, v):
    return who if v == 1 else f'{who}_{v}'


if __name__ == '__main__':
    import time
    import traceback
    look, todo = None, []
    for a in sys.argv[1:]:
        if a.startswith('look='):
            look = pathlib.Path(a[5:])
        elif a == 'all':
            todo += [(w, v) for w in EVERYBODY for v in (range(1, FACES + 1) if not look else (1,))]
        else:
            w, _, v = a.partition(':')
            todo += [(w, int(q)) for q in (v.split(',') if v else (range(1, FACES + 1) if not look else (1,)))]
    for who, v in todo:
        t = time.time()
        try:
            p, colours, tall, extra = EVERYBODY[who](v)
            name = file_of(who, v)
            p.save(name)
            if look:
                import peek
                peek.sheet(p.parts, look / f'{name}.png')
            else:
                import colour
                colour.paint(p, colours, name, tall=tall, extra=extra)
            print(f'--- {name} {time.time() - t:.0f} s', flush=True)
        except Exception:
            traceback.print_exc()
            print(f'--- {who}:{v} FAILED', flush=True)
