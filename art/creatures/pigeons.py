"""Pigeons. Seven, always seven: two, two, two and one, standing on one another's backs and being somebody.
Every head has to have air round it, or nobody can count them: so no two look the same way, and the one
that faces backwards has not noticed. The fifth is white and looks at you. The third has the purse.

One bird is made once and put in seven places with seven coats and seven sets of bones. Its open wings
are folded away to nothing inside it until something bangs."""
import math
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / 'lib')]
from flesh import Flesh, V, along, ball, blend, clothe, dome, hose, limb, mix, nets, soft, unit  # noqa: E402
from frost import Two  # noqa: E402

SKIN, LEAF = 0, 1
MATERIALS = ('emit', 'cut_two_emit')
SLOTS = (('', False), ('', True))
STAND = {'still': {}}
LOOKS = (1, 2, 3)

# ---------------------------------------------------------------- seven places: x, y, z of the feet, turned to its left, size
PLACE = [(.135, .075, 0, 52, 1.06), (-.115, -.090, 0, -14, 1.06), (.120, -.085, .335, 2, 1.04), (-.105, .120, .335, 158, 1.04),
         (.095, .035, .670, 84, 1.04), (-.100, -.055, .670, -38, 1.04), (.0, .010, 1.010, 22, 1.27)]
LEVEL = ('hips', 'hips', 'chest', 'chest', 'neck', 'neck', 'head')
COLOURS = {1: ('#8b9ab5', '#7a89a6', '#97a4ba', '#6d7b98', '#eef0f2', '#7a89a6', '#97a4ba'),
           2: ('#97a4ba', '#b87a5c', '#7a89a6', '#97a4ba', '#6d7b98', '#8b9ab5', '#eef0f2'),
           3: ('#6d7b98', '#97a4ba', '#eef0f2', '#8b9ab5', '#a06a50', '#7a89a6', '#5c6680')}
KINDS = {1: ('bars', 'dark', 'check', 'bars', 'white', 'check', 'bars'),
         2: ('check', 'bars', 'bars', 'dark', 'check', 'bars', 'white'),
         3: ('bars', 'check', 'white', 'bars', 'bars', 'check', 'dark')}
MID = V(0, .02, .205)                                                             # where a bird's own bone is


def frame(i):
    x, y, z, deg, s = PLACE[i]
    a = math.radians(deg)
    return V(x, y, z), np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]), s


def out(i, p):
    at, R, s = frame(i)
    return np.asarray(p, float) * s @ R.T + at


def into(i, p):
    at, R, s = frame(i)
    return (np.asarray(p, float) - at) @ R / s


# ---------------------------------------------------------------- one bird
NECK = [(0, -.095, .275, .078), (0, -.150, .335, .057), (0, -.183, .392, .045), (0, -.200, .430, .046)]
_a = math.radians(27)
_T = np.array([[1, 0, 0], [0, math.cos(_a), math.sin(_a)], [0, -math.sin(_a), math.cos(_a)]])


def solid(p):
    d = ball((p - MID) @ _T.T, (0, 0, 0), (.108, .190, .102))
    d = blend(d, ball(p, (0, -.095, .225), (.096, .098, .108)), .05)
    d = blend(d, limb(p, [(0, .10, .165, .072), (0, .17, .135, .052), (0, .235, .108, .028)], 8)[0], .04)
    d = blend(d, limb(p, NECK, 12)[0], .035)
    d = blend(d, ball(p, (0, -.212, .437), (.043, .055, .045)), .018)
    for k in (-1, 1):
        d = blend(d, limb(p, [(.052 * k, .0, .150, .045), (.056 * k, .002, .080, .021)], 6)[0], .02)
    return d


def bird_weight(i):
    names = f'bird_{i}', f'neck_{i}', f'head_{i}'

    def w(ps):
        q = into(i, ps)
        t = limb(q, NECK, 12)[1]
        o = []
        for p, u in zip(q, t):
            if p[1] > -.06 or p[2] < .27:
                k = 0.0
            else:
                k = float(soft((u - .05) / .45))
            h = float(soft((u - .62) / .30)) if k else 0
            o.append({n: x for n, x in zip(names, (1 - k, k * (1 - h), k * h)) if x > 0})
        return o
    return w


def chart_of(i):
    def chart(p, who=None):
        q = into(i, p)
        if who is None:
            up = limb(q, NECK, 12)[1]
            who = np.where((q[:, 2] > .30) & (q[:, 1] < -.05) & (up > .25), 1, 0)
        a = np.where(who == 1, np.arctan2(q[:, 0], -(q[:, 1] + .165)), np.arctan2(q[:, 0], q[:, 2] - .20))
        r = np.where(who == 1, .055, .105)
        return who, a * r, np.where(who == 1, -q[:, 2], q[:, 1]), math.tau * r
    return chart


def bird(fl, i, mesh):
    v, n, f = mesh
    at, R, s = frame(i)
    b = {f'bird_{i}': 1}
    g = fl.rng
    P = lambda *p: out(i, V(*p))
    D = lambda *d: V(*d) @ R.T
    clothe(fl, out(i, v), n @ R.T, f, chart_of(i), bird_weight(i), 'down', mat=SKIN, bird=i)
    h = {f'head_{i}': 1}
    # beak, the white bit over it, eyes
    hose(fl, [P(0, -.250, .436), P(0, -.285, .430), P(0, -.318, .412)], np.array([.021, .016, 0]) * s, h, 'beak', 6, mat=SKIN, bird=i)
    dome(fl, P(0, -.262, .448), D(0, -.5, 1), .016 * s, h, 'cere', 2, 7, .8, mat=SKIN, bird=i)
    for k in (-1, 1):
        dome(fl, P(.034 * k, -.224, .447), D(k, -.28, .10), .0195 * s, h, 'eye', 2, 9, .55, cover=88, mat=SKIN, bird=i)
    # legs: a stalk and four toes
    for q, k in (('l', 1), ('r', -1)):
        w = {f'stand_{i}_{q}': 1}
        a = P(.056 * k, .012, .020)
        hose(fl, [P(.055 * k, .0, .105), a], .0135 * s, w, 'leg', 5, up=(1, .1, 0), tip=False, bird=i)
        for deg, L in ((-34, .072), (2, .084), (38, .070), (182, .046)):
            t = math.radians(deg * k)
            d = V(math.sin(t), -math.cos(t), 0)
            hose(fl, [a + V(0, 0, .002), a + (d @ R.T) * L * .55 * s + V(0, 0, -.004), a + (d @ R.T) * L * s + V(0, 0, -.012)], np.array([.0125, .0115, .004]) * s, w, 'leg', 4, mat=SKIN, bird=i)
    # tail: one stiff fan, seen from both sides
    T, X = np.linspace(0, 1, 4), np.linspace(-1, 1, 5)
    v = [P(x * (.050 + .036 * t), .165 + .245 * t, .142 - .078 * t - .018 * x * x + .020 * t * t) for t in T for x in X]
    flat(fl, v, 4, 5, (.17 * s, .25 * s), {f'tail_{i}': 1}, 'tail', D(0, .25, 1), i)
    # wings folded: laid over the back, the points crossed
    U, W = np.linspace(0, 1, 7), np.linspace(-1, 1, 5)
    for k in (1, -1):
        L = along([(.074, -.120, .292, .050), (.100, -.030, .262, .088), (.094, .100, .212, .084), (.058, .230, .160, .052), (.020 - .012 * k, .365, .112, .010)], U)
        v = []
        for u, (x, y, z, w) in zip(U, L):
            for a in W:
                ac = unit(V(-.42 + .75 * (a < 0) * -1 * -.0, .10, 1.0))
                v.append(P((x + ac[0] * a * w * (1 if a > 0 else -.12) + .020 * (1 - a * a) * (1 - u * .7)) * k, y + ac[1] * a * w, z + ac[2] * a * w * .92))
        flat(fl, v, 7, 5, (.19 * s, .52 * s), {f'fold_{i}': 1}, 'fold', D(k, 0, .5), i, hand=k)
    # wings open: an arm and a hand, small enough to be nowhere until they are wanted
    for q, k in (('l', 1), ('r', -1)):
        for part, x0, x1, c0, c1 in ((1, .050, .235, .215, .225), (2, .235, .500, .225, .165)):
            v = []
            for t in np.linspace(0, 1, 4):
                x = x0 + (x1 - x0) * t
                lead = -.135 - .030 * math.sin(math.pi * t) if part == 1 else -.135 + .10 * t * t
                for a in np.linspace(0, 1, 4):
                    v.append(P(x * k, lead + (c0 + (c1 - c0) * t) * a, .285 + .022 * math.sin(math.pi * min(1, a * 1.2)) - .012 * a))
            flat(fl, v, 4, 4, (.22 * s, (x1 - x0) * s), {f'wing_{i}_{q}{part}': 1}, 'open', D(0, 0, 1), i, part=part, hand=k)


def flat(fl, v, rows, cols, size, w, kind, up, i, **info):
    """A stiff sheet of feathers: rows along, cols across."""
    v = np.array(v).reshape(rows, cols, 3)
    n = unit(np.cross(np.gradient(v, axis=1), np.gradient(v, axis=0)))
    n *= np.sign((n @ np.asarray(up, float)).sum() + 1e-9)
    if kind in ('fold', 'tail'):
        n = unit(n * .45 + V(0, .25, 1) * .55)                                    # looking up, or the shop front greys the bars
    st = [(2 * b / (cols - 1) - 1, a / (rows - 1)) for a in range(rows) for b in range(cols)]
    px = [(s * size[0] / 2 * fl.k, t * size[1] * fl.k) for s, t in st]
    F = [(a * cols + b, a * cols + b + 1, (a + 1) * cols + b + 1, (a + 1) * cols + b) for a in range(rows - 1) for b in range(cols - 1)]
    fl.add(v.reshape(-1, 3), F, px, w, kind, st, n.reshape(-1, 3), LEAF, bird=i, wide=size[0], long=size[1], **info)


def purse(fl):
    """One purse between seven."""
    s = frame(2)[2]
    P = lambda *p: out(2, V(*p))
    R = frame(2)[1]
    fl.part('purse')
    w = {'purse': 1}
    c = P(0, -.318, .318)
    for k in (-1, 1):
        dome(fl, c, V(0, k, 0) @ R.T, .062 * s, w, 'purse', 4, 12, .52, cover=90, mat=SKIN)
    a = np.radians(np.linspace(8, 172, 8))
    hose(fl, [P(math.cos(q) * .052, -.318, .330 + math.sin(q) * .036) for q in a], .0105, w, 'gold', 5, up=(0, 1, 0), mat=SKIN)
    for k in (-1, 1):
        dome(fl, P(.010 * k, -.318, .376), (.2 * k, 0, 1), .0145, w, 'gold', 3, 6, 1, cover=150, mat=SKIN)
    hose(fl, [P(0, -.300, .418), P(0, -.316, .395), P(0, -.318, .372)], .0085, w, 'gold', 4, mat=SKIN)


def build(seed=5):
    fl = Flesh(128, seed)
    mesh = nets(solid, (-.16, -.30, .05), (.16, .30, .51), .034)
    for i in range(7):
        bird(fl, i, mesh)
    purse(fl)
    return fl


# ---------------------------------------------------------------- bones

def bones():
    b = {'hips': (None, (0, 0, .02), (0, 0, .34)), 'chest': ('hips', (0, 0, .335), (0, 0, .67)), 'neck': ('chest', (0, 0, .67), (0, 0, 1.00)), 'head': ('neck', (0, 0, 1.01), (0, 0, 1.6)), 'hold': (None, (0, -.44, .85), (0, -.44, .95))}
    for i in range(7):
        P = lambda *p, i=i: out(i, V(*p))
        me = f'bird_{i}'
        b |= {me: (LEVEL[i], P(*MID), P(0, -.13, MID[2])), f'neck_{i}': (me, P(0, -.095, .275), P(0, -.183, .392)), f'head_{i}': (f'neck_{i}', P(0, -.190, .412), P(0, -.30, .430)),
              f'tail_{i}': (me, P(0, .165, .140), P(0, .40, .070)), f'fold_{i}': (me, P(0, -.02, .24), P(0, .20, .18))}
        for q, k in (('l', 1), ('r', -1)):
            b |= {f'stand_{i}_{q}': (me, P(.055 * k, .0, .105), P(.056 * k, .012, .012)), f'wing_{i}_{q}1': (me, P(.050 * k, -.03, .285), P(.235 * k, -.03, .285)), f'wing_{i}_{q}2': (me, P(.235 * k, -.03, .285), P(.50 * k, -.03, .285))}
    b['purse'] = ('head_2', out(2, V(0, -.305, .412)), out(2, V(0, -.318, .300)))
    return b


RIG = Two(bones())

# ---------------------------------------------------------------- paint
GREEN = ('#0a3a34', '#137058', '#22a878', '#6ae0a0', '#c4ffd8')
VIOLET = ('#2c1a4c', '#523088', '#7c4ec0', '#b088f0', '#e8d0ff')
BAR = ('#10131c', '#1c2232', '#2b3244', '#4a546c')
PINK = ('#7a1c34', '#c43a58', '#ff5d74', '#ff98a4', '#ffd0d0')


def ramp(h, white=False):
    c = np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], float) / 255
    dark = np.array([.10, .12, .22]) if not white else np.array([.30, .36, .50])
    t = lambda a, b, k: a * (1 - k) + b * k
    q = [t(c, dark, .80), t(c, dark, .52), t(c, dark, .25), c, t(c, np.ones(3), .30), t(c, np.ones(3), .62)]
    return ['#%02x%02x%02x' % tuple((np.clip(x, 0, 1) * 255 + .5).astype(int)) for x in q]


def paint(fl, rays=36, look=1):
    from coat import Coat, dice, noise
    COLOUR, KIND = COLOURS[look], KINDS[look]                               # seven, in another order
    c = Coat(fl, rays)
    s, t = c.s, c.t
    X, Y = c.place()
    for i in range(7):
        me = np.array([p.get('bird', -1) == i for p in fl.patches] + [False])[c.pid]
        q = np.zeros_like(c.p)
        q[me] = into(i, c.p[me])
        x, y, z = q[..., 0], q[..., 1], q[..., 2]
        white = KIND[i] == 'white'
        G = ramp(COLOUR[i], white)
        glow = .46 if white else .40
        n = noise(q * (1, .6, 1), .030, i)
        big = noise(q, .10, 20 + i)
        # ---- down: pale underneath, darker on the head, scalloped where feathers overlap
        d = me & c.of('down')
        neck = d & c.of('down', piece=1)
        v = 2.7 + (c.open - .55) * 2.4 + (n - .5) * 1.6 + .5 * (big - .5)
        c.lay(G, v, d, .5)
        rump = d & ~neck & (y > .10) & (z > .13 - .2 * (y - .1))
        c.lay(('#8e9ab0', '#c8d0de', '#f2f4f6'), 1.4 + (n - .5), rump, .5)
        if not white:
            ch = d & (y < -.09) & (z < .34)
            c.lay(('#2a2840', '#4c4a70', '#716c98', '#9490b8', '#c0bcd8'), v - .6, ch, .6)               # a wine-coloured breast
            sh = d & (z > .285) & (z < .405) & (y < -.05)
            f = np.sin(z * 95 + 3 * np.abs(np.arctan2(x, -(y + .15))) + 3 * n)
            c.lay(GREEN, 1.4 + 1.6 * n + 1.2 * (c.open - .5), sh & (f > -.25), .7)
            c.lay(VIOLET, 1.5 + 1.6 * n + 1.2 * (c.open - .5), sh & (f <= -.25), .7)
            hd = d & (z >= .40)
            c.lay(ramp('#5e6c88'), 2.7 + (c.open - .5) * 1.6 + (n - .5), hd, .4)
            c.shine(.60, sh)
        elif white:
            fl_ = d & (noise(q, .035, 77) > .86)
            c.lay(ramp('#97a4ba'), 3, fl_, .5)
        c.shine(glow, d & ~(me & (z > .285) & (z < .405) & (y < -.05) & (not white)))
        # ---- folded wings: rows of feathers, then two bars, or a chessboard
        w = me & c.of('fold')
        u, r = t, s                                                                # along to the point, across: up is +
        rows = np.floor(u * 13 + .5 * ((np.floor((r + 1) * 3.5) % 2)))
        edge = (u * 13 + .5 * ((np.floor((r + 1) * 3.5) % 2))) % 1
        c.lay(G, 3.3 - .9 * (edge > .78) + .5 * (edge < .2) + (dice(rows * 7 + np.floor((r + 1) * 3.5) + i * 99, 3) - .5) * .9 - 1.0 * (c.open < .3), w, .4)
        slant = u + .10 * r
        if KIND[i] in ('bars', 'dark'):
            c.lay(BAR if not white else G, 1.6, w & ((np.abs(slant - .43) < .030) | (np.abs(slant - .60) < .034)) & (r < .75), .4)
        if KIND[i] == 'check':
            c.lay(BAR, 1.7, w & (((np.floor(u * 15) + np.floor((r + 1) * 4)) % 2) == 0) & (u > .12) & (u < .66) & (r < .8), .4)
        prim = w & (u > .70)
        c.lay(BAR if not white else ramp('#c9cfd8'), 1.4 + 1.6 * (np.abs(((r + 1) * 3) % 1 - .5) > .38), prim, .3)
        c.shine(glow, w)
        # ---- tail
        k = me & c.of('tail')
        c.lay(G, 2.6 - .8 * (np.abs(((s + 1) * 3.5) % 1 - .5) > .40) + .4 * t, k, .4)
        c.lay(BAR if not white else ramp('#c9cfd8'), 1.6, k & (t > .74) & (t < .93), .4)
        c.clear(np.where(t < .97 - .06 * (np.abs(((s + 1) * 3.5) % 1 - .5) > .40) - .05 * s * s, 1, 0), k)
        c.shine(glow, k)
        # ---- open wings: pale under, dark round the edge, fingers at the end
        o = me & c.of('open')
        a = (s + 1) / 2                                                            # 0 the front edge
        O = ramp('#9aa8c0' if not white else '#f4f6fa', white)
        c.lay(O, 3.5 - .9 * (np.abs((t * 5) % 1 - .5) > .42) * (a > .35) - .8 * (a < .10), o, .4)
        hand = c.note('part') == 2
        if not white:
            c.lay(BAR, 1.6, o & (a > .80) & ~hand, .4)
            c.lay(BAR, 1.8, o & hand & (t + .30 * a > .86), .4)
            c.lay(BAR, 1.6, o & ~hand & (np.abs(a - .52) < .05), .4)
        cut = np.where(hand, a < 1 - .32 * (np.abs((t * 5) % 1 - .5) > .30) * (t > .1) - .5 * np.clip(t - .75, 0, 1), a < .97 - .07 * (np.abs((t * 5) % 1 - .5) > .36))
        c.clear(np.where(cut, 1, 0), o)
        c.shine(glow + .04, o)
        # ---- beak, eyes, feet
        b = me & c.of('beak')
        c.lay(('#121218', '#2a2a30', '#54545e', '#8a8a92'), 1.0 + 1.6 * c.open, b, .4).shine(.35, b)
        b = me & c.of('cere')
        c.lay(('#a8a8b0', '#f4f4f0'), 1.2, b, .3).shine(.5, b)
        e = me & c.of('eye')
        r = np.hypot(s, t)
        if i == 3:                                                                 # asleep
            c.lay(ramp('#8f9bb0'), 3.2, e, .3).flat('#1c2232', e & (np.abs(t + .1) < .20)).shine(.4, e)
        else:
            c.flat('#ff8a1e', e).flat('#ffc05a', e & (t > .45)).flat('#140a05', e & (r < .46)).shine(.80, e)
            c.flat('#ffffff', e & (np.hypot(s - .2, t - .25) < .2)).shine(.9, e & (np.hypot(s - .2, t - .25) < .2))
        l = me & c.of('leg')
        c.lay(PINK, 1.3 + 1.6 * c.open - .8 * ((t * 7) % 1 > .75), l, .4).shine(.60, l)
    q = c.of('purse')
    r = np.hypot(s, t)
    c.lay(('#2c0810', '#5e1420', '#9c2434', '#d04850', '#f08078'), 1.8 + 1.6 * (c.open - .4) + .9 * t - 1.2 * (np.abs((np.arctan2(t, s) * 2.6) % 1 - .5) > .42) * (t > 0), q, .5).shine(.50, q)
    q = c.of('gold')
    c.lay(('#6a4408', '#b8841a', '#f0c048', '#fff0a8'), 1.2 + 1.8 * c.open, q, .4).shine(.62, q)
    return c


import pigeons_acts as acts  # noqa: E402

acts.RIG = RIG
ACTIONS = acts.ACTIONS

if __name__ == '__main__':
    import show
    show.main('pigeons', *sys.argv[1:])
