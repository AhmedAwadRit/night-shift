"""The clerk's wardrobe: cutting. Everything the player can choose to wear, each piece fitted to the
clerk as they stand in artifacts/people/clerk.npz. wardrobe.py paints it all and writes the file.

One rule keeps hundreds of combinations whole: the apron never moves. It is the clerk's own, in every
cut and pattern, and whatever goes under it gives way to it (under()). Trousers go over every shoe,
shirts go into every waistband, and hair has a version of itself for every hat."""
import copy
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [p for p in (str(HERE), str(ROOT / 'art/lib')) if p not in sys.path]
import clerk                                                            # noqa: E402
import cloth as C                                                       # noqa: E402
import cut                                                              # noqa: E402
import dress as D                                                       # noqa: E402
import flesh                                                            # noqa: E402
import folk                                                             # noqa: E402
import hair as H                                                        # noqa: E402
import hats                                                             # noqa: E402
import heads                                                            # noqa: E402
import keepsakes as K                                                   # noqa: E402
import sew                                                              # noqa: E402
import shoes                                                            # noqa: E402
import tailor as T                                                      # noqa: E402
from cloth import unit                                                  # noqa: E402

M = flesh.stance(flesh.EASY)
UP = np.array([0, 0, 1.0])
_own = []


def own(*names):
    """The clerk's own pieces, ready to paint. A fresh copy each time."""
    if not _own:
        _own.append(D.Wardrobe(clerk.MADE).objs)
    return [copy.deepcopy(p) for p in _own[0] if p.name in names]


def skull():
    """Their head, and how far out its skin is every way. Measured once."""
    h = own('head')[0]
    if len(_own) < 2:
        _own.append(H.Skull(h.P, h.F))
        _own[1].far = .165
    return h, _own[1]


# ---------------------------------------------------------------- what everything has to fit under

def under(P, gap=.0035, low=.90, trunk=None, names=('apron', 'strap', 'tie', 'bow')):
    """P gives way to the apron: it ends up behind the inside of it. trunk: which points may be pushed."""
    Q, N = [], []
    for p in own(*names):
        q = np.where(p.F[:, 3:] >= 0, p.F[:, 3:], p.F[:, :1])[:, 0]
        c = np.stack([p.P[p.F[:, 0]], p.P[p.F[:, 1]], p.P[p.F[:, 2]], p.P[q]], 1)
        n = unit(np.cross(c[:, 2] - c[:, 0], c[:, 3] - c[:, 1]))
        mid = c.mean(1)
        out = mid - np.stack([0 * mid[:, 0], .0 * mid[:, 0], mid[:, 2] - .25 * np.clip(mid[:, 2] - 1.10, 0, 1)], 1)
        ok = ((n * unit(out)).sum(1) < -.35) & (mid[:, 2] > low)         # the faces that look at the body
        for a, b in ((.2, .2), (.8, .2), (.8, .8), (.2, .8), (.5, .5)):
            w = [(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b]
            Q.append(sum(c[ok, k] * w[k] for k in range(4))), N.append(-n[ok])
    R = C.press(P, np.vstack(Q), np.vstack(N), gap=gap)
    return R if trunk is None else np.where(trunk[:, None], R, P)


# ---------------------------------------------------------------- shirts

def _shirt(past, sleeve, sleeve_rows, arm=(1.02, 1.10), ends=((-1, 1.0), (-2, .9), (-3, .3)), neck=(.068, .068), neck_z=(1.156, 1.232, 1.238), ease=.026, gap=.010, loose=()):
    """Cut like the clerk's own, and as that one is: in at the belt, out of the way of the apron."""
    p = K.Clerk(('sole', 'upper', 'trousers'))
    form = C.Form(p.b)
    top = cut.Top(form, ease=ease, shoulder=.013, neck=neck, neck_z=neck_z, hem=.884, rows=7, wide=.012, taper=.35, sleeve=sleeve, past=past, sleeve_rows=sleeve_rows)
    W = C.weigh(form, top.P, top.F)
    P1 = flesh.move(top.P, W, M)
    q = top.ring(top.rows - 1)
    a = np.arctan2(top.P[q, 0], -(top.P[q, 1] - form.axis(.884)))
    r = form.reach(np.full(len(q), .884), a) + .006
    P1[q] = np.stack([r * np.sin(a), form.axis(.884) - r * np.cos(a), np.full(len(q), .884)], 1)
    room = np.full(len(top.P), gap)
    room[q] = 0
    grow = np.ones((len(top.F), 2))
    grow[~top.arm], grow[top.arm] = (1.03, 1.09), arm
    grow[~top.arm & (top.at[:, 0] < 6)] = 1.02
    grow[top.arm & (top.at[:, 0] >= top.sleeves.shape[1] - 4)] = 1
    pin = np.zeros(len(top.P))
    pin[top.ring(0)], pin[top.ring(1)], pin[q] = .8, .15, 1
    for j, k in ends:
        pin[top.sleeves[:, j].ravel()] = k
    h = C.drape(top, C.Form(p.fists, over=p.under), M, W, pin, start=P1, gap=room, stiff=.75, squash=.6, grow=grow, near=.006, keep=q)
    body = np.ones(len(top.P), bool)
    body[np.unique(top.F[top.arm])] = False
    h.P = under(h.P, low=.80, trunk=body | (h.P[:, 2] > 1.10))
    h.N = C.point_normals(h.P, h.F)
    s = sew.Part('shirt', h.P, h.F, W, lines=top.seams(h.P))
    s.fine = h.fine
    p.parts = []
    p.add(top.lay_flat(s))
    p.wears(h.P, h.F, W)
    ch = top.charts(h.P, h.N, W)
    p.tr, p.sleeves = ch['trunk'], (ch['sleeve_l'], ch['sleeve_r'])
    return p


def epaulettes_and_tie():
    """What makes the clerk's own shirt one of the old bus company's: bars on the shoulders and a tie."""
    p = K.Clerk()
    top = own('shirt')[0]
    p.wears(top.P, top.F, top.W)
    f = p.field()
    for s in (-1, 1):
        q, n = sew.snug(sew.finer_line([(s * .128, -.012, 1.225), (s * .165, -.006, 1.215), (s * .205, .002, 1.180)], 6), f, gap=.005, smooth=.15)
        p.add(sew.ribbon('bar', q, n, np.array([.030, .034, .038, .040, .040, .040, .040]), .006, p.carried(q)))
        P, F = sew.disc(.008, .004, 6)
        e = unit(np.cross(n[1], [0, 1.0, 0]))
        P = q[1] + n[1] * .006 + P[:, :1] * e + P[:, 1:2] * np.cross(n[1], e) + P[:, 2:] * n[1]
        p.add(sew.outward(sew.Part('bar_button', P, F, np.repeat(p.carried(q[1:2]), len(P), 0), sew.flat_uv(P, F), '', 40)))
    z = np.array([1.188, 1.172, 1.150, 1.10, 1.05, 1.00, .96, .932])
    w = np.array([.020, .028, .026, .032, .038, .044, .048, .010])
    g = np.stack([0 * z, np.interp(z, *zip(*sorted((b, top.P[(np.abs(top.P[:, 0]) < .03) & (np.abs(top.P[:, 2] - b) < .035) & (top.P[:, 1] < 0), 1].min()) for b in z))), z], 1)
    q, n = sew.snug(g, f, gap=.0025, hold=(), smooth=.12)
    n = unit(n * [.1, 1, 1])
    q[:3] += n[:3] * np.array([.006, .007, .003])[:, None]
    q[:, 0] = 0
    p.add(sew.ribbon('necktie', q, n, w, .0035, p.carried(q)))
    return p.parts


def flannel():
    """A checked shirt with its sleeves down."""
    p = _shirt(.004, (.078, .060, .047), 13, arm=(1.02, 1.12))
    for k in p.sleeves:
        p.add(sew.lining('cuff_in', k, 1, thick=.006), sew.band('cuff', k, k.rows - 1.35, k.rows - .08, thick=.007, rows=1))
    p.add(sew.band('placket', p.tr, .15, 6.5, -.55, .55, thick=.005, rows=6, cols=1))
    P, F = sew.disc(.010, .004, 6)
    for r in (1.2, 3.1):
        p.add(sew.solid('button', p.tr, r, 0, P, F, out=.005, uv=sew.flat_uv(P, F)))
    return [*p.parts, *own('collar')]


def rollneck():
    """A jumper with a collar that is turned over once."""
    p = _shirt(.012, (.078, .062, .049), 13, arm=(1.02, 1.13), neck=(.070, .072), neck_z=(1.168, 1.228, 1.240), gap=.012)
    for k in p.sleeves:
        p.add(sew.lining('cuff_in', k, 1, thick=.006), sew.band('ribbing', k, k.rows - 1.9, k.rows - .08, thick=.006, rows=2))
    c = np.radians(np.arange(20) * 18.0)
    rx, ry, cy = .078, .076, -.012
    back = (1 - np.cos(c)) / 2
    ring = lambda out, z: np.stack([(rx + out) * np.sin(c), cy - (ry + out) * np.cos(c), z + .030 * back], 1)
    R = [ring(.034, 1.172), ring(.033, 1.194), ring(.028, 1.226), ring(.021, 1.246), ring(.011, 1.250), ring(.003, 1.240), ring(.002, 1.200)]
    t = hats.turned('roll_neck', R, end=False)
    k = np.clip((t.P[:, 2] - 1.19) / .07, 0, 1)[:, None] * .75
    W = np.zeros_like(t.W)
    W[:, flesh.INDEX['neck_01']] = 1
    t.W = p.carried(t.P) * (1 - k) + W * k
    p.add(t)
    return p.parts


def tee():
    """Short sleeves, a round neck."""
    p = _shirt(-.215, (.080, .078, .076), 7, arm=(1.02, 1.04), ends=((-1, .8), (-2, .3)), neck=(.072, .074), neck_z=(1.160, 1.226, 1.236))
    for k in p.sleeves:
        p.add(sew.lining('cuff_in', k, 1, thick=.006), sew.band('ribbing', k, k.rows - .62, k.rows - .06, thick=.004, rows=1))
    p.add(sew.band('ribbing', p.tr, .05, .62, thick=.005, rows=1))
    return p.parts


def arm(s, frm):
    """A bare arm from `frm` of the way down the upper arm, hand and all."""
    sh, el, wr = flesh.JOINTS[f'upperarm_{s}'][0], flesh.JOINTS[f'lowerarm_{s}'][0], flesh.JOINTS[f'hand_{s}'][0]
    names = [f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}'] + [f'{f}_0{i}_{s}' for f in heads.FINGERS for i in (1, 2, 3)]
    u = unit(el - sh)
    L = np.linalg.norm(el - sh)
    side = 1 if s == 'l' else -1
    P, F, W = heads.part_of('plain', names, lambda co, k: (k > .5) & (co[:, 0] * side > .18) & ((co - sh) @ u > frm * L))
    return sew.Part('hand', flesh.move(P, W, M), F, W, heads.hand_flat(P, F, s), angle=50)


def hands(length):
    """bare: to inside a short sleeve. rolled: the clerk's own. covered: only what comes out of a cuff."""
    if length == 'rolled':
        return own('hand')
    if length == 'bare':
        return [arm(s, .42) for s in 'lr']
    out = []
    for s in 'lr':
        P, F, W = heads.hand('plain', s, arm=.02)
        out.append(sew.Part('hand', flesh.move(P, W, M), F, W, heads.hand_flat(P, F, s), angle=50))
    return out


# ---------------------------------------------------------------- trousers

def cords():
    """Wide ones, with turn-ups."""
    p = K.Clerk(('sole', 'upper'))
    p.trousers(thigh=.093, knee=.085, hem=.093, long=1.08, bottom=.112, gap=.012)
    t = p.of('trousers')[0]
    # under the apron they give way, or the knees would come through it
    t.P = under(t.P, gap=.004, low=.34, names=('apron',))
    ch = p.legs
    for k in ch:
        p.add(sew.band('turnup', k, k.rows - 1.55, k.rows - .10, thick=.009, rows=1))
    return p.parts


# ---------------------------------------------------------------- shoes

def _pair(tuck=(0, .028), **kw):
    """tuck: from how far over the hem a shoe moves with the trouser leg, and over what height it starts to."""
    k = dict(laces=0, tongue=False, loop=False)
    k.update(kw)
    ps = shoes.pair(shoes.shoe(**k))
    t = own('trousers')[0]
    hem = np.vstack([p.P[p.P[:, 2] < .075] for p in own('hem_in')])
    C.tuck_in(ps, t.P, t.W, hem + [0, 0, tuck[0]], over=tuck[1])
    return ps


def socks(low=.045, high=.135, thick=.003):
    """What shows between a low shoe and a trouser leg."""
    out = []
    for s, m in (('l', 1), ('r', -1)):
        P, F, W = heads.part_of('plain', [f'calf_{s}', f'foot_{s}'], lambda co, k: (co[:, 2] > low) & (co[:, 2] < high) & (co[:, 0] * m > .004) & (co[:, 1] > -.10))
        P = flesh.move(P, W, M)
        P = P + C.point_normals(P, F) * thick
        out.append(sew.Part('sock', P, F, W, heads.one_piece(P, F), angle=70))
    return out


def boots():
    """No higher at the side and behind than it takes to be a boot: what is up in the trouser leg comes
    through it as soon as the foot turns under the knee."""
    return _pair(sole=.032, lip=.006, wide=1.02, front=.096, side=.066, back=.072, box=.070, collar=(.046, .034), puff=.005, tuck=(-.012, .014))


def slippers():
    """For a shop that is somebody's home between midnight and five."""
    ps = _pair(sole=.014, lip=.004, wide=1.06, front=.082, side=.060, back=.074, box=.058, collar=(.049, .043), puff=.010, spring=.004)
    for p in [q for q in ps if q.name == 'upper']:
        e = p.lines.get('edge')
        if e:
            q = np.asarray(e[0])[:-1]
            W = C.borrow(q, p.P, p.W)
            r = T.roll(q + [0, 0, .003], .011, W, name='fluff', sides=6, flat=1.0, seed=3)
            ps.append(r)
    return ps + socks()


def slipons():
    return _pair(sole=.026, lip=.003, wide=.98, front=.100, side=.076, back=.094, box=.058, puff=.004, spring=.006) + socks()


# ---------------------------------------------------------------- on the head

hats.BAND.update(paper=(hats.slope(36, 20), 9), driver=(hats.slope(27, 3), 11))


def paper(sk, rise=hats.BAND['paper'][0], tall=.072, off=.013):
    """Folded out of one sheet, as they came with the first hot dog machine: a boat, its edge turned up."""
    P, o, a, c = hats.ring(sk, rise, off, n=28)
    lev = P[:, 2].mean() - P[:, 2]
    y = -np.cos(a)                                                       # -1 in front, 1 behind
    peak = .020 * np.abs(y) ** 3
    R = [P, hats.scaled(P, c, 1.0, tall * .55 + lev * .4), hats.scaled(P, c, .96, tall + lev * .8 + peak)]
    top = R[-1].copy()
    top[:, 0] *= .10
    top[:, 2] -= .018
    crown = hats.clear_of(sk, hats.turned('hat', [*R, top], flat=(2,)))
    e = P + o * .004
    edge = .040 + .016 * np.clip(-y, 0, 1) ** 2
    cuff = hats.turned('hat_cuff', [e - UP * .002, e + o * .005, e + o * .008 + UP * edge[:, None], e + o * .003 + UP * (edge - .002)[:, None]], end=False)
    return [crown, cuff]


def driver(sk, rise=hats.BAND['driver'][0], off=.013):
    """A bus driver's cap from before the company changed its name: a stiff band, a wide flat top, a shiny peak."""
    P, o, a, c = hats.ring(sk, rise, off, n=28)
    lev = P[:, 2].mean() - P[:, 2]
    f = (1 + np.cos(a)) / 2                                              # 1 in front
    R = [P, hats.scaled(P, c, 1.0, .034 + lev * .25), hats.scaled(P, c, 1.17, .066 + lev * .55 + .020 * f, (0, -.004)), hats.scaled(P, c, 1.19, .078 + lev * .6 + .022 * f, (0, -.004)),
         hats.scaled(P, c, 1.10, .086 + lev * .62 + .022 * f, (0, -.004)), hats.scaled(P, c, .55, .090 + lev * .7 + .014 * f, (0, -.004))]
    crown = hats.clear_of(sk, hats.turned('hat', R, flat=(3, 4)))
    band = hats.turned('hatband', [P + o * .003, P + o * .006 + UP * .002, R[1] + o * .006 - UP * .002, R[1] + o * .001], end=False)
    pipe = R[3] + o * .001
    tube = T.roll(pipe, .0042, hats.on_head(pipe), name='piping', sides=5, flat=1.0)
    peak = hats.peak(P, o, a, long=.060, wide=56, dip=.034, tilt=-.014)
    g, n = (R[1][0] + P[0]) / 2 + o[0] * .007 + UP * .010, unit(o[0] + UP * .25)
    Q, F = sew.disc(.017, .007, 8)
    side = unit(np.cross(UP, n))
    Q = g + Q[:, :1] * side + Q[:, 1:2] * np.cross(n, side) * 1.15 + Q[:, 2:] * n
    badge = sew.outward(sew.Part('cap_badge', Q, F, hats.on_head(Q), sew.flat_uv(Q, F), '', 40))
    return [crown, band, tube, peak, badge]


def hat(kind):
    h, sk = skull()
    if kind == 'visor':
        return own('visor', 'brim')
    if kind == 'bobble':
        return hats.beanie(sk, bobble=.042, slouch=.010)
    return {'beanie': lambda sk: hats.beanie(sk, slouch=.020), 'paper': paper, 'driver': driver}[kind](sk)


# ---------------------------------------------------------------- hair

def tail(sk, at=(180, 13), low=1.195):
    """Long hair, tied. It hangs clear of the collar."""
    c, n = sk.at(*at, .010)
    c, n = c[0], n[0]
    y = max(c[1] + .050, .152)
    L = np.array([c, c + n * .030, [0, (c[1] + y) / 2 + .016, c[2] - .012], [.006, y, c[2] - .060], [.012, y + .004, (c[2] + low) / 2 - .012], [.008, y + .002, low]])
    q = sew.finer_line(L, 10)
    r = np.interp(np.linspace(0, 1, 11), [0, .10, .18, .40, .70, .92, 1], [.020, .017, .026, .034, .031, .018, .006])
    t = sew.tube('hair', q, r, H.hang_weights(q) * 0 + hats.on_head(q), sides=8, flat=.72, up=[1.0, 0, 0])
    k = int(np.argmin(np.linalg.norm(q - (c + n * .022), axis=1)))
    d = unit(q[k + 1] - q[max(k - 1, 0)])
    band = sew.tube('hair_tie', np.array([q[k] - d * .007, q[k] + d * .007]), .0235, hats.on_head(q[:2]), sides=8, flat=.8, up=[1.0, 0, 0])
    return [t, band]


HAIR = {
    'short': lambda sk: [H.comb('hair', sk, clerk.CUT, seed=4)],
    'parted': lambda sk: [H.comb('hair', sk, H.CUTS['parted'], seed=4, thin=True)],
    'crop': lambda sk: [H.comb('hair', sk, H.CUTS['crop'], seed=4, thin=True)],
    'curls': lambda sk: [H.curls('hair', sk, 'short', r=.038, n=74, seed=3)],
    'bob': lambda sk: [H.comb('hair', sk, H.CUTS['bob'], seed=4, thin=True)],
    'tail': lambda sk, **k: [H.comb('hair', sk, H.CUTS['slick'], seed=4, thin=True), *tail(sk, **k)],
    'bun': lambda sk, at=(180, 34): [H.comb('hair', sk, H.CUTS['slick'], seed=4, thin=True), H.ball(sk, at, .060 if at[1] > 0 else .046, out=.042 if at[1] > 0 else .034)],
}
LOW = {'tail': dict(at=(180, -23)), 'bun': dict(at=(180, -22))}              # where they are tied under a hat


def hair(kind, hat_='none', like=None):
    """A haircut, or what becomes of it under a hat. like: the same one painted, whose picture it uses."""
    h, sk = skull()
    shut = hat_ in ('beanie', 'bobble', 'paper', 'driver')
    ps = HAIR[kind](sk, **(LOW.get(kind, {}) if shut else dict(at=(180, 47)) if kind == 'bun' and hat_ == 'visor' else {}))
    for q, p in zip(ps, like or []):
        q.uv = p.uv.copy()
    if hat_ == 'visor':
        hats.press(ps[0], sk, lambda a: 25 - 14 * (1 - np.cos(np.radians(a))) / 2, *((13, .008, 15) if kind == 'bob' else (8,)))
    if shut:
        rise, high = hats.BAND['beanie' if hat_ == 'bobble' else hat_]
        hats.tuck(ps[0], sk, rise, high)
        if kind not in ('short', 'curls'):                              # a smooth fringe under a band is only a row of splinters
            q = np.stack([ps[0].P[np.maximum(f, 0)][f >= 0].mean(0) for f in ps[0].F])
            ps[0].drop((q[:, 1] < -.055) & (np.abs(q[:, 0]) < (.078 if kind == 'bob' else .112)) & (q[:, 2] > 1.47))
    return ps


# ---------------------------------------------------------------- on the nose, round the neck, in the pocket

def glasses(kind):
    h, sk = skull()
    if kind == 'round':
        return hats.glasses(h, 'round', r=.038, x=.048, z=1.475, thick=.0070)
    if kind == 'square':
        return hats.glasses(h, 'square', r=.040, x=.049, z=1.475, thick=.0090)
    if kind == 'half':
        return hats.glasses(h, 'half', r=.032, x=.046, z=1.440, thick=.0080, out=.014)
    fr = hats.glasses(h, 'square', r=.042, x=.051, z=1.473, thick=.0085)
    return fr + [folk.lens(h, s * .051, .0375, z=1.473, square=.35) for s in (-1, 1)]


def beard(only=False):
    p = K.Clerk()
    p.parts = own('head')
    p.beard(only=only)
    return p.parts[1:]


def plaster():
    """Across the nose."""
    h, sk = skull()
    P, F, W, uv = heads.decal(h.P, h.F, h.W, (0, 1.431), (9, 4), out=.0032)
    return [sew.Part('plaster', P, F, W, np.concatenate([uv, uv[:, 2:]], 1) * [9 / 128, 4 / 128], angle=70)]


def pencil():
    h, sk = skull()
    a, b = np.array([-.146, -.088, 1.480]), np.array([-.150, .052, 1.462])
    d = unit(b - a)
    W = hats.on_head(np.zeros((2, 3)))
    wood = sew.tube('pencil', np.array([a, b - d * .016]), .0068, W, sides=6)
    tip = sew.tube('pencil_tip', np.array([a - d * .018, a]), np.array([.0015, .0066]), W, sides=6)
    rub = sew.tube('pencil_end', np.array([b - d * .016, b]), .0070, W, sides=6)
    return [wood, tip, rub]


def _forearm(s='l', at=.10):
    """A ring on the skin above the wrist: middle, two ways across, and how far the skin is."""
    hd = [p for p in own('hand') if (p.P[:, 0].mean() > 0) == (s == 'l')][0]
    k = np.eye(len(flesh.BONES))[flesh.INDEX[f'lowerarm_{s}']][None]
    e, w = (flesh.move(flesh.JOINTS[f'{b}_{s}'][0][None], k, M)[0] for b in ('lowerarm', 'hand'))
    d = unit(e - w)
    c = w + d * np.linalg.norm(e - w) * at
    q, _ = C.dense(hd.P, hd.F, .006)
    q = q[np.abs((q - c) @ d) < .012]
    q = q - ((q - c) @ d)[:, None] * d
    c = (q.min(0) + q.max(0)) / 2
    x = unit(np.cross(d, [0, 1.0, 0]))
    y = np.cross(d, x)
    t = np.arange(14) * 2 * np.pi / 14
    a = np.arctan2((q - c) @ y, (q - c) @ x) % (2 * np.pi)
    rr = np.linalg.norm(q - c, axis=1)
    k = [rr[np.abs((a - b + np.pi) % (2 * np.pi) - np.pi) < .5] for b in t]
    r = np.array([v.max() if len(v) else np.nan for v in k])
    r = np.where(np.isnan(r), np.nanmean(r), r)
    for _ in range(2):
        r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    return c, d, x, y, t, r


def watch():
    c, d, x, y, t, r = _forearm('l', .12)
    W = lambda n: np.tile(np.eye(len(flesh.BONES))[flesh.INDEX['lowerarm_l']], (n, 1))
    ring = lambda out, h: c + d * h + (np.cos(t) * (r + out))[:, None] * x + (np.sin(t) * (r + out))[:, None] * y
    strap = hats.turned('watch_strap', [ring(-.002, -.011), ring(.005, -.010), ring(.005, .010), ring(-.002, .011)], end=False)
    strap.W = W(len(strap.P))
    # the face is on the back of the wrist: away from the body
    i = int(np.argmax([(np.cos(b) * x + np.sin(b) * y) @ [1.0, -.25, .35] for b in t]))
    n = unit(np.cos(t[i]) * x + np.sin(t[i]) * y)
    o = c + n * (r[i] + .004)
    s = np.cross(d, n)
    k = np.arange(8) * np.pi / 4 + np.pi / 8
    disc = lambda q, h: o + n * h + (np.cos(k) * q)[:, None] * s + (np.sin(k) * q)[:, None] * d
    case = hats.turned('watch', [disc(.021, -.002), disc(.022, .005), disc(.018, .008)], end=True, flat=(2,))
    case.W = W(len(case.P))
    sew.outward(case, o - n * .01)
    return [strap, case]


def gloves():
    """Knitted, without fingers."""
    out = []
    for s in 'lr':
        names = [f'hand_{s}'] + [f'{f}_01_{s}' for f in heads.FINGERS]
        a, b = flesh.JOINTS[f'lowerarm_{s}'][0], flesh.JOINTS[f'hand_{s}'][0]
        u = unit(b - a)
        side = 1 if s == 'l' else -1
        P, F, W = heads.part_of('plain', names, lambda co, k: (co[:, 0] * side > .30) & (np.abs(co - b).max(1) < .25) & ((k > .55) | ((co - b) @ u > -.050) & ((co - b) @ u < .05)))
        uv = heads.hand_flat(P, F, s)
        P = flesh.move(P, W, M)
        e0, e1, *_ = D.sides_of(F)
        key = np.minimum(e0, e1) * len(P) + np.maximum(e0, e1)
        v, k = np.unique(key, return_counts=True)
        rim = np.zeros(len(P), bool)
        for e in v[k == 1]:
            rim[[e // len(P), e % len(P)]] = True
        P = P + C.point_normals(P, F) * np.where(rim, .0005, .0055)[:, None]
        out.append(sew.Part('glove', P, F, W, uv, angle=60))
    return out


def scarf():
    p = K.Clerk(('shirt', 'collar', 'strap', 'apron'))
    p.parts = []
    p.scarf(end=0, r=(.034, .028), ring=(.112, .106), z=1.204, side=1)
    # its ends hang straight down from the knot, in front of whatever comes furthest forward
    on = np.vstack([q.P for q in own('shirt', 'collar', 'strap', 'apron', 'mark', 'badge')] + [q.P for q in p.parts])
    for i, (x, ln, out) in enumerate(((.030, .215, .016), (.066, .160, .009))):
        z = 1.205 - np.linspace(0, 1, 7) * ln
        y = np.array([on[(np.abs(on[:, 0] - x) < .050) & (np.abs(on[:, 2] - h) < .030) & (on[:, 1] < 0), 1].min() for h in z])
        y = np.minimum.accumulate(y) - out
        y[0] += .020
        q = np.stack([x + .010 * np.linspace(0, 1, 7), y, z], 1)
        m = np.tile([.12 * (1 if i else -1), -1.0, .08], (7, 1))
        w = np.interp(np.linspace(0, 1, 7), [0, .25, 1], [.046, .062, .066])
        f = sew.ribbon('scarf', q, m, w, .010, p.carried(q))
        f.lines = {'edge': f.lines['edge']}
        p.add(f)
        for k in np.linspace(-.40, .40, 5):
            o = q[-1] + np.array([k * w[-1], -.005, 0])
            t = np.array([o - [.006, 0, 0], o + [.006, 0, 0], o + [k * .010, 0, -.026]])
            p.add(sew.Part('fringe', t, [[0, 1, 2, -1], [2, 1, 0, -1]], np.tile(p.carried(o[None]), (3, 1)), np.array([[[0, 0], [.012, 0], [.006, -.03], [.006, -.03]]] * 2), '', 40))
    return p.parts


def pin():
    """A small enamel one, beside the bib."""
    top = own('shirt')[0]
    n = C.point_normals(top.P, top.F)
    at = np.array([.118, -.13, 1.095])
    k = np.argsort(np.linalg.norm((top.P - at) * [1, .2, 1], axis=1) + 9 * (n[:, 1] > -.3))[:4]
    m = unit(n[k].mean(0))
    w = 1 / (np.linalg.norm((top.P[k] - at) * [1, 0, 1], axis=1) + .004)
    o = (top.P[k] * w[:, None]).sum(0) / w.sum() + m * .004
    W = C.borrow(o[None], top.P, top.W)[0]
    s = unit(np.cross(UP, m))
    P, F = sew.disc(.0155, .007, 10)
    P = o + P[:, :1] * s + P[:, 1:2] * np.cross(m, s) + P[:, 2:] * m
    return [sew.outward(sew.Part('pin', P, F, np.tile(W, (len(P), 1)), sew.flat_uv(P, F), '', 40))]


# ---------------------------------------------------------------- aprons and what is pinned to them

def sheet():
    """The apron's own cloth again, as the tailor had it: rows 0 to 17, columns -8 to 8."""
    a = own('apron')[0]
    n = len(a.P) // 2
    A, B = a.P[:n], a.P[n:]
    ids = np.arange(n).reshape(18, 17)
    N = unit(A - B)
    return sew.Chart(ids, (A + B) / 2, N, a.W[:n], c0=-8)


WAIST = 6                                                                # the row the ties are sewn to


def apron(kind):
    """The cloth is the clerk's own apron's. waist: nothing above the ties."""
    keep = own('apron', 'ap_pocket', 'tie', 'bow', 'pen', 'rag', *(('strap', 'mark') if kind != 'waist' else ()))
    if kind == 'moquette':
        keep = [p for p in keep if p.name != 'mark']
    if kind == 'waist':
        c = sheet()
        a = [p for p in keep if p.name == 'apron'][0]
        a.drop(_above(a, c))
        b = sew.band('waistband', c, WAIST - .98, WAIST + .60, -7.95, 7.95, thick=.0085, rows=2, cols=16, sink=.0045)
        keep.append(b)
        keep.append(_back_of(b, c))
    return keep


def _above(a, c):
    """Faces of the slab that lie above the waistband."""
    m = a.middle()
    g = np.stack(np.meshgrid(np.arange(0, 17.01, .25), np.arange(-8, 8.01, .5), indexing='ij'), -1).reshape(-1, 2)
    q = c.at(g[:, 0], g[:, 1])
    _, i = C.cKDTree(q).query(m)
    return g[i, 0] < WAIST - .99


def _back_of(b, c):
    """The inside of the waistband: what the floor sees, with nobody in it."""
    r, k = np.meshgrid(np.linspace(WAIST - .98, WAIST + .60, 3), np.linspace(-7.95, 7.95, 17), indexing='ij')
    P = c.at(r, k, -.0042).reshape(-1, 3)
    F = sew.quads(np.arange(51).reshape(3, 17))[:, ::-1]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:17], axis=0), axis=1))]
    uv = np.stack([np.tile(-L, 3), np.repeat([0, -.03, -.06], 17)], 1)[F]
    return sew.Part('waistband', P, F, c.weights(r.ravel(), k.ravel()), uv, '', 50)


def badge(kind, low=False):
    """low: on an apron without a bib."""
    c = sheet()
    if kind == 'blank' and not low:
        return own('badge')
    r, k = c.near((.030, 0, .846) if low else (-.038, 0, 1.056), 'front')
    if kind == 'blank':
        return [sew.patch('badge', c, r, k, .055, .032, thick=.010, n=(1, 1), turn=-4, sink=0, slope=.1)]
    t = {'smile': 12, 'inspector': 10, 'month': 10}[kind]
    a = np.arange(t) * 2 * np.pi / t + (np.pi / 2)
    size = {'smile': .0205, 'inspector': .024, 'month': .024}[kind]
    rr = np.ones(t) if kind == 'smile' else np.where(np.arange(t) % 2 == 0, 1, .56) if kind == 'month' else np.ones(t)
    e = np.stack([np.cos(a) * rr, np.sin(a) * rr], 1) * size
    if kind == 'inspector':                                              # a shield
        e = np.array([(0, 1.05), (-.55, .86), (-.92, .98), (-.94, .1), (-.62, -.62), (0, -1.12), (.62, -.62), (.94, .1), (.92, .98), (.55, .86)]) * size
    P = np.vstack([np.c_[e, np.zeros(t)], np.c_[e * .96, np.full(t, .006)], [[0, 0, .0085]]])
    i = np.arange(t)
    j = (i + 1) % t
    F = np.vstack([np.stack([i, j, t + j, t + i], 1), np.stack([t + i, t + j, np.full(t, 2 * t), np.full(t, -1)], 1)])
    uv = P[np.maximum(F, 0)][..., :2].copy()
    uv[:t] += [.10, 0]
    b = sew.solid('badge', c, r, k, P, F, out=.0042, turn=-5 if kind != 'month' else 6, uv=uv, angle=30)
    return [b]
