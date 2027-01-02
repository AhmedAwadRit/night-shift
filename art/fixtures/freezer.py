"""The chest freezer.   python tools/native/bl.py art/fixtures/freezer.py [ship]

It came off the night ferry, where it was lashed down on the car deck: hence the rings, what is
left of a strap, and the blue band. Goods lie in two wire baskets and pile up over the rim, so it
has no lid. The blind that ought to be drawn over it at closing time has never been unrolled: this
shop is only ever open at night."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
X, Z, RIM = .965, .427, .74
IX, IZ = .85, .33                      # the opening
FLOOR = .335
COLD = ['#1d2b33', '#37505a', '#5d7780', '#869da2', '#adbfbf', '#cfdcd8', '#e9f0ea']
FACE = .414                            # where the front of the body is, half way up


def ring(at, face):
    """A lashing eye: a plate, two bolts, and a ring that hangs."""
    x, h, z = at
    o = [T.slab('plate', (x - .04, x + .04), (h - .03, h + .03), (z - .004, z + .01), bevel=.003)]
    for k in (-1, 1):
        o.append(H.box('bolt', .014, .014, .014, at=T.at(x + k * .027, h - .007, z + .012)))
    p = [T.at(x + .034 * math.sin(a), h - .036 - .034 * math.cos(a), z + .018 + .006 * math.cos(a)) for a in np.linspace(0, math.tau, 9)]
    o.append(H.tube('ring', p, .0085, seg=4, caps=False))
    for q in o:
        if face:
            q.data.transform(Matrix.Rotation(math.radians(face), 4, 'Z'))
    return o


def frost():
    """It grows from the rim down, thickest where the air gets in: the corners and the far side."""
    pts = round_rect(IX - .004, IZ - .004, .05, 3)
    p = np.array(pts + pts[:1])
    seg = np.hypot(*np.diff(p, axis=0).T)
    run_ = np.concatenate([[0], np.cumsum(seg)])
    n = 72
    g = random.Random(8)
    v, f = [], []
    for i in range(n):
        s = run_[-1] * i / n
        x, z = np.interp(s, run_, p[:, 0]), np.interp(s, run_, p[:, 1])
        l = math.hypot(x / IX, z / IZ)
        ix, iz = -x / IX * (abs(x) > IX - .06), -z / IZ * (abs(z) > IZ - .06)
        m = math.hypot(ix, iz) or 1
        ix, iz = ix / m, iz / m
        fat = .018 + .017 * g.random() + (.01 if z < 0 else 0)
        for out, h in ((-.012, .736), (fat * .7, .705), (fat, .655 - .02 * g.random()), (fat * .5, .59 - .05 * g.random()), (-.004, .53 - .07 * g.random())):
            v.append(T.at(x + ix * out, h, z + iz * out))
    k = 5
    for i in range(n):
        for j in range(k - 1):
            a, b = i * k + j, (i + 1) % n * k + j
            f.append((a, b, b + 1, a + 1))
    return H.smoothed(H.mesh('frost', v, f), 32)


def build_parts():
    big, fine_ = [], []
    r = .075
    big.append(loft('body', [(round_rect(.925, .39, r), .075), (round_rect(.94, .404, r), .12), (round_rect(.95, .414, r), .68)], T, close=(True, False)))
    big.append(loft('rim', [(round_rect(.95, .412, r), .672), (round_rect(X, Z, r + .01), .682), (round_rect(X, Z, r + .01), .722), (round_rect(X - .012, Z - .012, r), RIM), (round_rect(IX + .008, IZ + .008, .055), RIM), (round_rect(IX, IZ, .05), RIM - .01)], T, smooth=30))
    big.append(loft('liner', [(round_rect(IX, IZ, .05), RIM - .01), (round_rect(IX - .012, IZ - .01, .045), FLOOR - .02)], T, close=(False, True)))
    big.append(frost())
    # what keeps the motor cool, low on the front where a foot can find it
    fine_.append(T.slab('hole', (.43, .86), (.125, .335), (FACE - .012, FACE - .003)))
    for i in range(4):
        h = .14 + i * .05
        fine_.append(bent(T.slab('blade', (.43, .86), (h, h + .024), (FACE - .006, FACE + .018)), (0, h, FACE), T, tilt=22))
    for q in ((.415, .433, .112, .348), (.857, .875, .112, .348), (.415, .875, .335, .35), (.415, .875, .11, .125)):
        fine_.append(T.slab('trim', q[:2], q[2:], (FACE - .012, FACE + .018), bevel=.003))
    for x in (-.84, .84):
        for z in (-.3, .3):
            fine_.append(T.slab('fork', (x - .022, x + .022), (.05, .08), (z - .03, z + .03)))
            w = H.lathe('wheel', [(0, -.013), (.036, -.013), (.036, .013), (0, .013)], 10)
            w.data.transform(Matrix.Translation(T.at(x, .036, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
            fine_.append(w)
    for x in (-.86, .86):
        for face in (0, 180):
            fine_ += ring((x if face == 0 else -x, .61, FACE), face)
    # the strap: hacked through, and nobody undid what was left
    x, z = .86, FACE + .03
    s = [(x, .548, z), (x + .004, .5, z + .006), (x - .006, .43, z + .008), (x + .004, .375, z)]
    v = [T.at(p[0] + k * .021, p[1], p[2]) for p in s for k in (-1, 1)]
    fine_.append(H.mesh('strap', v + [q + Vector((0, .005, 0)) for q in v], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(3)] + [(8 + 2 * i, 8 + 2 * i + 1, 8 + 2 * i + 3, 8 + 2 * i + 2) for i in range(3)]))
    fine_.append(T.slab('ratchet', (x - .032, x + .032), (.485, .54), (z - .004, z + .026), bevel=.006))
    fine_.append(T.slab('ratchet', (x - .024, x + .024), (.47, .5), (z + .012, z + .036), bevel=.005))
    # baskets
    for c in (-1, 1):
        a, b = sorted((c * .052, c * (IX - .058)))
        zz = IZ - .062
        for i in range(8):
            u = a + .03 + (b - a - .06) * i / 7
            fine_.append(run('wire', [T.at(u, .69, -zz), T.at(u, FLOOR, -zz + .012), T.at(u, FLOOR, zz - .012), T.at(u, .69, zz)], .0085))
        for h in (.69, .52):
            for p, q in (((a, -zz), (b, -zz)), ((b, -zz), (b, zz)), ((b, zz), (a, zz)), ((a, zz), (a, -zz))):
                fine_.append(run('wire', [T.at(p[0], h, p[1]), T.at(q[0], h, q[1])], .0105 if h > .6 else .008))
        for u in (-.13, .13):
            fine_.append(run('wire', [T.at(a, FLOOR - .008, u), T.at(b, FLOOR - .008, u)], .0085))
        for u in (a + .16, b - .16):                         # hung on the rim by these
            for k in (-1, 1):
                fine_.append(run('hook', [T.at(u, .69, k * zz), T.at(u, RIM + .012, k * (IZ + .01)), T.at(u, RIM + .012, k * (IZ + .045))], .0095))
    # the blind, still in its brackets
    o = H.tube('blind', [T.at(-.83, .766, -.392), T.at(.83, .766, -.392)], .024, seg=8)
    fine_.append(o)
    fine_.append(T.slab('bar', (-.83, .83), (.742, .756), (-.366, -.35), bevel=.003))
    for x in (-.85, .85):
        fine_.append(T.slab('bracket', (x - .012, x + .012), (RIM - .002, .8), (-.42, -.36), bevel=.004))
    # where the tickets go
    for c in (-1, 1):
        fine_.append(T.slab('rail', tuple(sorted((c * .12, c * .8))), (.682, .724), (Z - .002, Z + .008), bevel=.003))
    return big, fine_


def coat_big(o, near):
    s = Coat(o, BIG, T, near=near, rays=20, reach=.16)
    f, b = fine(COLD, 4), s.of('body')
    s.paint(f, 16.2, b, form=3.0, contact=5, edge=2, dither=0)
    s.paint(f, 14.4, b & (s.z < .2 + .05 * s.blotch(.3, 4)), form=3.0, contact=5, edge=2, dither=0)       # hosed down with the deck
    band = b & (s.z > .425) & (s.z < .565)
    w = fine('water', 4)
    s.paint(w, 5.4, band, form=2.4, contact=3, dither=0)
    s.line(f, 21, b & (s.z > .565) & (s.z < .58))
    s.line(w, 8, band & (s.z > .55))
    s.line(f, 17, band & (s.blotch(.045, 6) > .8) & (s.blotch(.3, 2) > .5))                                 # scraped by cars
    # rust: under the rings, where salt water sat behind the plates, and along the foot
    for x in (-.86, .86):
        for k in (-1, 1):
            d = b & (np.abs(s.gx - x) < .02 + .012 * s.blotch(.03, 7)) & (s.z < .6) & (s.z > .33 + .12 * s.blotch(.05, 9)) & (k * s.gz > .3)
            s.line('wood', 3, d & (np.abs(s.gx - x) < .012) & ~band)
            s.line('wood', 2, d & (s.z > .565))
    foot = b & (s.z < .12)
    s.line('wood', 2.7, foot & (s.blotch(.06, 3) > .45))
    s.line('wood', 1.6, foot & (s.blotch(.06, 3) > .66))
    # a car touched it once
    t = b & (s.gz > .3) & (np.abs(s.z - .27 - (s.gx + .55) * .1) < .018) & (s.gx > -.82) & (s.gx < -.5)
    s.line('leaf', 2.2, t & (s.blotch(.04, 5) > .35))
    s.line(f, 9, t & (s.blotch(.04, 5) > .7))
    r = s.of('rim')
    m = fine('slate', 4)
    s.paint(m, 14, r, form=4.0, contact=3, edge=4, dither=0)
    top = r & (s.nz > .8)
    s.line(m, 17.5, top & (s.blotch(.09, 5) > .56))
    s.line(m, 11.5, top & (np.abs(s.gx) < .8) & (np.mod(np.floor(s.px(s.gx + s.gz * .4)), 9) == 0) & (s.blotch(.2, 8) > .5))
    l = s.of('liner')
    # Deep blue at the bottom: ice and white bags have to be told from what they lie on.
    e = fine(['#0e2a3c', '#1b4a66', '#2f7092', '#5c9cb6', '#93c3d0'], 4)
    s.paint(e, 11.5 - (RIM - s.z) * 19, l, form=1.0, contact=2, edge=0, dither=.5)
    s.line(e, 6.5, l & (s.nz > .8) & (s.blotch(.09, 2) > .6))
    k = s.of('frost')
    i = fine(['#4f7f96', '#7fb0c2', '#b2d7de', '#dcf0ef', '#f7fdf8'], 4)
    s.paint(i, 11.5, k, form=3.6, contact=3, edge=0, dither=.4)
    s.line(i, 15.5, k & (s.nz > .35) & (s.blotch(.03, 4) > .4))
    s.done('freezer')


def coat_small(o):
    s = Coat(o, SMALL, T, rays=12, reach=.05)
    s.paint('slate', .5, s.of('hole'), form=.2, dither=0)
    s.paint('slate', 2.5, s.of('blade'), form=1.3, contact=1.4, edge=.8, dither=0)
    s.paint('slate', 3.1, s.of('trim', 'fork', 'bracket', 'bar'), form=1.0, contact=.8, edge=1, dither=0)
    s.paint('slate', 1.1, s.of('wheel'), form=.8, edge=.8, dither=0)
    s.paint('wood', 2.5, s.of('plate', 'bolt'), form=1.2, contact=.8, edge=1, dither=.3)
    s.paint('slate', 2.7, s.of('ring', 'ratchet'), form=1.4, contact=.8, edge=1.2, dither=0)
    s.line('wood', 2.7, s.of('ring', 'ratchet') & (s.blotch(.03, 5) > .66))
    a = s.of('strap')
    s.paint(prints.YELLOW, 2.6, a, form=.8, contact=.8, edge=0, dither=0)
    s.line('navy', 1.6, a & (np.abs(s.gx - .86) < .006))
    s.line(prints.YELLOW, 4.4, a & (s.z < .385) & (np.mod(np.floor(s.px(s.gx)), 2) == 0))
    s.paint('bone', 2.7, s.of('wire', 'hook'), form=.9, edge=0, dither=0)
    s.line('slate', 2.5, s.of('hook') & (s.z > .73))
    q = s.of('blind')
    s.paint('navy', 3.7, q, form=1.6, contact=1, edge=0, dither=0)
    s.line('navy', 5, q & (np.mod(np.floor(s.px(s.gx) / 5), 5) == 0) & (s.nz > .2))                       # the wrapping it came in
    s.paint('bone', 2.7, s.of('rail'), form=.5, contact=.5, edge=.8, dither=0)
    s.done('freezer_bits')


def snow():
    """What a basket has in it when it has nothing in it."""
    p = Pix(44, 34)
    g = random.Random(12)
    for _ in range(26):
        x, y, r = g.uniform(3, 41), g.uniform(3, 31), g.uniform(1.6, 4.6)
        p.disc(x, y, r, ('water', 5), r * .7).disc(x - .4, y - .6, r * .6, ('bone', 4), r * .4)
    for _ in range(11):                                            # a bag split in here in the summer
        x, y = g.randrange(3, 40), g.randrange(3, 30)
        p.rect(x, y, 2, 2, ('leaf', 3)).px(x, y, ('leaf', 4))
    return p


def build():
    H.begin()
    big, bits = build_parts()
    coat_small(bits)
    coat_big(big, bits)
    paper = Papers('freezer_papers', prints.freezer_sheet())
    cut = Papers('freezer_stencil_cut', dict(deck=prints.deck(), snow=snow(), dial=prints.dial_cold()))
    ps = [cut.upright('deck', 'deck', T.at(.3, .496, FACE + .001), w=26 / SOUTH[0], h=7 / SOUTH[1])]
    for k, x in ((0, -.62), (1, -.3), (2, .27), (0, .64)):
        ps.append(paper.upright('ticket', f'ticket_{k}', T.at(x, .703, Z + .0095), density=130))
    ps.append(cut.upright('dial', 'dial', T.at(.02, .62, FACE + .001), w=.105, h=.105))
    ps.append(paper.upright('plate', 'plate', T.at(.951, .2, .1), face=90, w=.17, h=.1))
    ps.append(paper.upright('warning', 'warning', T.at(.951, .3, -.16), face=90, w=9 / 30, h=.17))
    note = weld([paper.upright('seat', 'seat', T.at(-.22, .235, FACE + .004), w=23 / SOUTH[0], h=17 / SOUTH[1], roll=-2)], 'once_seat', origin=(0, 0, 0))
    gone = []
    for i, c in enumerate((-1, 1)):
        x = c * .47
        o = [cut.sheet('snow', 'snow', w=.7, h=.52, at=T.at(x, FLOOR + .012, 0))]
        for face, z in ((0, -.262), (180, .262)):
            o.append(paper.upright('gone', 'gone', T.at(x, .6, z), face=face, w=25 / SOUTH[0], h=12 / SOUTH[1], lean=10))
        gone.append(weld(o, f'empty_{i}', origin=(0, 0, 0)))
    return [weld(big + bits + ps, 'freezer'), note], gone, slots('freezer')


if __name__ == '__main__':
    fixed, gone, marks = build()
    bpy.context.view_layer.update()
    print(H.stats(fixed + gone + marks))
    peek('freezer', fixed + [gone[1]], [Shot('play', k=5), Shot('turned', yaw=28 + 180, k=5), Shot('front', (0, 0, .42), 14, 20, 1.1, 4, 128, 2.1)])
    full = stock('freezer', [('peas', 8), ('ice', 5)])
    peek('freezer_full', fixed + full, [Shot('play', k=5), Shot('side', yaw=118, k=5), Shot('near', (.2, 0, .55), 28, 35, 1.2, 4, 128, 2.0)])
    for o in full:
        bpy.data.objects.remove(o)
    if 'ship' in ARGS:
        ship('freezer', fixed + gone + marks)
    else:
        trial('freezer', fixed + marks)
