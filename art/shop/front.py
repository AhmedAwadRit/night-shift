"""The shopfront, as it is seen from both sides: sill, frame, header, two sliding leaves,
glass, the papers in the window, the shutter that has not come down in years.

The frame is steel, painted shop green by hand more often than it needed. The leaves came
later and are bare aluminium, so that anybody can see at a glance where the way in is."""
from room import *
from room import DOOR, HALF, HIGH, LOW, WAS_W, Coat, H, Pix, T, bpy, fine, math, np, plate, weld
import signs

GREEN = ['#0c1f1e', '#143230', '#1d4742', '#276055', '#387b6c', '#5b9c8a', '#8dbfae']
STONE = ['#3d3f38', '#5d5f55', '#7f8173', '#a0a191', '#bdbdac', '#d6d5c4']
ALU = ['#232a2c', '#3d484b', '#5b686a', '#7f8c8c', '#a3aeab', '#c4cdc8', '#e2e8e2']
JAMB = .06


def bays(w):
    """Upright posts left and right of the door, west to east: (from, to) of every pane."""
    a, b = [(.05, 1.6), (1.6, 3.12)], [(5.28, 7.12), (7.12, 8.97)]
    if w > WAS_W:
        b[1] = (7.12, 9.0)
        b.append((9.24, 10.97))
    return a, b


def frame(w):
    o = []
    left, right = bays(w)
    # A stone sill, in lengths a man could carry. Towards the door it stops flush, or the leaves would hit it.
    for i, (a, b, lip) in enumerate([(0, 1.16, .065), (1.17, 2.3, .065), (2.31, 3.14, -.002)] + [(5.26, 6.1, -.002), (6.11, 7.2, .065), (7.21, 8.3, .065), (8.31, 9.0, .065)] + ([(9.24, 10.2, .05), (10.21, 11.0, .05)] if w > WAS_W else [])):
        o.append(T.slab('sill', (a, b), (LOW - .002, LOW + .038 + (.004 if i == 1 else 0)), (-.215, lip), bevel=.008))
    for a, b in ((0, 3.14), (5.26, w)):
        o.append(T.slab('core', (a, b), (0, LOW), (-.165, -.004)))
    for part in (left, right):
        a, b = part[0][0], part[-1][1]
        o.append(T.slab('rail', (a, b), (LOW + .036, LOW + .1), (-.125, -.035), bevel=.006))
        o.append(T.slab('rail', (a, b), (1.94, 1.99), (-.12, -.04), bevel=.006))
        for x in sorted({q for p in part for q in p}):
            o.append(T.slab('post', (x - .03, x + .03), (LOW + .036, 2.43), (-.135, -.03), bevel=.007))
            o.append(T.slab('cap', (x - .014, x + .014), (LOW + .1, 2.43), (-.03, -.016), bevel=.004))
    for x in (DOOR - HALF - .05, DOOR + HALF + .05):
        o.append(T.slab('jamb', (x - JAMB, x + JAMB), (0, 2.43), (-.17, .004), bevel=.01))
    o.append(T.slab('beam', (-.2, w + .02), (2.42, HIGH - .03), (-.17, -.004), bevel=.008))
    o.append(T.slab('flash', (-.21, w + .03), (HIGH - .032, HIGH - .012), (-.2, .018), bevel=.005))
    # The box that opens the doors.
    o.append(T.slab('box', (DOOR - 1.12, DOOR + 1.12), (2.2, 2.405), (-.16, .08), bevel=.012))
    for s in (-1, 1):
        o.append(T.slab('end', (DOOR + s * 1.12 - .02, DOOR + s * 1.12 + .02), (2.19, 2.415), (-.165, .088), bevel=.008))
    o.append(T.slab('eye', (DOOR - .085, DOOR + .085), (2.225, 2.3), (.07, .118), bevel=.014))
    o.append(T.slab('track', (DOOR - HALF, DOOR + HALF), (0, .012), (-.2, .062), bevel=.004))
    if w > WAS_W:
        o.append(T.slab('party', (WAS_W, WAS_W + .24), (0, HIGH), (-.17, -.12)))
    return o


def leaf(side):
    """side -1 is door_l. Its own zero is where the rules put it: the middle, on the floor."""
    o, x0 = [], DOOR + side * .5
    X = lambda a, b: (x0 + min(a * side, b * side), x0 + max(a * side, b * side))   # noqa: E731
    n = 'leaf'
    o.append(T.slab(n, X(-.485, -.43), (.012, 2.19), (.012, .05), bevel=.006))      # the edge that meets the other
    o.append(T.slab(n, X(.43, .485), (.012, 2.19), (.012, .05), bevel=.006))
    o.append(T.slab(n, X(-.44, .44), (.012, .13), (.014, .048), bevel=.005))
    o.append(T.slab(n, X(-.44, .44), (2.12, 2.19), (.014, .048), bevel=.005))
    o.append(T.slab(n, X(-.44, .44), (.96, .995), (.018, .044), bevel=.005))
    o.append(T.slab('plate', X(-.482, -.405), (1.0, 1.28), (.05, .056)))
    for z in (.085, -.022):
        s = 1 if z > .03 else -1
        o.append(H.tube('pull', [T.at(x0 - side * .4, 1.3, .031 + s * .015), T.at(x0 - side * .4, 1.3, z), T.at(x0 - side * .4, .78, z), T.at(x0 - side * .4, .78, .031 + s * .015)], .013, seg=6))
    o.append(T.slab('seal', X(-.497, -.484), (.02, 2.18), (.022, .04)))
    return o


def coat(objs):
    """All of it on one picture."""
    s = Coat(objs, 64, T, rays=12, reach=.14)
    g = fine(GREEN, 4)
    old = s.of('rail', 'post', 'cap', 'jamb', 'beam', 'core', 'party')
    s.paint(g, 13.5, old, form=2.6, contact=4, edge=2.6, dither=0)
    s.paint(g, 5, s.of('core', 'party'), form=1, dither=0)
    s.line(g, 9.5, s.of('beam') & (np.abs(np.mod(s.gx, 1.1) - .55) < .009) & (s.ny < -.5))             # where lengths meet
    s.line(g, 19, s.of('beam') & (s.ny < -.5) & (np.hypot(np.abs(np.mod(s.gx, 1.1) - .55) - .06, np.mod(s.z, .12) - .06) < .011))
    s.line(g, 16.5, s.of('post', 'cap') & (s.blotch(.09, 6) > .8))                                    # a coat too many
    # Paint gone where trolleys, umbrellas' owners and boots go by; the steel under it has been wet.
    low = s.of('jamb') & (s.z < .5) & (s.blotch(.045, 3) > .52 + s.z * .7)
    s.line('slate', 3, low)
    s.line('wood', 3, low & (s.blotch(.03, 9) > .66))
    st = fine(STONE, 4)
    sill = s.of('sill')
    s.paint(st, 12, sill, form=3, contact=4, edge=2.4, dither=0)
    s.line(st, 9.5, sill & (s.nz > .5) & (s.blotch(.12, 5) > .7))
    s.line(st, 7, sill & (s.nz > .5) & (s.gz < -.12) & (s.blotch(.2, 2) > .45))                        # rain that found a way in
    s.ring(s.gx - 1.72, s.gz - .018, .032, sill & (s.nz > .5), st, 6)
    a = fine(ALU, 4)
    box = s.of('box', 'flash', 'leaf', 'pull', 'track', 'plate')
    s.paint(a, 14.5, box, form=3.4, contact=4, edge=3, dither=0)
    s.paint(a, 9, s.of('flash'), form=3, contact=3, edge=3, dither=0)
    s.paint(a, 10.5, s.of('end'), form=2, contact=3, edge=3, dither=0)
    s.line(a, 19, s.of('plate') & (s.blotch(.06, 4) > .38))                                            # where hands go
    s.line(a, 9, s.of('plate') & (np.abs(s.z - 1.02) < .009) | s.of('plate') & (np.abs(s.z - 1.262) < .009))
    s.line(a, 11, s.of('leaf') & (s.z < .13) & (np.abs(s.ny) > .6) & (s.blotch(.05, 7) > .5))          # toes
    s.line(a, 8, s.of('box') & (s.ny < -.6) & (np.mod(np.floor(s.px(s.z)), 3) == 0) & (np.abs(np.abs(s.gx - DOOR) - .86) < .13))
    s.line(a, 7, s.of('box') & (s.ny < -.6) & (np.abs(s.gx - DOOR - .42) < .008))
    s.line(a, 8.5, s.of('track') & (s.nz > .5) & (np.mod(np.floor(s.px(s.gz)), 4) == 0))
    s.line(a, 21, s.of('track') & (s.nz > .5) & (np.abs(s.gx - DOOR) < .55) & (s.blotch(.1, 3) > .5) & (np.mod(np.floor(s.px(s.gz)), 4) == 2))
    s.paint('slate', .8, s.of('seal', 'eye'), form=.8, edge=.6, dither=0)
    # Gaskets: black, along everything that holds glass.
    s.line(g, 3, s.of('post') & (np.abs(s.nx) > .6) & (np.abs(s.gz + .08) < .016))
    s.line(g, 3, s.of('rail') & (np.abs(s.nz) > .6) & (np.abs(s.gz + .08) < .016))
    s.line(g, 21, s.of('cap') & (np.abs(s.nx) < .4) & ((np.abs(s.z - .7) < .01) | (np.abs(s.z - 1.86) < .01) | (np.abs(s.z - 2.1) < .01)))
    s.done('front')


def glass_art(W, hh, seed=0, kind='pane'):
    """A pane: hardly there, dirty where a cloth does not get to."""
    p = Pix(W, hh)
    y, x = np.mgrid[0:hh, 0:W]
    g = np.random.default_rng(seed)
    a = np.full((hh, W), 16.0)
    k = (x + (hh - y) * .72 + seed * 37) % (W * 1.7)
    a += 20 * ((k > W * .5) & (k < W * .5 + 5)) + 12 * ((k > W * .5 + 8) & (k < W * .5 + 10))
    wob = np.repeat(g.uniform(0, 3, W // 4 + 1), 4)[:W]
    e = np.minimum(np.minimum(x, W - 1 - x) + 1, (hh - y) - wob * .8)
    a = np.where(e < 1.6, 74, np.where(e < 3, 44, a))
    if kind == 'leaf':
        m = np.hypot((x - W * .16) / 5, (y - hh * .56) / 8) < 1
        a = np.where(m & ((x + y) % 3 > 0), 52, a)                    # hands, though it opens by itself
    p.a[..., :3] = (190, 226, 212)
    p.a[..., 3] = a
    if kind == 'leaf':
        for i in range(4):                                            # so that nobody walks into it
            c = '#c9bf98'
            p.rect(3 + i * ((W - 4) // 4), hh // 2 - 13, (W - 4) // 4 - 3, 4, c)
    return p


def glazing(w):
    """All the panes that do not move, as one object; and one leaf's own."""
    art = {'big': glass_art(98, 84, 1), 'small': glass_art(98, 26, 2), 'leaf': glass_art(56, 126, 3, 'leaf')}
    G = Papers('window_glass_two', art)
    left, right = bays(w)
    o = []
    for i, (a, b) in enumerate(left + right):
        n = 1.0
        f = lambda k: [(G.uv(k)[j][0], G.uv(k)[j][1]) for j in ((0, 1, 2, 3) if i % 2 else (1, 0, 3, 2))]   # noqa: E731,B023
        o.append(plate('pane', [(a + .03, LOW + .1, -.08), (b - .03, LOW + .1, -.08), (b - .03, 1.94, -.08), (a + .03, 1.94, -.08)], G.mat, f('big')))
        o.append(plate('pane', [(a + .03, 1.99, -.08), (b - .03, 1.99, -.08), (b - .03, 2.42, -.08), (a + .03, 2.42, -.08)], G.mat, f('small')))
    leaves = []
    for s in (-1, 1):
        x = DOOR + s * .5
        u = G.uv('leaf')
        u = [u[j] for j in ((1, 0, 3, 2) if s < 0 else (0, 1, 2, 3))]
        leaves.append(plate('pane', [(x - .435, .125, .031), (x + .435, .125, .031), (x + .435, 2.125, .031), (x - .435, 2.125, .031)], G.mat, u))
    return weld(o, 'glass', origin=(0, 0, 0)), leaves


def window_papers(w):
    """What is stuck to the glass, told from inside by its back."""
    A = signs.sheet_window()
    S = Papers('window_papers', {k: v for k, v in A.items() if 'back' in k})
    E = Papers('window_posters_emit', {k: signs.lit(v) for k, v in A.items() if k in ('cup', 'ice', 'itself')})      # lit from behind, as paper on a window is
    C = Papers('window_letters_cut_two', {'hours': A['hours']})
    o, door = [], []

    def stick(out, k, bk, x, h, z, turn=0, d=signs.ROAD):
        p = A[k]
        ww, hh = p.w / d[0], p.h / d[1]
        out.append(E.upright(k, k, T.at(x, h, z - .006), face=180, w=ww, h=hh, roll=turn))
        out.append(S.upright(bk, bk, T.at(x, h, z + .006), face=0, w=ww, h=hh, roll=-turn))

    stick(o, 'cup', 'back_a', .52, 1.04, -.08, 2)
    stick(o, 'ice', 'back_b', 6.55, 1.05, -.08, -1.5)
    stick(door, 'itself', 'note_back', DOOR - .44, 1.62, .031, -3, (50, 50))
    o.append(C.upright('hours', 'hours', T.at(2.36, 1.38, -.084), face=180, w=1.12, h=.82))
    return o, door


def shutter():
    """Its last slats hang where they stuck. Origin at the top: scale it along y to bring it down."""
    p = Pix(8, 48, ('slate', 2))
    for y in range(0, 48, 4):
        p.rect(0, y, 8, 1, ('slate', 4)).rect(0, y + 3, 8, 1, ('slate', 0))
    p.rect(0, 45, 8, 3, ('slate', 1))
    m = H.mat('shutter_two', p)
    a = plate('shutter', [(DOOR + 1.02, .02, -.225), (DOOR - 1.02, .02, -.225), (DOOR - 1.02, 2.4, -.225), (DOOR + 1.02, 2.4, -.225)], m, ((9, 0), (0, 0), (0, 1), (9, 1)))
    a.data.transform(Matrix.Translation(-T.at(DOOR, 2.4, -.225)))
    a.location = T.at(DOOR, 2.4, -.225)
    a.scale = (1, 1, .07)
    return a


def build(w):
    """Everything of the front that both sides see. Returns still parts and the two leaves."""
    bodies = frame(w)
    L, R = leaf(-1), leaf(1)
    coat([*bodies, *L, *R])
    glass, panes = glazing(w)
    papers, note = window_papers(w)
    still = weld(bodies + papers, 'shopfront', origin=(0, 0, 0))
    red = H.mat('eye_emit', color='#ff5a3c', emit=2.2)
    lamp = T.slab('eye_light', (DOOR + .03, DOOR + .055), (2.25, 2.272), (.118, .121), mat=red)
    # A leaf stands .031 into the room; its zero is on the line the rules slide it along.
    l_ = weld([*L, panes[0], *note], 'door_l', origin=T.at(DOOR - .5, 0, 0))
    r_ = weld([*R, panes[1]], 'door_r', origin=T.at(DOOR + .5, 0, 0))
    return [still, glass, lamp, shutter()], [l_, r_]
