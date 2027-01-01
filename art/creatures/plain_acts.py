"""The usual things everybody in the shop has to be able to do, for a body that only needs to do them its
own way: walk, wait, talk, sit, mop, take something, be pleased, be let down, be startled.

    ACTIONS = plain_acts.Way(RIG, step=.58, time=1.0, seat=.60, more=more).all()

more(a, what, k) is called before the action is finished, for whatever else this body has: a flame, a
key, four more arms. k is how far into the thing it is, 0..1, for what happens once. ticks: it moves in
so many jerks a second, as clockwork does. legs=False: it goes along on its foot, like a candlestick."""
import math

import numpy as np

import gait as G
from flesh import V, soft
from motion import Act, lean, mul, nod, twist

US = 60                                 # how far round to its left you are


class Way:
    def __init__(self, rig, step=.58, time=1.0, down=.56, high=.06, seat=.60, feet=.30, legs=True, ticks=0, sway=1.0, us=US, more=None, low=(.20, -.20, .86), take=(.07, -.46, .98), bow=1.0, pole=None):
        self.__dict__.update(rig=rig, step=step, time=time, down=down, high=high, seat=seat, feet=feet, legs=legs, ticks=ticks, sway=sway, us=us, more=more, low=low, take=take, bow=bow, pole=pole)
        self.kept = {}
        self.hip = rig.head[rig.i['hips']]
        self.rest = {s: rig.head[rig.i[f'arm_{s}_3']] for s in 'lr'}

    # ---- hands by where they should be
    def hands(self, a, l=None, r=None, k=1.0, palm=(0, 0), air=0.0, late=.3):
        """l, r: a place (out, y, z) each hand goes to, k of the way. air: how far they drift by themselves."""
        d = []
        for s, to, q in (('l', l, 0), ('r', r, late)):
            o = self.rest[s]
            by = np.zeros((a.frames, 3)) if to is None else np.stack([np.broadcast_to(np.asarray(c, float), a.frames) for c in to], -1) - np.array([abs(o[0]), o[1], o[2]])
            by = by * np.broadcast_to(np.asarray(k, float), a.frames)[:, None]
            n = lambda c, p: air * np.sin(math.tau * (c * (1 if a.loop else .5) * a.t / a.T + p + q))
            d.append((by[:, 0] + .4 * n(1, 0), -by[:, 1] + n(2, .1), by[:, 2] + .6 * n(2, .35)))
        return G.hands(a, *d, palm, self.pole)

    def done(self, a, what, k=0.0, once=False):
        if self.more:
            self.more(a, what, np.broadcast_to(np.asarray(k, float), a.frames))
        if self.ticks:
            self.tick(a, what)
        if once:
            return G.ends(a, self.ref())
        return a.tidy()

    def tick(self, a, what):
        """Nothing in between: it is in one place, and then, in two frames, in the next."""
        n = max(1, round(a.T * self.ticks))
        u = a.t / a.T * n
        i = np.floor(u)
        t = (i + soft((u - i) * 30 * a.T / n / 2.4)) / n * a.T * 30
        f = np.minimum(np.round(t).astype(int), a.frames - 1) if not a.loop else np.round(t).astype(int) % a.frames
        keep = ('hips',) if what == 'walk' else ()
        for b in a.pose:
            if b.startswith('leg_') or b in keep or b in getattr(self, 'smooth', ()):
                continue
            a.pose[b] = a.pose[b][f]

    def ref(self):
        if 'idle' not in self.kept:
            self.kept['idle'] = self.idle()
        return self.kept['idle']

    def stand(self, a, *l, **k):
        return G.stand(a, *l, **k) if self.legs else a

    # ---- over and over
    def idle(self):
        a = Act(self.rig, 9, loop=True)
        b, s = a.wave(2), self.sway
        G.body(a, .5 * b * s, .8 * a.wave(2, .08) * s, .5 * b * s, .8 * a.wave(2, .16) * s, .9 * a.wave(1) * s, 2 * a.wave(1, .3) * s, self.us * .25 + 6 * a.wave(1, .2), 1.5 * a.wave(1, .5) * s, (.006 * a.wave(1) * s, 0, .003 * b * s))
        self.hands(a, air=.008 * s)
        self.stand(a)
        return self.done(a, 'idle')

    def walk(self):
        a = Act(self.rig, self.time, loop=True)
        w, c2 = a.wave(1, -.02), np.cos(math.tau * 2 * (a.t / a.T - .10))
        s = self.sway
        if self.legs:
            G.body(a, 3, 1.5 + .8 * c2, 0, -2 + 1.0 * c2, -2.5 * w * s, 5 * np.cos(math.tau * a.t / a.T) * s, 0, 1.5 * w, (.014 * w * s, 0, -.012 + .012 * c2))
            self.hands(a)
            for k, o in (('l', 1), ('r', -1)):
                swing = o * np.cos(math.tau * (a.t / a.T - .02))
                a.turn(f'arm_{k}_1', nod(13 * swing * s))
            G.walk(a, self.step, self.down, (self.high, self.high))
        else:
            # Over one edge, over the other, and a little forward each time
            u = 2 * a.t / a.T
            e = np.abs(np.sin(math.pi * u))
            r = .17
            tip = 7.5 * np.sin(math.pi * u) * np.where(np.floor(u) % 2 == 0, 1, 1)
            G.body(a, 2 + 1.5 * e, 1.5 * e, 0, -1 - 2 * e, 0, 0, 0, 0, (0, 0, 0))
            a.turn('hips', mul(lean(tip), twist(9 * np.cos(math.pi * u))))
            a.move('hips', G.full(a, 0, 0, self.hip[2] * 0 + r * np.abs(np.sin(np.radians(tip))) + .012 * e))
            self.hands(a, air=.015)
            a.notes.update(stride=2 * self.step)
            a.mark('step_l', [0]).mark('step_r', [round(a.T / 2, 4)])
        return self.done(a, 'walk')

    def wait(self):
        a = Act(self.rig, 11, loop=True)
        b, s = a.wave(3), self.sway
        see = a.keys((0, .2), (2.2, .2), (3.0, 1), (5.6, 1), (6.5, -.5), (8.6, -.5), (9.6, .2), (11, .2))
        G.body(a, .6 * b * s, 1 * a.wave(3, .1) * s, 1, 2 + a.wave(3, .2) * s, 1.4 * a.wave(1) * s, 6 * see, self.us * see, 3 * a.wave(1, .5), (.014 * a.wave(1) * s, 0, .003 * b * s))
        self.hands(a, air=.014 * s)
        self.stand(a)
        return self.done(a, 'wait')

    def talk(self):
        a = Act(self.rig, 4.2, loop=True)
        p = a.keys((0, 0), (.4, 1), (1.0, .8), (1.5, .1), (2.1, 0), (4.2, 0))
        q = a.keys((0, 0), (2.0, 0), (2.5, 1), (3.1, .7), (3.8, 0), (4.2, 0))
        n = np.sin(math.tau * 3 * a.t / a.T)
        G.body(a, 1, 1 + 1.6 * (p + q), 1, 2 + 3.2 * n * self.bow, 1.5 * (p - q), 7 * (p - q) + 4, self.us * .7, 3 * (q - p), (0, 0, .003 * n))
        self.hands(a, (.25 + .05 * q, -.34, 1.10 + .03 * n), (.25, -.36, 1.13 + .03 * n), 0)
        o = {s: self.rest[s] for s in 'lr'}
        for s, k in (('l', p), ('r', q)):
            to = V(.24, -.36, 1.12)
            by = (to - V(abs(o[s][0]), o[s][1], o[s][2]))
            self.kept[s] = (by[0] * k, -by[1] * k, by[2] * k + .03 * n * k)
        G.hands(a, self.kept.pop('l'), self.kept.pop('r'), (-18 * p, -18 * q), self.pole)
        self.stand(a)
        return self.done(a, 'talk')

    def sit(self):
        a = Act(self.rig, 9, loop=True)
        b = a.wave(2)
        if not self.legs:
            return self.done(self.idle_like(9), 'sit')
        z = self.seat - self.hip[2]
        G.body(a, -3 + .5 * b, 3 + .8 * b, 2, 3 + a.wave(2, .15), .8 * a.wave(1), 2 * a.wave(1, .3), self.us * .25 + 9 * a.wave(1, .2), 2 * a.wave(1, .5), (0, -.02, z + .003 * b))
        down = -z
        self.hands(a, (.13, -.27, self.seat + .11 + down), (.13, -.27, self.seat + .11 + down), 1, (-8, -8))
        self.stand(a, (0, self.feet, 0), (0, self.feet, 0), pole=(.05, -1, .5))
        a.notes.update(down=dict(l=[0, 0], r=[0, 0]))
        return self.done(a, 'sit')

    def idle_like(self, T):
        a = Act(self.rig, T, loop=True)
        b = a.wave(2)
        G.body(a, .5 * b, .8 * b, 1, 2, .9 * a.wave(1), 2 * a.wave(1, .3), self.us * .2, 1.5 * a.wave(1, .5))
        return self.hands(a, air=.01)

    def mop(self):
        a = Act(self.rig, 2, loop=True)
        x, late, d = a.wave(1), a.wave(1, .10), a.wave(2)
        G.body(a, 8 + 1.2 * d, 6 - 1.2 * d, 2, -2, -4 * late, 15 * x, 5 + 8 * late, 2 * late, (.04 * x, -.05, -.05 - .01 * d if self.legs else 0))
        self.hands(a, (.03 + .09 * x, -.36, .86 - .02 * d), (.03 - .09 * x, -.40, 1.10 - .02 * d), 1, (18, 8))
        self.stand(a, (.04, .09, 0), (.04, -.09, 0))
        return self.done(a, 'mop')

    # ---- once
    def once(self, T):
        return Act(self.rig, T)

    def accept(self):
        a = self.once(1.9)
        go = a.keys((0, 0), (.12, -.08), (.48, 1), (.68, 1), (1.25, .2), (1.7, 0))
        near = a.keys((0, 0), (.62, 0), (1.05, 1), (1.4, .85), (1.85, 0))
        k = np.clip(go + near, 0, 1)
        g = np.clip(go / np.maximum(go + near, 1e-6), 0, 1)
        G.body(a, 5 * go, 6 * go, 1, 2 + 5 * go + 6 * near, 0, 0, self.us * .25 * (1 - .8 * k), 2 * near, (0, .02 * go, -.008 * go if self.legs else 0))
        to = lambda s: (self.take[0] + .01, self.take[1] * g + -.30 * (1 - g), self.take[2] * g + 1.04 * (1 - g))
        self.hands(a, to('l'), to('r'), np.maximum(k, np.minimum(go, 0)), (-24 * k, -24 * k))
        self.stand(a)
        return self.done(a, 'accept', go, True).mark('touch', .5)

    def happy(self):
        a = self.once(2.2)
        up = a.keys((0, 0), (.3, 1), (1.3, .9), (2.0, 0))
        j = np.abs(np.sin(math.tau * 1.25 * a.t)) * up
        s = np.sin(math.tau * 1.25 * a.t) * up
        G.body(a, -1 * up, -5 * up, 0, -7 * up, 5 * s, 0, self.us * .6 * up, 6 * s, (.02 * s, 0, .030 * j if self.legs else 0))
        self.hands(a, (.34, -.24, 1.24 + .05 * j), (.34, -.24, 1.24 + .05 * j), up, (-30 * up, -30 * up))
        self.stand(a)
        return self.done(a, 'happy', up, True)

    def upset(self):
        a = self.once(3.2)
        low = a.keys((0, 0), (.7, 1), (2.3, 1), (3.0, 0))
        sh = np.sin(math.tau * 1.6 * a.t) * np.clip(np.minimum((a.t - .8) / .2, (2.1 - a.t) / .3), 0, 1)
        G.body(a, 4 * low, 11 * low, 6 * low, 15 * low, 0, 0, 9 * sh, 2 * low, (0, 0, -.022 * low if self.legs else 0))
        self.hands(a, (abs(self.rest['l'][0]) * .92, self.rest['l'][1] - .05, self.rest['l'][2] - .01), (abs(self.rest['r'][0]) * .92, self.rest['r'][1] - .05, self.rest['r'][2] - .01), low, (16 * low, 16 * low))
        self.stand(a)
        return self.done(a, 'upset', low, True)

    def startle(self):
        a = self.once(1.6)
        j = a.keys((0, 0), (.09, 1), (.35, .7), (.9, .2), (1.45, 0))
        r = np.exp(-a.t * 5) * np.sin(a.t * 30) * soft(a.t / .08)
        G.body(a, -5 * j, -7 * j, -2 * j, -6 * j, 2 * r, 0, self.us * .6 * j, 3 * r, (0, -.05 * j, .02 * j if self.legs else 0))
        self.hands(a, (.25, -.30, 1.26), (.25, -.30, 1.26), j, (-38 * j, -38 * j))
        self.stand(a)
        return self.done(a, 'startle', j, True)

    def own(self):
        a = self.once(5)
        k = a.keys((0, 0), (.8, 1), (3.9, 1), (4.7, 0))
        G.body(a, 1 * k, 3 * k, 2 * k, 12 * k, 0, 6 * k, 16 * k + 5 * np.sin(math.tau * .5 * a.t) * k, 4 * k)
        self.hands(a, (.13, -.30, 1.10), (.05, -.33, 1.13 + .0), k, (-30 * k, -30 * k))
        self.stand(a)
        return self.done(a, 'own', k, True)

    def all(self, **others):
        return dict(idle=self.idle, walk=self.walk, wait=self.wait, talk=self.talk, sit=self.sit, mop=self.mop, accept=self.accept, happy=self.happy, upset=self.upset, startle=self.startle, own=self.own) | others
