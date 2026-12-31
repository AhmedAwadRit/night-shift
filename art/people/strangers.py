"""Everybody who is only waiting for a bus: people/person_1.glb, person_2.glb … the game takes as many as there are.

    python art/people/strangers.py 1 2 3            # or 1-8
    python art/people/strangers.py 1-8 look=C:/x    # cut only, a quick sheet of each

Nothing odd about any of them and nothing bright: that is for the others. The first ones are chosen by hand;
from there on the number throws the dice, with the odds in docs/native/CHARACTER_ROSTER.md."""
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

COATS = '#3b4757 #8f8674 #646b6e #565b45 #5b4a3f #573c40 #44565b #343a40 #77705f #4d5a4c'.split()
TRIM = '#cbbf9f #2a2b2e #a89870 #90979a'.split()
LEGS = '#2c313a #3b3733 #454b4f #33302f #51493d'.split()
SHOES = '#231f1e #3a2a20 #2d3034 #4c4440'.split()
SKIN = '#f0cba4 #e3b088 #c98f63 #a96f47 #7d4e32 #5b3826 #f4d8bd #d39e74'.split()
HAIR = '#2a211d #4a3326 #6e4a2c #9a7146 #8f8b88 #d8d4cd #1d1c22 #7a3d25'.split()

HAND = {
    1: dict(coat='overcoat', colour=2, trim=1, legs=0, shoes=0, skin=1, hair=4, cut='short', head='worn', hat='flat_cap', hat_colour=8, scarf=5, lines=.8, tall=1.02),
    2: dict(coat='raincoat', colour=1, trim=2, legs=2, shoes=1, skin=6, hair=2, cut='bob', head='soft', bag=4, tall=.965),
    3: dict(coat='parka', colour=0, trim=0, legs=1, shoes=3, skin=4, hair=6, cut='crop', head='round', hat='beanie', hat_colour=5, tall=1.0, beard=True),
    4: dict(coat='jacket', colour=4, trim=1, legs=2, shoes=3, skin=3, hair=6, cut=None, head='square', beard=True, tall=1.055, build='broad', bag=2),
    5: dict(coat='overcoat', colour=5, trim=2, legs=1, shoes=0, skin=2, hair=4, cut='back', head='button', hat='headscarf', hat_colour=1, bag=7, tall=.94, lines=1.0),
    6: dict(coat='raincoat', colour=6, trim=3, legs=0, shoes=2, skin=0, hair=1, cut='short', head='long', hood=True, glasses='round', tall=1.03),
    7: dict(coat='jacket', colour=3, trim=0, legs=0, shoes=3, skin=5, hair=6, cut='curly', head='sharp', scarf=8, tall=.98),
    8: dict(coat='overcoat', colour=7, trim=3, legs=3, shoes=1, skin=7, hair=0, cut='bun', head='plain', glasses='square', scarf=1, tall=.99),
}


def roll(n):
    """Somebody by number."""
    if n in HAND:
        return HAND[n]
    r = np.random.default_rng(7000 + n)
    pick = lambda kinds, odds: kinds[r.choice(len(kinds), p=np.array(odds) / sum(odds))]
    k = dict(coat=pick(['overcoat', 'raincoat', 'parka', 'jacket'], [2, 2, 1, 1]), colour=int(r.integers(10)), trim=int(r.integers(4)), legs=int(r.integers(5)), shoes=int(r.integers(4)),
             skin=int(r.integers(8)), hair=int(r.integers(8)), cut=pick(['short', 'parted', 'crop', 'bob', 'bun', 'curly', 'long', None], [2, 1, 1, 3, 1, 1.4, 1.4, 1]),
             head=pick(['plain', 'soft', 'round', 'long', 'square', 'sharp', 'worn', 'button'], [1] * 8), tall=float(np.round(r.uniform(.94, 1.065), 3)))
    hat = pick([None, 'beanie', 'bucket', 'flat_cap', 'headscarf', 'hood', 'cap'], [4, 1, 1, 1, 1, 1, 1])
    if hat == 'hood' and k['coat'] in ('raincoat', 'parka'):
        k['hood'] = True
    elif hat and hat != 'hood':
        k.update(hat=hat, hat_colour=(k['colour'] + int(r.integers(2, 9))) % 10)
    if r.random() < .26 and not k.get('hood'):
        k['scarf'] = (k['colour'] + int(r.integers(2, 9))) % 10
    if r.random() < .24:
        k['glasses'] = pick(['round', 'square'], [1, 1])
    if r.random() < .38:
        k['bag'] = int(r.integers(10))
    if k['cut'] in ('short', 'parted', 'crop', None) and r.random() < .33:
        k['beard'] = True
    if k['hair'] in (4, 5) or r.random() < .2:
        k['lines'] = .8
    return k


def overcoat(p, k):
    p.top('coat', ease=.036, shoulder=.022, wide=.028, neck=(.092, .096), hem=.260, flare=.075, taper=.14, tail=(.01, 0, 0, .01, .01), sleeve=(.094, .084, .072), past=.030, oval=(1.12, .84), rows=14,
          gap=.018, stiff=.84, squash=.6, grow=(1.04, 1.03), arm=(1.03, 1.12), near=.010)
    p.inside(rows=8, step=2)
    p.storm(r0=6.0, c0=-.9, c1=1.3, thick=.011)
    p.lapels(to=6.2, wide=.092)
    if not k.get('scarf'):
        p.fold_collar(gap=2.6, stand=.034, fall=.070, point=.082, spread=.034)
    p.flaps(x=.130, z=.70, w=.128, h=.052, turn=5)
    p.cuffs(long=1.5)
    p.buttons((7.2, 9.8, 12.4, 15.0), across=.85, r=.015)


def raincoat(p, k):
    p.top('coat', ease=.036, shoulder=.018, wide=.024, neck=(.090, .094), hem=.34, flare=.130, taper=.06, tail=(0, 0, 0, .01, .01), sleeve=(.092, .086, .076), past=.040, oval=(1.12, .84), rows=13,
          gap=.018, stiff=.90, squash=.5, grow=(1.03, 1.02), arm=(1.02, 1.12), near=.010)
    p.inside(rows=8, step=2)
    p.storm(c0=-1.0, c1=1.4, thick=.012)
    p.flaps(x=.125, z=.70, w=.130, h=.050, turn=10, thick=.011, lift=.008)
    p.cuffs(long=1.5, thick=.009)
    p.buttons((3.2, 7.0, 10.6, 14.2), across=.95, r=.013)
    if not k.get('hood'):
        p.hood_down(deep=.150, bulge=.060)


def parka(p, k):
    p.top('coat', ease=.046, shoulder=.022, wide=.020, neck=(.090, .094), hem=.50, flare=.030, taper=.08, tail=(0, 0, .005, .015, .02), sleeve=(.092, .084, .066), past=.040, oval=(1.14, .82), rows=11,
          gap=.020, stiff=.80, squash=.6, grow=(1.05, 1.06), arm=(1.02, 1.17), near=.010, cords=[(8, .93, (1, 1, 0))])
    p.inside(rows=6, step=2)
    p.storm(c0=-1.1, c1=1.5, thick=.012)
    p.patch_pockets(x=.108, z=.690, w=.128, h=.140, thick=.014)
    p.cuffs(long=1.45)
    p.buttons((3.4, 6.2, 9.0, 11.8), across=.95, r=.014)
    if not k.get('hood'):
        p.tall_collar(high=.060, gap=.8, lean=.014, thick=.012, dip=.15)
        p.hood_down(deep=.150, bulge=.066)


def jacket(p, k):
    p.top('coat', ease=.032, shoulder=.020, wide=.024, neck=(.088, .092), hem=.640, flare=.006, taper=.12, tail=(0, 0, .004, .008), sleeve=(.090, .082, .064), past=.030, oval=(1.12, .84), rows=9,
          gap=.016, stiff=.78, squash=.6, grow=(1.05, 1.07), arm=(1.03, 1.16), near=.009, cords=[(-1, .94, (1, 1, 0))])
    p.inside(rows=3, step=1)
    p.ribbed(hem=1.2, cuff=1.5, thick=.008)
    p.storm(r1=p.tr.rows - 1.25, c0=-.8, c1=1.1, thick=.010)
    p.flaps(x=.118, z=.770, w=.110, h=.030, turn=16, thick=.009, lift=.004)
    p.buttons((2.6, 5.6, 8.6), across=.60, r=.013)
    if not k.get('scarf'):
        p.fold_collar(gap=1.2, stand=.028, fall=.056, point=.066, spread=.026)


COAT = dict(overcoat=(overcoat, 'wool', .37), raincoat=(raincoat, 'oilskin', .46), parka=(parka, 'twill', .60), jacket=(jacket, 'cotton', .72))
UNDER = {'curly': 'back', 'bun': 'back', None: None}                   # what is left of a haircut under a hat


def stranger(n):
    k = roll(n)
    p = T.Somebody(k.get('build', 'plain'))
    p.shoes('boot' if k['coat'] == 'raincoat' else 'laced')
    make, weave, hidden = COAT[k['coat']]
    p.trousers(hidden=hidden, hem=.070, long=1.06, bottom=.125)
    make(p, k)
    p.head(k['head'], chest=True)
    cut, hat, hood = k['cut'], k.get('hat'), k.get('hood')
    if hat or hood:
        cut = UNDER.get(cut, cut)
    if cut == 'curly':
        p.curls('short', r=.038, n=60, seed=n)
    elif cut == 'bun':
        p.bun()
    elif cut:
        p.hair(cut, seed=n + 2)
    if k.get('beard'):
        p.beard(thick=.011, chin=.008)
    if hood:
        p.hat('hood', tr=p.tr)
    elif hat:
        p.hat(hat, **(dict(bobble=.030) if hat == 'beanie' else {}))
    if k.get('scarf') is not None:
        p.scarf(end=.26, side=1)
    if k.get('glasses'):
        p.add(hats.glasses(p.of('head')[0], k['glasses']))
    if k.get('bag') is not None:
        p.bag()
    p.hands()
    look = dict(coat=COATS[k['colour']], weave=weave, trim=TRIM[k['trim']], trousers=LEGS[k['legs']], shoes=SHOES[k['shoes']], skin=SKIN[k['skin']], hair=HAIR[k['hair']] if k['cut'] or k.get('beard') else None,
                damp=.45, worn=.5, bags=.45 + .1 * (n % 4), lines=k.get('lines', 0), glasses='#26303a', shoe_kind='slip' if k['coat'] == 'raincoat' else 'laced')
    if k['cut'] is None:
        look['shorn'] = False
    if hat:
        look.update(hat=COATS[k['hat_colour']], hat_kind=hat)
    if k.get('scarf') is not None:
        look['scarf'] = COATS[k['scarf']]
    if k.get('bag') is not None:
        look['bag'] = D._hex(D._oklab(COATS[k['bag']]) * [.72, .9, .9])
    if k['coat'] == 'parka' and not k.get('hood'):
        look['collar'] = look['trim']
    return p, look, k['tall'], None


if __name__ == '__main__':
    import time
    import traceback
    look, todo = None, []
    for a in sys.argv[1:]:
        if a.startswith('look='):
            look = pathlib.Path(a[5:])
        else:
            i, _, j = a.partition('-')
            todo += range(int(i), int(j or i) + 1)
    for n in todo:
        t = time.time()
        try:
            p, colours, tall, extra = stranger(n)
            p.save(f'person_{n}')
            if look:
                import peek
                peek.sheet(p.parts, look / f'person_{n}.png')
            else:
                import colour
                colour.paint(p, colours, f'person_{n}', tall=tall, extra=extra)
            print(f'--- person_{n} {sum(q.tris() for q in p.parts)} triangles {time.time() - t:.0f} s', flush=True)
        except Exception:
            traceback.print_exc()
            print(f'--- person_{n} FAILED', flush=True)
