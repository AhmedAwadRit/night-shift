"""The stock crate, and the trolley that takes two of them.
python tools/native/bl.py art/fixtures/crate.py [ship]

The crate came with the fridge: GASPAR's own bottle crate, which nobody has asked to have back.
The trolley is one of the terminus's luggage trolleys, and says so.

Both face the way they are carried or pushed: whoever has them stands behind, at +Y."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

W, D, HIGH = .52, .36, .23


# ---------------------------------------------------------------- the crate

def crate_body():
    o = []
    b = lambda name, w, d, h, at, bevel=0.0: o.append(H.box(name, w, d, h, at=at, bevel=bevel))
    x, y = W / 2, D / 2
    for i in (-1, 1):
        for j in (-1, 1):
            b('post', .042, .042, .19, (i * (x - .024), j * (y - .024), .002))
    for j in (-1, 1):
        b('rim', W, .026, .044, (0, j * (y - .013), HIGH - .044), .007)
        b('panel', W - .085, .014, .132, (0, j * (y - .013), .008))
        for k in (-1, 1):
            b('rib', .022, .016, .052, (k * .08, j * (y - .014), .138))
    for i in (-1, 1):
        b('rim', .026, D - .05, .044, (i * (x - .013), 0, HIGH - .044), .007)
        b('panel', .014, D - .085, .132, (i * (x - .013), 0, .008))
    b('tray', W - .036, D - .036, .012, (0, 0, .008))
    return o


def coat_crate(o):
    s = Coat(o, SMALL, rays=16, reach=.08)
    f = fine(prints.YELLOW, 4)
    s.paint(f, 10.6, form=2.6, contact=4, edge=3.2, dither=0)
    r = s.of('rim')
    s.paint(f, 12.6, r, form=2.6, contact=2.5, edge=3.0, dither=0)                # bleached where the sun gets at it
    s.line(f, 16, r & (s.nz > .8) & (s.blotch(.07, 5) > .55))
    s.wear(f, 17, .4, s.of('rim', 'post'), scale=.05, seed=3)
    s.line(f, 4, s.of('post', 'panel') & (s.z < .035) & (s.blotch(.04, 8) > .45))  # dragged about on tarmac
    # the terminus paints a stripe on whatever belongs to it; it was half right
    m = s.of('rim') & (s.x > .12) & (s.x < .185) & (s.y < 0)
    s.line('orange', 3, m & (s.blotch(.03, 2) > .25))
    s.paint(f, 7, s.of('tray') & (s.nz > .5), form=0, contact=4, edge=0, dither=0)
    s.done('crate')


def crate_goods(paper):
    """Six things and two bottles, so that it clinks."""
    o = []
    for k, w, d, h, x, y, t, side in (('box_a', .17, .15, .25, -.142, .062, 3, 'box_a'), ('box_b', .14, .13, .2, .018, .075, -6, 'box_b'), ('wrap', .2, .13, .175, .125, -.078, 2, 'wrap'),
                                      ('bag', .125, .1, .28, .165, .078, 9, 'bag'), ('box_c', .13, .115, .15, -.035, -.09, -9, 'box_c')):
        c = paper.carton(k, w, d, h, k, (k + '_top') if k + '_top' in paper.at else k, side, k)
        c.data.transform(Matrix.Translation((x, y, .02)) @ Matrix.Rotation(math.radians(t), 4, 'Z'))
        o.append(c)
    for x, y in ((-.2, -.1), (-.137, -.112)):
        b = H.lathe('bottle', [(.03, .0), (.031, .16), (.013, .205), (.013, .25)], 8, at=(x, y, .02))
        uv = b.data.uv_layers.new(name='UVMap').data
        (a, c), _, (e, d), _ = paper.uv('bottle')
        for l in b.data.loops:
            v = b.data.vertices[l.vertex_index].co
            uv[l.index].uv = (a + (e - a) * (.5 + (v.x - x) / .064), c + (d - c) * min(1, (v.z - .02) / .25))
        b.data.materials.append(paper.mat)
        o += [b, paper.carton('cap', .03, .03, .016, 'cap', at=(x, y, .268))]
    return o


def crate(paper, name='crate'):
    """Returns the crate; what is in it is its child, so that it can be emptied."""
    x, y = W / 2, D / 2
    body = crate_body()
    coat_crate(body)
    p = [paper.upright('plaque', k, (0, j * (y - .0055), .074), face=0 if j < 0 else 180, w=25 / SOUTH[0] - .004, h=7 / SOUTH[1] - .002) for j, k in ((-1, 'long'), (1, 'long_worn'))]
    p += [paper.upright('plaque', 'short', (i * (x - .0055), 0, .074), face=90 * i, w=D - .087, h=7 / SOUTH[1] - .002) for i in (-1, 1)]
    under = paper.sheet('under', 'floor', w=W - .04, h=D - .04, at=(0, 0, 0))
    under.data.transform(Matrix.Translation((0, 0, .0075)) @ Matrix.Rotation(math.pi, 4, 'Y'))
    c = weld([*body, *p, under], name, origin=(0, 0, 0))
    g = hang(weld(crate_goods(paper), name + '_goods', origin=(0, 0, 0)), c)
    for n, i in (('hand_l', 1), ('hand_r', -1)):               # whoever carries it looks the same way it does
        hang(H.empty(n, (i * (x - .012), 0, HIGH - .02)), c)
    return c, g


# ---------------------------------------------------------------- the trolley

# High enough for the wheels to show, and open between the bars: with small wheels and a solid
# ribbed deck it was a chair with a notice on its back.
DECK = .205
TRAY = .515
BACK = (.355, .5), (.415, .9)                   # the uprights lean away from the load: (y, z) low and high


def trolley_parts():
    o = {}
    add = lambda k, *v: o.setdefault(k, []).extend(v)
    x = .262
    (y1, z1), (y2, z2) = BACK
    g = DECK - .032
    path = [(x, -.43, g), (x, .285, g), (x, .318, g + .022), (x, .335, g + .072), (x, y1, z1), (x, y2, z2), (x - .012, y2 + .008, z2 + .035), (x - .045, y2 + .012, z2 + .05)]
    add('tube', H.tube('tube', path + [(-a, b, c) for a, b, c in path[::-1]], .0145, seg=6))
    add('tube', H.tube('tube', [(-x, .16, g - .01), (x, .16, g - .01)], .012, seg=5), H.tube('tube', [(-x, y1 + .004, z1 - .02), (x, y1 + .004, z1 - .02)], .011, seg=5))
    add('sleeve', H.tube('sleeve', [(-.17, y2 + .012, z2 + .05), (.17, y2 + .012, z2 + .05)], .0205, seg=8))
    for i in range(5):
        add('deck', H.box('deck', .05, .74, .022, at=((i - 2) * .109, -.055, DECK - .022)))
    for y in (-.34, .23):
        add('under', H.box('under', .5, .036, .014, at=(0, y, DECK - .036)))
    add('floor', H.box('floor', .5, .146, .01, at=(0, .27, TRAY)))
    for y in (.2, .34):
        add('tray', H.box('tray', .5, .01, .052, at=(0, y, TRAY)))
    for q in (-.245, .245):
        add('tray', H.box('tray', .01, .13, .052, at=(q, .27, TRAY)))
    gun = [(-.062, -.03), (.03, -.036), (.066, -.02), (.066, .006), (.0, .018), (-.012, .062), (-.044, .064), (-.036, .014), (-.062, .008)]
    add('gun', H.prism('gun', gun, .034, at=(-.12, .262, TRAY + .034), face='top', bevel=.004))
    add('roll', H.lathe('roll', [(0, 0), (.042, 0), (.042, .034), (0, .034)], 9, at=(.05, .275, TRAY + .01)))
    add('pen', H.box('pen', .1, .014, .014, at=(.16, .25, TRAY + .01)))
    add('lip', H.box('lip', .5, .018, .04, at=(0, -.42, DECK - .004), bevel=.004))
    add('buffer', H.prism('buffer', [(-.3, -.02), (-.27, -.035), (.27, -.035), (.3, -.02), (.3, .022), (-.3, .022)], .058, at=(0, -.452, g), face='top', bevel=.009))
    add('plate', H.box('plate', .57, .008, .27, at=(0, 0, -.135)))
    k = math.atan2(y2 - y1, z2 - z1)
    o['plate'][0].data.transform(Matrix.Translation((0, y1 + (.69 - z1) * (y2 - y1) / (z2 - z1) - .02, .69)) @ Matrix.Rotation(-k, 4, 'X'))
    for i in (-1, 1):                                          # forks
        add('fork', H.box('fork', .012, .075, .1, at=(i * .272, .27, .08)), H.box('fork', .055, .055, .012, at=(i * .215, -.335, g - .026)))
    return o, k


def wheels():
    """Back pair fixed, front pair on castors. The front left one is off a mop bucket."""
    out = []
    for n, x, y, r, w in (('wheel_0', .215, -.31, .066, .03), ('wheel_1', -.215, -.31, .056, .036), ('wheel_2', .3, .27, .096, .036), ('wheel_3', -.3, .27, .096, .036)):
        o = H.lathe(n, [(r * .5, -w / 2 - .002), (r - .004, -w / 2), (r, -w / 4), (r, w / 4), (r - .004, w / 2), (r * .5, w / 2 + .002)], 12)
        hub = H.lathe(n + '_hub', [(r * .34, -w / 2 - .007), (r * .34, w / 2 + .007)], 6)
        for q in (o, hub):
            q.data.transform(Matrix.Translation((x, y, r)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
        out.append((n, o, hub, (x, y, r)))
    legs = [[H.box('leg', .008, .055, .1, at=(i * .215 + j * .024, -.322, .055), top=(1, .7)) for j in (-1, 1)] for i in (1, -1)]
    return out, legs


def coat_trolley(o, wh, legs):
    every = [q for v in o.values() for q in v] + [q for w in wh for q in w[1:3]] + [q for v in legs for q in v]
    s = Coat(every, SMALL, rays=14, reach=.1)
    f = fine('slate', 4)
    s.paint(f, 14.5, s.of('tube'), form=4, contact=3, edge=0, dither=0)
    s.line(f, 9, s.of('tube') & (s.blotch(.05, 4) > .72))                       # zinc, gone dull in patches
    s.paint('orange', 2.7, s.of('sleeve'), form=1.1, edge=0, dither=0)
    h = s.of('sleeve') & (np.abs(np.abs(s.x) - .1) < .04)
    s.paint('orange', 3.9, h & (s.blotch(.02, 3) > .3), form=.8, edge=0, dither=0)       # two hands wide
    d = s.of('deck')
    s.paint(f, 12.5, d, form=3, contact=2, edge=3, dither=0)
    s.line(f, 16, d & (s.nz > .8) & (s.blotch(.09, 5) > .5))                     # where crates are slid on
    s.line('wood', 2, d & (s.nz > .8) & (s.blotch(.03, 12) > .84))
    s.paint(f, 6, s.of('under'), form=2, edge=2, dither=0)
    s.paint('mint', 1.9, s.of('tray'), form=.9, contact=.8, edge=1.3, dither=0)
    s.paint('teal', 2.4, s.of('floor'), form=.5, contact=1, edge=0, dither=0)
    s.paint('orange', 2.8, s.of('gun'), form=.8, edge=1.2, dither=0)              # the price gun
    s.line('slate', 1, s.of('gun') & (s.x > -.075))
    s.paint('amber', 3, s.of('roll'), form=.8, edge=1, dither=0)
    s.line('wood', 1.5, s.of('roll') & (np.hypot(s.x - .05, s.y - .275) < .02))
    s.paint('navy', 1.4, s.of('pen'), form=.6, edge=1, dither=0)
    s.paint(f, 12, s.of('lip'), form=3, edge=4, dither=0)
    b = s.of('buffer')
    s.paint('slate', 1.0, b, form=.9, contact=.5, edge=1.2, dither=0)
    s.line('mint', 2, b & (s.y < -.46) & (s.blotch(.035, 6) > .7))               # it has met the counter
    s.line('wood', 3, b & (s.y < -.46) & (s.blotch(.03, 9) > .78))
    s.paint(f, 9, s.of('plate'), form=1, edge=2, dither=0)
    s.paint(f, 9, s.of('fork', 'leg'), form=3, contact=3, edge=3, dither=0)
    for n, *_ in wh:
        w, h = s.of(n), s.of(n + '_hub')
        r = np.hypot(s.y - _[2][1], s.z - _[2][2])
        s.paint('slate', 2.4, w, form=1.1, edge=1.2, dither=0)                   # grey rubber: it must not mark a station floor
        s.line('slate', 1, w & (r < _[2][2] * .66))
        # a mark on the rim, so that you can see it turn
        s.line('bone', 3, w & (r < _[2][2] * .9) & (r > _[2][2] * .66) & (np.abs(np.arctan2(s.y - _[2][1], s.z - _[2][2])) < .5))
        s.paint(f, 17, h, form=3, edge=3, dither=0)
        if n == 'wheel_1':
            s.paint('orange', 2.2, w, form=1, edge=1.1, dither=0)
            s.line('orange', 1, w & (r < _[2][2] * .7) & (r > _[2][2] * .5))
    s.done('trolley')


def trolley():
    o, k = trolley_parts()
    wh, legs = wheels()
    coat_trolley(o, wh, legs)
    paper = Papers('trolley_papers_two', {'lug': prints.luggage(), 'shop': prints.stock_only(), 'tag': prints.bagtag(), 'string': Pix(2, 2, ('bone', 3))})
    m = o['plate'][0].data
    mid = sum((v.co for v in m.vertices), Vector()) / 8
    n = Vector((0, -math.cos(k), math.sin(k)))
    signs = [paper.upright('sign', 'lug', mid + n * .0055, face=0, lean=math.degrees(k), w=.55, h=.262), paper.upright('sign', 'shop', mid - n * .0055, face=180, lean=-math.degrees(k), w=.55, h=.254)]
    body = weld([q for v in o.values() for q in v] + signs, 'trolley', origin=(0, 0, 0))
    out = []
    for (name, a, b, at), leg in zip(wh, legs + [None, None]):
        a = weld([a, b], name, origin=at)
        if leg:                                                # castors swing about their pin, and the wheel turns in them
            c = hang(weld(leg, name.replace('wheel', 'castor'), origin=(at[0], -.335, DECK - .058)), body)
            hang(a, c)
        else:
            hang(a, body)
        out.append(a)
    (y2, z2) = BACK[1]
    at = Vector((.215, y2 + .01, z2 + .04))
    tag_ = [paper.upright('tag', 'tag', at + Vector((0, .018, -.1)), face=180, density=110), paper.upright('string', 'string', at + Vector((0, .016, -.03)), face=180, w=.008, h=.06)]
    tag_ = hang(weld(tag_, 'tag', origin=at), body)
    for n_, p in (('crate_0', (0, -.225, DECK)), ('crate_1', (0, .138, DECK)), ('hand_l', (.1, y2 + .012, z2 + .05)), ('hand_r', (-.1, y2 + .012, z2 + .05))):
        hang(H.empty(n_, p), body)
    return body


if __name__ == '__main__':
    H.begin()
    paper = Papers('crate_papers', prints.crate_sheet())
    c, g = crate(paper)
    bpy.context.view_layer.update()
    print('CRATE', H.stats([c]))
    peek('crate', [c], [Shot('play', yaw=28, k=8), Shot('back', yaw=28 + 180, k=8), Shot('side', yaw=28 + 90, k=8), Shot('near', None, 24, 24, .5, 4, 256), Shot('under', (0, 0, .1), 24, -30, .5, 4, 256)])
    if 'ship' in ARGS:
        ship('crate', [c])
    for q in H.tree([c]):                                      # the trolley wants these names
        if q.name.startswith('hand_'):
            q.name = 'crate_' + q.name
    t = trolley()
    bpy.context.view_layer.update()
    print('TROLLEY', H.stats([t]))
    two = []
    for i, y in enumerate((-.225, .138)):
        q = lay(c, (0, y, DECK), turn=180 * i + (3 if i else -2), name=f'load_{i}')
        r = lay(g, (0, 0, 0), name=f'load_{i}_goods')
        r.parent = q
        two.append(q)
    bpy.context.view_layer.update()
    peek('trolley', [t], [Shot('play', k=6), Shot('pushed away', yaw=28 + 180, k=6), Shot('near', (0, 0, .5), 24, 20, 1.15, 4, 160, 1.1)])
    peek('trolley_two', [t, *two], [Shot('play', k=6), Shot('pushed away', yaw=28 + 180, k=6), Shot('across', yaw=28 + 90, k=6), Shot('near', (0, 0, .5), -30, 20, 1.15, 4, 160, 1.1)])
    if 'ship' in ARGS:
        for q in two:
            for r in H.tree([q])[::-1]:
                bpy.data.objects.remove(r)
        ship('trolley', [t])
    else:
        H.export(r'C:/Users/ghost/AppData/Local/Temp/claude/s/456369044899/scratchpad/fixtures/trolley.glb', [t, *two])
