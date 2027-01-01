"""The same creatures, as somebody would make them at a kitchen table: for the night of the convention.

    python art/people/costume.py moth reservoir        (that calls this one; it puts trousers and trainers under it)

What a creature is made of is laid over the bones of a person, joint by joint, so that it moves the way
people move. Then it is painted once more, as cloth: nothing shines, nothing is wet, nothing glows. What was
alive is stuffed and hangs a little. The zip goes up the back.

FIT says for each of them where everything goes:
  z        heights on the creature and the heights they come to lie at on the person
  xy       how much wider and deeper its trunk becomes (at those heights, or one number)
  hem      nothing below this is worn; trouser legs are
  drop     bones whose faces are left out. cut: what is left out besides, as a rule f(point, kind)
  legs     'limbs': sewn on tight. 'skirt': it hangs round both
  put      whatever is fastened in one place: {bone: (bone of the person, place, turned by (x, y, z) degrees, size)}.
           place None: where its root comes to lie. size: one number, or three along what was x, y and z
  arms, thighs        how thick, against how they were
  shin     legs made of bones lie in front of the trousers, this far"""
import importlib
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'lib')]
from flesh import V, unit  # noqa: E402

# Where the joints of a person are, standing as they are built (art/people/base.blend), front -Y, its left +X.
MAN = dict(pelvis=V(0, .002, .775), spine_01=V(0, .004, .845), spine_02=V(0, .004, .905), spine_03=V(0, .006, .972), neck_01=V(0, .018, 1.222), head=V(0, -.006, 1.332),
           upperarm=V(.180, .012, 1.178), lowerarm=V(.326, .017, 1.016), hand=V(.443, -.029, .874), fingers=V(.500, -.055, .800), thigh=V(.090, 0, .765), calf=V(.099, -.014, .425), foot=V(.107, .014, .088), ball=V(.116, -.106, .028))
SPINE = [('pelvis', .70), ('spine_01', .86), ('spine_02', .93), ('spine_03', 1.06), ('neck_01', 1.255), ('head', 1.345)]


def turn(e):
    x, y, z = np.radians(e)
    X = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Y = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Z = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    return Z @ Y @ X


def onto(a, b):
    """The shortest turn from one way to the other."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), a @ b
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c) if c > -.9999 else np.diag([-1, -1, 1.0])


def spine(z):
    """What moves the trunk at this height."""
    n, h = zip(*SPINE)
    k = float(np.interp(z, h, np.arange(len(h))))
    i = min(int(k), len(h) - 2)
    return {n[i]: 1 - (k - i), n[i + 1]: k - i}


class Fit:
    def __init__(self, c, how):
        self.how, self.rig = how, c.RIG
        r = self.rig
        self.at = {b: np.array(r.head[i], float) for i, b in enumerate(r.names)}
        self.tail = {b: np.array(r.tail[i], float) for i, b in enumerate(r.names)}
        self.up = {b: r.names[p] if p >= 0 else None for b, p in zip(r.names, r.parent)}
        self.z0, self.z1 = zip(*how['z'])
        self.wx = how.get('xy', 1.0) if not isinstance(how.get('xy'), dict) else None
        self.seat = {}
        for s, k in (('l', 1), ('r', -1)):
            m = V(k, 1, 1)
            for limb, joints in (('arm', ('upperarm', 'lowerarm', 'hand', 'fingers')), ('leg', ('thigh', 'calf', 'foot', 'ball'))):
                if f'{limb}_{s}_1' not in self.at or (limb == 'leg' and how.get('legs') != 'limbs') or how.get('no_' + limb) or f'{limb}_{s}_1' in how.get('put', {}):
                    continue
                a = [self.at[f'{limb}_{s}_{i}'] for i in (1, 2, 3)] + [self.tail[f'{limb}_{s}_3']]
                b = [MAN[j] * m for j in joints]
                for i in range(3):
                    L0, L1 = np.linalg.norm(a[i + 1] - a[i]), np.linalg.norm(b[i + 1] - b[i])
                    d0 = unit(a[i + 1] - a[i])
                    thick = how.get('arms' if limb == 'arm' else 'thighs', 1.0)
                    S = thick * np.eye(3) + (L1 / L0 - thick) * np.outer(d0, d0)
                    self.seat[f'{limb}_{s}_{i + 1}'] = ('limb', a[i], b[i] + V(0, -how.get('shin', 0) * (limb == 'leg'), 0), onto(d0, b[i + 1] - b[i]) @ S, f'{joints[i]}_{s}')
        for b, (man, place, e, size) in how.get('put', {}).items():
            p = self.at[b]
            self.seat[b] = ('put', p, self.trunk(p) if place is None else V(*place), turn(e) * np.broadcast_to(size, 3), man)
        self.found = {}

    def trunk(self, p):
        z = float(np.interp(p[2], self.z0, self.z1)) + min(0, p[2] - self.z0[0]) + max(0, p[2] - self.z0[-1])
        xy = self.how.get('xy', 1.0)
        wx, wy = (np.interp(z, xy['at'], xy['x']), np.interp(z, xy['at'], xy['y'])) if isinstance(xy, dict) else (xy, xy)
        o = self.how.get('back', 0.0)
        return V(p[0] * wx, p[1] * wy + o, z)

    def of(self, b):
        """Which of the seats a bone belongs to: its own, or that of whatever it hangs from."""
        if b not in self.found:
            q = b
            while q and q not in self.seat:
                q = self.up[q]
            self.found[b] = q
        return self.found[b]

    def point(self, p, w):
        """The place on the person, what turns it there, and what moves it from then on."""
        out, R, man = np.zeros(3), np.zeros((3, 3)), {}
        for b, x in w.items():
            s = self.of(b)
            if s:
                _, a, t, M, n = self.seat[s]
                q, r = t + M @ (p - a), M
                own = {n: 1.0}
            else:
                q, r = self.trunk(p), np.eye(3)
                own = spine(q[2])
                if self.how.get('legs') == 'skirt' and q[2] < .78:
                    # It swings with whichever leg is nearer.
                    k = min(1, (.78 - q[2]) / .30)
                    left = float(np.clip(.5 + q[0] / .16, 0, 1))
                    low = float(np.clip((.44 - q[2]) / .2, 0, 1)) * .6
                    own = {n_: v * (1 - k * .9) for n_, v in own.items()}
                    for s_, v in (('l', left), ('r', 1 - left)):
                        own[f'thigh_{s_}'] = own.get(f'thigh_{s_}', 0) + k * .9 * v * (1 - low)
                        own[f'calf_{s_}'] = own.get(f'calf_{s_}', 0) + k * .9 * v * low
            out += x * q
            R += x * r
            for n_, v in own.items():
                man[n_] = man.get(n_, 0) + x * v
        return out, R, man


# ---------------------------------------------------------------- where everything goes

WINGS = {f'{k}_{s}_1': ('spine_03', None, (0, t * (1 if s == 'l' else -1), 0), .93) for s in 'lr' for k, t in (('fore', 15), ('hind', 11))}

FIT = dict(
    moth=dict(z=[(.60, .52), (.93, .74), (1.10, .95), (1.32, 1.20), (1.46, 1.34), (1.75, 1.64)], xy=1.02, legs='limbs', hem=.150, arms=1.25, drop=('wool_1',), pieces=('wool',),
              put={**WINGS, 'ant_l_1': ('head', None, (0, 20, 0), .92), 'ant_r_1': ('head', None, (0, -11, 0), .92), 'mid_l_1': ('spine_03', None, (34, 0, -6), .95), 'mid_r_1': ('spine_03', None, (40, 0, 4), .95),
                   'tail_1': ('pelvis', None, (4, 0, 0), .9)}),
    reservoir=dict(z=[(.02, .22), (.64, .72), (.98, .96), (1.27, 1.17), (1.36, 1.235), (1.47, 1.345), (1.77, 1.655)], xy=dict(at=(.3, .62, .80, 1.0), x=(1.16, 1.14, 1.06, 1.0), y=(1.35, 1.35, 1.12, 1.0)), legs='skirt', hem=.20, arms=1.05, keep=('w_1',),
                   drop=('pool', 'town', 'weed_1_1', 'weed_2_1', 'weed_3_1', 'bub_1', 'bub_2', 'bub_3', 'bub_4', 'bub_5', 'bub_6', 'drip_1', 'drip_2', 'drip_3') + tuple(f'hem_{i}' for i in range(1, 9)),
                   put={'fish': ('spine_02', (0, -.245, 1.01), (0, 0, 86), .95), 'pad': ('head', None, (9, 14, 0), .95), 'bloom': ('head', None, (0, 24, 0), .95)}),
    beetroot=dict(z=[(.28, .40), (.50, .60), (.82, .93), (1.02, 1.13), (1.22, 1.35)], xy=dict(at=(.4, .7, 1.0, 1.3), x=(.9, .84, .80, .95), y=(.95, .92, .90, .95)), legs='none', hem=.36, arms=.95,
                  drop=('leg_l_1', 'leg_r_1'), put={'tail_1': ('pelvis', (0, .26, .62), (-38, 0, 0), .85), **{f'leaf_{i}_1': ('head', None, (e, f, 0), .9) for i, e, f in ((1, 14, 0), (2, 8, 14), (3, 0, 20), (4, -16, 10), (5, -12, 0), (6, -6, -24), (7, 0, -18), (8, 12, -10))}}),
    pigeons=dict(z=[(0, .4), (1.5, 1.5)], legs='none', hem=-1, no_arm=True,
                 drop=tuple(f'wing_{i}_{s}' for i in range(7) for s in ('l1', 'l2', 'r1', 'r2')) + ('purse',), pieces=('purse',),
                 put={'bird_0': ('thigh_l', (.155, .045, .570), (0, 6, 12), 1.0), 'bird_1': ('thigh_r', (-.150, -.050, .600), (0, -7, -10), 1.0), 'bird_2': ('spine_02', (.060, -.185, .865), (-8, 4, 0), 1.0), 'bird_3': ('spine_02', (-.050, .185, .905), (6, -6, 0), 1.0),
                      'bird_4': ('spine_03', (.190, .020, 1.215), (0, 9, 0), 1.0), 'bird_5': ('spine_03', (-.195, -.010, 1.195), (0, -12, 0), 1.0), 'bird_6': ('head', (0, .035, 1.455), (7, 4, -24), 1.28)}),
    frost=dict(z=[(.10, .14), (.66, .74), (.98, .96), (1.30, 1.19), (1.40, 1.235), (1.50, 1.335), (1.85, 1.69)], xy=dict(at=(.5, .9, 1.2, 1.5), x=(.90, .88, .84, .92), y=(.92, .90, .90, .95)), legs='limbs', hem=.17, arms=.92, thighs=.95),
    statue=dict(z=[(0, .115), (.33, .40), (1.09, .99), (1.38, 1.185), (1.45, 1.235), (1.53, 1.335), (1.86, 1.66)], xy=.98, legs='none', hem=.0, arms=1.15, put={'arm_l_1': ('spine_03', None, (0, 6, 0), .94)}),
    fossil=dict(z=[(0, 0), (1, 1)], legs='limbs', hem=.125, thighs=1.3, shin=.075, no_arm=True, drop=('neck', 'toe_l', 'toe_r'), keep=('head',),
                put={'hips': ('spine_02', (0, .075, .80), (-64, 0, 0), (1.72, .78, 1.02)), 'tail_1': ('pelvis', (0, .15, .80), (7, 0, 0), .86), 'head': ('head', (0, .010, 1.440), (6, 0, 0), (1.62, 1.16, 1.22)),
                     'arm_l_1': ('spine_03', (.085, -.175, 1.10), (-14, 0, 8), 1.1), 'arm_r_1': ('spine_03', (-.085, -.175, 1.10), (-14, 0, -8), 1.1)}),
    signal=dict(z=[(.60, .66), (.90, .90), (1.27, 1.19), (1.37, 1.30)], xy=dict(at=(.6, 1.3), x=(1.55, 1.5), y=(1.0, 1.0)), legs='limbs', hem=.14, arms=1.5, thighs=1.55, drop=('leg_m_1',) + tuple(f'pic_{k}' for k in ('blink', 'glad', 'wide', 'snow', 'hiss', 'rain', 'glove', 'line')),
                put={'head': ('head', (0, .0, 1.335), (3, 0, 2), .93), 'cord_1': ('pelvis', (.03, .17, .72), (0, 0, 0), .8)}),
    wax=dict(z=[(.0, .11), (.50, .56), (.80, .84), (1.20, 1.19), (1.33, 1.33)], xy=1.0, legs='skirt', hem=.10, arms=1.1, put={'flame_1': ('head', None, (0, 5, 0), (1.05, .8, .84))}),
    tailor=dict(z=[(.80, .74), (1.00, .96), (1.26, 1.215), (1.36, 1.335), (1.6, 1.57)], xy=1.16, legs='limbs', hem=.14, arms=1.4, thighs=1.6,
                put={'abdomen': ('pelvis', None, (-9, 0, 0), .92), **{f'{k}rm_{s}_1': ('spine_03', None, (e, 0, f * (1 if s == 'l' else -1)), .88) for s in 'lr' for k, e, f in (('b', 5, 4), ('c', 9, -5))}}),
    windup=dict(z=[(.10, .14), (.62, .74), (.79, .87), (1.18, 1.20), (1.24, 1.30), (1.6, 1.62)], xy=1.0, legs='none', drop=('leg_l_1', 'leg_r_1'), hem=.16, arms=1.1, put={'key': ('spine_03', None, (0, 0, 7), .95)}),
)
# Cloth: nothing of what light does on living things. And how much brighter it is dyed, to look right from afar
# beside somebody who shines by themselves: (red, green, blue). LIGHTS: with a string of little lights sewn in, this strong.
WEAVE = dict(moth=.030, reservoir=.016, beetroot=.040, pigeons=.034)
DYE = dict(reservoir=(1.0, 1.5, 1.6), beetroot=(1.38, 1.22, 1.06))
LIGHTS = dict(reservoir=.85, signal=.5, wax=.7, frost=.25)


def felt(color, glow, name):
    """What was fur, skin, water or feather, in felt and foam: a little flatter, a little greyer, and woven."""
    a = color.copy()
    lit = glow.max(-1, keepdims=True)
    rgb = a[..., :3]
    # Light of their own becomes a patch of pale cloth.
    rgb = rgb + (np.clip(glow, 0, 1) * .55 + .06 - rgb * .25) * np.clip(lit * 1.4, 0, 1) * .6
    grey = rgb.mean(-1, keepdims=True)
    rgb = grey + (rgb - grey) * .86
    rgb = .5 + (rgb - .5) * .86 + .012
    h, w = a.shape[:2]
    y, x = np.mgrid[:h, :w]
    rgb = rgb * (1 + WEAVE.get(name, .03) * (((x + y) % 2) * 2 - 1))[..., None]
    rgb = np.clip(rgb, 0, 1)
    dyed = rgb ** (1 / np.array(DYE.get(name, (1, 1, 1))))
    water = name != 'reservoir' or ((rgb[..., 2] > rgb[..., 0] * 1.25) & (rgb[..., 2] > rgb[..., 1] * .9))[..., None]
    a[..., :3] = np.where(water, dyed, rgb)
    lights = None
    if name == 'reservoir':
        lights = np.where(water, dyed ** 1.2 * LIGHTS[name] * (.35, 1.0, 1.5), 0)
    elif name in LIGHTS:                                                # a torch behind what shone by itself
        lights = glow * LIGHTS[name]
    return a, lights


def make(name):
    c = importlib.import_module({'signal': 'mast'}.get(name, name))
    how = dict(FIT[name])
    fl = c.build()
    fl.pack()
    coat = c.paint(fl)
    color, glow = coat.done()
    m = coat.m
    fit = Fit(c, how)
    gone = set(how.get('drop', ()))

    def lost(b):
        while b:
            if b in how.get('keep', ()):
                return False
            if b in gone:
                return True
            b = fit.up[b]
        return False
    n = len(m['v'])
    P, N, W, bad = np.zeros((n, 3)), np.zeros((n, 3)), [None] * n, np.zeros(n, bool)
    for i in range(n):
        w = fl.w[i]
        s = sum(w.values())
        bad[i] = sum(x for b, x in w.items() if lost(b)) > .5 * s
        P[i], R, W[i] = fit.point(m['v'][i], {b: x / s for b, x in w.items()})
        N[i] = np.linalg.inv(R + 1e-9 * np.eye(3)).T @ m['n'][i]
    N = unit(N)
    rule = how.get('cut')
    F, U, M = [], [], []
    Wd, Hh = fl.size
    for f, q, pi, ma, piece in zip(fl.f, fl.fuv, fl.fp, fl.fm, fl.piece):
        if piece in how.get('pieces', ()) or bad[list(f)].any():
            continue
        q_ = P[list(f)]
        if q_[:, 2].mean() < how['hem'] or rule and rule(q_.mean(0), fl.patches[pi]['kind']):
            continue
        o = np.array(fl.patches[pi]['at'], float)
        for k in range(1, len(f) - 1):
            F.append((f[0], f[k], f[k + 1]))
            U.append([(q[j] + o) / (Wd, Hh) for j in (0, k, k + 1)])
            M.append(ma)
    P = P + 0
    names = sorted({b for w in W for b in w})
    Wm = np.zeros((n, len(names)))
    for i, w in enumerate(W):
        for b, x in w.items():
            Wm[i, names.index(b)] = x
    tags = []
    for k in c.MATERIALS:
        tags.append('_'.join(x for x in k.split('_') if x in ('cut', 'two')))
    byte = lambda a: (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
    picture, lights = felt(color, glow, name)
    return dict(P=P, N=N, W=Wm, names=np.array(names), F=np.array(F), U=np.array(U), M=np.array(M), tags=np.array(tags), picture=byte(picture), **({} if lights is None else dict(lights=byte(lights))))


if __name__ == '__main__':
    name, out = sys.argv[1:3]
    d = make(name)
    np.savez_compressed(out, **d)
    lo, hi = d['P'][d['F'].ravel()].min(0), d['P'][d['F'].ravel()].max(0)
    print(f'suit of {name}: {len(d["F"])} triangles, from', lo.round(2), 'to', hi.round(2))
