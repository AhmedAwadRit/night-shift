"""Everything the player can choose to wear: one file of parts on the people's skeleton, and the list of them.

    python art/people/wardrobe.py            # native/assets/models/people/wardrobe.glb and native/data/looks.json
    python art/people/wardrobe.py data       # only the list: names, prices, colours

clerk.glb stays the clerk as they come. As soon as anything else is chosen the game hides that body and
puts the parts on instead (native/view/guests/wardrobe.gd). A part is a mesh called

    look_<part>_<id>                 look_hat_beanie. A haircut under a hat: look_hair_curls_under_beanie
    look_arms_<bare|rolled|covered>  as much arm as the shirt leaves (`arms` in the list)
    apron_<id>, badge_<id>[_low]     the only ones the floor may ever show. _low: for an apron with no bib

Everything is painted in the first colour of its kind. Another colour is another run of the same number
of steps (PAINT.<kind> in the list), swapped in the picture itself, so shadows keep their own hue."""
import json
import sys

import numpy as np

import wardrobe_cut as W                                                # first: it finds the others
import clerk
import colour
import dress as D
import faces
from faces import mix
from pix import rgb

FILE = 'native/assets/models/people/wardrobe.glb'
LIST = W.ROOT / 'native/data/looks.json'


def item(name, price, night, blurb, **more):
    return dict(name=name, price=price, night=night, blurb=blurb, **more)


PARTS = {
    # No part of its own: native/view/guests/cut.gd takes everything in for her.
    'body': ('Body', {
        'man': item('Man', 0, 1, 'The apron fits.'),
        'woman': item('Woman', 0, 1, 'The apron fits.'),
    }),
    'hair': ('Hair', {
        'short': item('Short', 0, 1, 'As it comes.'),
        'crop': item('Cropped', 0, 1, 'Nothing to hold on to.'),
        'curls': item('Curls', 0, 1, 'After two they do as they like.'),
        'tail': item('Tied back', 0, 1, 'Out of the coffee.', **{'not': ['extra.scarf']}),
        'bald': item('None', 0, 1, 'One thing less before work.'),
        'parted': item('Parted', 15, 2, 'For when the manager comes. Nobody has met the manager.'),
        'bun': item('Bun', 15, 2, 'Holds a pencil, if you have one.'),
        'bob': item('Bob', 25, 4, 'Cut with the good scissors.'),
    }),
    'face': ('Face', {
        'plain': item('Your own', 0, 1, 'Slept until four.'),
        'freckles': item('Freckles', 0, 1, 'From some other summer.'),
        'lashes': item('Lashes', 0, 1, 'The strip lights do the rest.'),
        'stubble': item('Unshaven', 15, 2, 'You were going to do it before work.'),
        'moustache': item('Moustache', 20, 3, 'It gets a look from people in hats.'),
        'beard': item('Beard', 30, 4, 'One evening it was simply there.'),
    }),
    'hat': ('On the head', {
        'visor': item('Visor', 0, 1, 'Comes with the job.', colour='#e4572e'),
        'none': item('Nothing', 0, 1, 'Mind the door frame.'),
        'beanie': item('Knitted cap', 25, 2, 'The heating goes off at one.', colour='#2f5f86'),
        'paper': item('Paper hat', 20, 3, 'Forty to a box. This is the last box.', colour='#e4572e'),
        'bobble': item('Bobble hat', 35, 5, 'Somebody knitted this for somebody.', colour='#8a3f52'),
        'driver': item("Driver's cap", 110, 9, 'From before the company changed its name.', colour='#e0a638'),
    }),
    'glasses': ('Glasses', {
        'none': item('None', 0, 1, 'You can read the small print. You just don\'t.'),
        'round': item('Round', 0, 1, 'They fog up at the fryer.'),
        'square': item('Square', 20, 2, 'Good for stocktaking.'),
        'half': item('Reading', 25, 4, 'To look over, at people.'),
        'shades': item('Dark', 45, 6, 'For when the fridge is open.'),
    }),
    'shirt': ('Shirt', {
        'plain': item('Work shirt', 0, 1, 'Sleeves up. There is a floor to do.', colour='#e6ebe0', arms='rolled'),
        'tee': item('T-shirt', 0, 1, 'It was a free one. Nobody remembers for what.', colour='#7d9a72', arms='bare'),
        'flannel': item('Checked shirt', 30, 2, 'Warm, and it hides gravy.', colour='#b9543f', arms='covered'),
        'rollneck': item('Roll-neck', 40, 4, 'For the walk home.', colour='#46597a', arms='covered'),
        'uniform': item('Old uniform', 95, 8, 'The bus company never asked for it back.', colour='#a9c4d2', arms='rolled'),
    }),
    'trousers': ('Trousers', {
        'plain': item('Slacks', 0, 1, 'They have pockets. That is the best of them.', colour='#2d3b44'),
        'checks': item('Kitchen checks', 25, 2, 'Out of a kitchen that closed.', colour='#8f8a80'),
        'cords': item('Corduroys', 35, 5, 'You can hear them in the aisle.', colour='#6a5138'),
    }),
    'shoes': ('Shoes', {
        'trainers': item('Trainers', 0, 1, 'They used to be for running.', colour='#e9e6da'),
        'slipons': item('Slip-ons', 20, 2, 'No laces to get wet.', colour='#2b2c2e'),
        'boots': item('Work boots', 45, 4, 'Steel in the toes. Tins fall.', colour='#7a4a2e'),
        'slippers': item('Slippers', 35, 7, 'Nobody looks at your feet. Nobody looks up, either.', colour='#a8432f'),
    }),
    'apron': ('Apron', {
        'plain': item('Shop apron', 0, 1, 'With the moon on it.'),
        'waist': item('Half apron', 20, 2, 'For quick hands and slow customers.', low=True),
        'striped': item('Butcher\'s stripe', 30, 3, 'There is no butcher.'),
        'seat': item('Seat cloth', 120, 10, 'Enough for two bus seats, or one of these. Nothing shows on it.'),
    }),
    'badge': ('Badge', {
        'blank': item('Name badge', 0, 1, 'The name has come off.'),
        'smile': item('Smile', 15, 2, 'It does it for you.'),
        'month': item('Of the month', 50, 6, 'There is one of you on nights. You won again.'),
        'inspector': item("Inspector's", 120, 12, 'Enamel. People start looking for their ticket.'),
    }),
    'extra': ('And', {
        'none': item('Nothing', 0, 1, 'That will do.'),
        'pencil': item('Pencil', 15, 2, 'Behind the ear, where you will look last.', **{'not': ['hat.beanie', 'hat.bobble']}),
        'plaster': item('Plaster', 15, 3, 'Kitchen blue. The shelf won.'),
        'gloves': item('Fingerless gloves', 30, 3, 'For the freezer, and for counting change.'),
        'watch': item('Wristwatch', 45, 5, 'It agrees with the clock. One of them is right.', **{'not': ['shirt.flannel', 'shirt.rollneck']}),
        'scarf': item('Scarf', 45, 6, 'Long enough to be found by.', **{'not': ['hair.tail']}),
        'pin': item('Enamel pin', 60, 8, 'A very small bus. It is on time.'),
    }),
}
COLOURS = {
    'skin': ['#d9a47a', '#efc6a2', '#bb8258', '#8d5a3c', '#5f3b2a'],
    'hair': ['#4b392f', '#25211f', '#7d4c2e', '#b5562a', '#d2aa63', '#98968f', '#e3ded3', '#3f8088', '#b25b7b'],
    'hat': ['#e4572e', '#2f7a66', '#2f5f86', '#e0a638', '#8a3f52', '#3a4048', '#ddd6c4'],
    'shirt': ['#e6ebe0', '#a9c4d2', '#d9b25a', '#b9543f', '#7d9a72', '#46597a', '#3d4247', '#c990a2'],
    'trousers': ['#2d3b44', '#6a5138', '#7f7a5e', '#3f5a86', '#5f3a48', '#8f8a80', '#1f2124'],
    'shoes': ['#e9e6da', '#2b2c2e', '#a8432f', '#3f7a68', '#3f6fa0', '#c29a52', '#7a4a2e'],
}
STITCH = '#d6ddd3'                                                      # on the clerk's collar: goes along with the shirt


def run(kind, c):
    """The steps of a colour, as many as the first of its kind has."""
    first = {'skin': clerk.SKIN, 'hair': clerk.HAIR, 'hat': clerk.ORANGE, 'shirt': [*clerk.SHIRT, STITCH], 'trousers': clerk.SLATE, 'shoes': clerk.CANVAS}[kind]
    if c == COLOURS[kind][0]:
        return list(first)
    if kind == 'skin':
        return colour.skins(c)
    if kind == 'shirt':
        r = D.ramp(c, 3, 1, step=.085)
        return [*r, mix(r[3], r[1], .35)]
    return D.ramp(c, *{'hair': (3, 1, .085), 'hat': (3, 2, .080), 'trousers': (2, 3, .070), 'shoes': (3, 1, .090)}[kind])


# ---------------------------------------------------------------- the rail everything hangs on

RAIL, PICTURES = [], {}


def hang(name, w, parts):
    """These parts, painted, are one mesh."""
    for p in parts:
        q = W.copy.copy(p)
        q.name = name
        RAIL.append(q)
        PICTURES[p.stuff] = w.pictures[p.stuff]


def table(new, instead=(), density=128, reach=.13, alone=False):
    """Lay new parts out to be painted, with the rest of the clerk round them for the shadows."""
    names = [n for n in ('sole', 'upper', 'trousers', 'shirt', 'collar', 'apron', 'strap', 'tie', 'head', 'hand') if n not in instead]
    rest = [] if alone else W.own(*names)
    w = D.Wardrobe([*new, *rest], W.M)
    return w, D.Cloth(w, new, density=density, near=rest, reach=reach)


# ---------------------------------------------------------------- skin

FACES = {
    'plain': dict(clerk.FACE),
    'freckles': dict(iris=('#1f2f22', '#5f8f5f'), thick=2, mild=1),
    'lashes': dict(iris=('#1b2733', '#4f7fa3'), thick=2, mild=0, big=1, red=.62),
    'stubble': dict(clerk.FACE, heavy=1),
    'moustache': dict(iris=('#241712', '#6b5230'), thick=2, mild=2),
    'beard': dict(iris=('#20201c', '#5d6b5a'), thick=2, mild=0),
}


def head(kind, tone):
    """One face in one skin. Returns the table and its parts."""
    S = run('skin', tone)
    base = tone == COLOURS['skin'][0]
    f = dict(FACES[kind])
    red = f.pop('red', .42)
    f['lip'] = '#b06a52' if base and red == .42 else mix(tone, '#9a3c36', red)
    extra = W.beard(kind == 'moustache') if kind in ('moustache', 'beard') else []
    new = [*W.own('head', 'chest'), *extra]
    parts = [*new, *W.own('eyes_cut', 'mouth_cut')]                     # those two have sheets of their own: faces.py
    rest = W.own('trousers', 'shirt', 'collar')
    w = D.Wardrobe([*parts, *rest], W.M)
    s = D.Cloth(w, new, near=rest)
    D.skin(s, S, clerk.HAIR, value=2.6, bags={'plain': .9, 'stubble': 1.3, 'lashes': .1}.get(kind, .5), stubble=.9 if kind == 'stubble' else 0,
           blush='#d08a6a' if base else mix(tone, '#c8504a', .45), parts=('head', 'chest'))
    bare = s.of('head') & (s.y > .01) & (s.z > 1.35) & (np.abs(s.x) < .125)     # nobody sees it until the hair is off: no specks
    s.pix.a[bare & (s.pix.a[..., :3] == rgb(S[1])[:3]).all(-1), :3] = rgb(S[2])[:3]
    if kind == 'freckles':
        x, z = np.abs(s.x), s.z
        k = s.of('head') & (s.ny < .1) & (np.hypot((x - .050) / .042, (z - 1.408) / .022) < 1)
        s.nudge(S, -1, k & (s.blotch(.0085, 4) > .68), 0)
    if kind == 'lashes':
        s.tinge(mix(tone, '#c8504a', .5), .35, s.of('head') & (s.ny < .2) & (np.hypot((np.abs(s.x) - .066) / .026, (s.z - 1.398) / .015) < 1))
    clerk.paint_hair(s, ('beard',))
    s.done('skin_' + kind)
    D.face(w, S, clerk.HAIR[3], **f)
    for p in parts[len(new):]:
        was = p.name
        p.stuff = f'{was}_{kind}'
        w.pictures[p.stuff] = w.pictures.pop(was)
    return w, parts


def arms(length, tone):
    w, s = table(W.hands(length), instead=('hand', 'head'))
    D.skin(s, run('skin', tone), clerk.HAIR, value=2.6, parts=('hand',))
    s.done('skin_arms_' + length)
    return w, s.objs


def skins():
    """Every face and length of arm in the first tone; and what becomes of each colour in the others."""
    first, *others = COLOURS['skin']
    todo = [(f'look_face_{k}', head, k) for k in FACES] + [(f'look_arms_{k}', arms, k) for k in ('rolled', 'bare', 'covered')]
    swap = {c: {} for c in others}
    own_hair = {rgb(c) for c in clerk.HAIR}
    for name, make, k in todo:
        w, parts = make(k, first)
        hang(name, w, parts)
        for c in others:
            w2, parts2 = make(k, c)
            for a, b in zip(parts, parts2):
                A, B = (x.pictures[p.stuff].a for x, p in ((w, a), (w2, b)))
                m = np.ones(A.shape[:2], bool)
                pairs, n = np.unique(np.concatenate([A[m][:, :3], B[m][:, :3]], 1), axis=0, return_counts=True)
                for q, i in zip(pairs, n):
                    old, new = tuple(int(v) for v in q[:3]), tuple(int(v) for v in q[3:])
                    if old not in own_hair:
                        swap[c].setdefault(old, {}).setdefault(new, 0)
                        swap[c][old][new] += int(i)
    hexa = lambda c: '#%02x%02x%02x' % c
    olds = sorted({o for c in others for o, v in swap[c].items() if any(n != o for n in v)})
    split = sum(sum(v.values()) - max(v.values()) for c in others for v in swap[c].values())
    total = sum(sum(v.values()) for c in others for v in swap[c].values())
    print(f'skin: {len(olds)} colours change with it; {split} pixels of {total} take a neighbour\'s step')
    runs = {first: [hexa(o) for o in olds]}
    for c in others:
        runs[c] = [hexa(max(swap[c].get(o, {o: 1}).items(), key=lambda v: v[1])[0]) for o in olds]
    return runs


# ---------------------------------------------------------------- hair and hats

def hairs():
    for kind in W.HAIR:
        ps = W.hair(kind, 'none')
        w, s = table(ps, instead=('apron', 'strap', 'tie', 'sole', 'upper', 'trousers'))
        if kind == 'curls':                                             # soft, or it is a heap of stones
            s.paint(clerk.HAIR, 1.7 + 1.3 * np.clip((s.z - 1.48) / .13, 0, 1) + 1.5 * (s.blotch(.011, 8) - .5) + .5 * s.nap(2, 5), s.of('hair'), form=.8, contact=.6, edge=0, dither=.1)
        else:
            clerk.paint_hair(s)
        s.paint(D.ramp('#a8432f'), 3.0, s.of('hair_tie'), form=1.0, dither=0)
        s.done('hair_' + kind)
        hang('look_hair_' + kind, w, ps)
        for hat in PARTS['hat'][1]:
            if hat != 'none':
                q = W.hair(kind, hat, like=ps)
                w2 = D.Wardrobe(q, W.M)
                w2.pictures = w.pictures
                for p in q:
                    p.stuff = 'hair_' + kind
                hang(f'look_hair_{kind}_under_{hat}', w2, q)


NAVY = D.ramp('#2c3852')
BRASS = ['#4a3312', '#7d5a20', '#b58a35', '#e0b95a', '#f8e3a0']
BLACK = ['#0b0d10', '#15181c', '#22272d', '#3a4249', '#6d7a82', '#b4c3c8']


def hat_(kind):
    O = clerk.ORANGE
    ps = W.hat(kind)
    w, s = table(ps, instead=('apron', 'strap', 'tie', 'sole', 'upper', 'trousers'))
    of = s.of
    if kind == 'visor':
        clerk.paint_visor(s, w)
    elif kind in ('beanie', 'bobble'):
        t = colour.weave(s, 'knit')
        hi = np.clip((s.z - 1.50) / .12, 0, 1)
        s.cloth(O, 2.55 + .5 * hi + t, of('hat'), form=1.05, folds=0, mottle=.3, contact=1.3, dither=0)
        s.cloth(O, 3.5 + t, of('turnup'), form=.9, folds=0, dither=0)
        if kind == 'bobble':
            bars = of('hat') & (np.abs((s.z - 1.545 + .14 * s.y) % .060 - .030) < .008)
            s.cloth(D.ramp('#e9dfc8'), 3.0 + t * .7, bars, form=1.0, folds=0, dither=0)
            s.cloth(D.ramp('#e9dfc8'), 3.0 + .5 * s.nap(2, 4), of('bobble'), form=1.2, folds=0, dither=0)
    elif kind == 'paper':
        P = ['#9a917c', '#c4bba6', '#e2dbc9', '#f4efe2', '#fffdf4']
        s.cloth(P, 2.7, of('hat'), form=1.0, folds=0, mottle=.15, contact=1.2, dither=0)
        s.cloth(P, 3.0, of('hat_cuff'), form=.9, folds=0, mottle=.1, edge=.8, dither=0)
        m = of('hat_cuff') & (s.open > .25)
        d, a = s.run(w.line('hat_cuff', 'edge'), within=of('hat_cuff'))
        lo = of('hat_cuff') & (np.hypot(s.x, s.y) > 0)
        s.line(O, 3, lo & (d > .012) & (d < .021))
        s.line(O, 2, lo & (d > .027) & (d < .0345))
        s.nudge(P, -1, of('hat') & (np.abs(s.x) < .004), 0)              # the fold along the top
    else:
        s.cloth(NAVY, 3.0 + colour.weave(s, 'twill'), of('hat'), form=1.05, folds=0, mottle=.3, contact=1.2, dither=0)
        s.cloth(NAVY, 1.6, of('hatband'), form=.9, folds=0, mottle=.1, dither=0)
        s.line(O, 3, of('hatband') & (np.abs(s.lo - s.hi) < 1.01) & (s.lo > .9))
        s.paint(O, 3.1, of('piping'), form=.7, edge=0, dither=0)
        sh = np.exp(-((s.x + .020) / .016) ** 2)
        s.paint(BLACK, 1.5 + 2.6 * sh * (s.nz > 0), of('brim'), form=.7, edge=.9, dither=0)
        s.paint(BRASS, 2.6, of('cap_badge'), form=1.3, edge=.6, dither=0)
        m = of('cap_badge')
        c = [(v[m].min() + v[m].max()) / 2 for v in (s.x, s.z)]
        s.paint(['#0f3d33', '#1b6350', '#2f8a6e'], 1.3, m & (np.hypot(s.x - c[0], s.z - c[1]) < .0095), form=.5, edge=0, dither=0)
    s.done('hat_' + kind)
    hang('look_hat_' + kind, w, ps)


# ---------------------------------------------------------------- clothes

def weft(s):
    """Where each pixel is on the cloth, across and down, in pixels."""
    Y, X = np.mgrid[:s.h, :s.w]
    return X, Y


def shirt(kind):
    R = clerk.SHIRT
    ps = {'plain': lambda: W.own('shirt', 'cuff_in', 'roll', 'placket', 'button', 'collar'), 'uniform': lambda: W.own('shirt', 'cuff_in', 'roll', 'placket', 'button', 'collar') + W.epaulettes_and_tie(),
          'flannel': W.flannel, 'rollneck': W.rollneck, 'tee': W.tee}[kind]()
    w, s = table(ps, instead=('shirt', 'collar'))
    of = s.of
    X, Y = weft(s)
    clerk.paint_shirt(s, w)
    if kind == 'uniform':
        s.cloth(NAVY, 3.0, of('bar'), form=1.0, folds=0, mottle=.1, edge=1.0, dither=0)
        s.paint(BRASS, 2.8, of('bar_button'), form=1.0, dither=0)
        s.cloth(NAVY, 2.9, of('necktie'), form=1.0, folds=0, mottle=.1, edge=.9, dither=0)
        k = of('necktie') & (s.z < 1.155) & ((np.floor((s.z + .8 * s.x) * 128) % 7) < 2)
        s.paint(['#8f7434', '#c9a64e', '#ead08a'], 1.2, k, form=.5, edge=.3, dither=0)
    if kind == 'flannel':
        s.cloth(R, 2.9 + .22 * s.nap(2, 6), of('cuff'), form=.9, folds=.5, mottle=.1, dither=0)
        m = of('shirt', 'collar', 'cuff', 'placket')
        a, b = X % 20, Y % 20
        s.nudge(R, -1, m & (a < 10), 0).nudge(R, -1, m & (b < 10), 0)
        s.nudge(R, 1, m & ((a == 14) | (a == 15) | (b == 14) | (b == 15)), 0)
    if kind == 'rollneck':
        t = colour.weave(s, 'cord') * .8
        s.cloth(R, 2.85 + .55 * colour.weave(s, 'knit'), of('shirt'), form=1.05, folds=1.0, mottle=.15, dither=0)
        for k in ('seam', 'arm'):
            d, _ = s.run(w.line('shirt', k), within=of('shirt'))
            s.seam(R, d, of('shirt'), dark=-.7, light=.2)
        s.cloth(R, 2.9 + t, of('ribbing', 'roll_neck'), form=1.15, folds=0, mottle=.1, edge=.8, dither=0)
    if kind == 'tee':
        s.cloth(R, 2.1, of('ribbing'), form=.8, folds=0, mottle=.1, edge=.5, dither=0)
    s.done('shirt_' + kind)
    hang('look_shirt_' + kind, w, ps)


def trousers(kind):
    R = clerk.SLATE
    ps = W.own('trousers', 'hem_in', 'back_pocket', 'belt', 'loop') if kind != 'cords' else [*W.cords(), *W.own('belt', 'loop', 'back_pocket')]
    w, s = table(ps, instead=('trousers',))
    of = s.of
    X, Y = weft(s)
    clerk.paint_trousers(s, w)
    if kind == 'checks':
        m = of('trousers', 'back_pocket')
        s.nudge(R, .8, m, 0)
        s.nudge(R, -1, m & (X % 12 < 6), 0).nudge(R, -1, m & (Y % 12 < 6), 0)
    if kind == 'cords':
        s.cloth(R, 2.25 + .7 * np.where(X % 3 == 0, -1.0, .25), of('trousers'), form=1.0, folds=1.2, mottle=.25, dither=0)
        d, _ = s.run(w.line('trousers', 'seam') + w.line('trousers', 'fly'), within=of('trousers'))
        s.seam(R, d, of('trousers'), light=.3)
        s.nudge(R, .8, of('trousers') & (s.ny < -.3) & (np.abs(s.z - .435) < .05) & (np.abs(np.abs(s.x) - .10) < .045) & (s.blotch(.035, 9) > .45), 0)
        s.cloth(R, 2.7 + .6 * np.where(X % 3 == 0, -1.0, .25), of('turnup'), form=1.0, folds=.4, mottle=.2, edge=1.0, dither=0)
        s.cloth(R, 2.3 + .6 * np.where(X % 3 == 0, -1.0, .25), of('back_pocket'), form=1.0, folds=.3, edge=.9, dither=0)
    s.done('trousers_' + kind)
    hang('look_trousers_' + kind, w, ps)


def shoes_(kind):
    R = clerk.CANVAS
    ps = {'trainers': lambda: W.own('sole', 'upper'), 'boots': W.boots, 'slippers': W.slippers, 'slipons': W.slipons}[kind]()
    w, s = table(ps, instead=('sole', 'upper'))
    of = s.of
    X, Y = weft(s)
    up, so = of('upper'), of('sole')
    if kind == 'trainers':
        clerk.paint_trainers(s, w)
    else:
        S = D.ramp({'boots': '#3a322b', 'slippers': '#5a4636', 'slipons': '#e2d9c0'}[kind])
        s.cloth(S, 3.2, so, form=.6, folds=0, mottle=.2, dither=0)
        s.line(S, 1.4, so & (np.abs(s.nz) < .6) & (np.abs(s.z - .010) < .0042))
        s.line(S, 1.5, so & (s.nz < -.7) & (np.floor(s.y / .016) % 2 == 0))
        s.cloth(D.ramp('#77736c'), 3.0 + .5 * colour.weave(s, 'knit'), of('sock'), form=.8, folds=0, dither=0)
    if kind == 'boots':
        s.cloth(R, 2.7, up, form=1.1, folds=0, mottle=.35, scale=.05, dither=0)
        s.nudge(R, .9, up & (s.y < -.165) & (s.nz > .1) & (s.blotch(.020, 3) > .5), 0)
        d, _ = s.run(w.line('sole', 'edge') or w.line('upper', 'edge'), within=up)
        s.nudge(R, -1, up & (np.abs(s.y + .150 - .05 * np.abs(np.abs(s.x) - .12)) < .0042) & (s.nz > -.2), 0)      # the toe cap's seam
        tie = up & (s.nz > .2) & (s.y < -.040) & (s.y > -.125)
        row = ((s.y + .125) * 128) % 3
        mid = np.abs(np.abs(s.x) - .1105 - .02 * (s.y + .08)) < .022
        s.flat('#3b2413', tie & mid & (row < 1)).flat('#d3b25f', tie & mid & (row >= 1))
    if kind == 'slippers':
        s.cloth(R, 2.8 + .2 * s.nap(2, 8), up, form=1.1, folds=0, mottle=.15, scale=.05, dither=0)
        s.nudge(R, -1, up & (X % 8 < 3), 0).nudge(R, -1, up & (Y % 8 < 3), 0)
        s.paint(['#b0913f', '#dcbf6a'], 1, up & ((X % 8 == 5) | (Y % 8 == 5)), form=.4, edge=0, dither=0)
        s.cloth(D.ramp('#e2d8c2'), 3.0 + .7 * s.nap(2, 9), of('fluff'), form=1.1, folds=0, dither=0)
    if kind == 'slipons':
        s.cloth(['#8b8474', '#b5ae9c', '#d6d0be', '#ece7d8', '#fbf8ee'], 2.9, up, form=.8, folds=0, mottle=.1, dither=0)
        s.cloth(R, 2.8, up & ((X // 3 + Y // 3) % 2 == 0), form=.9, folds=0, mottle=.1, dither=0)
        s.cloth(R, 2.7, up & (s.z < .040), form=.9, folds=0, mottle=.1, dither=0)
    s.done('shoes_' + kind)
    hang('look_shoes_' + kind, w, ps)


# ---------------------------------------------------------------- small things

def glasses(kind):
    ps = W.glasses(kind)
    w, s = table(ps, instead=('apron', 'strap', 'tie', 'sole', 'upper', 'trousers', 'shirt'), reach=.03)
    s.paint(D.ramp({'round': '#a8803c', 'square': '#23282e', 'half': '#7a4526', 'shades': '#1d2024'}[kind]), 3.1, s.of('glasses'), form=1.1, edge=.4, contact=.5, dither=0)
    if kind == 'half':
        s.nudge(D.ramp('#7a4526'), 1.2, s.of('glasses') & (s.blotch(.010, 3) > .6), 0)
    m = s.of('lens')
    s.paint(['#0c1013', '#141b1f', '#22303a'], .9, m, form=.5, edge=0, contact=0, dither=0)
    s.paint(['#4d6c74', '#86a9ac'], .6, m & (np.abs(((np.abs(s.x) - .051) - (s.z - 1.473) + .010) % 1) < .0055), form=.2, edge=0, contact=0, dither=0)
    s.done('glasses_' + kind)
    hang('look_glasses_' + kind, w, ps)


def middle(s, m):
    """Across and up from the middle of something small, in its own plane, -1 to 1."""
    P = np.stack([s.x, s.y, s.z], -1)
    q = P[m]
    c = (q.min(0) + q.max(0)) / 2
    n = D.unit(s.n[m].sum(0))
    side = D.unit(np.cross([0, 0, 1.0], n))
    a, b = (P - c) @ side, (P - c) @ np.cross(n, side)
    return a / max(a[m].max(), 1e-6), b / max(b[m].max(), 1e-6)


def extra(kind):
    ps = getattr(W, kind)()
    w, s = table(ps, density=256 if kind == 'pin' else 128, instead=('hand',) if kind == 'gloves' else (), reach=.05)
    of = s.of
    if kind == 'pencil':
        s.paint(['#7a4f14', '#b98224', '#e6b23a', '#f8d774'], 1.9, of('pencil'), form=.9, dither=0)
        s.paint(['#a8783f', '#d9ae74', '#f0d3a4'], 1.3, of('pencil_tip'), form=.7, edge=0, dither=0)
        s.flat('#23262a', of('pencil_tip') & (s.y < s.y[of('pencil_tip')].min() + .007))
        s.paint(['#8f4a50', '#cf7f86', '#eeb0b2'], 1.2, of('pencil_end'), form=.7, edge=0, dither=0)
    elif kind == 'plaster':
        s.paint(['#1c4f86', '#2f78b8', '#4f9fdc', '#86c6f0'], 1.9, of('plaster'), form=.9, edge=.3, contact=.3, dither=0)
        s.nudge(['#1c4f86', '#2f78b8', '#4f9fdc', '#86c6f0'], 1, of('plaster') & (np.abs(s.x) < .014), 0)
    elif kind == 'gloves':
        C = D.ramp('#7a3f4e')
        s.cloth(C, 3.0 + .8 * colour.weave(s, 'knit'), of('glove'), form=1.05, folds=0, mottle=.2, edge=.7, dither=0)
    elif kind == 'watch':
        s.paint(clerk.LEATHER, 2.1, of('watch_strap'), form=.9, dither=0)
        s.paint(BLACK, 4.1, of('watch'), form=.8, dither=0)
        m = of('watch') & (s.nx > .55)
        a, b = middle(s, m)
        r = np.hypot(a, b)
        s.flat('#f3ecd8', m & (r < .80))
        s.flat('#23262a', m & (r < .80) & ((np.abs(a) < .17) & (b > -.1) & (b < .6) | (np.abs(b) < .17) & (a > -.1) & (a < .45)))
    elif kind == 'scarf':
        C = D.ramp('#2f7a66')
        v = colour.weave(s, 'knit') * .8
        s.cloth(C, 3.0 + v, of('scarf'), form=1.1, folds=0, mottle=.2, edge=.8, dither=0)
        for k, p in enumerate(s.objs):
            if p.name == 'scarf' and 'along' not in p.lines:
                q = s.ob == k
                z0 = s.z[q].min()
                s.cloth(D.ramp('#e9dfc8'), 2.9 + v, q & (np.abs((s.z - z0 - .030) % .052 - .004) < .0095) & (s.z < z0 + .125), form=.9, folds=0, dither=0)
        s.paint(D.ramp('#e9dfc8'), 3.2, of('fringe'), form=.4, dither=0)
    elif kind == 'pin':
        m = of('pin')
        s.paint(BRASS, 2.5, m, form=1.0, dither=0)
        a, b = middle(s, m)
        face = m & (np.hypot(a, b) < .86)
        s.flat('#e9e2cc', face)
        bus = face & (np.abs(a) < .62) & (b < .46) & (b > -.34)
        s.flat('#b23a2a', bus).flat('#7fb0c4', bus & (b > .08) & (b < .36) & (np.abs(a) < .50) & (np.abs(np.abs(a) - .18) > .07))
        s.flat('#23262a', face & (b <= -.30) & (b > -.56) & (np.abs(np.abs(a) - .36) < .14))
    s.done('extra_' + kind)
    hang('look_extra_' + kind, w, ps)


# ---------------------------------------------------------------- aprons and badges

def weave_apron(kind):
    G = clerk.GREY

    def striped(s):
        m = s.of('apron')
        s.nudge(G, 1, m, 0)
        s.nudge(G, -6, m & (np.floor(s.x * 128 + 803) % 12 < 5), 0)     # as wide as the game can show

    def seat(s):
        """Small upright blocks in staggered rows, every other row paler: it holds on a skirt that flares."""
        m = s.of('apron', 'ap_pocket')
        row = np.floor(s.z / .100 + 40.4)
        a, b = (s.x / .082 + 40.5 + .5 * (row % 2)) % 1, (s.z / .100 + 40.4) % 1
        k = m & (a < .60) & (b < .66)
        s.nudge(G, -6, m, 0)
        s.nudge(G, 7, k & (row % 2 == 0), 0).nudge(G, 3, k & (row % 2 == 1), 0)
    return {'striped': striped, 'seat': seat}.get(kind)


def apron(kind):
    ps = W.apron({'seat': 'moquette', 'striped': 'plain'}.get(kind, kind))
    rest = W.own('sole', 'upper', 'trousers', 'shirt', 'collar', 'head', 'hand')
    w = D.Wardrobe([*ps, *rest], W.M)
    ap, bits = [p for p in ps if p.name not in clerk.THINGS], [p for p in ps if p.name in clerk.THINGS]
    clerk.paint_apron(w, ap, bits, rest, pattern=weave_apron(kind), name='_' + kind)
    hang('apron_' + kind, w, ps)


def badge(kind):
    for low in (False, True):
        ps = W.badge(kind, low)
        w, s = table(ps, density=128 if kind == 'blank' else 256, reach=.03)
        m = s.of('badge')
        if kind == 'blank':
            s.flat('#fffbe8', m).flat('#d8cfb8', m & (s.lo < .95)).flat('#c9c0a8', m & (s.z < s.z[m].min() + .010))
        else:
            a, b = middle(s, m)
            r = np.hypot(a, b)
            if kind == 'smile':
                s.paint(['#a06c12', '#d69a1e', '#f4c63a', '#fde58a'], 2.0, m, form=.8, edge=.4, contact=.3, dither=0)
                s.flat('#2a2115', m & (np.abs(np.abs(a) - .34) < .11) & (np.abs(b - .26) < .20))
                s.flat('#2a2115', m & (np.abs(np.hypot(a, b + .02) - .56) < .11) & (b < -.14))
            if kind == 'month':
                s.paint(BRASS, 2.9, m, form=1.1, edge=.5, contact=.3, dither=0)
                s.flat('#fbf0c4', m & (r < .22))
            if kind == 'inspector':
                s.paint(BRASS, 2.8, m, form=1.0, edge=.3, contact=.3, dither=0)
                k = m & (np.abs(a) < .74) & (b < .70) & (b > -.95 + .9 * np.abs(a))
                s.paint(['#0c3a30', '#15594a', '#237a64', '#4fa68c'], 1.5, k, form=.6, edge=0, contact=.2, dither=0)
                s.flat('#f0e6c8', k & (np.abs(b - .12) < .15))
                s.flat('#a63a2a', k & (np.hypot(a, b - .12) < .24))
        s.done(f'badge_{kind}' + ('_low' if low else ''))
        hang(f'badge_{kind}' + ('_low' if low else ''), w, ps)


# ---------------------------------------------------------------- all of it

def write_list(skin=None):
    old = json.loads(LIST.read_text(encoding='utf8')) if LIST.exists() else {}
    paint = {k: {c: run(k, c) for c in COLOURS[k]} for k in ('hair', 'hat', 'shirt', 'trousers', 'shoes')}
    paint['skin'] = skin or old['PAINT']['skin']
    # where a head has no hair, its scalp was painted as hair: that much darker skin instead
    paint['scalp'] = {c: [S[i] for i in (2, 2, 3, 3, 4)] for c in COLOURS['skin'] for S in [run('skin', c)]}
    data = {'PARTS': {k: {'name': n, 'of': v} for k, (n, v) in PARTS.items()}, 'COLOURS': COLOURS, 'PAINT': paint}
    data = {**data, **{k: v for k, v in old.items() if k not in data}}                              # COLOUR_NAMES are written by hand in there
    t = json.dumps(data, ensure_ascii=False, indent='\t')
    import re
    t = re.sub(r'\[\s+((?:"[^"]*",?\s*)+)\]', lambda m: '[' + ' '.join(m[1].split()) + ']', t)                      # short lists on one line
    LIST.write_text(t + '\n', encoding='utf8', newline='\n')
    print('wrote', LIST.relative_to(W.ROOT).as_posix(), {k: len(v) for k, (_, v) in PARTS.items()})


def main():
    skin = skins()
    hairs()
    for make, kind in ((hat_, 'hat'), (shirt, 'shirt'), (trousers, 'trousers'), (shoes_, 'shoes'), (glasses, 'glasses'), (extra, 'extra'), (apron, 'apron'), (badge, 'badge')):
        for k in PARTS[kind][1]:
            if k != 'none':
                make(k)
    w = D.Wardrobe([], W.M)
    w.objs, w.pictures = RAIL, PICTURES
    w.write(FILE, {n: [n] for n in dict.fromkeys(p.name for p in RAIL)}, tint={k: '#e4572e' for k in PICTURES if k.startswith('tint_apron')})
    write_list(skin)


if __name__ == '__main__':
    write_list() if 'data' in sys.argv else main()
