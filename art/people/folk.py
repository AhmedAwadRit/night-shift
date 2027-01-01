"""The four who come back to talk, and a lorry driver. One face each: they are somebody in particular.

    python art/people/folk.py                     # all of them, into native/assets/models/people
    python art/people/folk.py taps ditto          # only these
    python art/people/folk.py look=OUT taps       # false colours from six sides, no painting

What the floor shows of them is in docs/native/evidence/creatures/folk.jpg. Their clothes may only
say it to somebody who already knows: a cardigan in a bus company's colours, a white coat with two
bands, a raincoat with the creases of something that was folded and put up, an apron that is the
clerk's the way a mirror would have it."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]

import numpy as np

import cloth as C
import clerk
import cut
import dress as D
import flesh
import hats
import sew
import tailor as T
from faces import mix
from hats import unit


def lens(head, x, r, z=1.462, out=.010, name='lens', k=12, square=.0):
    """What is in a pair of glasses: a disc a little behind the front of the frame."""
    P = head.P
    y0 = P[(np.abs(P[:, 0]) < .10) & (np.abs(P[:, 2] - z) < .03)][:, 1].min() - out
    t = np.arange(k) * 2 * np.pi / k
    sh = lambda v: np.sign(v) * np.abs(v) ** (1 - square)
    q = np.stack([x + sh(np.cos(t)) * r, y0 + .10 * np.abs(x + sh(np.cos(t)) * r) ** 1.5 + .001, z + sh(np.sin(t)) * r], 1)
    V = np.vstack([q, q.mean(0) - [0, .005, 0]])
    F = np.stack([np.arange(k), np.roll(np.arange(k), -1), np.full(k, k), np.full(k, -1)], 1)
    n = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])
    if n[1] > 0:
        F = F[:, [1, 0, 2, 3]]
    return sew.Part(name, V, F, hats.on_head(V), (V - [x, 0, z])[:, [0, 2]][np.maximum(F, 0)], '', 60)


# ---------------------------------------------------------------- Cardigan: forty-one years in service

def cardigan(v=1):
    p = T.Somebody('old')
    p.shoes('laced')
    p.trousers(hidden=.74, thigh=.092, knee=.080, hem=.080, long=1.10, bottom=.120)
    p.top('coat', ease=.030, shoulder=.018, wide=.030, neck=(.088, .094), hem=.655, flare=.014, taper=.10, tail=(0, 0, 0, .005, .01), sleeve=(.092, .084, .066), past=.045, oval=(1.10, .85), rows=9,
          gap=.016, stiff=.72, squash=.6, grow=(1.05, 1.05), arm=(1.03, 1.17), near=.010)
    # buttoned one wrong: his left side hangs a button lower than his right
    tr = p.tr
    c = np.r_[np.arange(0, 17), np.arange(-15, 0)]                       # the columns as the chart keeps them, from -16
    c = np.arange(tr.ids.shape[1]) - 16
    for j, q in enumerate(c):
        if j == tr.ids.shape[1] - 1:
            break
        k = np.clip(1 - (abs(q) - 1) / 9, 0, 1) if q else 0
        i = tr.ids[:, j]
        d = np.linspace(.75, 1, len(i))
        tr.P[i[i >= 0], 2] -= (np.sign(q) * .021 * k * d)[i >= 0]
    p.inside(rows=4, step=2)
    p.vneck(to=4.6, wide=.030, thick=.014, rise=.0075)
    p.storm(r0=4.3, c0=-.55, c1=.95, thick=.012, name='ribbing')
    p.ribbed(hem=1.10, cuff=1.5, thick=.009)
    p.buttons((5.2, 6.9, 8.6, 10.3), across=.20, r=.016, h=.008)
    r, k = tr.near((-.050, 0, 1.085), 'front')                          # the one that has nothing to go into
    P, F = sew.disc(.016, .008, 6)
    p.add(sew.solid('button', tr, 3.0, -1.75, P, F, out=.013, uv=sew.flat_uv(P, F)))
    p.patch_pockets(x=.112, z=.725, w=.108, h=.095, flap=0, thick=.012)
    # a tie, though nobody has asked for one since
    r = np.linspace(.25, 4.9, 7)
    w = np.interp(r, [0, .6, 1.2, 4.9], [.42, .42, .34, .62])[:, None] * np.array([-1, 0, 1])
    p.add(T.panel('tie', tr, np.repeat(r[:, None], 3, 1), w, np.full((7, 3), .0135)))
    p.fold_collar(gap=1.1, stand=.022, fall=.044, point=.060, spread=.020, thick=.006, cols=18, name='inner')
    # a small round badge for long service
    r, k = tr.near((.085, 0, 1.075), 'front')
    P, F = sew.disc(.012, .005, 8)
    p.add(sew.solid('pin', tr, r, k, P, F, out=.006, uv=sew.flat_uv(P, F)))
    p.head('worn', width=.99, chest=True)
    p.hair('receding', seed=5)
    p.beard(thick=.013, chin=0, only=True)
    p.hat('flat_cap')
    h = p.of('head')[0]
    p.add(hats.glasses(h, 'round', r=.041, x=.0495, out=.013, thick=.0095))
    p.add(lens(h, -.0495, .037, out=.013, name='tape', square=.35))
    p.hands()

    def extra(s, w, R):
        B = D.ramp('#5d3b26')
        knit = np.where(np.mgrid[:s.h, :s.w][1] % 4 == 0, -.7, .15)
        s.cloth(B, 3.1 + knit, s.of('ribbing'), form=.9, folds=.5, mottle=.15, dither=0)
        s.cloth(B, 3.3, s.of('pocket'), form=.9, folds=.5, mottle=.15, dither=0)
        d, a = s.run(w.line('pocket', 'edge'), within=s.of('pocket'))
        s.nudge(R['coat'], .5, s.of('pocket') & (d < .007), 0)
        # leather on the elbows, sewn by himself
        el = s.of('coat') & (np.hypot((np.abs(s.x) - .285) / .050, (s.z - .965) / .060) < 1) & (s.ny > -.2)
        rim = s.of('coat') & (np.abs(np.hypot((np.abs(s.x) - .285) / .050, (s.z - .965) / .060) - .86) < .07) & (s.ny > -.2)
        s.cloth(B, 2.7, el, form=.9, folds=.6, dither=0).nudge(B, 1.4, rim & (np.floor((s.z + s.x) * 128) % 3 < 2), 0)
        # the cloth pulls from each button towards the one it belongs to
        f = s.of('coat') & (s.ny < -.4) & (np.abs(s.x) < .115) & (s.z < 1.0)
        s.nudge(R['coat'], -.9, f & ((np.floor((s.z + .55 * s.x) / .0235) % 3) == 0) & (s.blotch(.04, 61) > .42), 0)
        W_ = ['#7f8076', '#a7a798', '#cfcdbb', '#e7e4d3', '#f6f3e6']
        s.cloth(W_, 2.6, s.of('inner'), form=.9, folds=.3, contact=1.4, dither=0)
        K = D.ramp('#6b2530')
        t = s.of('tie')
        s.paint(K, 2.8, t, form=1.0, dither=0).nudge(K, 1.5, t & (np.floor((s.z + .9 * s.x) / .0118) % 3 == 0), 0)
        s.paint(D.ramp('#4a3020'), 3.3, s.of('button'), form=1.0, dither=0)
        s.paint(D.ramp('#c9a24a'), 3.4, s.of('pin'), form=1.2, dither=0)
        # tape over one of them, in two goes
        M = ['#2c2118', '#453323', '#64492f', '#80613f', '#a08058']
        t = s.of('tape')
        m = s.of('tape')
        if m.any():
            u, z = s.x - s.x[m].mean(), s.z - s.z[m].mean()
            s.paint(M, 2.3, t, form=.6, contact=.4, dither=0)
            s.nudge(M, 1.0, t & (np.abs(z + .35 * u - .004) < .012), 0).nudge(M, -1.2, t & (np.abs(np.abs(z + .35 * u - .004) - .014) < .003), 0)
        G = D.ramp('#aab0ac')
        s.paint(G, 3.3, s.of('glasses'), form=1.1, edge=.5, dither=0)
        s.paint(R['hair'], 3.6 + .5 * s.nap(5, 3), s.of('beard'), form=.9, dither=0)
        s.nudge(R['trousers'], .9, s.of('trousers') & (np.abs(s.nx) < .35) & (s.ny < -.5) & (np.abs(np.abs(s.x) - .105) < .005) & (s.z > .13), 0)   # a crease: pressed every day
    return p, dict(coat='#b98a2f', weave='knit', lining='#5d3b26', trim='#4a3020', hat='#6a5036', hat_kind='flat_cap', trousers='#54504a', trouser_weave='wool', shoes='#3a2416', skin='#dba582', hair='#cfccc2', shorn=True,
                   damp=.25, worn=.9, bags=1.0, lines=1.0, face=dict(brow='#c2beb2', heavy=1, iris=('#20242a', '#56707c'))), .965, extra


# ---------------------------------------------------------------- Taps: very tall, narrow, and says nothing

def taps(v=1):
    p = T.Somebody('slight', more=.9)
    p.shoes('boot')
    p.trousers(hidden=.30, hem=.070, long=1.06, bottom=.125)
    p.top('coat', ease=.030, shoulder=.016, wide=.014, neck=(.084, .090), hem=.170, flare=.060, taper=.06, tail=(0, 0, 0, .01, .015), sleeve=(.082, .074, .064), past=.020, oval=(1.06, .90), rows=17,
          gap=.016, stiff=.94, squash=.45, grow=(1.01, 1.0), arm=(1.01, 1.06), near=.010, calm=6)
    p.inside(rows=9, step=3)
    p.storm(r0=.5, c0=-1.0, c1=1.4, thick=.011)
    p.cuffs(long=1.7, thick=.009)
    p.tall_collar(high=.078, gap=.7, lean=.010, thick=.010, dip=.12)
    p.head('long', width=.95, temple=-2)
    p.hair('crop', seed=3)
    p.hat('bowler', brim=.070, tall=.118)
    p.hands()

    def extra(s, w, R):
        C_ = R['coat']
        m = s.of('coat', 'storm')
        # two bands, red once, and the salt has been at them
        red = D.ramp('#b25a49')
        wob = .006 * (s.blotch(.05, 71) - .5)
        arm = np.abs(s.x) > np.where(s.z > .70, .186, .30)
        band = m & ~arm & ((np.abs(s.z + wob - .880) < .060) | (np.abs(s.z + wob - .480) < .060))
        s.cloth(red, 3.2, band, form=.95, folds=1.2, mottle=.5, dither=0)
        s.nudge(red, 1.1, band & (s.blotch(.022, 72) > .62), 0).nudge(red, 2.2, band & (s.blotch(.014, 73) > .80), 0)
        # rust, a little, under each button that is not there
        # green where the water comes to
        G = D.ramp('#47593a')
        up = s.z + .07 * (s.blotch(.045, 74) - .5)
        low = s.of('upper', 'sole', 'tongue', 'laces', 'trousers')
        s.paint(G, 2.6 + 1.2 * (s.blotch(.018, 75) - .5), low & (up < .095), form=.9, dither=0)
        s.paint(D.ramp('#6f8f42'), 3.2, low & (up < .105) & (s.blotch(.011, 76) > .76), form=.9, dither=0)
        s.tinge('#7f9a5a', .50, s.of('coat', 'storm') & (up < .225))
        s.tinge('#7f9a5a', .55, s.of('coat', 'storm') & (up < .200) & (s.blotch(.02, 77) > .45))
        run = D.noise(s.p * [1, 1, .07], .018, 78)
        s.nudge(C_, -.9, m & ~band & (run > .72) & (np.abs(s.nz) < .6) & (s.z < .86), 0)
    return p, dict(coat='#cfd2c6', weave='twill', value=3.15, lining='#6a7472', trim='#8f8b80', hat='#2b333a', hat_kind='bowler', hatband='#10151a', trousers='#39434a', shoes='#2b2f2c', sole='#23281f', skin='#dcb596', hair='#2a2a2c',
                   damp=.5, worn=.2, bags=.9, lines=.35, face=dict(iris=('#4a3c14', '#d8b65a'), white='#efe8cf', brow='#3a3632', mild=1)), 1.165, extra


# ---------------------------------------------------------------- Anyone: you have forgotten them already

def anyone(v=1):
    p = T.Somebody('plain')
    p.shoes('slim')
    p.trousers(hidden=.50, hem=.068, long=1.06, bottom=.120)
    p.top('coat', ease=.036, shoulder=.018, wide=.022, neck=(.090, .094), hem=.355, flare=.060, taper=.05, tail=(0, 0, 0, .01, .01), sleeve=(.092, .086, .076), past=.045, oval=(1.12, .84), rows=13,
          gap=.018, stiff=.96, squash=.42, grow=(1.0, 1.0), arm=(1.0, 1.06), near=.010, calm=6)
    p.inside(rows=8, step=2)
    p.storm(r0=.6, c0=-1.0, c1=1.3, thick=.008)
    p.fold_collar(gap=1.2, stand=.026, fall=.056, point=.070, spread=.024, thick=.006)
    p.cuffs(long=1.5, thick=.007)
    p.flaps(x=.122, z=.715, w=.125, h=.046, turn=7)
    for s in (-1, 1):                                                   # held up at both corners, once
        r, c = p.tr.near((s * .150, .0, 1.160), 'front')
        P, F = sew.disc(.013, .007, 6)
        p.add(sew.solid('pin', p.tr, r, c, P, F, out=.006, uv=sew.flat_uv(P, F)))
    q = p.tr
    r, c = q.near((.118, 0, .640), 'front')                             # one strip is half off
    n = np.asarray(q.normal(r, c))
    strip = p.lies('strip', np.asarray(q.at(r, c, .026)), n + [.1, 0, -.1], (.042, .165), turn=-13, curl=.25, bow=.16)
    p.head('soft', chest=True)
    p.hair('parted', seed=6)
    p.hands()

    def extra(s, w, R):
        P_ = R['coat']
        m = s.of('coat')
        trunk = m & (np.abs(s.x) < .215)
        # where it was folded: twice down, once across, and the sleeves went in with it
        def crease(d, k):
            s.nudge(P_, -1.3, k & (np.abs(d + .004) < .0042), 0).nudge(P_, 1.0, k & (np.abs(d - .004) < .0042), 0)
        for z in (.985, .665):
            crease(s.z - z, trunk | (s.of('storm')))
        for x in (-.100, .100):
            crease(s.x - x, trunk & (np.abs(s.ny) > .35))
        crease(s.x, trunk & (s.ny > .3))
        crease(np.abs(s.x) - .318, m & (np.abs(s.x) > .25))
        # rain has got into the ink
        K = D.ramp('#6d7477')
        run = D.noise(s.p * [1, 1, .10], .022, 81)
        s.tinge('#7b878e', .42, s.of('coat', 'storm', 'cuff') & (s.z < .475 + .05 * (s.blotch(.05, 82) - .5)) & (run > .50) & (np.abs(s.nz) < .7))
        s.tinge('#7b878e', .30, s.of('coat', 'storm') & (run > .74) & (np.abs(s.nz) < .6))
        # cuts along the hem, evenly, as if something had once been torn off there
        a = np.arctan2(s.x, -(s.y - .01)) / (2 * np.pi) * 26
        s.nudge(P_, -2.2, trunk & (s.z < .428) & (np.abs(a - np.round(a)) < .045), 0)
        # somebody's cat
        for x0, z0, dx, dz, side in ((.060, 1.045, .030, -.018, -1), (-.120, .800, .012, -.040, -1), (.030, .555, -.034, .012, -1), (-.060, 1.080, .022, .030, 1)):
            t = np.clip(((s.x - x0) * dx + (s.z - z0) * dz) / (dx * dx + dz * dz), -1, 1)
            bend = .006 * (1 - t * t)
            d = np.hypot(s.x - x0 - t * dx, s.z - z0 - t * dz - bend)
            s.flat('#d9762c', s.of('coat', 'storm') & (s.ny * side > .2) & (d < .0036))
        W_ = ['#3b3a36', '#8f7f52', '#c9b578', '#e8d79a', '#f6ebbf']
        q = s.of('strip')
        s.paint(W_, 3.2, q, form=.6, contact=.6, dither=0)
        Y, X = np.mgrid[:s.h, :s.w]
        if q.any():
            x0 = X[q].min()
            s.paint(W_, 0, q & ((X - x0) % 7 > 1) & ((X - x0) % 7 < 4) & (Y % 4 < 3) & (s.z < s.z[q].max() - .02), form=0, edge=0, contact=0, dither=0)   # a number, too small to read
        s.paint(D.ramp('#8d9294'), 3.6, s.of('pin'), form=1.2, dither=0)
        s.cloth(D.ramp('#9a9688'), 2.6, s.of('inner'), form=.8, folds=0, dither=0)
    return p, dict(coat='#dcd8c8', weave='cotton', value=3.05, lining='#c9853f', trim='#c9c4b2', trousers='#5d6163', shoes='#4a4a48', skin='#dfb394', hair='#7d6a55', damp=.15, worn=.1, bags=.5,
                   face=dict(iris=('#33332c', '#7a7a62'), brow='#8a7660', mild=1, thick=1)), .985, extra


# ---------------------------------------------------------------- Ditto: has been watching how it is done

def apron_on(p, front=True):
    """The clerk's apron the other way about, over whatever they have on. front: its strings come round to the
    front and are tied there. Everything in and on it is where a mirror would put it."""
    form, M, fists = C.Form(p.b), p.M, p.fists
    ap = cut.Apron(form, wide=((1.085, .080), (1.0, .090), (.965, .112), (.932, .166), (.905, .236), (.70, .276), (.40, .300)), waist=.905, ease=.046, down=11)
    W = C.skirt(C.weigh(form, ap.P, ap.F, rounds=4), ap.P, waist=.88, full=.68, front=.98, width=.05, knee=.55)
    P = flesh.move(ap.P, W, M)
    bib = ap.chart(P, C.point_normals(P, ap.F), W)
    f, carried = p.trunk()
    lines = []
    for s in (-1, 1):
        e = bib.at(ap.at_waist, s * ap.cols / 2, 0)
        a0 = np.arctan2(e[0], -(e[1] - form.axis(e[2])))
        end = s * (2 * np.pi - .10) if front else s * np.pi
        a = np.linspace(a0, end, 24 if front else 12)
        z = np.linspace(e[2], .914, len(a)) + (.010 * s * np.sin(np.linspace(0, np.pi, len(a))) if front else 0)
        r = form.reach(z, (a + np.pi) % (2 * np.pi) - np.pi) + np.r_[.032, np.full(len(a) - 1, .046)]
        q = np.stack([r * np.sin(a), form.axis(z) - r * np.cos(a), z], 1)
        q[0] = e - unit(q[1] - e) * .018
        n = unit(np.stack([np.sin(a), -np.cos(a), a * 0], 1))
        lines.append((q, n))
    # what is under it gives way
    g = np.stack(np.meshgrid(np.arange(0, ap.at_waist + 1.6, .5), np.arange(0, ap.cols + .1, .5) - ap.cols / 2, indexing='ij'), -1).reshape(-1, 2)
    tight = [(bib.at(g[:, 0], g[:, 1]), bib.normal(g[:, 0], g[:, 1]))]
    for q, n in lines:
        m = len(q) // 2 + 1 if front else len(q)
        k = sew.finer_line(q[:m], 44)
        n = np.repeat(n[:m], int(np.ceil(45 / m)) + 1, 0)
        n = n[np.linspace(0, len(n) - 1, len(k)).astype(int)]
        tight += [(k + [0, 0, u], n) for u in (-.016, 0, .016)]
    tight = [np.vstack(k) for k in zip(*tight)]
    h = p.h
    h.P[:] = C.press(h.P, *tight, gap=.009)
    h.N[:] = C.point_normals(h.P, h.F)
    coat = p.of('coat')[0]
    if coat.P is not h.P and len(coat.P) == len(h.P):
        coat.P[:] = h.P
    # the skirt hangs from the strings
    hem = ap.ids[:ap.at_waist + 1].ravel()
    pin, room = np.zeros(len(ap.P)), np.full(len(ap.P), .014)
    pin[hem], room[hem] = 1, -1
    pin[ap.ids[ap.at_waist + 1]] = .3
    grow = np.ones((len(ap.F), 2))
    grow[ap.cols * ap.at_waist:, 0] = 1.06
    d = C.drape(ap, C.Form(fists, over=p.under), M, W, pin, start=P, gap=room, stiff=.75, squash=.6, grow=grow, near=.009, keep=hem)
    d.P[hem] = P[hem]
    d.N = C.point_normals(d.P, d.F)
    c = ap.chart(d.P, d.N, W)
    sheet = sew.slab('apron', c, thick=.007)
    sheet.fine = d.fine
    p.add(sheet)
    r, k = c.near((0, 0, .728), 'front')
    p.add(sew.patch('ap_pocket', c, r, k, .226, .116, thick=.011, n=(8, 3), chamfer=.10, sink=.001))
    pen, rag = c.walk(r, k, -.078, .062), c.walk(r, k, .066, .034)
    X, F = sew.block(.011, .052, .009, .7)
    p.add(sew.solid('pen', c, *pen, X, F, out=.012, turn=-6, uv=sew.flat_uv(X, F)))
    p.add(sew.patch('rag', c, *rag, .058, .085, thick=.017, n=(3, 4), lift=.006, turn=8, shape=lambda a, q: (a * (1 + .18 * (q < 0)) + .10 * np.sin(q * 4), q - .12 * a * (q < -.4)), sink=-.006))
    r, k = c.near((.038, 0, 1.056), 'front')
    p.add(sew.patch('badge', c, r, k, .055, .032, thick=.010, n=(1, 1), turn=4, sink=0, slope=.1))
    r, k = c.near((0, 0, .966), 'front')
    p.add(sew.patch('mark', c, r, k, len(clerk.MARK[0]) / 128, len(clerk.MARK) / 128, thick=.0068, n=(4, 4), sink=0, slope=.05))
    for s in (-1, 1):
        A = c.at(0, s * (ap.cols / 2 - 1.3), .004)
        q = np.array([[s * abs(A[0]), A[1], A[2] - .012], [s * abs(A[0]), A[1] + .004, A[2] + .010], (s * .084, -.100, 1.150), (s * .100, -.040, 1.235), (s * .106, .020, 1.255), (s * .098, .090, 1.215), (s * .062, .135, 1.115), (0, .145, 1.030), (s * -.062, .140, .970), (s * -.104, .125, .926)])
        q, n = sew.snug(sew.finer_line(q, 24), f, gap=.006 if s < 0 else .0095, hold=(0, 1, -1))
        p.add(sew.ribbon('strap', q, n, .034, .005, carried(q)))
    p.wears(d.P, d.F, W)
    p.wears(sheet.P, sheet.F, sheet.W)
    F = p.h.F[~p.t.arm]
    full = C.Form(p.b, over=[(p.h.P, F), (sheet.P, sheet.F)], barefoot=False).skin
    k = np.unique(F[F >= 0])
    both = np.vstack([p.h.P[k], sheet.P]), np.vstack([p.W[k], sheet.W])
    carried = lambda q: C.borrow(np.atleast_2d(q), *both)
    top = []
    for s, (q, n) in zip((-1, 1), lines):
        if front:
            q, n = sew.snug(sew.finer_line(q, 46), full, gap=.006 if s < 0 else .0105, hold=(0,), smooth=.25)
        t = sew.ribbon('tie', q, n, .042, .005, carried(q))
        top.append(t)
    p.add(top)
    if front:
        y = min(t.P[np.abs(t.P[:, 0]) < .05][:, 1].min() for t in top) - .001
        k = np.array([0, y, .914])
        p.add(sew.bow('bow', k, (0, -1, .05), (0, 0, 1), carried(k[None])[0], w=.040, loops=(.120, .132), ends=(.215, .175), field=full))
    else:
        k = np.array([0, max(t.P[:, 1].max() for t in top) + .001, .914])
        p.add(sew.bow('bow', k, (0, 1, .05), (0, 0, 1), carried(k[None])[0], w=.042, loops=(.120, .135), ends=(.225, .275), field=full))


def ditto(v=1):
    import hair as H
    p = T.Somebody('plain')
    p.shoes('trainer')
    p.trousers(hidden=.62, hem=.074, long=1.10, bottom=.114)
    p.top('coat', ease=.026, shoulder=.016, wide=.018, neck=(.084, .088), hem=.500, flare=.025, taper=.12, tail=(0, 0, 0, .01), sleeve=(.086, .078, .066), past=.030, oval=(1.10, .85), rows=11,
          gap=.014, stiff=.85, squash=.55, grow=(1.02, 1.03), arm=(1.02, 1.12), near=.010)
    apron_on(p, front=v == 1)
    p.inside(rows=5, step=2)
    p.fold_collar(gap=1.0, stand=.024, fall=.050, point=.064, spread=.022, thick=.006)
    p.cuffs(long=1.5, thick=.008)
    p.head('plain', chest=True, brow=-5, chin=-3, tip=-6, cheekbone=-3, socket=-2, lips=-2, philtrum=-1)   # the same face, from memory
    hair = H.comb('hair', p.sk, clerk.CUT, seed=4)                      # the same hair, and the parting is where a mirror has it
    hair.P = hair.P * [-1, 1, 1]
    hair.F, hair.uv = sew.flip(hair.F, hair.uv)
    p.add(hair)
    p.hands()

    def extra(s, w, R):
        pass
    kw = (clerk.APRON + clerk.THINGS, lambda w, a, own: clerk.paint_apron(w, [q for q in a if q.name in clerk.APRON], [q for q in a if q.name in clerk.THINGS], own),
          dict(groups={'apron': [*clerk.APRON, *clerk.THINGS], 'ditto': None}, tint={'tint_apron': '#e4572e'}))
    return p, dict(coat='#4b6064', weave='wool', lining='#2f4a46', trim='#8a938f', trousers='#37424a', shoes='#a7a294', sole='#77736a', skin='#d9a47a', hair='#33261f', damp=.3, worn=.1, bags=.2, apart=kw,
                   face=dict(iris=('#101c1a', '#2f6157'), thick=2, lip='#b06a52', big=1)), 1.0, extra


# ---------------------------------------------------------------- the lorry driver: a sandwich, if there is one

def lorry(v=1):
    p = T.Somebody('broad')
    p.shoes('boot')
    p.trousers(hidden=.74, thigh=.100, knee=.086, hem=.082, long=1.12, bottom=.135)
    p.top('coat', ease=.034, shoulder=.022, wide=.030, neck=(.090, .096), hem=.690, flare=.016, taper=.12, tail=(0, 0, 0, .01), sleeve=(.096, .088, .072), past=.040, oval=(1.12, .86), rows=9,
          gap=.016, stiff=.78, squash=.6, grow=(1.04, 1.05), arm=(1.03, 1.16), near=.010)
    p.inside(rows=3, step=1)
    p.ribbed(hem=0, cuff=1.4, thick=.008)
    # the waistcoat is the trunk of the same pattern, a little further out, with an edge of its own
    t, coat = p.t, p.of('coat')[0]
    arm = t.arm[:len(coat.F)]
    vest = sew.Part('vest', p.h.P + p.h.N * .012, coat.F[~arm], coat.W, coat.uv[~arm], '', coat.angle, {})
    vest.lines = {'arm': coat.lines.get('arm', []), 'hem': [q + [0, 0, 0] for q in coat.lines.get('hem', [])]}
    vest.fine = coat.fine
    rim = []
    for s in (0, 1):
        q = t.sleeves[s][0]
        rim.append((q, np.roll(q, -1)))
    q = t.ring(t.rows - 1)
    rim.append((q, np.roll(q, -1)))
    n0 = len(vest.P)
    vest.P, vest.W = np.vstack([vest.P, p.h.P - p.h.N * .002]), np.vstack([coat.W, coat.W])
    for a, b in rim:
        G = np.stack([a, b, b + n0, a + n0], 1)
        mid = vest.P[a].mean(0)
        f = G[0]
        nn = np.cross(vest.P[f[1]] - vest.P[f[0]], vest.P[f[3]] - vest.P[f[0]])
        u = np.r_[0, np.cumsum(np.linalg.norm(vest.P[b] - vest.P[a], axis=1))]
        uv = np.stack([np.stack([u[:-1], 0 * u[1:]], 1), np.stack([u[1:], 0 * u[1:]], 1), np.stack([u[1:], 0 * u[1:] + .016], 1), np.stack([u[:-1], 0 * u[1:] + .016], 1)], 1) + [2.0 + .5 * len(vest.F), 0]
        vest.F, vest.uv = np.vstack([vest.F, G, G[:, ::-1]]), np.concatenate([vest.uv, uv, uv[:, ::-1] + [0, .05]])
    vest.drop(np.zeros(len(vest.F), bool))
    coat.drop(~arm[:len(coat.F)])
    p.add(vest)
    p.storm(r0=.6, c0=-.34, c1=.34, thick=.020, name='zip')
    p.tall_collar(high=.062, gap=.8, lean=.014, thick=.010, dip=.25)
    r, c = p.tr.near((-.110, 0, .810), 'front')
    p.add(sew.patch('vpocket', p.tr, r, c, .105, .100, thick=.022, n=(3, 3), chamfer=.12))
    # keys on a long cord round the neck
    f, carried = p.trunk(out=.012)
    for s in (-1, 1):
        ahead = lambda x, z: vest.P[(np.abs(vest.P[:, 0] - x) < .04) & (np.abs(vest.P[:, 2] - z) < .04)][:, 1].min() - .012
        L = np.array([(s * .050, .060, 1.262), (s * .092, .010, 1.248), (s * .088, -.060, 1.205), *[(x, ahead(x, z), z) for x, z in ((s * .074, 1.14), (s * .052, 1.05), (s * .024, .965), (s * .004, .922))]])
        q, n = sew.snug(sew.finer_line(L, 18), f, gap=.016, rounds=40, hold=(), smooth=.25)
        p.add(sew.ribbon('cord', q, n, .012, .006, carried(q)))
    k = q[-1]
    Wk = carried(k[None])
    P, F = sew.disc(.016, .004, 8)
    p.add(sew.Part('ring', k + P[:, :1] * [1, 0, 0] + P[:, 1:2] * [0, 0, 1] + P[:, 2:] * [0, -1, 0] + [0, -.004, -.012], F, np.repeat(Wk, len(P), 0), sew.flat_uv(P, F), '', 40))
    for x, ln, a in ((-.008, .062, -12), (.010, .050, 14)):
        P, F = sew.block(.019, ln, .006, .6)
        a = np.radians(a)
        o = k + [x, -.006, -.022 - ln * .5]
        X = P[:, 0] * np.cos(a) - P[:, 1] * np.sin(a), P[:, 0] * np.sin(a) + P[:, 1] * np.cos(a)
        p.add(sew.Part('key', o + np.stack([X[0], -P[:, 2], X[1]], 1), F, np.repeat(Wk, len(P), 0), sew.flat_uv(P, F), '', 40))
    p.head('square', build='heavy', width=1.0, chest=True)
    p.hair('crop', seed=9)
    p.beard(thick=.008, chin=.004)
    p.hat('beanie', turn=.046, slouch=.016)
    p.hands()

    def extra(s, w, R):
        Y = D.ramp('#c3cf35', 3, 3)
        m = s.of('vest')
        s.cloth(Y, 3.05, m, form=.95, folds=1.3, mottle=.2, edge=.6, dither=0)
        s.cloth(Y, 3.3, s.of('vpocket'), form=.9, folds=.4, dither=0)
        s.paint(D.ramp('#3b3f3c'), 3.0, s.of('zip'), form=.5, dither=0)
        d, a = s.run(w.line('vest', 'arm') + w.line('coat', 'arm'), within=m)
        s.nudge(Y, -1.3, m & (d < .016), 0)
        S = ['#70777a', '#949b9c', '#b9c0bf', '#d7dcd8', '#eef1ea']
        across = s.of('vest', 'vpocket') & ((np.abs(s.z - .795) < .0215) | (np.abs(s.z - .945) < .0215))
        down = m & (np.abs(np.abs(s.x) - .088) < .0195) & (s.z > .945)
        for k in (across, down):
            s.paint(S, 2.9, k, form=.9, edge=.3, dither=0)
        s.nudge(S, -1.2, (across | down) & ((np.floor((s.x + s.z) * 64) % 2) == 0), 0)
        s.nudge(Y, -1.2, m & (s.z < .78) & (s.blotch(.045, 91) > .66), 0)          # diesel, and last week's lunch
        s.paint(D.ramp('#b3392c'), 3.1, s.of('cord'), form=.8, dither=0)
        s.paint(D.ramp('#8a6f3a'), 3.2, s.of('key', 'ring'), form=1.3, dither=0)
        s.paint(R['hair'], 2.9 + .5 * s.nap(5, 3), s.of('beard'), form=1.0, dither=0)
    return p, dict(coat='#3c4a5b', weave='shaggy', lining='#2a3340', trim='#3b3f3c', hat='#a8552f', hat_kind='beanie', trousers='#3f4d60', trouser_weave='denim', shoes='#6e5236', sole='#2a2724', skin='#d68f6c', hair='#6b4a34',
                   damp=.5, worn=.6, bags=.9, lines=.4), 1.035, extra


def cup():
    """Taps' own: white enamel, a green rim, chipped where it has been put down on rock. Not worn: a thing by itself."""
    t = np.arange(14) * 2 * np.pi / 14
    c = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
    at = lambda r, z: c * r + [0, 0, z]
    out = hats.turned('mug', [at(.036, .0), at(.041, .004), at(.043, .040), at(.044, .080), at(.0465, .084), at(.0445, .0865), at(.041, .082), at(.040, .012)], flat=(0,))
    floor_ = hats.turned('mug', [at(.036, .0005), at(.015, .0005)], flat=(0, 1))
    hats.face_up(floor_, down=True)
    a = np.linspace(-1.25, 1.25, 8)
    q = np.stack([.043 + .030 * np.cos(a) * 1.0 - .006, 0 * a, .044 + .027 * np.sin(a) * 1.15], 1)
    h = sew.tube('handle', q, .0052, hats.on_head(q), sides=6, flat=.7)
    p = T.Somebody.__new__(T.Somebody)
    p.parts = [out, floor_, h]
    for q in p.parts:
        q.rest = q.P
    w = D.Wardrobe(p.parts, flesh.stance({}))
    for q in p.parts:
        q.rest = q.P
    s = D.Cloth(w)
    E = ['#8e9a94', '#b7c1b8', '#dbe0d4', '#f1f2e6', '#fbfbf2']
    G = D.ramp('#3f7050')
    m = s.of('mug', 'handle')
    s.paint(E, 2.7, m, form=1.2, dither=0)
    s.paint(G, 3.2, s.of('mug') & (s.z > .0785), form=.9, dither=0)
    r = np.hypot(s.x, s.y)
    s.paint(['#3a2c20', '#5b4632', '#7c6144', '#9a7d5a'], 1.6, s.of('mug') & (r < .0395) & (s.z > .002) & (s.z < .030), form=.5, dither=0)   # tea, for years
    chip = s.of('mug') & (((s.z < .010) & (s.blotch(.010, 5) > .62)) | ((s.z > .070) & (s.blotch(.009, 6) > .80)))
    s.paint(['#15181a', '#262b2d', '#3d4446'], 1.2, chip, form=.5, dither=0)
    s.done('taps_cup')
    w.write('native/assets/models/people/taps_cup.glb', {'taps_cup': ['mug', 'handle']}, stiff={'taps_cup': (0, 0, 0)})


EVERYBODY = dict(cardigan=cardigan, taps=taps, anyone=anyone, ditto=ditto, ditto_again=lambda: ditto(2), lorry=lorry)


if __name__ == '__main__':
    import time
    import traceback
    look, todo = None, []
    for a in sys.argv[1:]:
        if a.startswith('look='):
            look = pathlib.Path(a[5:])
        else:
            todo.append(a)
    for who in todo or [*EVERYBODY, 'taps_cup']:
        t = time.time()
        try:
            if who == 'taps_cup':
                cup()
                continue
            p, colours, tall, extra = EVERYBODY[who]()
            if look:
                import peek
                peek.sheet(p.parts, look / f'{who}.png')
            else:
                import colour
                apart = colours.pop('apart', None)
                if apart:
                    mine = [n for n in dict.fromkeys(q.name for q in p.parts) if n not in apart[0]]
                    apart[2]['groups'] = {k: v or mine for k, v in apart[2]['groups'].items()}
                colour.paint(p, colours, who, tall=tall, extra=extra, apart=apart)
            print(f'--- {who} {p.tris()} triangles {time.time() - t:.0f} s', flush=True)
        except Exception:
            traceback.print_exc()
            print(f'--- {who} FAILED', flush=True)
