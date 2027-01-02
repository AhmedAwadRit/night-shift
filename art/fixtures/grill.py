"""The hot dog grill.   python tools/native/bl.py art/fixtures/grill.py [ship]

A cart that stood in a car park on match days. It still has the push bar and the skirt; the wheels
were taken off when it came indoors. Six rollers turn (`roller_0` to `roller_5`), the two
bottles can be picked up (`mustard`, `ketchup`), `heat` glows under the hood and `lamp` says how far they are: all three are coloured by the game."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
X, Z = .43, .39
BRICK = ['#2a0f0c', '#4a1a14', '#6f281c', '#933a27', '#b45638', '#d07f59']


def cart():
    s = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)
    o = [s('body', (-X, X), (.1, .84), (-Z, Z - .02), bevel=.014)]
    o.append(s('body', (-X, X), (.075, .11), (-Z, Z - .02)))
    # the bun drawer, in the lower half, left open by a hand's breadth
    o.append(s('gap', (-.3, .3), (.135, .335), (Z - .021, Z - .0185)))
    # a frame round the sign
    for q in ((-.385, .385, .815, .833), (-.385, .385, .337, .353)):
        o.append(s('bead', q[:2], q[2:], (Z - .022, Z - .004), bevel=.003))
    for x in (-.385, .367):
        o.append(s('bead', (x, x + .018), (.353, .815), (Z - .022, Z - .004), bevel=.003))
    return o


def metal():
    s = lambda name, x, h, z, **kw: T.slab(name, x, h, z, **kw)
    o = [s('top', (-.46, .46), (.862, .91), (-.42, .42), bevel=.012), s('top', (-.45, .45), (.84, .864), (-.41, .41))]
    # the box the rollers lie in
    for q in (((-.4, .4), (.91, 1.0), (.2, .215)), ((-.4, .4), (.91, 1.0), (-.3, -.285)), ((-.4, -.36), (.91, 1.055), (-.285, .2)), ((.36, .4), (.91, 1.055), (-.285, .2))):
        o.append(s('box', *q, bevel=.005))
    o.append(s('pan', (-.36, .36), (.911, .94), (-.285, .2)))
    # hood on two posts, with a turned-down lip
    o.append(s('hood', (-.4, .4), (1.362, 1.38), (-.3, .19), bevel=.005))
    o.append(s('hood', (-.4, .4), (1.336, 1.366), (.178, .192), bevel=.003))
    for x in (-.4, .388):
        o.append(s('hood', (x, x + .012), (1.336, 1.366), (-.3, .19)))
    o.append(s('hood', (-.4, .4), (1.336, 1.366), (-.3, -.288)))
    for x in (-.385, .36):
        o.append(s('post', (x, x + .025), (.91, 1.37), (-.31, -.285), bevel=.004))
    # knobs: the rollers, the heat
    o.append(s('box', (-.33, .38), (.875, .9), (.418, .424)))
    for x in (-.26, -.13):
        k = H.lathe('knob', [(.024, 0), (.021, .02), (0, .021)], 8)
        k.data.transform(Matrix.Translation(T.at(x, .888, .423)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        o.append(k)
        o.append(s('mark', (x - .003, x + .003), (.89, .908), (.443, .4455)))
    # the push bar, along the side
    for z in (-.26, .26):
        o.append(run('bar', [T.at(X - .01, .7, z), T.at(X + .028, .7, z)], .012))
    o.append(H.tube('bar', [T.at(X + .028, .7, -.31), T.at(X + .028, .7, .31)], .0135, seg=6))
    # tongs, hung on it
    for d in (-.012, .012):
        o.append(H.tube('tongs', [T.at(X + .046, .712, .12), T.at(X + .05, .6, .12 + d), T.at(X + .046, .47, .12 + d * 1.7)], [.007, .008, .011], seg=4))
    # drawer
    o.append(s('drawer', (-.31, .31), (.13, .34), (Z + .026, Z + .042), bevel=.006))
    o.append(s('drawer', (-.29, .29), (.14, .3), (Z + .024, Z + .028)))
    for x in (-.29, .278):
        o.append(s('drawer', (x, x + .012), (.14, .28), (Z - .02, Z + .03)))
    for x in (-.09, .09):
        o.append(run('bar', [T.at(x, .24, Z + .04), T.at(x, .24, Z + .062)], .009))
    o.append(H.tube('bar', [T.at(-.12, .24, Z + .062), T.at(.12, .24, Z + .062)], .011, seg=6))
    for x in (-.36, .36):                  # short legs where the axles were
        for z in (-.32, .3):
            o.append(s('leg', (x - .024, x + .024), (.0, .08), (z - .024, z + .024)))
    # mustard and the other one, in a rack at the end of the top
    for i, (z, name) in enumerate(((.33, 'mustard'), (.24, 'red'))):
        o.append(H.lathe(name, [(.031, 0), (.034, .01), (.034, .12), (.026, .142), (.012, .152), (.006, .195), (0, .196)], 9, at=T.at(.424 - .0, .91, z)))
    for h in (.965,):
        o.append(run('rack', [T.at(.385, h, .2), T.at(.385, h, .372), T.at(.459, h, .372), T.at(.459, h, .2)], .006))
    # napkins under a stone from the car park
    o.append(s('napkins', (-.45, -.33), (.91, .95), (.24, .37), bevel=.004))
    o.append(H.lathe('stone', [(.03, 0), (.04, .014), (.026, .034), (0, .04)], 7, at=T.at(-.385, .95, .3), squash=.75))
    return o


def buns():
    g = random.Random(2)
    o = []
    for i in range(5):
        x = -.232 + i * .115
        p = [(.014, 0), (.044, .02), (.05, .075), (.05, .13), (.04, .18), (.014, .2)]
        b = H.lathe('bun', p, 8, squash=.8)
        b.data.transform(Matrix.Translation(T.at(x, .285 + g.uniform(-.006, .008), Z - .16)) @ Matrix.Rotation(math.radians(g.uniform(-6, 6)), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        o.append(b)
    return o


def rollers():
    o = [H.tube(f'r{i}', [(-.35, 0, 0), (.35, 0, 0)], .029, seg=8) for i in range(1)][0]
    s = Coat([o], 64, T, rays=0)
    f = fine('slate', 4)
    s.paint(f, 14.5, form=1.5, edge=0, dither=0)
    a = np.arctan2(s.z, s.y)
    s.line('wood', 1.7, np.abs(np.mod(a + s.x * 5, math.tau) - 2) < .5)          # burnt on in a spiral: this is how one sees it turn
    s.line('wood', 2.8, np.abs(np.mod(a - s.x * 3, math.tau) - 4.4) < .24)
    s.line(f, 21, np.abs(np.mod(a, math.tau) - 5.4) < .3)
    s.line('slate', 1, np.abs(s.x) > .335)
    s.done('grill_roller')
    out = []
    for i in range(6):
        r = lay(o, T.at(0, 1.03, -.22 + i * .09), name=f'roller_{i}')
        out.append(r)
    H.bpy.data.objects.remove(o)
    return out


def coat_cart(o, near):
    s = Coat(o, BIG, T, near=near, rays=20, reach=.13)
    f, b = fine(BRICK, 4), s.of('body')
    s.paint(f, 11.4, b, form=3.2, contact=6, edge=3.2, dither=0)
    s.line(f, 14.2, b & (np.abs(s.nx) > .9) & (np.abs(s.z - .66) < .012))
    s.line('cream', 2.4, b & (np.abs(s.nx) > .9) & (np.abs(s.z - .62) < .017))
    s.line(f, 6.5, b & (s.z < .17 + .03 * s.blotch(.07, 5)))
    # fat, from the lip of the top down
    for x, l in ((-.33, .2), (.18, .11), (.31, .3)):
        s.line(f, 7, b & (s.ny < -.8) & (np.abs(s.gx - x) < .012) & (s.z > .84 - l))
    s.line('slate', 2.7, b & (s.blotch(.045, 8) > .82) & (s.hi < 2.5))
    # a bumper found it on the customers' side
    d = b & (s.nx > .8) & (np.hypot((s.gz + .05) * .6, s.z - .33) < .07)
    s.line(f, 8.6, d)
    s.line(f, 15.5, d & (np.hypot((s.gz + .05) * .6, s.z - .33) > .052) & (s.z < .33))
    s.line('slate', 3, d & (np.hypot((s.gz + .03) * .6, s.z - .34) < .017))
    s.paint('slate', .4, s.of('gap'), form=.2, dither=0)
    s.paint('cream', 2.1, s.of('bead'), form=1, contact=1, edge=1, dither=0)
    s.done('grill_cart')


def coat_metal(o):
    s = Coat(o, 96, T, rays=14, reach=.07)
    m = fine('slate', 4)
    s.paint(m, 14.5, s.of('top', 'box', 'hood', 'post', 'drawer'), form=4.4, contact=6, edge=3.8, dither=0)
    t = s.of('top', 'hood') & (s.nz > .8)
    s.line(m, 16.5, t & (s.blotch(.14, 4) > .55))
    s.line('wood', 2.2, s.of('top') & (s.nz > .8) & (s.gz > .2) & (np.abs(s.gx) < .3) & (s.blotch(.07, 6) > .84))
    s.paint('wood', 1.0, s.of('pan'), form=.4, contact=.6, edge=0, dither=.4)
    s.line('amber', 1.2, s.of('pan') & (s.blotch(.05, 3) > .6))
    s.paint('slate', .8, s.of('knob', 'leg'), form=1, edge=1, dither=0)
    s.line('bone', 4, s.of('mark'))
    s.paint(m, 15.5, s.of('bar', 'tongs', 'rack'), form=4.5, contact=3, edge=0, dither=0)
    a, r = s.of('mustard'), s.of('red')
    s.paint('amber', 3, a, form=1.2, contact=1, edge=.8, dither=0)
    s.paint('red', 2.7, r, form=1.2, contact=1, edge=.8, dither=0)
    s.line('bone', 3.4, (a | r) & (np.abs(s.z - .975) < .017))
    s.line('amber', 1, a & (s.z > 1.098))
    s.line('red', 1, r & (s.z > 1.098))
    s.paint('bone', 3.4, s.of('napkins'), form=1, contact=1, edge=.6, dither=0)
    s.line('bone', 2, s.of('napkins') & (np.abs(s.nz) < .5) & (np.mod(np.floor(s.px(s.z)), 2) == 0))
    s.paint('slate', 2, s.of('stone'), form=1.6, contact=1, edge=0, dither=.5)
    s.done('grill_metal')


def build():
    H.begin()
    m = metal()
    c = cart()
    coat_metal(m)
    coat_cart(c, m)
    b = buns()
    s = Coat(b, 64, T, rays=8, reach=.05)
    s.paint(['#7a4518', '#a5652a', '#cb8b46', '#e2ad6a', '#f2cf98'], 2.4, form=1.3, contact=1.3, edge=0, dither=.3)
    s.done('buns')
    r = rollers()
    paper = Papers('grill_papers', prints.grill_sheet())
    ps = [paper.upright('sign', 'sign', T.at(0, .584, Z - .019), w=33 / SOUTH[0], h=.46)]
    ps.append(paper.upright('permit', 'permit', T.at(X + .0015, .47, -.24), face=90, w=.24, h=.25, roll=2))
    ps.append(paper.upright('plate', 'plate', T.at(X + .0015, .2, .16), face=90, w=.16, h=.08))
    skirt = Papers('grill_skirt', dict(s=prints.stripes(48, 6)))
    for q in ((0, .83, 48, Z - .0185 + .001, 0), (90, .83, 48, X + .001, 0)):
        ps.append(skirt.upright('skirt', 's', T.at(q[3] if q[0] else 0, .832 - .008, -.01 if q[0] else q[3]), face=q[0], w=.76 if q[0] else .84, h=.05))
    heat = T.slab('heat', (-.35, .35), (1.345, 1.357), (-.22, .14), mat=H.mat('grill_heat_emit', color='#e07a34'))
    lamp = H.lathe('lamp', [(.03, 0), (.027, .012), (.014, .02), (0, .022)], 8, mat=H.mat('grill_lamp_emit', color='#d98a1c'))
    lamp.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    lamp.location = T.at(.33, .888, .424)
    g = H.mat('grill_glass', prints.grill_glass())
    panes = [H.mesh('pane', [T.at(*q) for q in ((-.39, 1.0, .208), (.39, 1.0, .208), (.39, 1.336, .186), (-.39, 1.336, .186))], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=g)]
    for k in (1, -1):
        q = [T.at(k * .394, h, z) for h, z in ((1.055, .2), (1.055, -.28), (1.336, -.28), (1.336, .186))]
        q = q if k > 0 else [q[1], q[0], q[3], q[2]]
        panes.append(H.mesh('pane', q, [(0, 1, 2, 3)], uvs=[(0, 0), (.6, 0), (.6, 1), (0, 1)], mat=g))
    gone = weld(gone_cards(paper, 'gone', (0, 1.17, -.06), None, T) + [paper.upright('gone', 'gone', T.at(0, 1.17, -.16), face=180, w=25 / SOUTH[0], h=12 / SOUTH[1], lean=8)], 'empty_0', origin=(0, 0, 0))
    # the bottles come out of the rack when somebody makes one by hand
    bottles = [weld([q for q in m if q.name.startswith(k)], name, origin=T.at(.424, .91, z)) for k, name, z in (('mustard', 'mustard', .33), ('red', 'ketchup', .24))]
    m = [q for q in m if q not in bottles]
    fixed = [weld(c + m + ps, 'grill'), *bottles, weld(b, 'once_buns', origin=(0, 0, 0)), weld([heat], 'heat'), lamp, weld(panes, 'panes'), *r, H.empty('light_0', T.at(0, 1.25, .12))]
    return fixed, [gone], slots('grill')


if __name__ == '__main__':
    fixed, gone, marks = build()
    bpy.context.view_layer.update()
    print(H.stats(fixed + gone + marks))
    dogs = stock('grill', [('hotdog', 3)])
    peek('grill', fixed + dogs, [Shot('play', k=6), Shot('turned', yaw=118, k=6), Shot('front', (0, 0, .95), 20, 24, 1.1, 4, 128, 1.15)])
    for q in dogs:
        bpy.data.objects.remove(q)
    (ship if 'ship' in ARGS else trial)('grill', fixed + ([] if 'ship' not in ARGS else gone) + marks)
