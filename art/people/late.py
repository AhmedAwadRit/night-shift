"""The six who start to come later on. Two of them are only people.

    python art/people/late.py                      # all of them, into native/assets/models/people
    python art/people/late.py vampire wax          # only these
    python art/people/late.py look=OUT tailor      # false colours from six sides, no painting

sleeper     pyjamas under a coat, slippers. Two of them
vampire     somebody who has dressed beautifully for a very long time
wax         a good dark coat, hair combed flat, a forehead that shines
backwards   everything buttoned at the back, and the cap the wrong way round
tailor      a suit that fits everywhere but in the sleeves; a tape measure
windup      a grown-up dressed as a child for a photograph; a hole in the back of the coat"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]

import numpy as np

import dress as D
import hair as H
import hats
import sew
import tailor as T

def hair(p, cut, seed=4, scale=1.0, **more):
    """p.hair, with `more` only for the locks: what lies under them knows nothing of wild or lift."""
    p.sk.far = .15                                                     # an ear throws it off otherwise
    return p.hair([r if 'shell' in r else dict(r, **more) for r in H.CUTS[cut]], seed=seed, scale=scale)


def drape(p, pts, wide, gap=.012, n=22):
    """A line over everything that is on already, lapels and all: seen from the front, x and z stay and y comes forward. Points with y > 0 stay as they are."""
    S = []
    for q in p.parts:
        if q.name in ('hair',):
            continue
        T_ = q.P[np.where(q.F[:, 3:] >= 0, q.F, q.F[:, [0, 1, 2, 2]])]
        for a in (.1, .5, .9):
            for b in (.1, .5, .9):
                S.append((T_[:, 0] * (1 - a) + T_[:, 1] * a) * (1 - b) + (T_[:, 3] * (1 - a) + T_[:, 2] * a) * b)
        S.append(q.P)
    S = np.vstack(S)
    L = sew.finer_line(np.array(pts, float), n)
    y = L[:, 1].copy()
    for i, (x, yy, z) in enumerate(L):
        m = (np.abs(S[:, 0] - x) < wide * .6) & (np.abs(S[:, 2] - z) < .022) & (S[:, 1] < .03)
        if yy < .02 and m.any():
            y[i] = S[m, 1].min() - gap
    for _ in range(3):
        y[1:-1] = np.minimum(y[1:-1], (y[:-2] + 2 * y[1:-1] + y[2:]) / 4)
    L[:, 1] = y
    N = np.stack([L[:, 0] * 2.2, np.where(y < .0, -.5, .1), np.where(L[:, 2] > 1.21, .8, .05)], 1)
    return L, sew.unit(N)


LINEN = ['#9aa0a0', '#bcc2bf', '#d8dcd6', '#ecefe8', '#fbfbf4']


def slippers(p):
    """Open at the heel, soft all over."""
    p.shoes('wide', front=.082, side=.046, back=.040, box=.062, sole=.018, lip=.006, wide=1.16, puff=.010)


def stripes(s, where, a, b, step=.030, wide=.5):
    """Down the cloth, as far round the body as across it."""
    u = np.where(np.abs(s.nx) > .75, s.y, s.x)
    s.cloth(D.ramp(a), 3.2, where, form=.95, folds=.9, mottle=.15, dither=0)
    s.cloth(D.ramp(b), 3.0, where & ((u / step) % 1 < wide), form=.95, folds=.9, mottle=.15, dither=0)


# ---------------------------------------------------------------- Sleepwalkers

def sleeper(v=1):
    p = T.Somebody('plain' if v == 1 else 'slight')
    slippers(p)
    if v == 1:
        p.trousers(hidden=.56, thigh=.094, knee=.086, hem=.084, long=1.10, bottom=.110)
        hem = .50
    else:
        p.top('gown', ease=.034, shoulder=.014, wide=.014, neck=(.086, .090), hem=.30, flare=.060, taper=.04, tail=(0, 0, .005, .01, .01), sleeve=(.078, .072, .060), past=.010, oval=(1.08, .86), rows=12,
              gap=.016, stiff=.62, squash=.6, grow=(1.05, 1.03), arm=(1.0, 1.06), near=.008)
        p.legs_bare(low=.052, high=.40)
        hem = .58
    p.top('coat', ease=.044, shoulder=.024, wide=.034, neck=(.094, .098), hem=hem, flare=.050, taper=.06, tail=(.004, 0, .006, .012, .01), sleeve=(.096, .088, .078), past=.035, oval=(1.13, .84), rows=11,
          gap=.018, stiff=.82, squash=.6, grow=(1.05, 1.04), arm=(1.03, 1.14), near=.010, calm=4)
    p.inside(rows=6, step=2)
    p.storm(r0=5.9, c0=-.8, c1=1.2, thick=.011)
    p.lapels(to=6.0, wide=.085)
    p.fold_collar(gap=2.6, stand=.030, fall=.064, point=.076, spread=.030)
    p.patch_pockets(x=.118, z=.73, w=.118, h=.120, flap=0, thick=.013)
    p.cuffs(long=1.4)
    p.buttons((7.0, 9.6), across=.85, r=.016)
    p.head('round' if v == 1 else 'soft', chest=True)
    if v == 1:
        hair(p, 'short', seed=11, wild=26, lift=.022)
    else:
        hair(p, 'bob', seed=4)
        # the mask that did not help
        a = np.radians(np.linspace(-62, 62, 13))
        q = np.stack([.104 * np.sin(a), -.118 * np.cos(a) + .010, 1.520 + 0 * a], 1)
        n = np.stack([np.sin(a), -np.cos(a), a * 0 + .25], 1)
        W = hats.on_head(q)
        p.add(sew.ribbon('mask', q, n, np.interp(np.abs(np.degrees(a)), [0, 12, 30, 62], [.030, .046, .046, .014]), .012, W))
    p.hands()

    def extra(s, w, R):
        if v == 1:
            stripes(s, s.of('trousers', 'hem_in'), '#c6d4dc', '#4f77a0', .046)
            stripes(s, s.of('inner'), '#c6d4dc', '#4f77a0', .034)
            d = np.abs(s.x)
            s.paint(LINEN, 3.4, s.of('inner') & (d < .006) & (np.floor(s.z / .011) % 5 == 0), form=.3, dither=0)
        else:
            s.cloth(LINEN, 2.7, s.of('gown', 'inner'), form=1.0, folds=1.1, mottle=.15, dither=0)
            d, _ = s.run(w.line('gown', 'hem'), within=s.of('gown'))
            s.nudge(LINEN, -1.1, s.of('gown') & (np.abs(d - .030) < .004), 0)
            F = D.ramp('#c98a9c')
            s.paint(F, 3.0, s.of('gown') & (np.hypot((s.x + s.y * .6) % .060 - .03, s.z % .060 - .03) < .0075), form=.6, dither=0)
            s.cloth(D.ramp('#5b4a86'), 3.0, s.of('mask'), form=1.0, folds=0, mottle=.1, dither=0)
            s.nudge(D.ramp('#5b4a86'), -1.6, s.of('mask') & (np.abs(np.abs(s.x) - .046) < .030) & (np.abs(s.z - 1.518) < .0035), 0)
        K = D.ramp('#8e2f35' if v == 1 else '#7d8f6a')
        u = s.of('upper')
        s.cloth(K, 3.0, u, form=1.0, folds=0, mottle=.3, dither=0)
        if v == 1:
            s.nudge(K, 1.3, u & ((s.x % .034 < .006) | ((s.y + s.z) % .034 < .006)), 0)
        s.paint(LINEN, 2.6, u & (s.z > .060) & (s.y > -.055), form=.7, dither=0)
        # one side of the face has been slept on
        s.tinge('#b0564a', .30, s.of('head') & (s.x > .035) & (s.z < 1.44) & (s.z > 1.33) & (np.abs((s.z + .5 * s.x) % .022 - .011) < .003))
    return p, dict(coat='#a9855a' if v == 1 else '#95566a', weave='wool', lining='#5d3d2c', trim='#4a3320', inner='#c6d4dc', trousers='#c6d4dc', shoes='#8e2f35', sole='#3a2a22', skin='#dba582' if v == 1 else '#9c6647',
                   hair='#4b3020' if v == 1 else '#231a18', damp=.35, worn=.5, bags=.9, shoe_kind='slip', face=dict(brow=None)), 1.0 if v == 1 else .955, extra


# ---------------------------------------------------------------- The Count: has never been in a hurry

def vampire(v=1):
    p = T.Somebody('slight', more=.96)
    p.shoes('slim')
    p.trousers(hidden=.34, hem=.066, long=1.06, bottom=.120)
    p.top('coat', ease=.030, shoulder=.020, wide=.030, neck=(.088, .092), hem=.205, flare=.100, taper=.16, tail=(.005, 0, 0, .005, .005), sleeve=(.086, .076, .064), past=.020, oval=(1.08, .88), rows=16,
          gap=.016, stiff=.94, squash=.45, grow=(1.01, 1.0), arm=(1.01, 1.06), near=.010, calm=6)
    p.inside(rows=9, step=3)
    p.storm(r0=6.3, c0=-.8, c1=1.5, thick=.011)
    p.lapels(to=6.4, wide=.100)
    p.fold_collar(gap=2.6, stand=.040, fall=.060, point=.074, spread=.030)
    p.cuffs(long=1.5)
    p.buttons((7.2, 9.4, 11.6), across=(-1.9, 1.35), r=.014, h=.008)
    # a white silk scarf, once over each shoulder and straight down
    for s in (-1, 1):
        q = np.array([(s * .070, .075, 1.245), (s * .098, .020, 1.262), (s * .092, -.060, 1.215), (s * .070, -.110, 1.130), (s * .058, -.125, .98), (s * .060, -.13, .80), (s * .064, -.13, .665 if s > 0 else .70)])
        q, n = drape(p, q, .056, gap=.014)
        p.add(sew.ribbon('silk', q, n, np.interp(np.linspace(0, 1, len(q)), [0, .2, 1], [.040, .048, .064]), .010, p.carried(q)))
    # a handkerchief, folded to three points
    r, c = p.tr.near((.085, 0, 1.045), 'front')
    p.lies('hanky', np.asarray(p.tr.at(r, c, .012)), np.asarray(p.tr.normal(r, c)) + [0, 0, .1], (.040, .030), turn=4)
    p.head('long', width=.96, chest=True, cheekbone=4, cheek=-4, socket=3, bridge=3)
    hair(p, 'slick', seed=5, scale=1.5)
    p.hands()

    def extra(s, w, R):
        C = R['coat']
        V = D.ramp('#1b1420')
        s.cloth(V, 3.2, s.of('collar', 'lapel'), form=1.1, folds=0, mottle=.1, edge=1.0, dither=0)       # velvet
        s.cloth(LINEN, 3.3, s.of('silk'), form=1.0, folds=0, mottle=.05, contact=1.3, edge=.8, dither=0)
        k = s.of('silk') & (s.z < .735)
        s.nudge(LINEN, -1.6, k & (np.abs((s.z % .016) - .008) < .002), 0)
        s.paint(LINEN, 3.2, s.of('hanky'), form=.7, dither=0)
        m = s.of('inner')
        s.cloth(D.ramp('#6a1c30'), 2.9, m, form=.9, folds=0, mottle=.1, dither=0)                         # a waistcoat, the red of old theatre seats
        s.cloth(LINEN, 3.3, m & (np.abs(s.x) < .012 + .55 * np.clip(s.z - 1.06, 0, 1)), form=.9, folds=0, dither=0)
        s.paint(D.ramp('#1a1a20'), 2.4, m & (np.abs(s.x) < .034) & (np.abs(s.z - 1.186) < .012 - .15 * np.abs(s.x) * 0), form=.8, dither=0)
        s.paint(D.ramp('#c9cdd2'), 3.4, s.of('button'), form=1.3, dither=0)
        s.nudge(R['shoes'], 2.2, s.of('upper') & (s.nz > .6) & (s.y < -.10) & (np.abs(np.abs(s.x) - .12) < .012), 0)
    return p, dict(coat='#3a2638', weave='wool', value=2.85, lining='#7a1f33', trim='#c9cdd2', inner='#6a1c30', trousers='#22202a', shoes='#1a181c', sole='#0e0d10', skin='#dccbc2', blush='#a892a0', hair='#a9adb4',
                   damp=.15, worn=.1, bags=.7, lines=.8, shoe_kind='slip', face=dict(iris=('#2a1014', '#8a2a34'), brow='#b4b2b0', thick=2, white='#f2ece6', lip='#a87880')), 1.06, extra


# ---------------------------------------------------------------- Mr Tallow: gets shorter as the night goes on

def wax(v=1):
    p = T.Somebody('slight', more=1.0)
    p.shoes('laced')
    p.trousers(hidden=.44, hem=.068, long=1.06, bottom=.120)
    p.top('coat', ease=.034, shoulder=.014, wide=.022, neck=(.090, .094), hem=.320, flare=.050, taper=.06, tail=(0, 0, 0, .01, .01), sleeve=(.088, .080, .070), past=.030, oval=(1.06, .92), rows=14,
          gap=.016, stiff=.92, squash=.5, grow=(1.02, 1.01), arm=(1.02, 1.08), near=.010, calm=6)
    p.inside(rows=8, step=2)
    p.storm(r0=4.3, c0=-.8, c1=1.2, thick=.011)
    p.lapels(to=4.4, wide=.072)
    p.fold_collar(gap=2.4, stand=.030, fall=.060, point=.070, spread=.026)
    p.flaps(x=.122, z=.70, w=.120, h=.046, turn=4)
    p.cuffs(long=1.4)
    p.buttons((5.4, 7.9, 10.4), across=.85, r=.014)
    # what has run down inside the collar and set there
    for x, z, h in ((-.060, 1.165, .050), (.072, 1.150, .070), (.030, 1.175, .034), (-.125, 1.120, .040)):
        r, c = p.tr.near((x, 0, z), 'front')
        P, F = sew.block(.017, h, .012, .9)
        p.add(sew.solid('drip', p.tr, r, c, P, F, out=.014, uv=sew.flat_uv(P, F)))
    p.head('long', width=.97, chest=True, forehead=4, jaw=2)
    hair(p, 'receding', seed=8, scale=.75, wild=1, lift=.002)
    p.hands()

    def extra(s, w, R):
        m = s.of('inner')
        s.cloth(LINEN, 3.0, m, form=.9, folds=0, dither=0)
        s.paint(D.ramp('#1f2422'), 2.8, m & (np.abs(s.x) < .017 + .05 * np.clip(1.17 - s.z, 0, .3)), form=.8, dither=0)
        W_ = ['#a8884e', '#cdb07a', '#e9d6a4', '#f7ebc8', '#fffaea']
        s.paint(W_, 3.1, s.of('drip'), form=1.2, dither=0)
        h = s.of('head')
        # as if it had been polished
        s.flat('#fffdf0', h & (np.hypot((s.x + .020) / .034, (s.z - 1.512) / .012) < 1) & (s.ny < -.1))
        s.flat('#fffdf0', h & (np.hypot((s.x - .030) / .012, (s.z - 1.520) / .006) < 1) & (s.ny < -.1))
        s.tinge('#fff6d8', .45, h & (s.z > 1.475) & (s.ny < .2))
        s.flat('#fff8e0', h & (np.hypot(s.x / .008, (s.z - 1.405) / .010) < 1) & (s.ny < -.5))
        # one has started at the temple
        s.tinge('#fff3c8', .7, h & (np.abs(s.x - .088 - .010 * np.sin(s.z * 60)) < .006) & (s.z < 1.49) & (s.z > 1.36) & (s.ny < -.1))
        H = R['hair']
        s.nudge(H, 1.6, s.of('hair') & (np.abs((s.x * 90) % 3 - 1) < .5) & (s.nz > .2), 0)
    return p, dict(coat='#26362f', weave='wool', value=2.95, lining='#101815', trim='#14100c', inner='#e6e2d4', trousers='#23262a', shoes='#1d1814', skin='#f0dfae', blush='#e2b26a', hair='#33241a', shorn=True, damp=.0, worn=.15, bags=.4,
                   face=dict(iris=('#3a2410', '#b87a28'), brow='#5a4226', white='#fbf3dc', lip='#c8905c', mild=1)), 1.075, extra


# ---------------------------------------------------------------- Going the other way

def backwards(v=1):
    p = T.Somebody('plain' if v == 1 else 'slight')
    p.shoes('laced')
    p.trousers(hidden=.50, hem=.070, long=1.06, bottom=.125)
    p.top('coat', ease=.038, shoulder=.020, wide=.028, neck=(.092, .096), hem=.44, flare=.050, taper=.08, tail=(0, 0, .005, .01, .01), sleeve=(.094, .086, .072), past=.035, oval=(1.12, .84), rows=12,
          gap=.018, stiff=.84, squash=.6, grow=(1.04, 1.03), arm=(1.03, 1.14), near=.010, calm=4)
    p.inside(rows=7, step=2)
    half = p.tr.cols / 2
    p.storm(r0=.4, c0=half - 1.5, c1=half + 1.1, thick=.013)
    p.buttons((2.6, 5.2, 7.8, 10.4), across=half - .9, r=.017, h=.009)
    for s in (-1, 1):                                                  # pockets one has to reach behind for
        r, c = p.tr.near((s * .105, 0, .74), 'back')
        p.add(sew.patch('pocket', p.tr, r, c, .120, .125, thick=.014, n=(4, 4), chamfer=.12))
    # a tie, down the back
    t = T.panel('tie', p.tr, np.linspace(.3, 5.6, 7)[:, None].repeat(3, 1), half + np.interp(np.linspace(0, 1, 7), [0, .15, .9, 1], [.55, .40, .95, .10])[:, None] * np.array([-1, 0, 1]), np.full((7, 3), .021))
    p.add(t)
    # the collar is open behind, and comes to its points there
    for s in (-1, 1):
        r, c = p.tr.near((s * .050, 0, 1.175), 'back')
        p.add(sew.patch('collar', p.tr, r, c, .072, .060, thick=.016, n=(3, 3), lift=.006, turn=s * 24, shape=lambda a, q: (a * (1 - .30 * (1 - q) * .5), q)))
    p.tall_collar(high=.040, gap=.0, lean=.008, thick=.010, dip=.0)
    p.cuffs(long=1.4)
    # the rucksack goes where a rucksack goes, if that is the back
    r, c = p.tr.near((0, 0, .985), 'front')
    at = np.asarray(p.tr.at(r, c, -.004), float).ravel()
    W = p.carried(at[None])[0]
    for name, w, h, d, o, up in (('bag', .225, .255, .080, 0, 0), ('bag_pocket', .160, .105, .034, .076, -.056), ('bag_flap', .232, .085, .020, .070, .088)):
        P, F, uv = T.box(w, h, d, .016 if name == 'bag' else .009)
        q = at + np.stack([P[:, 0], -(P[:, 2] + o), P[:, 1] + up], 1)
        p.add(sew.outward(sew.Part(name, q, F, np.tile(W, (len(q), 1)), uv, '', 40)))
    f = p.field()
    for s in (-1, 1):
        q = np.array([(s * .085, -.155, 1.085), (s * .104, -.095, 1.190), (s * .112, -.010, 1.245), (s * .116, .080, 1.200), (s * .135, .125, 1.08), (s * .165, .080, .955), (s * .150, -.060, .880), (s * .105, -.150, .875)])
        q, n = sew.snug(sew.finer_line(q, 22), f, gap=.008, hold=(0, -1))
        p.add(sew.ribbon('bag_strap', q, n, .032, .008, p.carried(q)))
    p.head('square' if v == 1 else 'button', chest=False)
    hair(p, 'crop' if v == 1 else 'short', seed=6)
    was = len(p.parts)
    p.hat('cap')
    # and the cap: half a turn, with the peak behind
    for h in p.parts[was:]:
        if h.name in ('hat', 'brim', 'brim_in', 'button', 'tab') or h.name.startswith(('hat', 'brim')):
            c0 = np.array([0, .012])
            h.P = np.c_[2 * c0 - h.P[:, :2], h.P[:, 2]]
            for key in ('N',):
                if getattr(h, key, None) is not None:
                    n = getattr(h, key)
                    setattr(h, key, n * [-1, -1, 1])
            for key, ls in h.lines.items():
                h.lines[key] = [np.c_[2 * c0 - np.asarray(l)[:, :2], np.asarray(l)[:, 2]] for l in ls]
    p.hands()

    def extra(s, w, R):
        C = R['coat']
        K = D.ramp('#2f6f74')
        s.cloth(K, 3.0, s.of('tie'), form=1.0, folds=0, dither=0)
        s.nudge(K, 1.6, s.of('tie') & (np.floor((s.z + .9 * s.x) / .0145) % 3 == 0), 0)
        B = D.ramp('#a07a3a' if v == 1 else '#6a7c46')
        s.cloth(B, 3.0, s.of('bag'), form=1.0, folds=0, mottle=.3, edge=.9, dither=0)
        s.cloth(B, 3.3, s.of('bag_pocket', 'bag_flap'), form=1.0, folds=0, mottle=.2, edge=1.0, dither=0)
        s.cloth(D.ramp('#4a3626'), 3.0, s.of('bag_strap'), form=.9, folds=0, dither=0)
        s.paint(D.ramp('#d8c070'), 3.2, s.of('bag_pocket') & (np.abs(np.abs(s.x) - .040) < .007) & (np.abs(s.z - .955) < .012), form=.8, dither=0)
        # what ought to be the front is a back: a seam down the middle, a half belt
        d = s.of('coat') & (s.ny < -.3)
        s.nudge(C, -1.0, d & (np.abs(s.x) < .0035), 0)
    return p, dict(coat='#a24a33' if v == 1 else '#4f6a8c', weave='twill', lining='#3a2420', trim='#e4d2a4', bag='#a07a3a', hat='#4f5a5e' if v == 1 else '#8a3a3a', hat_kind='cap', trousers='#3b4350', shoes='#4a3020', skin='#c98f66' if v == 1 else '#edc4a2', hair='#2c2220' if v == 1 else '#a8642e',
                   damp=.4, worn=.4, bags=.4, face=dict()), 1.01 if v == 1 else .96, extra


# ---------------------------------------------------------------- The tailor: everything to measure but the sleeves

def tailor(v=1):
    p = T.Somebody('slight', lumps=())
    p.shoes('slim')
    p.trousers(hidden=.66, thigh=.084, knee=.070, hem=.062, long=1.05, bottom=.115)
    p.top('coat', ease=.024, shoulder=.022, wide=.030, neck=(.086, .090), hem=.60, flare=.030, taper=.20, tail=(0, 0, .006, .012), sleeve=(.112, .118, .098), past=.020, oval=(1.08, .86), rows=10,
          gap=.014, stiff=.94, squash=.5, grow=(1.0, 1.0), arm=(1.02, 1.10), near=.009, calm=5)
    p.inside(rows=4, step=2)
    p.storm(r0=5.2, c0=-.7, c1=1.0, thick=.009)
    p.lapels(to=5.3, wide=.078)
    p.fold_collar(gap=2.5, stand=.030, fall=.056, point=.066, spread=.024)
    p.flaps(x=.112, z=.755, w=.108, h=.038, turn=6, thick=.008)
    p.cuffs(long=1.2)
    p.buttons((6.2, 7.9), across=.70, r=.013)
    # the tape: round the neck and down to both pockets
    for s in (-1, 1):
        q = np.array([(0, .098, 1.215), (s * .070, .070, 1.240), (s * .100, .010, 1.255), (s * .096, -.060, 1.215), (s * .082, -.110, 1.120), (s * .078, -.120, .98), (s * .084, -.125, .84 if s > 0 else .76), (s * .088, -.125, .76 if s > 0 else .66)])
        q, n = drape(p, q, .030, gap=.005, n=26)
        p.add(sew.ribbon('tape', q, n, .030, .006, p.carried(q)))
    # pins in the lapel, in a row
    for i in range(5):
        r, c = p.tr.near((-.088 + .006 * i, 0, 1.085 - .018 * i), 'front')
        P, F = sew.disc(.0052, .012, 5)
        p.add(sew.solid('pin', p.tr, r, c, P, F, out=.014, uv=sew.flat_uv(P, F)))
    p.head('sharp', chest=True)
    hair(p, 'parted', seed=2, wild=1, scale=.8)
    p.beard(thick=.008, chin=0, only=True)
    p.add(hats.glasses(p.of('head')[0], 'half', r=.031, x=.046, z=1.440, thick=.0075, out=.014))
    p.hands()

    def extra(s, w, R):
        C = R['coat']
        on = s.of('coat', 'trousers', 'lapel', 'collar', 'flap', 'cuff', 'storm')
        u = np.where(np.abs(s.nx) > .7, s.y + .01, s.x)
        arm = np.abs(s.x) > .20
        u = np.where(arm & s.of('coat', 'cuff'), s.y * .9 + (np.abs(s.x) - .2) * .55 + s.z * .42, u)
        line = (np.floor(u * 128) % 5 == 0)
        s.nudge(C, 1.5, on & line, 0)
        m = s.of('inner')
        Y = D.ramp('#b08a34')
        s.cloth(Y, 2.9, m, form=.9, folds=0, dither=0)
        s.nudge(Y, 1.3, m & ((np.floor(s.x * 128) + np.floor(s.z * 128)) % 4 == 0), 0)
        s.cloth(LINEN, 3.2, m & (np.abs(s.x) < .9 * np.clip(s.z - 1.095, 0, 1)), form=.9, folds=0, dither=0)
        s.paint(D.ramp('#7a2038'), 3.0, m & (np.abs(s.x) < .036) & (np.abs(s.z - 1.180) < .006 + .22 * np.abs(s.x)), form=.9, dither=0)
        T_ = ['#8a6a10', '#c49a1c', '#efc733', '#ffe06a', '#fff3b0']
        t = s.of('tape')
        s.paint(T_, 2.8, t, form=.7, contact=1.0, dither=0)
        s.nudge(T_, -2.6, t & (np.floor(s.z * 128) % 3 == 0) & (np.floor((s.x - s.x.min()) * 128) % 4 < 2), 0)
        s.paint(D.ramp('#e0e6ea'), 3.6, s.of('pin'), form=1.3, dither=0)
        G = D.ramp('#c9c4b6')
        h = s.of('hand')
        s.cloth(G, 3.1, h, form=1.0, folds=0, mottle=.1, edge=.8, dither=0)                               # gloves, and a button at each wrist
        s.nudge(G, -1.2, h & (s.nx * np.sign(s.x) > .4) & (np.abs((s.y * 128) % 3 - 1) < .5) & (s.z > .66), 0)
        s.paint(D.ramp('#c8a040'), 3.3, s.of('glasses'), form=1.1, edge=.4, dither=0)
    return p, dict(coat='#4b4460', weave='wool', value=2.95, lining='#8a2a44', trim='#221c2c', inner='#b08a34', trousers='#4b4460', trouser_weave='wool', shoes='#241a1c', sole='#120e10', skin='#d6a684', hair='#17141a', damp=.0, worn=.0, bags=.5, shoe_kind='slip',
                   glasses='#c8a040', face=dict(iris=('#120c10', '#3a2c38'), thick=2, heavy=1)), 1.02, extra


# ---------------------------------------------------------------- The toy: somebody had it dressed for a photograph, once

def windup(v=1):
    p = T.Somebody('plain')
    p.shoes('square')
    p.trousers(hidden=.66, thigh=.108, knee=.112, hem=.112, long=1.02, bottom=.455, cuffs=False)
    p.legs_bare(low=.085, high=.50)
    p.top('coat', ease=.030, shoulder=.030, wide=.020, neck=(.088, .092), hem=.590, flare=.070, taper=.18, tail=(0, 0, .004, .008), sleeve=(.088, .080, .068), past=.010, oval=(1.08, .90), rows=10,
          gap=.014, stiff=.97, squash=.4, grow=(1.0, 1.0), arm=(1.0, 1.04), near=.009, calm=7)
    p.inside(rows=4, step=2)
    p.storm(r0=.4, c0=-1.6, c1=1.9, thick=.011)
    p.cuffs(long=1.9, thick=.012)
    p.tall_collar(high=.052, gap=.5, lean=.006, thick=.012, dip=.05)
    p.belt(z=.915, wide=.034, thick=.012, tie=False)
    p.buttons((1.9, 3.9, 5.9), across=(-1.35, 1.65), r=.017, h=.012)
    # somebody has worn a hole in it, or something has
    r, c = p.tr.near((0, 0, 1.055), 'back')
    a = np.arange(14) * 2 * np.pi / 14
    for name, r0, r1, z0, z1 in (('rim', .036, .060, .034, .004), ('hole', 0, .042, .026, .026)):
        P = np.vstack([np.c_[np.cos(a) * r1, np.sin(a) * r1, a * 0 + z1], np.c_[np.cos(a) * r0, np.sin(a) * r0, a * 0 + z0]])
        F = sew.quads(np.arange(28).reshape(2, 14), True)
        q = sew.solid(name, p.tr, r, c, P, F, out=.008, uv=sew.flat_uv(P, F))
        n = np.cross(q.P[q.F[0, 1]] - q.P[q.F[0, 0]], q.P[q.F[0, 2]] - q.P[q.F[0, 0]])
        if n @ np.asarray(p.tr.normal(r, c)).ravel() < 0:
            q.F, q.uv = sew.flip(q.F, q.uv)
        p.add(q)
    p.head('button', chest=False, cheek=3)
    hair(p, 'bob', seed=3, wild=0)
    p.hands()

    def extra(s, w, R):
        G = D.ramp('#d9a93a')
        s.paint(G, 3.3, s.of('button', 'buckle'), form=1.3, dither=0)
        W_ = LINEN
        s.cloth(D.ramp('#23304e'), 3.0, s.of('belt', 'belt_knot'), form=1.0, folds=0, dither=0)
        for n in ('cuff', 'collar'):
            s.cloth(D.ramp('#23304e'), 3.0, s.of(n), form=1.0, folds=0, mottle=.1, edge=.9, dither=0)
            d, _ = s.run(w.line(n, 'edge'), within=s.of(n)) if w.line(n, 'edge') else (None, None)
            if d is not None:
                s.paint(G, 3.2, s.of(n) & (np.abs(d - .009) < .0042), form=.8, dither=0)
        # white socks, pulled right up
        L = s.of('leg')
        s.cloth(W_, 3.0, L & (s.z < .385), form=1.0, folds=0, mottle=.05, dither=0)
        s.nudge(W_, -1.4, L & (s.z < .385) & (s.z > .345) & (np.floor(s.z * 128) % 2 == 0), 0)
        # cheeks: two rounds, painted
        h = s.of('head')
        for k in (-1, 1):
            s.flat('#e2564e', h & (np.hypot(s.x - k * .068, s.z - 1.392) < .0205) & (s.ny < -.05))
            s.flat('#f08a7c', h & (np.hypot(s.x - k * .068 + .006, s.z - 1.399) < .007) & (s.ny < -.05))
        s.nudge(R['hair'], 1.8, s.of('hair') & (np.abs(s.z - 1.545 - .05 * np.abs(s.x)) < .008), 0)        # one line of light on it, as on a doll
        s.paint(G, 2.6, s.of('rim'), form=1.2, dither=0)
        s.flat('#070506', s.of('hole'))
        s.nudge(R['shoes'], 2.6, s.of('upper') & (s.nz > .55) & (s.y < -.12) & (np.abs(np.abs(s.x) - .125) < .014), 0)
    return p, dict(coat='#b32c34', weave='cotton', value=3.15, lining='#f0e2c0', trim='#d9a93a', trousers='#23304e', shoes='#15141a', sole='#0c0b0e', skin='#f2cfae', blush='#e2564e', hair='#5a2c1a', shorn=False, damp=.0, worn=.0, bags=0,
                   shoe_kind='slip', face=dict(iris=('#101018', '#2c4a78'), big=1, white='#ffffff', lip='#c8343c', thick=2)), .985, extra


EVERYBODY = dict(sleeper=sleeper, sleeper_2=lambda: sleeper(2), vampire=vampire, wax=wax, backwards=backwards, backwards_2=lambda: backwards(2), tailor=tailor, windup=windup)


if __name__ == '__main__':
    import time
    import traceback
    look, todo = None, []
    for a in sys.argv[1:]:
        if a.startswith('look='):
            look = pathlib.Path(a[5:])
        else:
            todo.append(a)
    for who in todo or EVERYBODY:
        t = time.time()
        try:
            p, colours, tall, extra = EVERYBODY[who]()
            if look:
                import peek
                peek.sheet(p.parts, look / f'{who}.png')
            else:
                import colour
                colour.paint(p, colours, who, tall=tall, extra=extra)
            print(f'--- {who} {p.tris()} triangles {time.time() - t:.0f} s', flush=True)
        except Exception:
            traceback.print_exc()
            print(f'--- {who} FAILED', flush=True)
