"""The glass fridge.   python tools/native/bl.py art/fixtures/fridge.py [ship]

Lent to the shop by a lemonade company that has since stopped. Glass on three sides, so what
is in it can be counted whichever way it is turned; the back has the pipes. Two tubes inside,
and one of them has given up."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
X, BACK, FRONT = .435, -.425, .345              # the case; the door stands in front of FRONT
BASE, SILL, CEIL, ROOF = .055, .425, 1.425, 1.695
DOOR = .045
HINGE = (-.412, .368)


def case():
    s = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)
    out = [s('body', (-X, X), (BASE, SILL), (BACK, .3), bevel=.012)]
    out.append(s('sill', (-X, X), (SILL - .045, SILL), (.29, FRONT), bevel=.006))
    for x in (-X, X - .05):
        out.append(s('post', (x, x + .05), (SILL, CEIL), (FRONT - .05, FRONT), bevel=.006))
        out.append(s('post', (x, x + .05), (SILL, CEIL), (BACK, BACK + .05), bevel=.006))
    out.append(s('backing', (-X + .05, X - .05), (SILL, CEIL), (BACK + .026, BACK + .04)))
    # the light box: a lid, a tray, and lit panels let in between them
    out.append(s('roof', (-X, X), (ROOF - .03, ROOF), (BACK, FRONT + DOOR), bevel=.012))
    out.append(s('roof', (-X, X), (CEIL, CEIL + .03), (BACK, FRONT + DOOR), bevel=.008))
    out.append(s('core', (-X + .014, X - .014), (CEIL + .03, ROOF - .03), (BACK + .004, FRONT + DOOR - .014)))
    for x in (-X, X - .022):
        for z in (BACK, FRONT + DOOR - .022):
            out.append(s('roof', (x, x + .022), (CEIL + .03, ROOF - .03), (z, z + .022)))
    return out


def liner():
    """White plastic, which takes the light and gives it back."""
    s = lambda name, x, h, z: T.slab(name, x, h, z)
    a, b = X - .05, FRONT - .05
    out = [H.mesh('liner', [T.at(-a, SILL, BACK + .041), T.at(a, SILL, BACK + .041), T.at(a, CEIL, BACK + .041), T.at(-a, CEIL, BACK + .041)], [(0, 1, 2, 3)]),
           H.mesh('floor', [T.at(-a, SILL + .001, b + .04), T.at(a, SILL + .001, b + .04), T.at(a, SILL + .001, BACK + .02), T.at(-a, SILL + .001, BACK + .04)], [(0, 1, 2, 3)])]
    return out


def small():
    """What is painted finer: the parts that hands and feet know."""
    out = {}
    s = lambda name, x, h, z, **kw: out.setdefault(name, []).append(T.slab(name, x, h, z, **kw))
    # grille
    s('hole', (-.36, -.065), (.1, .35), (.295, .3015))
    for i in range(5):
        h = .116 + i * .048
        o = T.slab('blade', (-.362, -.063), (h, h + .012), (.3, .336))
        o.data.transform(Matrix.Translation(T.at(0, h, .3)) @ Matrix.Rotation(math.radians(28), 4, 'X') @ Matrix.Translation(-T.at(0, h, .3)))
        out.setdefault('blade', []).append(o)
    for x in (-.376, -.065):
        s('trim', (x, x + .016), (.09, .36), (.3, .332), bevel=.003)
    s('trim', (-.376, -.049), (.35, .366), (.3, .335), bevel=.003)
    s('trim', (-.376, -.049), (.084, .1), (.3, .332), bevel=.003)
    for x, z in ((-.37, .24), (.37, .24), (-.37, -.36), (.37, -.36)):
        out.setdefault('foot', []).append(H.lathe('foot', [(.03, 0), (.03, .012), (.013, .018), (.013, .06)], 8, at=T.at(x, 0, z)))
    # drip tray, with something in it
    s('tray', (-.27, .27), (.008, .014), (.27, .415))
    for x in (-.275, .265):
        s('tray', (x, x + .01), (.008, .05), (.27, .415))
    s('tray', (-.275, .275), (.008, .05), (.405, .417))
    # fluff
    g = random.Random(6)
    for x, h in ((-.3, .165), (-.21, .165), (-.27, .213), (-.12, .117), (-.31, .117)):
        r = g.uniform(.018, .03)
        o = H.lathe('fluff', [(0, -r * .5), (r, -r * .1), (r * .7, r * .45), (0, r * .6)], 6, at=T.at(x, h + .012, .325), turn=g.random() * 6, squash=.7)
        out.setdefault('fluff', []).append(o)
    # shelves
    for h in (.45, .94):
        for i in range(8):
            x = -.336 + .096 * i
            out.setdefault('wire', []).append(run('wire', [T.at(x, h - .0095, -.37), T.at(x, h - .0095, .27)], .0095))
        for z in (-.33, -.05, .27):
            out.setdefault('wire', []).append(run('wire', [T.at(-.375, h - .0265, z), T.at(.375, h - .0265, z)], .0095))
        s('strip', (-.375, .375), (h - .036, h + .014), (.281, .293), bevel=.003)
    # pipes
    pts = []
    for i in range(10):
        a, b = (-.33, .33) if i % 2 == 0 else (.33, -.33)
        h = .5 + .095 * i
        pts += [T.at(a, h, BACK + .013), T.at(b, h, BACK + .013)]
    out['pipe'] = [run('pipe', pts, .011)]
    for x in (-.2, .2):
        out['pipe'].append(run('pipe', [T.at(x, .47, BACK + .018), T.at(x, 1.39, BACK + .018)], .009))
    return out


def door():
    """Aluminium, a rubber seal, a handle for a hand in a mitten."""
    z0, z1, w = FRONT + .002, FRONT + DOOR, .056
    s = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)
    lo, hi = SILL - .035, CEIL - .006
    out = [s('frame', (-X + .006, -X + .006 + w), (lo, hi), (z0, z1), bevel=.007), s('frame', (X - .006 - w, X - .006), (lo, hi), (z0, z1), bevel=.007),
           s('frame', (-X + w, X - w), (lo, lo + w), (z0, z1), bevel=.007), s('frame', (-X + w, X - w), (hi - w, hi), (z0, z1), bevel=.007)]
    a, b, c, d = -X + .006 + w, X - .006 - w, lo + w, hi - w
    for q in ((a, a + .016, c, d), (b - .016, b, c, d), (a + .016, b - .016, c, c + .016), (a + .016, b - .016, d - .016, d)):
        out.append(s('seal', (q[0], q[1]), (q[2], q[3]), (z0 + .012, z1 - .012)))
    # handle
    x, m = X - .006 - w / 2, .93
    grip = H.prism('grip', [(-.019, -.24), (.019, -.24), (.022, -.2), (.022, .2), (.019, .24), (-.019, .24), (-.022, .2), (-.022, -.2)], .03, at=T.at(x, m, z1 + .036), face='front', bevel=.007)
    out.append(grip)
    for h in (m - .2, m + .2):
        out.append(s('grip', (x - .015, x + .015), (h - .025, h + .025), (z1 - .002, z1 + .026)))
    for h in (lo - .012, hi):
        out.append(s('hinge', (-X + .01, -X + .075), (h, h + .014), (z0, z1), bevel=.003))
    glass = H.mesh('pane', [T.at(p, q, (z0 + z1) / 2) for p, q in ((a, c), (b, c), (b, d), (a, d))], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return out, glass, (x, m, z1 + .05)


def coat_case(o, near):
    s = Coat(o, BIG, T, near=near, rays=20, reach=.14)
    f = fine('teal', 4)
    b = s.of('body', 'post', 'sill', 'backing')
    s.paint(f, 7.4, b, form=2.4, contact=5, edge=3.2, dither=0)
    s.paint('slate', .3, s.of('backing') & (s.ny > .5), form=.3, contact=.6, dither=0)
    s.paint('slate', .8, s.of('core'), form=.2, dither=0)
    r = s.of('roof')
    s.paint(f, 8.2, r, form=2.2, contact=4, edge=3.4, dither=0)
    # the top: nobody has been up there with a cloth since the thing arrived
    t = r & (s.nz > .8) & (s.z > 1.6)
    d = fine('putty', 4)
    s.paint(d, 7.2 + (s.blotch(.16, 3) - .5) * 5, t, form=0, contact=5, edge=0, dither=.9)
    s.line(f, 9.5, t & (np.minimum(X - np.abs(s.gx), np.minimum(s.gz - BACK, FRONT + DOOR - s.gz)) < .035))
    c = t & (s.gx > -.33) & (s.gx < -.06) & (s.gz > -.36) & (s.gz < -.12)
    s.line(f, 7.6, c)                                          # where something square stood, once
    s.line(d, 3, c & (np.minimum.reduce([s.gx + .33, -.06 - s.gx, s.gz + .36, -.12 - s.gz]) < .016))
    # old louvres on the sides, rust where the mop has reached
    v = s.of('body') & (np.abs(s.nx) > .9) & (s.gz < -.05) & (s.gz > -.33) & (s.z > .16) & (s.z < .36)
    k = np.mod(np.floor(s.px(s.z)), 4)
    s.line(f, 2, v & (k == 0))
    s.line(f, 10.5, v & (k == 1))
    low = s.of('body') & (s.z < .13)
    s.line('wood', 2.6, low & (s.blotch(.05, 7) > .55 + (s.z - .05) * 4))
    s.line('wood', 1.5, low & (s.blotch(.05, 7) > .72 + (s.z - .05) * 4))
    s.wear(f, 12.5, .34, s.of('body', 'post', 'sill') | (r & ~t), scale=.06, seed=4)
    # kicked, as instructed
    p = s.of('body') & (s.ny < -.9)
    for x, h, w in ((.37, .13, .04), (.36, .165, .035), (.385, .2, .03), (.345, .1, .03), (.375, .235, .03)):
        s.line('slate', .7, p & (np.abs(s.gx - x) < w) & (np.abs(s.z - h - (s.gx - x) * .35) < .01))
    s.paint(f, 4.5, p & (np.hypot(s.gx - .365, (s.z - .17) * .7) < .035) & (s.blotch(.03, 2) > .3), form=1, dither=0)
    s.line(f, 11, p & (np.hypot(s.gx - .372, (s.z - .172) * .7) < .038) & (s.gx < .35) & (s.z > .13))
    s.done('fridge')


def coat_liner(o):
    """Painted dim, because it also glows. The left tube works, so the right side is darker."""
    s = Coat(o, BIG, T, rays=0)
    f = [tuple(int(v * .5) for v in c) for c in fine('mint', 4)]
    l, k = s.of('liner'), s.of('floor')
    d = np.hypot(s.gx + .36, 0)
    s.paint(f, 17.5 - d * 9 - (np.abs(s.z - .95) * 2.5) ** 2 * 1.5, l, form=0, edge=0, dither=.8)
    s.line(f, 8, l & (np.abs(s.px(np.mod(s.gx + .35, .1175))) < 1) & (s.z > .5))
    for h in (.45, .94):
        s.line(f, 7, l & (s.z < h) & (s.z > h - .05))
    s.paint(f, 13 - d * 7, k, form=0, edge=0, dither=.8)
    s.line([tuple(int(v * .5) for v in rgb(c)) for c in ('#5e2313', '#a5630f')], 1, k & (np.hypot((s.gx - .12) * .8, s.gz - .16) < .05) & (s.blotch(.03, 2) > .3))       # a bottle went, in the nineties
    s.done('liner_emit')


def coat_small(parts, door_parts):
    all_ = [o for v in parts.values() for o in v] + door_parts
    s = Coat(all_, SMALL, T, rays=14, reach=.05)
    s.paint('slate', .4, s.of('hole'), form=.2, dither=0)
    s.paint('slate', 2.2, s.of('blade'), form=1.2, contact=1.6, edge=.8, dither=0)
    s.line('putty', 2.2, s.of('blade') & (s.blotch(.05, 9) > .56) & (s.nz > .3))
    s.paint('slate', 2.7, s.of('trim'), form=.9, contact=.6, edge=1, dither=0)
    s.paint('slate', 1.2, s.of('foot'), form=.9, edge=.8, dither=0)
    s.paint('slate', 1.5, s.of('tray'), form=.8, contact=.5, edge=1.2, dither=0)
    s.paint('putty', 2.5, s.of('fluff'), form=1.3, contact=1.2, edge=0, dither=.8)
    w = s.of('wire')
    s.paint('bone', 2.1, w, form=.9, edge=0, dither=0)
    s.line('wood', 2.4, w & (s.blotch(.04, 5) > .85))
    s.paint('bone', 3.1, s.of('strip'), form=.5, edge=.7, dither=0)
    s.paint('slate', 1.5, s.of('pipe'), form=1.6, edge=0, dither=0)
    f = fine('slate', 4)
    m = s.of('frame', 'hinge')
    s.paint(f, 12.2, m, form=3.2, contact=3.5, edge=3.6, dither=0)
    s.line(f, 9.8, m & (np.abs(s.ny) > .9) & (np.mod(np.floor(s.px(s.gx) * 1.0), 5) == 0) & (s.blotch(.2, 3) > .55))
    s.paint('slate', .7, s.of('seal'), form=.3, edge=.4, dither=0)
    g = s.of('grip')
    s.paint('slate', 1.1, g, form=1.0, contact=.8, edge=1.3, dither=0)
    s.line('slate', 2.4, g & (s.z > .78) & (s.z < 1.0) & (s.ny < -.5) & (s.blotch(.03, 6) > .35))
    s.done('fridge_bits')


def flattened():
    """Cartons nobody has taken out to the bins."""
    out = []
    for i, (w, d, x, z, t) in enumerate(((.5, .38, .12, -.02, 8), (.42, .4, .1, .02, -5), (.46, .3, .15, -.05, 17))):
        o = H.box('card', w, d, .011, at=(0, 0, 0))
        o.data.transform(Matrix.Translation(T.at(x, ROOF + .001 + i * .012, z)) @ Matrix.Rotation(math.radians(t), 4, 'Z'))
        out.append(o)
    s = Coat(out, BIG, T, rays=12, reach=.05)
    f = fine('putty', 4)
    s.paint(f, 9.4, form=1.4, contact=4, edge=2, dither=0)
    a = s.ob
    top = s.on & (a == 2) & (s.nz > .8)
    s.line(f, 6.5, top & (np.abs(s.gx - .15 - (s.gz + .05) * .3) < .012))
    s.line('leaf', 1.6, top & (np.abs(s.gx - .05) < .05) & (np.abs(s.gz + .09) < .045) & (np.mod(np.floor(s.px(s.gx)), 4) < 3))
    s.done('cartons')
    return out


def empties(paper):
    """Sold out: the shrink-wrap tray and a card where the first row should be."""
    o = []
    for f, x, z in ((0, .02, .262), (90, .36, .06), (-90, -.36, -.02)):
        o.append(paper.upright('gone', 'gone', T.at(x, 1.15, z), face=f, w=(21 if f == 0 else 12) / (SOUTH[0] if f == 0 else EAST[0]), h=12 / SOUTH[1]))
    h = .455
    tray = paper.sheet('tray', 'crushed', w=.5, h=.3, at=(0, 0, 0))
    lip = [paper.upright('lip', 'card', (0, -.15, .026), w=.5, h=.05, lean=-12), paper.upright('lip', 'card_dark', (0, .15, .03), w=.5, h=.06, lean=6), paper.upright('lip', 'card', (.251, 0, .026), face=90, w=.3, h=.05, lean=-8), paper.upright('lip', 'card_dark', (-.249, 0, .026), face=90, w=.3, h=.05, lean=8)]
    for q in [tray, *lip]:
        q.data.transform(Matrix.Translation(T.at(.04, h, .06)) @ Matrix.Rotation(math.radians(-7), 4, 'Z'))
        o.append(q)
    return [weld(o, 'empty_0', origin=(0, 0, 0))]


def build():
    H.begin()
    c, l, sm = case(), liner(), small()
    d, pane, grip = door()
    coat_small(sm, d)
    bits = [o for v in sm.values() for o in v]
    coat_case(c, d + bits)
    coat_liner(l)
    cartons = flattened()
    paper = Papers('fridge_papers', prints.fridge_sheet())
    ps = []
    for k, x, h in ((0, -.26, .45), (1, .05, .45), (2, .24, .45), (1, -.2, .94), (0, .19, .94)):
        ps.append(paper.upright('ticket', f'ticket_{k}', T.at(x, h - .011, .2945), density=140))
    kick = weld([paper.upright('kick', 'kick', T.at(.14, .206, .303), w=20 / SOUTH[0], h=13 / SOUTH[1])], 'once_kick', origin=(0, 0, 0))
    ps.append(paper.upright('warning', 'warning', T.at(X + .002, .265, .18), face=90, w=9 / 34, h=8 / SOUTH[1]))
    ps.append(paper.upright('plate', 'plate', T.at(X + .002, .1, .16), face=90, w=.15, h=.09))
    ps.append(paper.upright('dial', 'dial', T.at(-.29, CEIL - .075, .3), w=.1, h=.1))
    # things that light up
    front = Papers('header_emit', {'header': prints.dim(prints.header(), .7)})
    side = Papers('header_side_emit', {'side': prints.dim(prints.header_side(), .5)})
    y = (CEIL + ROOF) / 2
    sign = front.upright('header', 'header', T.at(0, y, FRONT + DOOR - .012), w=2 * X - .044, h=ROOF - CEIL - .06)
    sides = [side.upright('header_side', 'side', T.at(k * (X - .012), y, (BACK + FRONT + DOOR) / 2), face=90 * k, w=FRONT + DOOR - BACK - .044, h=ROOF - CEIL - .06) for k in (1, -1)]
    lamp = T.slab('lamp', (-.378, -.362), (.47, 1.4), (.27, .286), mat=H.mat('lamp_emit', color='#d6f3de'))
    dead = T.slab('lamp', (.362, .378), (.47, 1.4), (.27, .286), mat=H.mat('lamp_dead', color='#6b7678'))
    # glass
    pane.data.materials.append(H.mat('door_glass', prints.door_glass()))
    g = H.mat('side_glass', prints.side_glass())
    panes = []
    for k in (1, -1):
        q = [T.at(k * (X - .012), h, z) for h, z in ((SILL, FRONT - .05), (SILL, BACK + .05), (CEIL, BACK + .05), (CEIL, FRONT - .05))]
        q = q if k > 0 else [q[1], q[0], q[3], q[2]]
        panes.append(H.mesh('side', q, [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=g))
    water = H.mesh('water', [T.at(*v) for v in ((-.265, .03, .405), (.265, .03, .405), (.265, .03, .28), (-.265, .03, .28))], [(0, 1, 2, 3)], mat=H.mat('puddle_wet', color='#2c625c'))
    body = weld(c + l + bits + ps + [lamp, dead, water], 'fridge')
    leaf = weld(d, 'door', origin=T.at(HINGE[0], 0, HINGE[1]))
    pane = hang(weld([pane], 'door_pane'), leaf)
    hand = hang(H.empty('hand_r', T.at(*grip)), leaf)
    out = [body, leaf, weld([sign], 'header'), weld(sides, 'header_sides'), weld(panes, 'side_panes'), kick, weld(cartons, 'once_cartons', origin=(0, 0, 0)), H.empty('light_0', T.at(-.2, 1.3, .2))]
    return out, empties(paper), slots('fridge')


if __name__ == '__main__':
    fixed, gone, marks = build()
    bpy.context.view_layer.update()
    print(H.stats(fixed + gone + marks))
    door_ = next(o for o in fixed if o.name == 'door')
    peek('fridge', fixed, [Shot('play', k=6), Shot('turned', yaw=28 - 90, k=6), Shot('behind', yaw=208, k=6), Shot('front', (0, 0, .9), 12, 10, 1.9, 4, 128, 1.3), Shot('low', (0, 0, .25), 24, 22, .75, 6, 128, 1.1)])
    full = stock('fridge', [('water', 6)])
    door_.rotation_euler.z = math.radians(-95)
    bpy.context.view_layer.update()
    peek('fridge_open', fixed + full, [Shot('play', k=6), Shot('front', (0, 0, .9), 12, 10, 1.9, 4, 128, 1.6)])
    door_.rotation_euler.z = 0
    bpy.context.view_layer.update()
    for o in full:
        bpy.data.objects.remove(o)
    peek('fridge_gone', fixed + gone, [Shot('play', k=6), Shot('turned', yaw=28 - 90, k=6), Shot('front', (0, 0, .9), 12, 10, 1.9, 4, 128, 1.3)])
    if 'ship' in ARGS:
        ship('fridge', fixed + gone + marks)
    else:
        H.export(r'C:/Users/ghost/AppData/Local/Temp/claude/s/456369044899/scratchpad/fixtures/fridge.glb', fixed + marks)
