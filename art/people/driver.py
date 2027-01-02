"""Whoever drives the wholesaler's van (art/street/van.py) and carries the boxes in: people/driver.glb.

    python art/people/driver.py                    # cut, painted, written
    python art/people/driver.py look=C:/x          # cut only, a quick sheet

An ordinary person of fifty or so, in the firm's colours: bottle green, a grey stripe that shines round the
jacket and the sleeves, a cap with a pale crown, because the crown is what one sees from above. Same bones, sizes and
names as the strangers, but not one of them: the game counts person_N and lets every one of them in as a customer."""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'art/lib')]
import numpy as np

import dress as D
import sew
import tailor as T

GREEN = '#1d4030'
SHINE = ['#6c7477', '#919a9a', '#b8c0be', '#d9dfda', '#f2f5ee']
#        how high the stripe goes round the jacket, and how far down the arm from the shoulder; half its width
ROUND, ARM, WIDE = .815, .160, .026
#        the upper edge of the band round the cap: degrees from the front, height
BAND = [0, 40, 80, 120, 180], [1.564, 1.553, 1.528, 1.506, 1.495]


def driver():
    p = T.Somebody('broad')
    p.shoes('boot')
    p.trousers(hidden=.74, thigh=.098, knee=.084, hem=.080, long=1.10, bottom=.130)
    p.top('coat', ease=.034, shoulder=.020, wide=.026, neck=(.090, .094), hem=.665, flare=.010, taper=.12, tail=(0, 0, .004, .010), sleeve=(.094, .086, .068), past=.030, oval=(1.12, .85), rows=9,
          gap=.016, stiff=.80, squash=.6, grow=(1.04, 1.05), arm=(1.03, 1.14), near=.010, cords=[(-1, .95, (1, 1, 0))])
    p.inside(rows=3, step=1)
    p.ribbed(hem=0, cuff=1.4, thick=.008)
    p.storm(r1=p.tr.rows - .15, c0=-.55, c1=.55, thick=.011)
    p.fold_collar(gap=1.2, stand=.030, fall=.058, point=.068, spread=.028)
    r, c = p.tr.near((-.105, 0, 1.005), 'front')                       # a pocket for the delivery notes, and the notes
    p.add(sew.patch('pocket', p.tr, r, c, .096, .098, thick=.013, n=(3, 3), chamfer=.12))
    r, c = p.tr.walk(r, c, .006, .058)
    p.add(sew.patch('note', p.tr, r, c, .066, .046, thick=.010, n=(2, 2), turn=-5))
    p.flaps(x=.120, z=.745, w=.112, h=.040, turn=12, thick=.010, lift=.005)
    p.head('worn', width=1.03, chest=True)
    p.hair('short', seed=11)
    p.beard(only=True, thick=.012)
    p.hat('cap', long=.088)
    p.hands()

    def extra(s, w, R):
        m, S = s.of('coat'), R['coat']
        over = s.of('coat', 'storm', 'flap')
        # The stripe: round the jacket, and round each sleeve
        d = np.array([.669, 0, -.743])
        down = (np.abs(s.x) - .180) * d[0] + (s.z - 1.178) * d[2]
        sleeve = m & (np.abs(s.x) > .215) & (down > .05)
        k = (over & ~sleeve & (np.abs(s.z - ROUND) < WIDE)) | (sleeve & (np.abs(down - ARM) < WIDE))
        edge = (over & ~sleeve & (np.abs(s.z - ROUND) < WIDE + .0075)) | (sleeve & (np.abs(down - ARM) < WIDE + .0075))
        s.nudge(S, -1.3, edge & ~k, 0)
        s.paint(SHINE, 2.9, k, form=1.0, edge=.3, dither=0)
        s.nudge(SHINE, -.9, k & (np.floor((s.x + s.z + s.y) * 64) % 3 == 0), 0)
        s.paint(D.ramp('#e9e0c6'), 3.3, s.of('note'), form=.6, dither=0)
        s.line(D.ramp('#3b4757'), 2, s.of('note') & (np.floor(s.z * 128) % 3 == 0) & (s.ny < -.3))
        # The peak is the jacket's green, and so is a band round the cap, its button and its seams: a pale crown alone is fair hair
        s.cloth(S, 2.9, s.of('brim'), form=.9, folds=0, contact=1.1, edge=.9, dither=0)
        cap = s.of('hat')
        ang = np.degrees(np.arctan2(s.x, -(s.y - .012)))
        rim = np.interp(np.abs(ang), *BAND)
        s.cloth(S, 2.8, cap & (s.z < rim), form=.9, folds=0, edge=.5, dither=0)
        s.nudge(S, .9, cap & (np.abs(s.z - rim + .004) < .004), 0)
        r = np.hypot(s.x, s.y - .012)
        s.cloth(S, 3.0, cap & (r < .017), form=.9, folds=0, dither=0)
        a = np.abs((ang + 30) % 60 - 30)
        s.cloth(S, 3.2, cap & (s.z >= rim) & (np.radians(a) * r < .0042), form=.6, folds=0, edge=0, dither=0)
        s.paint(R['hair'], 2.7 + .5 * s.nap(5, 3), s.of('beard'), form=1.0, dither=0)
    return p, dict(coat=GREEN, weave='twill', value=2.8, lining='#3a3f3c', trim='#9aa39f', hat='#cdbf98', hat_kind='cap', trousers='#2b2f35', trouser_weave='twill', shoes='#5a4230', sole='#24211f', skin='#d39a74', hair='#8f8b88',
                   damp=.35, worn=.5, bags=.8, lines=.8), 1.01, extra


if __name__ == '__main__':
    look = next((pathlib.Path(a[5:]) for a in sys.argv[1:] if a.startswith('look=')), None)
    p, colours, tall, extra = driver()
    p.save('driver')
    if look:
        import peek
        peek.sheet(p.parts, look / 'driver.png')
    else:
        import colour
        colour.paint(p, colours, 'driver', tall=tall, extra=extra)
    print(f'--- driver {p.tris()} triangles')
