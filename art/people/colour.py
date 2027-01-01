"""Paint for anybody the tailor has dressed: a few colours in, a finished .glb out.

    colour.paint(p, dict(coat='#7d807c', trim='#cbbf9f', trousers='#454b4f', skin='#cfcfc6', hair=None), 'statue')

p: a tailor.Somebody. Every colour becomes a run of seven, darker ones cooler, lighter ones warmer,
and each kind of cloth has its own way of taking them (WEAVE). What has happened to the clothes
is painted too: rain on the shoulders, a splashed hem, pale elbows."""
import numpy as np

import dress as D
from faces import mix
from pix import rgb

# How much lighter or darker the pieces of a coat are than the coat itself, in steps.
PIECES = {'storm': -.55, 'pocket': .25, 'flap': -.55, 'cuff': -.60, 'lapel': .95, 'collar': .85, 'hood': .25, 'hood_up': .30, 'hood_neck': .10, 'hood_edge': .55, 'belt': -.45, 'belt_knot': -.30,
          'tab': -.40, 'yoke': .15, 'ribbing': -.5, 'panel': .1}
FOLDS = {'wool': 1.15, 'shaggy': 1.25, 'oilskin': 1.75, 'knit': .9, 'cotton': 1.35, 'twill': 1.35, 'stone': 1.5, 'tweed': 1.0, 'cord': 1.1, 'denim': 1.3, 'nylon': 1.9}


def skins(h, cold=False):
    """Five steps of skin. Shadows go red and strong, lights go pale; cold skin goes blue instead."""
    L, a, b = D._oklab(h)
    C, t = np.hypot(a, b), np.degrees(np.arctan2(b, a))
    out = []
    for k, (dl, c, dt) in enumerate(((-.235, 1.05, -16), (-.115, 1.10, -9), (0, 1, 0), (.060, .82, 4), (.110, .60, 8)) if not cold else ((-.21, 2.0, -10), (-.10, 1.5, -6), (0, 1, 0), (.035, .7, 0), (.06, .4, 0))):
        dl = dl * (.55 + .5 * L)
        x = np.radians(t + dt)
        out.append(D._hex(np.array([min(L + dl, .975), C * c * np.cos(x), C * c * np.sin(x)])))
    return out


def weave(s, kind):
    """What the surface of a cloth does to its value, pixel by pixel."""
    Y, X = np.mgrid[:s.h, :s.w]
    if kind == 'wool':
        return .30 * s.nap(3, 5) + .30 * (s.blotch(.030, 31) - .5)
    if kind == 'shaggy':
        return .42 * s.nap()
    if kind == 'knit':
        return np.where(X % 4 == 0, -.75, .12) + np.where((Y + (X % 4 > 1)) % 4 == 0, -.30, 0)
    if kind == 'cord':
        return np.where(X % 3 == 0, -.70, .18)
    if kind in ('twill', 'denim'):
        return .16 * (((X + Y) % 4) < 2) - .08 + .25 * (s.blotch(.05, 32) - .5)
    if kind == 'tweed':
        return .55 * s.nap(2, 9) + .30 * (s.blotch(.018, 33) - .5)
    if kind == 'stone':
        return .22 * (s.blotch(.09, 34) - .5)
    return np.zeros((s.h, s.w))


def stitches(s, w, R, name, at=.012, by=.8, gap=3):
    """A row of stitches along the edge of a piece."""
    m = s.of(name)
    if m.any():
        d, a = s.run(w.line(name, 'edge'), within=m)
        s.nudge(R, by, m & (np.abs(d - at) < .004) & (np.floor(a * 128) % gap < gap - 1), 0)


def coat(s, w, C, kind, look, name='coat', top=1.02):
    """The big garment and everything sewn to it."""
    m = s.of(name)
    lo = s.z[m].min()
    rise = np.clip((s.z - lo) / 1.0, 0, 1)
    t = weave(s, kind)
    v = look.get('value', 2.95) - .30 + .70 * rise
    s.cloth(C, v + t, m, form=.95, folds=FOLDS[kind], mottle=.25, dither=0)
    for n, by in PIECES.items():
        if n in w.names:
            s.cloth(C, v + .15 + by + (0 if n in ('belt', 'belt_knot') else t * .8), s.of(n), form=.95, folds=.7, mottle=.15, edge=.9, dither=0)
    for k, dark in (('seam', -.9), ('arm', -1.1)):
        d, a = s.run(w.line(name, k), within=m)
        s.seam(C, d, m, dark=dark, light=.4)
    d, a = s.run(w.line(name, 'hem'), within=m)
    s.nudge(C, -.8, m & (np.abs(d - .030) < .004), 0)
    for n in ('pocket', 'flap', 'storm', 'cuff', 'lapel', 'collar', 'tab', 'belt', 'yoke'):
        if n in w.names and kind not in ('oilskin', 'stone'):
            stitches(s, w, C, n, by=.65)
    if kind in ('oilskin', 'nylon'):                               # light runs along every fold of a wet coat
        k = m & (s.fold > .42) & (s.open > .55)
        s.nudge(C, 1.0, k, 0)
    s.cloth(D.ramp(look.get('lining', mix(look[name if name in look else 'coat'], '#2a1c1a', .55))), 2.2, s.of('lining', 'cuff_in', 'neck_in', 'hood_in'), form=.7, folds=0, contact=1.6, dither=0)
    damp = look.get('damp', .5)
    if damp:                                                       # it is raining out there
        over = s.of(name, 'hood', 'hood_up', 'collar', 'yoke') & (s.nz > .42) & (s.z > top)
        s.nudge(C, -.9, over & (s.blotch(.060, 12) + .35 * (s.nz - .6) > 1.02 - .50 * damp), 0)
        s.nudge(C, -.9, m & (d < .015 + .095 * damp * s.blotch(.060, 5)), 0)
    worn = look.get('worn', .5)
    if worn:
        s.nudge(C, .8, m & (np.abs(np.abs(s.x) - .280) < .05) & (np.abs(s.z - .975) < .05) & (s.ny > .1) & (s.blotch(.030, 9) > 1 - .6 * worn), 0)
        s.wear(C, 4.6, amount=.45 * worn, where=s.of('cuff', 'pocket', 'flap', 'storm', 'collar', 'lapel', 'belt'))
        s.wear(C, 4.3, amount=.35 * worn, where=m & (s.z > lo + .05))


def scarf(s, w, C, look):
    m = s.of('scarf')
    v = weave(s, 'knit') * .8
    s.cloth(C, 3.0 + v, m, form=1.1, folds=0, mottle=.2, edge=.8, dither=0)
    bars = look.get('bars')
    for k, p in enumerate(s.objs):
        if p.name == 'scarf' and 'along' not in p.lines:
            q = s.ob == k
            z0 = s.z[q].min()
            on = q & ((np.abs(s.z - z0 - .030) < .0085) | (np.abs(s.z - z0 - .058) < .0085))
            s.nudge(C, 1.3, on, 0) if bars is None else s.paint(D.ramp(bars), 3.0, on, form=.8, dither=0)
    s.paint(C if bars is None else D.ramp(bars), 3.3, s.of('fringe'), form=.4, dither=0)


HATS = {'beanie': 'knit', 'bucket': 'twill', 'flat_cap': 'tweed', 'cap': 'cotton', 'wide': 'stone', 'bowler': 'wool', 'headscarf': 'cotton'}


def hat(s, w, C, kind, look):
    t = weave(s, HATS.get(kind, 'cotton'))
    hi = np.clip((s.z - 1.50) / .12, 0, 1)
    s.cloth(C, 2.75 + .5 * hi + t, s.of('hat'), form=1.05, folds=0, mottle=.3, contact=1.3, dither=0)
    s.cloth(C, 3.7 + t, s.of('turnup'), form=.9, folds=0, dither=0)
    s.cloth(C, 4.2, s.of('bobble'), form=1.1, folds=0, dither=0)
    s.cloth(C, (2.5 if kind != 'wide' else 3.0) + t * .6, s.of('brim'), form=.8, folds=0, contact=1.1, edge=.9, dither=0)
    s.cloth(C, 1.7, s.of('brim_in'), form=.6, folds=0, contact=1.0, dither=0)
    if kind in ('bucket', 'cap', 'flat_cap'):
        d, _ = s.run(w.line('brim', 'edge'), within=s.of('brim'))
        for r in (.008, .024, .040) if kind == 'bucket' else (.010,):
            s.nudge(C, -.7, s.of('brim') & (np.abs(d - r) < .004), 0)
    if kind == 'cap':                                              # six pieces, sewn
        a = np.degrees(np.arctan2(s.x, -(s.y - .01))) % 60
        s.nudge(C, -.8, s.of('hat') & (np.minimum(a, 60 - a) < 1.7 / np.maximum(np.hypot(s.x, s.y - .01), .02) * .12), 0)
    if kind == 'headscarf':                                        # a pale line round the edge and small flowers
        d, _ = s.run(w.line('hat', 'edge'), within=s.of('hat'))
        s.nudge(C, 1.2, s.of('hat') & (np.abs(d - .018) < .004), 0)
        a, u = np.degrees(np.arctan2(s.x, -(s.y - .01))) * .0026, s.z
        q = (np.floor(a / .033) + np.floor(u / .033)) % 2 == 0
        s.nudge(C, 1.4, s.of('hat') & q & (np.hypot(a % .033 - .0165, u % .033 - .0165) < .0065) & (d > .03), 0)
    if 'hatband' in w.names:
        s.paint(D.ramp(look.get('hatband', '#1e1c1c'), 1, 4), 1.6, s.of('hatband'), form=.8, dither=0)
    if look.get('damp', .5):
        s.nudge(C, -.8, s.of('hat', 'brim') & (s.nz > .5) & (s.blotch(.050, 14) > .60), 0)


def shoes(s, w, C, look, kind):
    up = s.of('upper', 'tongue')
    mud = look.get('mud')
    if kind == 'wellingtons':                                      # rubber: one long light down the shin
        g = np.exp(-((s.n @ D.unit(np.array([-.45, -.80, .30])) - 1) / .055) ** 2)
        s.cloth(C, 2.5 + 1.9 * g, up, form=1.0, folds=0, mottle=.15, scale=.06, dither=0)
        hi = s.z[up].max()
        s.nudge(C, 1.0, up & (s.z > hi - .018), 0).nudge(C, -1.0, up & (np.abs(s.z - hi + .024) < .0045), 0)
        s.nudge(C, -.8, up & (np.abs(s.z - .075) < .0045), 0)
    else:
        s.cloth(C, 2.75, up, form=1.05, folds=0, mottle=.3, scale=.055, dither=0)
        toe = up & (s.y < -.165)
        s.nudge(C, .9, toe & (s.nz > .1) & (s.blotch(.020, 3) > .52), 0)
        d, _ = s.run(w.line('upper', 'edge'), within=up)
        s.nudge(C, .7, up & (d < .008), 0)
        if kind != 'slip':                                         # laces, drawn on
            k = up & (s.nz > .25) & (s.y < -.045) & (s.y > -.128) & (np.floor(s.y / .0105) % 2 == 0)
            f = np.abs(np.abs(s.x) - (.098 - .16 * (s.y + .05) * .35)) < .019
            s.paint(D.ramp(look.get('laces', mix(look['shoes'], '#b8ac94', .5))), 3.2, k & f, form=.4, dither=0)
    S = D.ramp(look.get('sole', mix(look['shoes'], '#1c1a18', .5)))
    so = s.of('sole')
    s.cloth(S, 3.2, so, form=.6, folds=0, mottle=.2, dither=0)
    s.line(S, 1.6, so & (np.abs(s.nz) < .6) & (np.abs(s.z - .010) < .0042))
    s.line(S, 1.5, so & (s.nz < -.7) & (np.floor(s.y / .016) % 2 == 0))
    if mud:
        E = D.ramp(mud)
        h = look.get('mud_to', .20)
        for n, m in (('shoe', s.of('upper', 'sole', 'tongue', 'laces')), ('leg', s.of('trousers'))):
            k = m & (s.z + .16 * (s.blotch(.045, 17) - .5) < h * (.62 if n == 'shoe' else 1.0))
            s.paint(E, 2.7 + 1.2 * (s.blotch(.020, 18) - .5), k, form=.7, edge=.4, dither=0)


def trousers(s, w, C, look, kind):
    m = s.of('trousers')
    s.cloth(C, 2.75 + weave(s, kind), m, form=.95, folds=FOLDS.get(kind, 1.2), mottle=.25, dither=0)
    s.cloth(C, 1.2, s.of('hem_in'), form=.5, folds=0, dither=0)
    d, a = s.run(w.line('trousers', 'seam') + w.line('trousers', 'fly'), within=m)
    s.seam(C, d, m, light=.4)
    d, a = s.run(w.line('trousers', 'hem'), within=m)
    s.nudge(C, -.9, m & (np.abs(d - .024) < .004), 0)
    s.nudge(C, -.8, m & (d < .02 + .10 * s.blotch(.05, 15) * look.get('damp', .5)), 0)
    s.nudge(C, .8, m & (s.ny < -.3) & (np.abs(s.z - .435) < .05) & (s.blotch(.035, 9) > .56), 0)


def hair(s, C, names=('hair', 'beard'), shine=1.0):
    v = 2.35 + 1.5 * np.clip((s.z - 1.48) / .10, 0, 1) * np.clip(s.nz + .1, 0, 1) + .55 * (s.blotch(.022, 8) - .5) + .40 * s.nap(9, 3)
    s.paint(C, v, s.of(*names), form=1.0 * shine, contact=1.15, edge=.65, dither=0)


def bag(s, w, C, look):
    s.cloth(C, 2.7, s.of('bag'), form=1.0, folds=0, mottle=.35, scale=.05, edge=.9, dither=0)
    s.cloth(C, 3.1, s.of('bag_flap'), form=1.0, folds=0, mottle=.35, scale=.05, edge=1.1, dither=0)
    s.cloth(C, 2.3, s.of('bag_strap'), form=.8, folds=0, mottle=.1, edge=.6, dither=0)
    s.wear(C, 4.5, amount=.5, where=s.of('bag', 'bag_flap'))


def paint(p, look, who, path=None, tall=1.0, extra=None, density=128, keep=False, apart=None):
    """look: colours by name, and
    weave, hat_kind, shoe_kind, trouser_weave; damp, worn 0..1; mud; bags, lines, stubble (skin);
    face: as faces.eyes(). extra(s, w, R): what only this one has. Material names that end in
    _wet shine (look['wet']). apart: (names, paint(w, those, the others), what to tell w.write): parts that
    have a picture of their own."""
    w = D.Wardrobe(p.parts, p.M)
    on = set(w.names)
    aside = w.of(*apart[0]) if apart else []
    own = [q for q in w.objs if q not in aside and not q.name.endswith('_cut')]
    s = D.Cloth(w, own, density=density, near=aside)
    R = {k: D.ramp(v) for k, v in look.items() if isinstance(v, str) and v.startswith('#') and k not in ('skin',)}
    cold = look.get('cold', False)
    R['skin'] = S = skins(look['skin'], cold)
    bald = look.get('hair') is None
    R['hair'] = H = D.ramp(look['hair'], 3, 3, step=.085) if not bald else None
    T = R.get('trim', D.ramp('#cbbf9f'))
    main = look.get('main', 'coat')
    if main in on:
        coat(s, w, R[main], look.get('weave', 'wool'), look, main)
    if 'collar' in look and 'collar' in on:                         # a collar of other cloth than the coat
        s.cloth(R['collar'], 3.0, s.of('collar'), form=1.0, folds=0, mottle=.3, edge=.8, dither=0)
    if 'inner' in on:
        s.cloth(R.get('inner', D.ramp('#8f8b80')), 2.7, s.of('inner'), form=.9, folds=0, contact=1.5, dither=0)
    if 'button' in on or 'toggle' in on:
        s.paint(T, 3.3, s.of('button', 'toggle'), form=.8, dither=0)
    s.paint(T, 3.6, s.of('buckle'), form=.9, dither=0)
    if 'scarf' in on:
        scarf(s, w, R['scarf'], look)
    if 'bag' in on:
        bag(s, w, R['bag'], look)
    if 'trousers' in on:
        trousers(s, w, R['trousers'], look, look.get('trouser_weave', 'twill'))
    shoes(s, w, R['shoes'], look, look.get('shoe_kind', 'laced'))
    D.skin(s, S, H or S, blush=look.get('blush', mix(look['skin'], '#c8504a' if not cold else '#8a7fc0', .45)), value=2.55, bags=look.get('bags', .5), stubble=look.get('stubble', 0), lines=look.get('lines', 0),
           parts=('head', 'hand', 'chest', 'leg', 'arm'), line=None if bald or look.get('shorn') is False else D.HAIRLINE)
    if H:
        hair(s, H)
    if on & {'hat', 'brim'}:
        hat(s, w, R['hat'], look.get('hat_kind', 'beanie'), look)
    if 'cup' in on:
        B, K = D.ramp('#2b2f36'), R['phones']
        s.paint(B, 3.1, s.of('band', 'pad', 'band_pad'), form=1.0, dither=0)
        s.paint(B, 1.9, s.of('pad') & (np.abs(s.nx) < .5), form=.8, dither=0)
        s.paint(K, 3.0, s.of('cup'), form=1.0, edge=1.0, dither=0)
        r = np.hypot(s.y - .004, (s.z - 1.428) / 1.08)
        s.nudge(K, -1.4, s.of('cup') & (np.abs(r - .030) < .0045) & (np.abs(s.nx) > .6), 0).nudge(K, 1.0, s.of('cup') & (r < .012), 0)
    if 'glasses' in on:
        s.paint(D.ramp(look.get('glasses', '#26303a')), 3.0, s.of('glasses'), form=1.1, edge=.4, dither=0)
    if extra:
        extra(s, w, R)
    name = who + ('_wet' if look.get('wet') else '')
    s.done(name, keep=keep)
    f = dict(iris=('#241712', '#5f4029'), thick=2, lip=mix(look['skin'], '#9a3c36' if not cold else '#7a6a9a', .42))
    f.update(look.get('face', {}))
    brow = f.pop('brow', None) or (mix(H[3], H[2], .4) if H else mix(look['skin'], '#1a1210', .45))
    D.face(w, S, brow, **f)
    if apart:
        apart[1](w, aside, own)
    w.write(path or f'native/assets/models/people/{who}.glb', tall=tall, **(apart[2] if apart else {}))
    return w, s
