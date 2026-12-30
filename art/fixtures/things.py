"""What stands on the counter, and under it.

    python tools/native/bl.py art/fixtures/things.py till pole      a look at some of them

A maker returns (parts, coat, finish). parts stand on z = 0 with their front towards -Y; coat
paints them; finish joins them into the objects the game moves. `make` lays a row of them on a
bench, paints the lot on one texture, and hands back {name: [objects]}, the first being the one
the others hang from. counter.py puts them in their places."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from peek import Shot, peek

TWO = 'x_two'


def about(o, at, axis, deg):
    """Turn a part about a point, in its points."""
    at = Vector(at)
    o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-at))
    return o


def slot_mat(o, name):
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.get(name) or H.mat(name))
    return o


# ---------------------------------------------------------------- the till

SLOPE = math.degrees(math.atan2(.072, .235))


def till():
    """SOMA, about 1991: a drawer with an adding machine sitting on it."""
    W, D = .45, .42
    foot = [H.box('till_foot', .05, .05, .012, at=(x, y, 0)) for x in (-.18, .18) for y in (-.17, .17)]
    base = H.box('till_base', W, D, .094, at=(0, 0, .01), bevel=.007)
    side = [(-.2, .106), (.204, .106), (.204, .262), (.18, .292), (.082, .3), (.048, .282), (.03, .2), (-.2, .128)]
    body = H.prism('till_body', side, W - .018, face='side', bevel=.007)
    put = Matrix.Translation((0, -.2, .129)) @ Matrix.Rotation(math.radians(SLOPE), 4, 'X')
    bed = H.box('till_bed', .4, .212, .006, at=(0, .117, -.001))
    keys = []

    def key(c, r, kind, w=1.0, h=1.0):
        p = .0405
        k = H.box(f'k_{kind}', p * w - .008, p * h - .008, .018, at=(-.182 + p * (c + w / 2), .021 + p * (r + h / 2), .005), top=(.8, .8))
        keys.append(drop_faces(k, lambda f: f.normal.z < -.9))

    for r in range(5):
        for c in range(2):
            key(c, r, 'void' if (c, r) == (0, 4) else 'fn')
    for r in range(1, 5):
        for c in range(3):
            key(2.4 + c, r, 'num')
    key(2.4, 0, 'num', 2)
    key(4.4, 0, 'num')
    for r in range(2, 5):
        for c in range(3):
            key(5.8 + c, r, 'dep')
    key(5.8, 0, 'sub', 1, 2)
    key(6.8, 0, 'total', 2, 2)
    for o in [bed, *keys]:
        o.data.transform(put)
    cap = H.box('till_cap', .16, .07, .014, at=(-.12, .134, .288), bevel=.005)
    slot = H.box('till_slot', .12, .016, .004, at=(-.12, .13, .301))
    lock = about(H.lathe('till_brass', [(.013, 0), (.013, .007), (.008, .009), (0, .009)], 7, at=(.17, .04, .235)), (.17, .04, .235), 'X', 78)
    tag_ = H.box('till_brass', .004, .012, .03, at=(.17, .026, .205))
    slip = slot_mat(H.surface('till_slip', lambda u, v: (-.165 + .09 * u, .13 + .05 * v * v, .3 + .085 * v - .02 * v ** 3), 2, 5), TWO)
    # The drawer. Its tray travels inside the case and is only seen when it is out.
    front = H.box('dr_front', W - .024, .018, .08, at=(0, -.216, .016), bevel=.005)
    lip = H.box('dr_front', .13, .014, .014, at=(0, -.23, .024), bevel=.004)
    dlock = about(H.lathe('till_brass', [(.012, 0), (.012, .005), (0, .005)], 7, at=(.15, -.225, .066)), (.15, -.225, .066), 'X', 90)
    tray = [H.box('dr_tray', .4, .35, .012, at=(0, -.03, .018))]
    tray += [H.box('dr_tray', .01, .35, .056, at=(x, -.03, .03)) for x in (-.195, .195)]
    tray += [H.box('dr_tray', .38, .01, .052, at=(0, y, .03)) for y in (-.075, .14)]
    tray += [H.box('dr_tray', .008, .11, .046, at=(-.19 + .38 * i / 5, -.135, .03)) for i in range(1, 5)]
    tray += [H.box('dr_tray', .008, .205, .046, at=(-.19 + .38 * i / 4, .033, .03)) for i in range(1, 4)]
    g = random.Random(5)
    heap = []
    for i in range(5):                                    # they pay in coins, mostly
        for k in range(3 if i in (1, 2, 4) else 2):
            r = .031 - k * .006
            heap.append(H.lathe('dr_gold' if i % 2 else 'dr_coin', [(r, 0), (r * .8, .014), (0, .016)], 7, at=(-.152 + .076 * i + g.uniform(-.004, .004), -.134 + g.uniform(-.014, .014), .03 + k * .011), turn=g.random() * 6))
    heap.append(H.lathe('dr_gold', [(.034, 0), (.024, .02), (0, .024)], 8, at=(.143, .02, .03)))
    notes = [H.box(n, .078, .17, .006 + .005 * i, at=(-.143 + .095 * i, .035, .03)) for i, n in enumerate(('dr_note_a', 'dr_note_b', 'dr_note_a'))]
    clips = [H.box('dr_coin', .014, .1, .005, at=(-.143 + .095 * i, .08, .043 + .005 * i)) for i in range(3)]
    static = [*foot, base, body, bed, *keys, cap, slot, lock, tag_, slip]
    dr = [front, lip, dlock, *tray, *heap, *notes, *clips]

    def coat(s):
        f, q = fine('cream', 4), fine('putty', 4)
        b = s.of('till_body', 'till_cap')
        s.paint(f, 6.2, b, form=2.6, contact=4, edge=3.4, dither=0)
        s.paint(q, 8.6, s.of('till_base', 'dr_front'), form=2.4, contact=4, edge=3.2, dither=0)
        s.paint('slate', .5, s.of('till_foot'), form=.2, edge=0, dither=0)
        # the case is two mouldings: the seam runs all the way round
        s.line(f, 2.4, b & (np.abs(s.px(s.z - .118)) < .6) & (np.abs(s.nz) < .5))
        # where the drawer sits in its hole
        s.line('slate', .4, s.of('till_base') & (s.ny < -.9) & (np.abs(s.x) < .219) & (s.z > .013) & (s.z < .1))
        s.paint('slate', .9, s.of('till_bed', 'till_slot'), form=.3, contact=.8, edge=.5, dither=0)
        for k, r, v in (('num', 'cream', 2.7), ('fn', 'slate', 3.3), ('dep', 'teal', 3.4), ('void', 'red', 3.0), ('sub', 'mint', 1.6), ('total', 'orange', 3.1)):
            s.paint(r, v, s.of('k_' + k), form=.9, contact=.6, edge=.35, dither=0)
        s.paint('amber', 2.3, s.of('till_brass', 'dr_gold'), form=.9, edge=.9, dither=0)
        s.paint('slate', 3.7, s.of('dr_coin'), form=.9, edge=.9, dither=0)
        s.paint('slate', .8, s.of('dr_tray'), form=.4, contact=1.1, edge=.9, dither=0)
        s.paint('leaf', 2.6, s.of('dr_note_a'), form=.3, edge=.7, dither=0)
        s.paint('plum', 2.6, s.of('dr_note_b'), form=.3, edge=.7, dither=0)
        p = s.of('till_slip')
        s.paint('bone', 3.2, p, form=.4, edge=0, dither=0)
        s.line('slate', 3, p & (np.mod(np.floor(s.px(s.z)), 3) == 0) & (s.x > -.155) & (s.x < -.095) & (s.z > .32))
        # a green window for the clerk's own figures
        win = Pix(26, 7, ('petrol', 0))
        win.frame(0, 0, 26, 7, ('slate', 1)).text(9, 1, '0.00', ('leaf', 4))
        s.stamp(b, win, at=(-.09, .03, .214), right=(1, 0, 0), up=(0, .2, 1), depth=.03, within=60)
        # what everyone else sees of it: the maker, vents, and the repairman's sticker
        plate = Pix(26, 9, ('slate', 1))
        plate.rect(0, 0, 26, 1, ('slate', 3)).rect(20, 2, 4, 5, ('orange', 3)).px(21, 4, ('cream', 3)).text(2, 2, 'SOMA', ('cream', 3))
        s.stamp(b, plate, at=(.17, .204, .19), right=(-1, 0, 0), depth=.02, within=30)
        v = b & (s.ny > .9) & (s.x > -.17) & (s.x < -.05) & (s.z > .15) & (s.z < .25)
        s.line(f, 1.6, v & (np.mod(np.floor(s.px(s.z)), 3) == 0))
        v = b & (np.abs(s.nx) > .9) & (s.y > .075) & (s.y < .18) & (s.z > .19) & (s.z < .275)
        s.line(f, 1.4, v & (np.mod(np.floor(s.px(s.z)), 3) == 0))
        stick = Pix(9, 6, ('mint', 3))
        stick.rect(0, 0, 9, 2, ('teal', 3)).rect(1, 3, 6, 1, ('slate', 2))
        s.stamp(b, stick, at=(.216, .1, .135), right=(0, 1, 0), depth=.02, within=30)
        # thumbs: the front edge under the keys is grey, the corners are rubbed
        s.line(f, 3.6, b & (s.y < -.17) & (s.nz > .5) & (s.blotch(.05, 4) > .45))
        s.wear(f, 10.5, .38, b, scale=.05, seed=3)
        s.wear(q, 14, .42, s.of('dr_front', 'till_base'), scale=.05, seed=8)
        s.line(f, 4.4, b & (s.open < .82) & (s.nz > .3))

    def finish(parts):
        body = weld([p for p in parts if p in static], 'till')
        drawer = weld([p for p in parts if p in dr], 'drawer', origin=(0, -.21, .055))
        return [body, hang(drawer, body)]
    return [*static, *dr], coat, finish


def pole():
    """The customers' display: two lines of green figures on a stalk. The game writes on it.
    It is turned exactly as the play camera is, 28 degrees, so that rows of dots stay rows. In
    the bigger shops its screen is 23 pixels wide: six figures, one pixel a dot."""
    w, h, lean = .52, .215, -17
    r = w / 2 - .02
    post = H.lathe('po_stalk', [(.05, 0), (.05, .01), (.026, .02), (.016, .03), (.016, .14)], 9)
    head = H.prism('po_head', [(-.026, .1), (.026, .1), (.034, .12), (.034, .1 + h - .02), (.02, .1 + h), (-.05, .1 + h), (-.05, .1 + h - .012), (-.026, .1 + h - .014)], w, face='side', bevel=.005)
    glass = H.box('po_bezel', w - .02, .006, h - .03, at=(0, -.028, .11))
    scr = H.mesh('screen', [(-r, -.0325, .118), (r, -.0325, .118), (r, -.0325, .1 + h - .026), (-r, -.0325, .1 + h - .026)], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Switched off it still shows the ghost of every figure it can light.
    g = Pix(48, 19, '#040a0b')
    for y in (3, 11):
        for x in range(4, 44, 4):
            g.text(x, y, '8', '#0a1d1a')
    scr.data.materials.append(H.mat('screen_emit', g))
    for o in (head, glass, scr):
        about(o, (0, 0, .13), 'X', lean)
    q = fine('putty', 4)

    def coat(s):
        s.paint(q, 9.5, s.of('po_head'), form=2.6, contact=3, edge=3.2, dither=0)
        s.paint('slate', 1.8, s.of('po_stalk'), form=1.2, edge=.8, dither=0)
        s.paint('petrol', .8, s.of('po_bezel'), form=.2, edge=1.2, dither=0)
        s.wear(q, 15, .35, s.of('po_head'), scale=.05)

    def finish(parts):
        o = weld(parts, 'display')
        return [o, hang(scr, o)]
    return [post, head, glass], coat, finish


# ---------------------------------------------------------------- the machines beside it

def scanner():
    base = H.lathe('sc_base', [(.058, 0), (.058, .01), (.046, .02), (0, .022)], 10)
    neck = H.tube('sc_neck', [(0, .026, .014), (0, .042, .05), (0, .042, .09), (0, .02, .125)], .014, seg=6, caps=False)
    head = H.box('sc_head', .122, .062, .092, at=(0, -.002, .096), bevel=.013)
    lid = H.box('sc_head', .126, .03, .018, at=(0, -.03, .182), bevel=.006)
    win = slot_mat(H.mesh('sc_win', [(-.045, -.0345, .112), (.045, -.0345, .112), (.045, -.0345, .168), (-.045, -.0345, .168)], [(0, 1, 2, 3)]), 'x_emit')

    def coat(s):
        s.paint('slate', 1.5, s.of('sc_base', 'sc_neck'), form=1.0, contact=1, edge=.9, dither=0)
        s.paint('slate', 2.3, s.of('sc_head'), form=1.0, contact=1, edge=1.1, dither=0)
        w = s.of('sc_win')
        s.flat(('red', 1), w)
        a, b = np.floor(s.px(s.x)), np.floor(s.px(s.z - .14))
        s.flat(('red', 3), w & ((np.abs(a - b * 1.6) < 1.2) | (np.abs(a + b * 1.6) < 1.2) | (b == 0)))
        s.flat(('red', 4), w & (b == 0) & (np.abs(a) < 2))
        s.wear('slate', 3.6, .3, s.of('sc_head'), scale=.04)
    return [base, neck, head, lid, win], coat, None


def reader():
    side = [(-.088, 0), (.088, 0), (.088, .05), (.066, .058), (-.088, .024)]
    body = H.prism('re_body', side, .092, face='side', bevel=.008)
    face = Pix(11, 21, ('slate', 1))
    face.rect(1, 2, 9, 6, ('petrol', 1)).rect(2, 3, 7, 4, ('mint', 2)).rect(3, 4, 5, 1, ('petrol', 2)).rect(3, 6, 3, 1, ('mint', 0))
    for j in range(4):
        for i in range(3):
            face.rect(1 + i * 3, 10 + j * 3 - (j == 3), 2, 2, ('slate', 4) if j < 3 else (('red', 3), ('amber', 3), ('leaf', 3))[i])
    lip = H.box('re_lip', .07, .014, .01, at=(0, -.09, .006))

    def coat(s):
        s.paint('slate', 1.3, s.of('re_body'), form=.9, contact=.8, edge=1.1, dither=0)
        s.paint('water', 2.4, s.of('re_lip'), form=.4, edge=.5, dither=0)
        s.stamp(s.of('re_body'), face, at=(-.043, -.082, .024), right=(1, 0, 0), up=(0, .154, .034), depth=.02, within=30)
    return [body, lip], coat, None


def printer():
    """Bought second-hand to go with the till. It has never known how long a receipt is."""
    lo = H.box('pr_lo', .16, .21, .072, at=(0, 0, .008), bevel=.007)
    hi = H.prism('pr_hi', [(-.1, .08), (.1, .08), (.1, .128), (.03, .14), (-.03, .138), (-.1, .1)], .15, face='side', bevel=.007)
    slot = H.box('pr_slot', .092, .016, .006, at=(0, -.018, .1365))
    foot = [H.box('pr_slot', .03, .03, .01, at=(x, y, 0)) for x in (-.06, .06) for y in (-.08, .08)]

    def curl(u, v):
        a = v * 4.9
        r = .056 - .018 * v
        return (-.037 + .074 * u + .012 * v * v, -.018 + r * math.cos(a) - .056, .14 + r * math.sin(a) + .012 * v)
    paper = slot_mat(H.surface('pr_paper', curl, 2, 11), TWO)
    run = lambda s: np.arctan2(s.z - .14, s.y + .074) % math.tau

    def coat(s):
        s.paint('putty', 3.0, s.of('pr_hi'), form=.9, contact=1.2, edge=1, dither=0)
        s.paint('putty', 1.9, s.of('pr_lo'), form=.8, contact=1.2, edge=.9, dither=0)
        s.paint('slate', .5, s.of('pr_slot'), form=.3, edge=0, dither=0)
        s.line('putty', 1, s.of('pr_hi') & (np.abs(s.px(s.y - .045)) < .6) & (s.nz > .5))
        k = s.of('pr_hi') & (s.nz > .6) & (s.y < -.055) & (s.y > -.085)
        s.line('leaf', 4, k & (np.abs(s.x + .05) < .007))
        s.line('slate', 4, k & (s.x > .02) & (s.x < .055))
        p = s.of('pr_paper')
        s.paint('bone', 3.4, p, form=.6, edge=0, contact=.6, dither=0)
        rows = np.floor(run(s) * .047 * s.density)
        s.line('slate', 2.6, p & (np.mod(rows, 2) == 0) & (rows > 3) & (s.x > -.026) & (s.x < .01 + .012 * (np.mod(rows, 6) == 0)))
        s.line('slate', 2, p & (np.mod(rows, 2) == 0) & (rows > 3) & (s.x > .022) & (s.x < .032))
        s.wear('putty', 4.2, .3, s.of('pr_hi', 'pr_lo'), scale=.05)

    def finish(parts):
        b = weld([p for p in parts if p is not paper], 'printer')
        return [b, hang(weld([paper], 'paper', origin=(0, -.018, .138)), b)]
    return [lo, hi, slot, *foot, paper], coat, finish


# ---------------------------------------------------------------- small things people put down

def mat():
    """Rubber, with a hundred little fingers so coins can be picked up again."""
    w, d, c = .27, .2, .03
    ol = [(-w / 2 + c, -d / 2), (w / 2 - c, -d / 2), (w / 2, -d / 2 + c), (w / 2, d / 2 - c), (w / 2 - c, d / 2), (-w / 2 + c, d / 2), (-w / 2, d / 2 - c), (-w / 2, -d / 2 + c)]
    o = H.prism('ma_mat', ol, .016, at=(0, 0, .008), face='top', bevel=.005)

    def coat(s):
        m = s.of('ma_mat')
        s.paint('petrol', 1.4, m, form=.5, contact=.4, edge=1.6, dither=0)
        inn = m & (s.nz > .9) & (np.abs(s.x) < w / 2 - .018) & (np.abs(s.y) < d / 2 - .018)
        s.line('petrol', .8, inn)
        a, b = np.floor(s.px(s.x)).astype(int), np.floor(s.px(s.y)).astype(int)
        s.line('petrol', 2.6, inn & (a % 3 == 0) & (b % 3 == 0))
        lemon = Pix(13, 9)
        lemon.disc(6.5, 4.5, 5, ('amber', 2), 3.4).rect(11, 4, 2, 1, ('amber', 2)).rect(0, 4, 2, 1, ('amber', 2)).rect(4, 3, 3, 1, ('amber', 3))
        s.stamp(m, lemon, at=(-.05, -.035, .016), right=(1, 0, 0), up=(0, 1, 0), depth=.01)
    return [o], coat, None


def pens():
    tin = H.lathe('pe_tin', [(.04, 0), (.04, .1), (.035, .1), (.035, .02), (0, .02)], 10)
    g = [('pe_navy', (-.012, .008), (-.034, .02), .165), ('pe_red', (.012, .012), (.03, .034), .155), ('pe_pencil', (.006, -.014), (.034, -.03), .178), ('pe_stick', (-.012, -.012), (-.026, -.036), .15)]
    pen = [H.tube(n, [(*a, .022), (*b, h)], .0095, seg=5, smooth=60) for n, a, b, h in g]

    def coat(s):
        t = s.of('pe_tin')
        s.paint('slate', 3.2, t, form=.9, contact=1.4, edge=1.0, dither=0)
        out = t & (np.hypot(s.x, s.y) > .038) & (np.abs(s.nz) < .5)
        s.paint('orange', 2.6, out & (s.z > .012) & (s.z < .088), form=.6, contact=1.2, edge=0, dither=0)
        s.line('cream', 2, out & (s.z > .036) & (s.z < .064))
        s.line('leaf', 2, out & (s.z > .042) & (s.z < .058) & (np.sin(np.arctan2(s.x, -s.y) * 5) > .2))
        s.line('slate', .6, t & (np.hypot(s.x, s.y) < .036) & (s.z < .085))
        for n, r, v in (('pe_navy', 'navy', 3.4), ('pe_red', 'red', 3), ('pe_pencil', 'amber', 3), ('pe_stick', 'wood', 4)):
            s.paint(r, v, s.of(n), form=.8, contact=.8, edge=0, dither=0)
        s.line('red', 4, s.of('pe_pencil') & (s.z > .163))
        s.line('slate', 4, s.of('pe_pencil') & (s.z > .155) & (s.z < .163))
        s.line('navy', 1.4, s.of('pe_navy') & (s.z > .14))
    return [tin, *pen], coat, None


def mug():
    """Hers. The O is nail varnish, so that nobody can say they did not know."""
    body = H.lathe('mu_body', [(.04, 0), (.044, .006), (.045, .094), (.039, .094), (.038, .02), (0, .02)], 12)
    tea = H.lathe('mu_tea', [(.0385, .066), (0, .066)], 12)
    drop_faces(tea, lambda f: f.normal.z < 0)
    ear = H.tube('mu_ear', [(.042, 0, .078), (.07, 0, .074), (.077, 0, .05), (.066, 0, .026), (.042, 0, .02)], .0088, seg=5, caps=False)
    spoon = H.tube('mu_spoon', [(-.012, .01, .05), (-.034, .03, .14)], [.009, .008], seg=5)

    def coat(s):
        b = s.of('mu_body', 'mu_ear')
        s.paint('cream', 2.9, b, form=.9, contact=1.3, edge=.5, dither=0)
        out = s.of('mu_body') & (np.hypot(s.x, s.y) > .042)
        s.line('teal', 3, out & (s.z > .08) & (s.z < .0885))
        s.line('cream', 1, s.of('mu_body') & (np.hypot(s.x, s.y) < .041) & (s.z > .062) & (s.z < .086))
        s.paint('wood', 1.7, s.of('mu_tea'), form=.2, contact=.4, dither=0)
        s.paint('slate', 4, s.of('mu_spoon'), form=.8, contact=.6, dither=0)
        o = Pix(6, 7)
        o.art(0, 0, [' ##+ ', '#  ##', '#   #', '#   #', '##  #', ' ####', '  +  '], {'#': ('red', 3), '+': ('red', 2)})
        s.stamp(b, o, at=(-.02, -.05, .018), right=(1, 0, 0), depth=.03, within=75)
        s.line('cream', .6, out & (s.z < .008))
    return [body, tea, ear, spoon], coat, None


def bell():
    foot = H.lathe('be_foot', [(.05, 0), (.05, .008), (.04, .014), (.036, .014)], 12)
    dome = H.lathe('be_dome', [(.045, .015), (.044, .026), (.036, .042), (.022, .052), (0, .055)], 12)
    knob = H.lathe('be_foot', [(.008, .053), (.008, .062), (.011, .064), (.011, .07), (0, .072)], 7)

    def coat(s):
        s.paint('slate', 1.2, s.of('be_foot'), form=.8, contact=.6, edge=1, dither=0)
        d = s.of('be_dome')
        s.paint('amber', 2.1, d, form=1.7, contact=1, edge=.4, dither=0)
        s.line('amber', 4.4, d & (s.z > .042) & (s.x < 0) & (s.y < .004) & (s.x > -.024))
        s.line('amber', 1, d & (s.z < .02))
    return [foot, dome, knob], coat, None


def dogs():
    """For the lost dogs' home. It is on a string because the last one also got lost."""
    can = H.lathe('do_can', [(.052, 0), (.052, .008), (.05, .012), (.05, .138), (.053, .142), (.053, .152), (.046, .156), (0, .156)], 12)
    slot = H.box('do_slot', .05, .012, .003, at=(0, 0, .155))
    face = Pix(20, 17, ('cream', 3))
    face.art(4, 1, ['   ##    # ', '  ####    #', ' ##.####  #', '##########  ', '   ####### ', '   ###### ', '   # # # #', '   # # # #'], {'#': ('wood', 1), '.': ('cream', 4)})
    face.rect(0, 10, 20, 7, ('teal', 2)).text(3, 11, 'LOST', ('cream', 4))

    def coat(s):
        c = s.of('do_can')
        s.paint('teal', 2.6, c, form=.9, contact=1.3, edge=.9, dither=0)
        s.paint('red', 2.4, c & (s.z > .139), form=.9, edge=.8, dither=0)
        s.line('slate', .3, s.of('do_slot'))
        s.stamp(c, face, at=(-.078, -.06, .008), right=(1, 0, 0), depth=.07, within=80, shade=.4)
        s.wear('slate', 4, .35, c, scale=.03, seed=5)
    return [can, slot], coat, None


def gum():
    """TRIZ. A counter box of gum: three steps of packets and a card that has been bent back."""
    d0, step = -.075, .05
    tray = H.box('gu_tray', .2, .15, .034, at=(0, 0, 0))
    steps = [H.box('gu_tray', .196, .05, .034 + .026 * i, at=(0, d0 + step * (i + .5), .004)) for i in range(1, 3)]
    card = H.surface('gu_card', lambda u, v: (-.1 + .2 * u, .075 + .022 * v * v, .0 + .21 * v), 2, 3, thick=.009)
    packs = []
    for r in range(3):
        for c in range(5):
            if (r, c) in ((0, 3), (1, 1)):
                continue
            packs.append(H.box(f'gu_{"abc"[r]}', .032, .04, .022, at=(-.076 + .038 * c, d0 + step * (r + .5), .034 + .026 * r + (.004 if r else 0))))
            if (r, c) == (0, 1):
                about(packs[-1], packs[-1].data.vertices[0].co, 'Z', 16)
    head = Pix(26, 12, ('leaf', 1))
    head.rect(0, 0, 26, 1, ('leaf', 3)).rect(0, 10, 26, 2, ('amber', 3))
    for i, ch in enumerate('TRIZ'):
        head.text(3 + i * 5, 3 - i % 2, ch, ('cream', 4))

    def coat(s):
        s.paint('leaf', 1.7, s.of('gu_tray'), form=.6, contact=1.2, edge=.8, dither=0)
        s.paint('leaf', 1.4, s.of('gu_card'), form=.4, contact=1, edge=0, dither=0)
        for k, r, v in (('a', 'mint', 2.6), ('b', 'amber', 2.7), ('c', 'red', 2.8)):
            m = s.of('gu_' + k)
            s.paint(r, v, m, form=.7, contact=.9, edge=.5, dither=0)
            s.line('cream', 3, m & (np.mod(np.floor(s.px(s.y - d0)), 6) == 3) & (s.nz > .5))
        s.stamp(s.of('gu_card'), head, at=(-.1, .068, .115), right=(1, 0, 0), up=(0, .1, 1), depth=.03, within=40)
    return [tray, *steps, card, *packs], coat, None


def spike():
    """Receipts nobody asked for, kept the old way."""
    base = H.lathe('sp_base', [(.042, 0), (.042, .01), (.03, .016), (0, .016)], 9)
    pin = H.lathe('sp_pin', [(.0085, .014), (.0085, .15), (0, .168)], 5)
    g = random.Random(3)
    slips = []
    for i in range(6):
        w, h, z = g.uniform(.055, .08), g.uniform(.09, .13), .024 + i * .014
        a, b, c = g.uniform(-.012, .012), g.uniform(-.02, .02), g.uniform(.6, 1)
        o = slot_mat(H.surface('sp_slip_' + 'ab'[i in (2, 5)], lambda u, v: ((u - .5) * w + a, (v - .5) * h + b, z + .02 * (2 * v - 1) ** 2 * c - .008), 2, 4), TWO)
        slips.append(about(o, (0, 0, z), 'Z', g.uniform(-70, 70)))

    def coat(s):
        s.paint('slate', 1.6, s.of('sp_base'), form=.9, edge=.9, dither=0)
        s.paint('slate', 4, s.of('sp_pin'), form=.8, dither=0)
        for k, r in (('a', 'bone'), ('b', 'amber')):
            m = s.of('sp_slip_' + k)
            s.paint(r, 3.2 if r == 'bone' else 4, m, form=.4, contact=1.5, edge=0, dither=0)
    return [base, pin, *slips], coat, None


def cloth():
    """A dishcloth, left where it stopped being needed."""
    g = [P.noise(np.array([[i * .31, j * .27, 0]]), .5, 7)[0] for j in range(6) for i in range(7)]

    def f(u, v):
        i, j = round(u * 6), round(v * 5)
        h = g[j * 7 + i]
        edge = min(u, 1 - u, v, 1 - v)
        return ((u - .5) * .22 + .02 * math.sin(v * 5), (v - .5) * .16 + .016 * math.sin(u * 7), .008 + h * .045 * min(1, edge * 5))
    o = H.surface('cl_cloth', f, 7, 6, thick=.006, smooth=70)

    def coat(s):
        m = s.of('cl_cloth')
        s.paint('bone', 1.5, m, form=1.1, contact=1.2, edge=0, dither=0)
        s.line('teal', 3, m & (s.nz > .2) & ((np.abs(np.abs(s.x) - .09) < .005) | (np.abs(np.abs(s.y) - .062) < .005)))
    return [o], coat, None


# ---------------------------------------------------------------- under the counter

def rolls():
    """The till-roll box: a carton with its lid cut off and most of the rolls gone."""
    w, d, h, t = .27, .19, .12, .008
    floor = H.box('ro_card', w, d, t, at=(0, 0, 0))
    wall = [H.box('ro_card', w, t, h, at=(0, y, 0)) for y in (-d / 2 + t / 2, d / 2 - t / 2)] + [H.box('ro_card', t, d - 2 * t, h, at=(x, 0, 0)) for x in (-w / 2 + t / 2, w / 2 - t / 2)]
    r = []
    for x, y, lie in ((-.085, .035, 0), (-.085, -.045, 0), (.0, .03, 0), (.075, -.02, 1)):
        o = H.lathe('ro_roll', [(.036, 0), (.036, .075), (.012, .075), (.012, .05), (0, .05)], 10, at=(x, y, t))
        if lie:
            about(o, (x, y, t + .036), 'X', 90)
        r.append(o)

    def coat(s):
        s.paint('putty', 3.0, s.of('ro_card'), form=.8, contact=1.3, edge=.8, dither=0)
        s.paint('bone', 3.4, s.of('ro_roll'), form=.8, contact=1.6, edge=.3, dither=0)
        s.line('red', 2.4, s.of('ro_card') & (np.abs(s.z - .06) < .012) & (np.abs(s.ny) > .8) & (np.abs(s.x) < .1))
    return [floor, *wall, *r], coat, None


def bags():
    """Carrier bags, flat, in the pile they came in."""
    g = random.Random(9)
    pile = [H.box('ba_' + 'ab'[i % 2], .3 - g.random() * .02, .24 - g.random() * .02, .013, at=(g.uniform(-.008, .008), g.uniform(-.008, .008), .013 * i)) for i in range(5)]
    for o in pile:
        about(o, (0, 0, 0), 'Z', g.uniform(-4, 4))
    ears = [slot_mat(H.surface('ba_ear', lambda u, v, x=x: (x + (u - .5) * .05, -.11 - .05 * v, .062 + .03 * math.sin(v * 2.6)), 2, 4), TWO) for x in (-.08, .07)]

    def coat(s):
        s.paint('mint', 2.6, s.of('ba_a', 'ba_ear'), form=.6, contact=1, edge=.7, dither=0)
        s.paint('mint', 1.7, s.of('ba_b'), form=.6, contact=1, edge=.7, dither=0)
        s.line('teal', 2, s.of('ba_a') & (s.nz > .8) & (np.abs(s.y) < .05) & (np.abs(s.x) < .08))
    return [*pile, *ears], coat, None


def cushion():
    """Hers too. Crocheted, and sat on for longer than the stool has existed."""
    def f(u, v):
        a, b = u * 2 - 1, v * 2 - 1
        q = lambda t: math.copysign(abs(t) ** .8, t)
        return q(a) * .17, q(b) * .16, max(0, 1 - max(abs(a), abs(b)) ** 3)

    def upper(u, v):
        x, y, r = f(u, v)
        return x, y, .035 + r * .055 - .022 * math.exp(-(x * x + y * y) * 160)

    def lower(u, v):
        x, y, r = f(u, v)
        return -x, y, .035 - r * .034
    a, b = H.surface('cu_top', upper, 9, 9, smooth=80), H.surface('cu_low', lower, 5, 5, smooth=80)

    def coat(s):
        m = s.of('cu_top', 'cu_low')
        s.paint('cream', 2, m, form=.8, contact=1.2, edge=0, dither=0)
        k = np.maximum(np.abs(s.x) / .17, np.abs(s.y) / .16)
        for lo, hi, r, v in ((0, .24, 'amber', 2.6), (.24, .46, 'orange', 2.6), (.46, .66, 'cream', 2.2), (.66, .86, 'teal', 2.6), (.86, 1.2, 'plum', 2)):
            s.paint(r, v, m & (k >= lo) & (k < hi), form=1.1, contact=1.4, edge=0, dither=0)
    return [a, b], coat, None


def lost():
    """A cardboard box with nothing in it."""
    w, d, h, t = .44, .33, .25, .01
    floor = H.box('lo_in', w - .02, d - .02, t, at=(0, 0, 0))
    wall = [H.box('lo_card', w, t, h, at=(0, y, 0)) for y in (-d / 2 + t / 2, d / 2 - t / 2)] + [H.box('lo_card', t, d - 2 * t, h, at=(x, 0, 0)) for x in (-w / 2 + t / 2, w / 2 - t / 2)]
    flaps = [about(H.box('lo_flap', w - .01, .1, .008, at=(0, d / 2 + .05, h - .008)), (0, d / 2, h), 'X', 66),
             about(H.box('lo_flap', .12, d - .02, .008, at=(-w / 2 - .06, 0, h - .008)), (-w / 2, 0, h), 'Y', -70)]
    words = Pix(52, 14)
    words.text(1, 1, 'LOST', ('petrol', 2), gap=2)
    words.text(1, 8, 'PROPERTY', ('petrol', 2), gap=1)

    def coat(s):
        c = s.of('lo_card', 'lo_flap')
        s.paint('putty', 2.7, c, form=.8, contact=1.4, edge=.7, dither=0)
        s.paint('putty', 1.2, s.of('lo_in'), form=.4, contact=.8, edge=0, dither=0)
        s.stamp(s.of('lo_card'), words, at=(-.18, -.2, .075), right=(1, 0, 0), depth=.06, within=30)
        s.grime('putty', 1.9, .3, s.of('lo_card') & (s.z < .1))
        s.line('putty', 3.6, s.of('lo_card') & (np.abs(s.ny) > .8) & (np.abs(s.x) < .035) & (s.z > .16))
    return [floor, *wall, *flaps], coat, None


MAKERS = dict(till=till, pole=pole, scanner=scanner, reader=reader, printer=printer, mat=mat, pens=pens, mug=mug, bell=bell, dogs=dogs, gum=gum, spike=spike, cloth=cloth,
              rolls=rolls, bags=bags, cushion=cushion, lost=lost)
NAMES = dict(pole='display', dogs='charity_tin', mat='change_mat', gum='gum_box', spike='receipts', cloth='dishcloth', rolls='roll_box', bags='carriers', lost='lost_box')


def make(tex, names, rays=16, density=SMALL):
    """Build, paint on one texture, join. {name: [objects]}, standing at the origin."""
    jobs = []
    for i, n in enumerate(names):
        parts, coat, finish = MAKERS[n]()
        for o in parts:
            o.location.x += i * 1.5
        jobs.append((n, parts, coat, finish))
    s = Coat([o for j in jobs for o in j[1]], density, rays=rays, reach=.05)
    for _, _, coat, _ in jobs:
        coat(s)
    s.done(tex)
    print('BENCH', tex, s.w, s.h, 'filled', round(s.used, 2))
    out = {}
    for i, (n, parts, _, finish) in enumerate(jobs):
        for o in parts:
            o.location.x -= i * 1.5
        bpy.context.view_layer.update()
        out[n] = finish(parts) if finish else [weld(parts, NAMES.get(n, n))]
        bpy.context.view_layer.update()
    return out


if __name__ == '__main__':
    H.begin()
    names = [a for a in ARGS if a in MAKERS] or list(MAKERS)
    got = make('things', names, rays=8)
    x, heads = 0.0, []
    for n in names:
        o = got[n][0]
        w = max(H.stats([o])['size (w, h, d)'][0], .12)
        o.location.x = x + w / 2
        x += w + .07
        heads.append(o)
        print(n, H.stats(got[n][:1])['tris'])
    bpy.context.view_layer.update()
    mid = (x / 2, 0, .12)
    peek(f'things_{names[0]}_{len(names)}', heads, [
        Shot('play', mid, 28, 35, .9, 4, 64, x + .3), Shot('front', mid, 0, 20, .55, 3, 160, x + .1), Shot('behind', mid, 160, 25, .55, 3, 160, x + .1)])
