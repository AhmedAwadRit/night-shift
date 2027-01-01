"""Everything a person can wear, each garment one call. Cutting and hanging only; colour.py paints.

    p = tailor.Somebody('plain')            # or slight heavy broad old, with lumps for what is folded away
    p.shoes('laced')
    p.trousers(hidden=.40)                  # above this height a coat hides them
    p.overcoat(buttons=3)
    p.head('round'); p.hair('bob'); p.hat('beanie')
    p.hands()
    p.save('person_2')                      # artifacts/people/person_2.npz: look at it with peek.py

From the inside out: whatever is put on later lies over what is on already. Every garment is hung
by cloth.py on the body as it stands, then trimmed by sew.py. A build only changes the flesh; the
bones never move."""
import os
import pathlib

import numpy as np

import cloth as C
import cut
import flesh
import hair as H
import hats
import heads
import sew
import shoes
from cloth import unit

ROOT = pathlib.Path(__file__).resolve().parents[2]
QUICK = bool(os.environ.get('QUICK'))                    # hang cloth badly but fast, to find mistakes


class Somebody:
    def __init__(self, build='plain', lumps=(), girth=None, more=None):
        self.build, self.lumps = build, [tuple(map(tuple, q)) for q in lumps]
        self.M = flesh.stance(flesh.EASY)
        self.b = flesh.body(build, girth=girth, more=more)
        self.fists = flesh.posed(flesh.mitten(self.b), self.M)
        self.parts, self.under, self.clothes = [], [], []        # under: (points, faces) already on. clothes: (points, weights) of it
        self.sk = None

    def add(self, *parts):
        self.parts += [q for p in parts for q in (p if isinstance(p, list) else [p])]
        return self.parts[-1]

    def of(self, *names):
        return [p for p in self.parts if p.name in names]

    def field(self, lumps=True):
        """What a strap, a scarf or a belt lies on: everything that is on so far."""
        return C.Form(self.fists, self.lumps if lumps else (), over=self.under, barefoot=False).skin

    def carried(self, P):
        """Weights for something lying on the clothes."""
        return C.borrow(np.atleast_2d(P), np.vstack([c[0] for c in self.clothes]), np.vstack([c[1] for c in self.clothes]))

    def trunk(self, out=0.0):
        """The coat without its sleeves: what to lie on, and whose weights to take, for whatever goes round the body."""
        F = self.h.F[~self.t.arm]
        k = np.unique(F[F >= 0])
        P = self.h.P + self.h.N * out
        return C.Form(self.b, self.lumps, over=[(P, F)], barefoot=False).skin, lambda q: C.borrow(np.atleast_2d(q), P[k], self.W[k])

    def wears(self, P, F, W):
        self.under.append((P, F)), self.clothes.append((P, W))

    # ---------------------------------------------------------------- below the hem

    SHOES = {
        'laced': dict(sole=.022, lip=.004, wide=1.02, front=.128, side=.108, back=.118, box=.064, puff=.007),
        'trainer': dict(sole=.028, lip=.005, wide=1.04, front=.122, side=.098, back=.116, box=.066, puff=.006),
        'boot': dict(sole=.026, lip=.006, wide=1.06, front=.150, side=.138, back=.146, box=.070, collar=(.056, .046), puff=.008),
        'slim': dict(sole=.015, lip=.003, wide=.92, front=.092, side=.070, back=.092, box=.054, puff=.003, spring=.006),
        'square': dict(sole=.024, lip=.004, wide=1.02, front=.128, side=.108, back=.118, box=.070, puff=.004, spring=.003,
                       along=[0, .05, .19, .40, .62, .80, .955, 1.0], outer=[0, .031, .044, .045, .052, .053, .050, .044], inner=[0, .030, .041, .037, .046, .051, .049, .043]),
        'wide': dict(sole=.024, lip=.008, wide=1.18, front=.120, side=.100, back=.112, box=.060, puff=.012, toe=-.236,
                     outer=[0, .034, .046, .050, .068, .076, .054, 0], inner=[0, .032, .043, .044, .060, .070, .052, 0]),
    }

    def shoes(self, kind='laced', laces=0, **more):
        k = dict(self.SHOES[kind], laces=laces, tongue=laces > 0, loop=False)
        k.update(more)
        ps = shoes.pair(shoes.shoe(**k))
        self.add(ps)
        for p in ps:
            if p.name in ('sole', 'upper', 'tongue'):
                self.under.append((p.P, p.F))

    def wellingtons(self, high=.34, wide=1.10):
        """Rubber boots. Trousers go inside them."""
        ps = shoes.pair(shoes.boot(high=high, wide=wide))
        self.add(ps)
        for p in ps:
            self.under.append((p.P, p.F))

    def trousers(self, hidden=None, thigh=.086, knee=.070, hem=.070, long=1.10, bottom=.120, gap=.012, name='trousers', cuffs=True, tucked=False, lumps=False, **kw):
        """hidden: leave out what is above this height. bottom: over .425 they are shorts; tucked: into boots.
        lumps: with whatever is folded away inside them."""
        form = C.Form(self.b, self.lumps if lumps else ())
        legs = cut.Legs(form, thigh=thigh, knee=knee, hem=hem, long=long, bottom=bottom, **kw)
        W = C.weigh(form, legs.P, legs.F, rounds=4)
        pin = np.zeros(len(legs.P))
        pin[legs.ring(0)], pin[legs.ring(1)] = .9, .3
        if tucked:
            pin[legs.cuffs().ravel()] = 1
        stand = C.Form(self.fists, self.lumps if lumps else (), over=() if tucked else self.under, barefoot=tucked or not self.under)
        h = C.drape(legs, stand, self.M, W, pin, gap=gap, stiff=.6, rub=.6, floor=.014, grow=legs.grow, **({'steps': (24, 8)} if QUICK else {}))
        t = sew.Part(name, h.P, h.F, W, lines=legs.seams(h.P))
        t.fine = h.fine
        legs.lay_flat(t)
        self.wears(h.P, h.F, W)
        if bottom < .22:
            C.tuck_in(self.of('sole', 'upper', 'tongue', 'laces'), h.P, W, h.P[legs.cuffs().ravel()])
        ch = legs.charts(h.P, h.N, W)
        self.hips, self.legs = ch['hips'], (ch['leg_l'], ch['leg_r'])
        if hidden:
            t.drop(t.middle()[:, 2] > hidden)
        self.add(t)
        self.low = t, hidden
        if cuffs and not tucked:
            for k in self.legs:
                self.add(sew.lining('hem_in', k, 1, thick=.006, step=1))
        return ch

    # ---------------------------------------------------------------- coats

    def top(self, name='coat', gap=.020, stiff=.8, squash=.6, near=.010, grow=(1.05, 1.05), arm=(1.02, 1.17), cords=(), pins=((-1, 1.0), (-2, 1.0), (-3, .9), (-4, .25)), neck_pin=(.6, .1),
            weigh=None, keep=None, pin=None, steps=(24, 8), calm=1.5, sag=1.16, **shape):
        """Any garment with a trunk and two sleeves. shape: as cut.Top. grow: how much more cloth there is than
        body, across and down. arm: the same for the sleeves. weigh: as cloth.tails, for whatever hangs below the hips.
        steps: hung for longer a long coat only stretches and loses its shape. sag: how much longer it gets; it is cut
        that much shorter, so that `hem` is where it ends."""
        if shape.get('hem', 1) < .80:
            shape['hem'] = 1.2 - (1.2 - shape['hem']) / sag
        form = C.Form(self.b, self.lumps)
        t = cut.Top(form, **shape)
        W = C.weigh(form, t.P, t.F)
        if t.P[:, 2].min() < .80:
            body = np.ones(len(t.P), bool)
            body[np.unique(t.F[t.arm])] = False
            body[t.sleeves[:, 0].ravel()] = True
            W = C.tails(W, t.P, only=body, **(weigh or {}))
        g = np.ones((len(t.F), 2))
        g[~t.arm], g[t.arm] = grow, arm
        g[t.arm & (t.at[:, 0] >= t.sleeves.shape[1] - 4)] = 1
        p = np.zeros(len(t.P))
        p[t.ring(0)], p[t.ring(1)] = neck_pin
        for r, k in pins:
            p[t.sleeves[:, r].ravel()] = k
        if pin is not None:
            pin(t, p)
        stand = C.Form(self.fists, self.lumps, over=self.under, barefoot=not self.under)
        h = C.drape(t, stand, self.M, W, p, cords=[(t.ring(r), k, ax) for r, k, ax in cords], gap=gap, stiff=stiff, squash=squash, grow=g, near=near, steps=steps, calm=calm)
        self.t, self.h, self.W = t, h, W
        part = sew.Part(name, h.P, h.F, W, lines=t.seams(h.P))
        part.fine = h.fine
        self.add(t.lay_flat(part))
        self.wears(h.P, h.F, W)
        ch = t.charts(h.P, h.N, W)
        self.tr, self.sleeves = ch['trunk'], (ch['sleeve_l'], ch['sleeve_r'])
        # whatever is under it goes along with it where it hides it
        low = getattr(self, 'low', None)
        if low and low[1] and name == 'coat':
            hem = h.P[t.ring(t.rows - 1), 2].min()
            k = np.unique(t.F[~t.arm])                                 # the trunk: a sleeve may hang closer, and would take a hip along with it
            low[0].W = C.follow(low[0].W, low[0].P, h.P[k], W[k], hem - .02, hem + .05)
        return part

    def inside(self, rows=8, thick=.014, step=2, cuffs=2, neck=0):
        """Linings: what shows from below, up the sleeves and in an open neck."""
        self.add(sew.lining('lining', self.tr, rows, thick=thick, step=step))
        for k in self.sleeves:
            self.add(sew.lining('cuff_in', k, cuffs, thick=.010, step=max(1, cuffs)))
        if neck:
            self.add(sew.lining('neck_in', self.tr, neck, thick=.008, edge='start'))

    def cuffs(self, long=1.45, thick=.008, name='cuff', rows=1):
        for k in self.sleeves:
            self.add(sew.band(name, k, k.rows - long, k.rows - .12, thick=thick, rows=rows))

    def buttons(self, rows, across=.95, r=.015, h=.006, name='button', sides=6, on=None):
        P, F = sew.disc(r, h, sides)
        for q in rows:
            for c in np.atleast_1d(across):
                self.add(sew.solid(name, on or self.tr, q, c, P, F, out=.011, uv=sew.flat_uv(P, F)))

    def row(self, z, x=0.0, face='front'):
        """The row of the trunk at a height, there."""
        return self.tr.near((x, 0, z), face)[0]

    def storm(self, r0=.4, r1=None, c0=-1.1, c1=1.5, thick=.011, name='storm'):
        """The strip that covers the fastening."""
        r1 = self.tr.rows - .12 if r1 is None else r1
        self.add(sew.band(name, self.tr, r0, r1, c0, c1, thick=thick, rows=max(4, int((r1 - r0) * .9)), cols=2))

    def patch_pockets(self, x=.105, z=.70, w=.125, h=.145, flap=.055, thick=.014, lift=.008, n=(4, 4)):
        for s in (-1, 1):
            r, c = self.tr.near((s * x, 0, z), 'front')
            self.add(sew.patch('pocket', self.tr, r, c, w, h, thick=thick, n=n, chamfer=.12))
            if flap:
                r, c = self.tr.walk(r, c, 0, h * .46)
                self.add(sew.patch('flap', self.tr, r, c, w * 1.09, flap, thick=thick + .006, lift=lift, n=(4, 2), chamfer=.25))

    def flaps(self, x=.115, z=.72, w=.120, h=.050, turn=8, thick=.010, lift=.007, name='flap'):
        """The flap of a pocket that is inside the coat."""
        for s in (-1, 1):
            r, c = self.tr.near((s * x, 0, z), 'front')
            self.add(sew.patch(name, self.tr, r, c, w, h, thick=thick, lift=lift, n=(4, 2), chamfer=.2, turn=-s * turn))

    def lapels(self, to, start=3.1, wide=.080, roll=.35, top=.05, n=7, thick=.009, inner=True):
        """Folded back from the neck down to row `to`, where the first button is. Between them
        something else is seen: a part called `inner`."""
        t = np.linspace(0, 1, n)
        w = wide * np.interp(t, [0, .10, .22, .30, .62, 1], [.42, .62, .98, 1.0, .72, .10])
        for s in (-1, 1):
            r = top + (to - top) * t
            c = s * (start + (roll - start) * t ** .85)
            o = np.array([self.tr.walk(a, b, s * q, q * .18) for a, b, q in zip(r, c, w)])
            m = np.array([self.tr.walk(a, b, s * q * .5, q * .09) for a, b, q in zip(r, c, w)])
            R, K = np.stack([r, m[:, 0], o[:, 0]], 1), np.stack([c, m[:, 1], o[:, 1]], 1)
            if s < 0:
                R, K = R[:, ::-1], K[:, ::-1]
            Hh = np.full(R.shape, thick) + np.array([.006, .003, 0])[::s] * np.interp(t, [0, .8, 1], [.6, 1, .3])[:, None]
            self.add(panel('lapel', self.tr, R, K, Hh))
        if inner:
            r = np.linspace(0, to, 6)
            half = start + (roll - start) * (r / to) ** .85 + .5
            K = half[:, None] * np.linspace(-1, 1, 5)
            self.add(panel('inner', self.tr, np.repeat(r[:, None], 5, 1), K, np.full(K.shape, .0065), sink=.001))

    def vneck(self, to, start=3.1, wide=.028, thick=.011, n=6, rib='ribbing', shirt='inner', rise=.003):
        """The neck of a cardigan: a ribbed edge down to row `to`, and a shirt inside it."""
        t = np.linspace(0, 1, n)
        for s in (-1, 1):
            r, c = .02 + (to - .02) * t, s * (start * (1 - t ** 1.25) + .30 * t)
            o = np.array([self.tr.walk(a, b, s * wide, .3 * wide) for a, b in zip(r, c)])
            R, K = np.stack([r, o[:, 0]], 1), np.stack([c, o[:, 1]], 1)
            if s < 0:
                R, K = R[:, ::-1], K[:, ::-1]
            self.add(panel(rib, self.tr, R, K, np.full(R.shape, thick)))
        r = np.linspace(0, to, 6)
        half = start * (1 - (r / to) ** 1.25) + .30 + .4
        K = half[:, None] * np.linspace(-1, 1, 5)
        self.add(panel(shirt, self.tr, np.repeat(r[:, None], 5, 1), K, np.full(K.shape, rise), sink=.001))

    def ribbed(self, hem=1.15, cuff=1.4, thick=.007, name='ribbing'):
        """Knitted edges, drawn in a little."""
        if hem:
            self.add(sew.band(name, self.tr, self.tr.rows - hem, self.tr.rows - .05, thick=thick, rows=1))
        if cuff:
            for k in self.sleeves:
                self.add(sew.band(name, k, k.rows - cuff, k.rows - .05, thick=thick, rows=1))

    def fold_collar(self, gap=2.6, stand=.030, fall=.066, point=.078, spread=.030, lean=.35, thick=.008, cols=22, roll=.012, name='collar', **kw):
        p = sew.collar(name, self.tr, gap=gap, stand=stand, fall=fall, point=point, spread=spread, lean=lean, thick=thick, cols=cols, roll=roll, **kw)
        self.add(p)
        self.wears(p.P, p.F, p.W)
        return p

    def tall_collar(self, high=.075, gap=1.0, lean=.02, thick=.009, cols=22, dip=.35, name='collar', wide=1.0):
        """A collar that stands: a funnel, or one turned up against the rain. dip: how much lower at the front."""
        tr = self.tr
        c = np.linspace(gap, tr.cols - gap, cols + 1)
        t = np.abs(np.linspace(-1, 1, cols + 1))
        base = tr.at(np.full(cols + 1, .15), c, .002)
        mid = np.array([0, base[:, 1].mean(), 0])
        out = unit((base - mid) * [1, 1, 0])
        hh = high * (1 - dip * np.clip((t - .35) / .65, 0, 1) ** 1.3)
        up = np.array([0, 0, 1.0])
        rows = [base + out * thick, base + up * (hh * .55)[:, None] + out * (thick + lean * .35), base + up * hh[:, None] + out * (thick + lean)]
        rows += [rows[-1] - out * thick * .9 + up * .001, rows[1] - out * thick, base - out * .002]
        R = np.stack(rows)
        if wide != 1:
            R[..., 0] *= wide
        ids = np.arange(R.size // 3).reshape(R.shape[:2])
        F = sew.quads(ids)
        L = np.hstack([np.zeros((len(R), 1)), np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), 1)])
        V = -np.vstack([np.zeros((1, cols + 1)), np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2), 0)])
        uv = sew.grid_uv(L, V)
        n = np.cross(R[1, 1] - R[0, 0], R[1, 0] - R[0, 0])
        ends = []
        for k in (0, cols):
            ends += [[ids[0, k], ids[1, k], ids[4, k], ids[5, k]], [ids[1, k], ids[2, k], ids[3, k], ids[4, k]]]
        P = R.reshape(-1, 3)
        p = sew.Part(name, P, F, np.tile(tr.weights(np.full(cols + 1, .3), c), (len(R), 1)), uv, '', 40, {'edge': [R[2]]})
        f = p.F[cols // 2]
        if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ out[cols // 2] < 0:
            p.F, p.uv = sew.flip(p.F, p.uv)
        for i, e in enumerate(ends):
            q = P[e]
            m = np.cross(q[1] - q[0], q[2] - q[0])
            away = P[e].mean(0) - P[ids[:, 1 if i < 2 else cols - 1]].mean(0)
            e = e if m @ away > 0 else e[::-1]
            q = P[e] - P[e[0]]
            p.F = np.vstack([p.F, e])
            p.uv = np.concatenate([p.uv, [np.stack([q @ out[0] + .8 + .05 * i, q[:, 2]], 1)]])
        self.add(p)
        self.wears(p.P, p.F, p.W)
        return p

    def hood_down(self, deep=.165, bulge=.070, r=.098, up=.030, rise=.020, n=15):
        a = np.radians(np.linspace(62, 298, n))
        base = np.stack([r * np.sin(a), .012 - r * np.cos(a), 1.215 + rise * (1 - np.cos(a)) / 2], 1)
        w = self.tr.weights(np.full(n, .6), np.interp(np.degrees(a), [0, 180, 360], [0, 16, 32]))
        return self.add(sew.pouch('hood', base, w, base - [0, .012, 0], deep, bulge=bulge, up=up))

    def belt(self, z=.905, wide=.036, thick=.010, tie=True, name='belt', gap=.006, tight=.0):
        """Round the waist, on top of everything. tie: knotted, with one end hanging; else a buckle."""
        f = self.field()
        r = self.row(z)
        h = wide / 2 / max(np.linalg.norm(np.asarray(self.tr.at(r + .5, 0, 0)) - self.tr.at(r - .5, 0, 0)), 1e-3)
        r = max(r, 6.15 + h)                                           # above that row are the armholes
        self.add(sew.band(name, self.tr, r - h, r + h, thick=thick + gap, rows=1))
        n = np.asarray(self.tr.normal(r, 0), float).reshape(1, 3)
        at = np.asarray(self.tr.at(r, 0, thick + gap + .001), float).reshape(3)
        W = self.carried(at[None])[0]
        if tie:
            side = np.array([1.0, 0, 0])
            P, F = sew.block(.034, wide * .9, .020, .75)
            P = at + P[:, :1] * side + P[:, 1:2] * [0, 0, 1] + P[:, 2:] * n[0]
            self.add(sew.Part(name + '_knot', P, F, np.tile(W, (len(P), 1)), sew.flat_uv(P, F), '', 60))
            for s, ln in ((1, .200), (-1, .120)):
                e = sew.finer_line([at + [0, 0, 0], at + [s * .018, -.006, -ln * .35], at + [s * .030, -.004, -ln * .7], at + [s * .034, 0, -ln]], 6)
                e, m = sew.snug(e, f, .012, hold=(0,), smooth=.15)
                self.add(sew.ribbon(name, e, m, wide * .92, .006, np.tile(W, (len(e), 1)) * .4 + self.carried(e) * .6))
        else:
            P, F = sew.disc(.026, .008, 4)
            P = at + P[:, :1] * [1, 0, 0] + P[:, 1:2] * [0, 0, .85] + P[:, 2:] * n[0]
            self.add(sew.Part('buckle', P, F, np.tile(W, (len(P), 1)), sew.flat_uv(P, F), '', 35))

    # ---------------------------------------------------------------- round the neck and over the shoulder

    def scarf(self, end=.26, r=(.031, .026), ring=(.098, .094), z=1.212, side=1, ends=2, wide=.075, fringe=True, turn=0.0):
        """Wound once round and pulled through. side: which way the end hangs, 1 is the figure's left."""
        f = self.field()
        th = np.linspace(0, 2 * np.pi, 25)[:-1]
        lie = np.stack([ring[0] * np.sin(th), .012 - ring[1] * np.cos(th), z + .018 * (1 - np.cos(th)) / 2 + .006 * np.sin(2 * th + 1)], 1)
        q, n = around(lie, f, r[1] * .55, up=.9)
        W = self.carried(q)
        W = W * .75 + np.eye(len(flesh.BONES))[flesh.INDEX['neck_01']] * .25
        for k, (dz, dr, rr) in enumerate(((0, 0, r[0]), (.040, -.010, r[1]))):
            p = roll(q + [0, 0, dz] + unit(q * [1, 1, 0] - [0, .012, 0]) * dr, rr * (1 + .10 * np.sin(th * 3 + k * 2)), W, name='scarf', seed=k)
            self.add(p)
        if end:
            a = np.array([side * .046, q[:, 1].min() - .012, z - .004])
            for i in range(ends):
                ln = end * (1 - .28 * i)
                x = a + [side * (.012 - .046 * i), .004 * i, 0]
                e = sew.finer_line([x + [0, .004, .012], x + [side * .004, -.018, -.030], x + [side * .010, -.012, -ln * .5], x + [side * .016, 0, -ln]], 6)
                e, m = sew.snug(e, f, .010 + .009 * (1 - i), hold=(0, 1), smooth=.12)
                w = np.interp(np.linspace(0, 1, 7), [0, .25, 1], [.6, .95, 1]) * wide
                b = sew.ribbon('scarf', e, m, w, .011, self.carried(e))
                self.add(b)
                if fringe:
                    d = unit(e[-1] - e[-2])
                    s = unit(np.cross(d, m[-1]))
                    for k in np.linspace(-.42, .42, 5):
                        o = e[-1] + s * k * w[-1] + m[-1] * .005
                        t = np.array([o - s * .006, o + s * .006, o + d * .030 + s * k * .010])
                        self.add(sew.Part('fringe', t, [[0, 1, 2, -1], [2, 1, 0, -1]], np.tile(self.carried(o[None]), (3, 1)), np.array([[[0, 0], [.012, 0], [.006, -.03], [.006, -.03]]] * 2), '', 40))
        return self

    def bag(self, z=.735, side=1, w=.205, h=.165, d=.070, strap=.026, x=None):
        """A shoulder bag on the hip (side 1: the figure's left, which the camera sees), its strap over the other shoulder."""
        f = self.field()
        # on the hip, a little behind the hand that hangs there
        r_, c_ = self.tr.near((side * .21, .075, z), 'back')
        hip = np.asarray(self.tr.at(r_, c_, .004), float)
        n = unit(np.array([side * 1.0, .45, .06]))
        s = unit(np.cross([0, 0, 1.0], n))
        u = np.cross(n, s)
        W = self.carried((hip - [0, 0, .02])[None])[0]
        W = W * .6 + np.eye(len(flesh.BONES))[flesh.INDEX['pelvis']] * .4
        P, F, uv = box(w, h, d, .012)
        q = hip + s * P[:, :1] + u * P[:, 1:2] + n * (P[:, 2:] + .002)
        self.add(sew.outward(sew.Part('bag', q, F, np.tile(W, (len(q), 1)), uv, '', 40)))
        P, F, uv = box(w * 1.03, h * .60, .016, .006)
        q = hip + s * P[:, :1] + u * (P[:, 1:2] + h * .215) + n * (P[:, 2:] + d * .96)
        self.add(sew.outward(sew.Part('bag_flap', q, F, np.tile(W, (len(q), 1)), uv, '', 40)))
        P, F = sew.block(.030, .036, .008, .8)
        q = hip + s * P[:, :1] + u * (P[:, 1:2] - h * .08) + n * (P[:, 2:] + d * .96 + .014)
        self.add(sew.Part('buckle', q, F, np.tile(W, (len(q), 1)), sew.flat_uv(P, F), '', 35))
        a, b = hip + s * (-w * .46) * side + u * h * .40 + n * d * .5, hip + s * (w * .46) * side + u * h * .40 + n * d * .5
        fr, bk = (a, b) if a[1] < b[1] else (b, a)
        k = -side
        L = [fr, (side * .17, -.21, .86), (side * .07, -.24, 1.00), (k * .035, -.20, 1.12), (k * .100, -.075, 1.245), (k * .114, .020, 1.262), (k * .098, .125, 1.21), (k * .02, .215, 1.06), (side * .11, .215, .90), bk]
        q, n_ = sew.snug(sew.finer_line(np.array(L, float), 30), f, gap=.013, hold=(0, -1), rounds=70)
        w_ = self.carried(q)
        w_[0] = w_[-1] = W
        self.add(sew.ribbon('bag_strap', q, n_, strap, .005, w_))

    # ---------------------------------------------------------------- heads

    HEADS = {
        'plain': (dict(), 1.0), 'soft': (dict(brow=-3, bridge=-2, tip=-4, cheek=3, cheekbone=-2, jaw=-3, chin=-2, socket=0), 1.0),
        'round': (dict(cheek=7, cheekbone=2, jaw=5, chin=-2, tip=1, wing=3, brow=-2, bridge=-3), 1.06),
        'long': (dict(cheek=-4, cheekbone=2, jaw=-4, chin=7, bridge=4, tip=2, brow=1), .94),
        'square': (dict(jaw=9, chin=5, chinwide=7, brow=4, cheekbone=2, cheek=-1, tip=1, bridge=2, forehead=2), 1.03),
        'sharp': (dict(cheekbone=6, cheek=-5, jaw=-3, chin=5, tip=5, bridge=5, brow=2, socket=3), .95),
        'worn': (dict(socket=4, cheek=-4, cheekbone=4, tip=6, wing=4, brow=4, jaw=2, chin=3, lips=-2, underlip=2, temple=-3), 1.0),
        'button': (dict(tip=-2, bridge=-5, wing=1, cheek=5, jaw=-5, chin=-3, brow=-4, socket=-1), 1.0),
        'carved': (dict(bridge=8, glabella=4, tip=2, brow=5, socket=4, lips=2, philtrum=2, chin=6, jaw=3, cheek=-2, cheekbone=2), .98),
    }

    def head(self, kind='plain', width=1.0, build=None, chest=False, **more):
        s, w = self.HEADS[kind]
        P, F, W = heads.head(build or ('old' if self.build == 'old' else 'plain'), {k: s.get(k, 0) + more.get(k, 0) for k in {*s, *more}}, width=w * width)
        P = flesh.move(P, W, self.M)
        self.add(sew.Part('head', P, F, W, heads.lay_flat(P, F), angle=48))
        for n, mid, size in (('eyes_cut', heads.EYES, heads.EYES_SIZE), ('mouth_cut', heads.MOUTH, heads.MOUTH_SIZE)):
            q, f, w_, uv = heads.decal(P, F, W, mid, size)
            self.add(sew.Part(n, q, f, w_, np.concatenate([uv, uv[:, 2:]], 1), mat=n, angle=60))
        self.sk = H.Skull(P, F)
        if chest:
            P, F, W = heads.chest(self.build)
            self.add(sew.Part('chest', flesh.move(P, W, self.M), F, W, heads.one_piece(P, F), angle=60))

    def hair(self, cut_='short', seed=4, name='hair', thin=True, scale=1.0, **more):
        rows = [dict(r, **more) for r in (H.CUTS[cut_] if isinstance(cut_, str) else cut_)]
        for r in rows:
            k = 'thick' if 'thick' in r else 'out'
            r[k] = r.get(k, .020) * scale
        p = H.comb(name, self.sk, rows, seed=seed, thin=thin)
        if self.under and cut_ == 'long':
            H.lie_on(p, self.field())
        return self.add(p)

    def curls(self, kind='short', r=.040, n=70, seed=3, **kw):
        return self.add(H.curls('hair', self.sk, kind, r=r, n=n, seed=seed, **kw))

    def bun(self, at=(180, 36), r=.062, cut_='back', **kw):
        self.hair(cut_)
        return self.add(H.ball(self.sk, at, r, **kw))

    def beard(self, thick=.012, low=1.262, high=1.400, chin=.010, name='beard', only=False):
        """Lies on the jaw, thickest under the chin, with a way out for the mouth. only: just the moustache."""
        h = self.of('head')[0]
        q = np.where(h.F[:, 3:] >= 0, h.F[:, 3:], h.F[:, :1])
        c = h.P[np.hstack([h.F[:, :3], q])].mean(1)
        x = np.abs(c[:, 0])
        top = np.interp(x, [0, .045, .075, .105, .125], [1.318, 1.322, 1.362, high, high + .030])
        lip = (np.abs(c[:, 2] - 1.3725) < .012) & (x < .055) & (c[:, 1] < -.10)
        mine = ((c[:, 2] < top) | lip) & (c[:, 2] > low) & (c[:, 1] < .012) & (x < .128) & ~((np.hypot(x / .050, (c[:, 2] - 1.3475) / .020) < 1) & (c[:, 1] < -.09))
        F = h.F[lip if only else mine]
        ids = np.unique(F[F >= 0])
        n = C.point_normals(h.P, h.F)[ids]
        new = np.full(len(h.P), -1)
        new[ids] = np.arange(len(ids))
        F = np.where(F >= 0, new[np.maximum(F, 0)], -1)
        P = h.P[ids]
        a, b, f, i, j = _sides(F)
        key = np.minimum(a, b) * len(P) + np.maximum(a, b)
        u, k = np.unique(key, return_counts=True)
        rim = np.zeros(len(P), bool)
        for e in u[k == 1]:
            rim[[e // len(P), e % len(P)]] = True
        t = np.where(rim, .002, thick) + np.where(rim, 0, chin) * np.clip((1.325 - P[:, 2]) / .04, 0, 1) * (P[:, 1] < -.04)
        P = P + n * t[:, None] + np.where(rim, 0, 1)[:, None] * [0, 0, -1] * (.25 * t)[:, None]
        return self.add(sew.Part(name, P, F, h.W[ids], heads.one_piece(P, F), angle=70))

    def hat(self, kind, **kw):
        """Hats go on after hair, which they press flat."""
        ps = getattr(hats, kind)(self.sk, **kw)
        rise, high = hats.BAND[kind]
        if 'rise' in kw:
            rise = kw['rise']
        for p in self.of('hair'):
            hats.tuck(p, self.sk, rise, high)
        self.add(ps)
        return ps

    def bare(self, name, bones, choose):
        """Skin that shows, off the body itself: choose(points, how much each belongs to the bones)."""
        P, F, W = heads.part_of(self.build, bones, choose)
        self.add(sew.Part(name, flesh.move(P, W, self.M), F, W, heads.one_piece(P, F), angle=60))
        return self.parts[-1]

    def legs_bare(self, low=.085, high=.56):
        for s, m in (('l', 1), ('r', -1)):
            self.bare('leg', [f'calf_{s}', f'thigh_{s}', f'foot_{s}'], lambda co, k: (co[:, 2] > low) & (co[:, 2] < high) & (co[:, 0] * m > .004))

    def cable(self, side=1, to=(.128, -.150, .760), r=.0042):
        """From the headphones into a pocket."""
        f = self.field()
        a = np.array([side * .150, -.012, 1.368])
        L = np.array([a, a + [-side * .004, -.030, -.060], (side * .108, -.120, 1.215), (side * .072, -.150, 1.10), (side * .070, -.160, .97), (side * .105, -.158, .86), (side * to[0], to[1], to[2])], float)
        q, _ = sew.snug(sew.finer_line(L, 15), f, gap=.007, hold=(0, 1, 2), smooth=.2)
        W = self.carried(q)
        k = np.clip((q[:, 2] - 1.19) / .12, 0, 1)[:, None]
        W = W * (1 - k) + _low_weights(q) * k
        self.add(sew.tube('cable', q, r, W, sides=4))

    def lies(self, name, p, n, size, turn=0.0, curl=.10, thick=.002, bow=0.0):
        """A flat thing caught in the cloth or sticking out of it: a corner of newspaper. p: its middle, n: which way it faces."""
        n = unit(np.asarray(n, float))
        s = unit(np.cross([0, 0, 1.0], n) if abs(n[2]) < .95 else np.array([1.0, 0, 0]))
        u = np.cross(n, s)
        t = np.radians(turn)
        s, u = s * np.cos(t) + u * np.sin(t), u * np.cos(t) - s * np.sin(t)
        a, b = np.meshgrid(np.linspace(-.5, .5, 3), np.linspace(-.5, .5, 3))
        o = np.asarray(p, float) + a[..., None] * s * size[0] + b[..., None] * u * size[1] + ((a ** 2 + a * b) * curl * size[0] + bow * b * b * size[1])[..., None] * n
        G = np.stack([o, o - n * thick])
        ids = np.arange(18).reshape(2, 3, 3)
        F = np.vstack([sew.quads(ids[0]), sew.quads(ids[1])[:, ::-1]])
        P = G.reshape(-1, 3)
        q = P[F[0]]
        if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0:
            F = F[:, ::-1]
        uv = np.stack([np.tile(a.ravel(), 2) * size[0] + np.r_[np.zeros(9), np.full(9, size[0] * 1.3)], np.tile(b.ravel(), 2) * size[1]], 1)[F]
        self.add(sew.Part(name, P, F, self.carried(P), uv, '', 40))
        return self.parts[-1]

    def leaves(self, at, sizes, name='leaf', seed=2):
        """Young leaves that have found their way out: at, a point on the crown and up; sizes: (length, width, which way, lean)."""
        rng = np.random.default_rng(seed)
        for ln, wd, a, lean in sizes:
            a = np.radians(a)
            out = np.array([np.sin(a), -np.cos(a), 0])
            t = np.linspace(0, 1, 7)
            c = np.asarray(at, float) + out * .014 + np.outer(np.sin(t * np.pi / 2 * .9) * lean * ln, out) + np.outer(ln * (t - .22 * lean * t ** 2.2), [0, 0, 1])
            d = unit(np.gradient(c, axis=0))
            s = unit(np.cross(d, out))
            n = np.cross(s, d)
            w = wd / 2 * np.interp(t, [0, .22, .34, .60, .85, 1], [.10, .10, .62, 1.0, .66, .05])
            wave = rng.uniform(-.5, .5, (2, 7)) * .020
            G = np.stack([c - s * w[:, None] + n * (w * .35 + wave[0] * w / wd)[:, None], c, c + s * w[:, None] + n * (w * .35 + wave[1] * w / wd)[:, None]], 1)
            for f in (1, -1):
                P = (G + n[:, None] * .0012 * f).reshape(-1, 3)
                F = sew.quads(np.arange(21).reshape(7, 3))
                q = P[F[4]]
                if (np.cross(q[1] - q[0], q[2] - q[0]) @ n[2]) * f < 0:
                    F = F[:, ::-1]
                uv = np.stack([np.stack([-w, 0 * w, w], 1).ravel() + (0 if f > 0 else wd * 1.4), np.repeat(t * ln, 3)], 1)[F]
                self.add(sew.Part(name, P, F, hats.on_head(P), uv, '', 60, {'rib': [c]}))

    def claws(self, at, name='claw', size=1.0):
        """Small feet where there should be none: at, (x, y, which way they point)."""
        for x, y, a in at:
            a = np.radians(a)
            f, r = np.array([np.sin(a), -np.cos(a), 0]), np.array([np.cos(a), np.sin(a), 0])
            o = np.array([x, y, 0.0])
            W = np.zeros((1, len(flesh.BONES)))
            W[0, flesh.INDEX['foot_l' if x > 0 else 'foot_r']] = 1
            for b in (-34, 0, 34, 180):
                b = np.radians(b)
                d = f * np.cos(b) + r * np.sin(b)
                ln = (.050 if abs(b) < 3 else .026) * size
                q = np.array([o + [0, 0, .016 * size], o + d * ln * .55 + [0, 0, .013 * size], o + d * ln + [0, 0, .004]])
                self.add(sew.tube(name, q, np.array([.0075, .0058, .0028]) * size, np.repeat(W, 3, 0), sides=4))
            q = np.array([o + [0, 0, .012], o - f * .010 + [0, 0, .075], o - f * .004 + [0, 0, .17]])
            self.add(sew.tube(name, q, np.array([.0065, .0055, .010]) * size, np.repeat(W, 3, 0), sides=4))

    def hands(self, arm=0.0, build=None):
        for s in 'lr':
            P, F, W = heads.hand(build or self.build, s, arm=arm)
            self.add(sew.Part('hand', flesh.move(P, W, self.M), F, W, heads.hand_flat(P, F, s), angle=50))

    # ---------------------------------------------------------------- done

    def tris(self):
        return sum(p.tris() for p in self.parts)

    def save(self, who):
        path = ROOT / f'artifacts/people/{who}.npz'
        path.parent.mkdir(parents=True, exist_ok=True)
        sew.save(path, self.parts, self.M)
        n = {}
        for p in self.parts:
            n[p.name] = n.get(p.name, 0) + p.tris()
        print('cut', who, self.tris(), 'triangles:', n)
        return path


# ---------------------------------------------------------------- shapes used above

def panel(name, chart, R, K, Hh, sink=.002, mat='', angle=35, slope=.35):
    """A piece lying on the cloth, its outline given by rows and columns: R, K and heights Hh, all (n, m)."""
    R, K, Hh = (np.asarray(v, float) for v in (R, K, Hh))
    top = chart.at(R, K, Hh)
    n, m = R.shape
    ring = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]
    i, j = np.array(ring).T
    T = top[i, j]
    c = top.reshape(-1, 3).mean(0)
    foot = chart.at(R[i, j], K[i, j], -sink)
    away = T - np.roll(np.roll(T, 1, 0) * .5 + np.roll(T, -1, 0) * .5, 0, 0)
    foot = foot + unit(foot - c) * (Hh[i, j] * slope)[:, None]
    ids = np.arange(n * m).reshape(n, m)
    P = np.vstack([top.reshape(-1, 3), foot])
    a = ids[i, j]
    b = n * m + np.arange(len(ring))
    F = np.vstack([sew.quads(ids), np.stack([a, np.roll(a, -1), np.roll(b, -1), b], 1)[:, ::-1]])
    W = np.vstack([chart.weights(R.ravel(), K.ravel()), chart.weights(R[i, j], K[i, j])])
    U = np.hstack([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(top, axis=1), axis=2), 1)])
    U -= U[:, m // 2:m // 2 + 1] if m > 2 else U.mean(1, keepdims=True)
    V = -np.vstack([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(top, axis=0), axis=2), 0)]).mean(1, keepdims=True).repeat(m, 1)
    g = np.stack([U, V], -1).reshape(-1, 2)
    mid = g.mean(0)
    rim = g[a] + unit(g[a] - mid) * (Hh[i, j][:, None] + sink)
    uv = np.vstack([g, rim])[F]
    p = sew.Part(name, P, F, W, uv, mat, angle, {'edge': [T[np.r_[np.arange(len(T)), 0]]]})
    f = p.F[len(sew.quads(ids)) // 2]
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ chart.normal(R[n // 2, m // 2], K[n // 2, m // 2]) < 0:
        p.F, p.uv = sew.flip(p.F, p.uv)
    return p


def _low_weights(P):
    return hats._low(P)


def _sides(F):
    from dress import sides_of
    return sides_of(F)


def around(q, field, gap, up=0.0, rounds=30, smooth=.30):
    """A closed line drawn tight round whatever is there. up: how much of its height each point keeps."""
    q = q.copy()
    z = q[:, 2].copy()
    c = q.mean(0)
    for _ in range(rounds):
        m = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
        q += (m - q) * smooth
        d, g = field(q, True)
        g = unit(g * [1, 1, 1 - up] + 1e-9)
        q -= g * np.clip(d - gap, -.05, .010)[:, None]
        q[:, 2] = q[:, 2] * (1 - max(up, .5)) + z * max(up, .5)
    n = field(q, True)[1]
    return q, unit(n * [1, 1, .3] + 1e-9)


def roll(q, r, W, name='scarf', sides=7, flat=.78, seed=0):
    """A soft closed roll of cloth along a ring of points."""
    n = len(q)
    d = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0))
    s = unit((q - q.mean(0)) * [1, 1, 0])
    s = unit(s - d * (s * d).sum(1, keepdims=True))
    t = np.cross(d, s)
    a = np.arange(sides) * 2 * np.pi / sides
    r = np.broadcast_to(r, n)
    rng = np.random.default_rng(seed + 5)
    w = r[:, None] * (1 + .10 * rng.uniform(-1, 1, (n, sides)))
    V = q[:, None] + (np.cos(a)[None, :, None] * s[:, None] * flat + np.sin(a)[None, :, None] * t[:, None]) * w[..., None]
    ids = np.arange(n * sides).reshape(n, sides)
    I = np.vstack([ids, ids[:1]])
    I = np.hstack([I, I[:, :1]])
    P = V.reshape(-1, 3)
    G = np.vstack([V, V[:1]])
    G = np.concatenate([G, G[:, :1]], 1)
    U = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]
    X = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))]
    F = sew.quads(I)
    uv = sew.grid_uv(np.tile(X, (n + 1, 1)), np.tile(-U[:, None], (1, sides + 1)))
    p = sew.Part(name, P, F, np.repeat(W, sides, 0), uv, '', 70)
    f = p.F[0]
    if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]) @ (P[f].mean(0) - q[0]) < 0:
        p.F, p.uv = sew.flip(p.F, p.uv)
    p.lines = {'along': [q]}
    return p


def box(w, h, d, soft=.010):
    """A soft-edged block, back at 0: points, faces, pattern places."""
    X = []
    for z, k in ((0, 0), (d * .30, soft), (d * .80, soft * .8), (d, -soft)):
        a, b = w / 2 + k, h / 2 + k
        X += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
    P = np.array(X)
    F = [[12, 13, 14, 15], [3, 2, 1, 0]]
    for r in range(3):
        for i in range(4):
            j = (i + 1) % 4
            F.append([4 * r + i, 4 * r + j, 4 * r + 4 + j, 4 * r + 4 + i])
    F = np.array(F)
    uv = np.zeros((len(F), 4, 2))
    uv[0], uv[1] = P[F[0]][:, :2], P[F[1]][:, :2] * [-1, 1] + [w * 1.4, 0]
    x = 0.0
    for i in range(4):
        ln = w if i % 2 == 0 else h
        for r in range(3):
            f = 2 + r * 4 + i
            z0, z1 = [0, d * .3, d * .8, d + soft][r], [0, d * .3, d * .8, d + soft][r + 1]
            uv[f] = [[x, z0 - h * 1.6], [x + ln, z0 - h * 1.6], [x + ln, z1 - h * 1.6], [x, z1 - h * 1.6]]
        x += ln
    return P, F, uv
