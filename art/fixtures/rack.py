"""The wire rack.   python tools/native/bl.py art/fixtures/rack.py [ship]

A shop fitter's gondola in plastic-coated wire: three slotted posts on sledges, two decks that
click into them, a grid down the middle. The grid is in the middle, not at the back, so that
the rack has goods on show whichever way round it is put, and so that you can always count
them. One corner has met the stock trolley."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

W = .945                       # half the width, to the middle of the end posts
DECKS = ((.23, .395), (.66, .335))              # where goods stand, and half the depth of the deck
R = .0105
FENCE = .078
# The coat is a grey with some of the shop's mint in it, half way down. In cream the rack was
# the brightest thing in the room and its goods came second.
WIRE = ['#1f2b2a', '#364744', '#526660', '#72867e', '#98aa9f', '#c8d3c8']


def pieces():
    """One of everything, in the place of its first copy."""
    o = {}
    for k, (h, d) in enumerate(DECKS):
        h -= R
        for v in 'abc':                                        # three, so that rust does not repeat
            o[f'rib_{k}{v}'] = run(f'rib_{k}{v}', [(0, -d, h + FENCE), (0, -d, h), (0, d, h), (0, d, h + FENCE)], R)
    for v in 'abc':
        o['long_' + v] = run('long_' + v, [(-W, 0, 0), (0, 0, 0), (W, 0, 0)], R)
    o['lip'] = run('lip', [(-W, 0, 0), (0, 0, 0), (W, 0, 0)], R)   # the front edges alone are light
    o['stem'] = run('stem', [(0, 0, .24), (0, 0, .62)], .009)
    o['stem_top'] = run('stem_top', [(0, 0, .67), (0, 0, 1.03)], .009)
    o['post'] = H.box('post', .036, .05, .98, at=(0, 0, .06), bevel=.006)
    o['cap'] = H.box('cap', .044, .058, .018, at=(0, 0, 1.034), bevel=.007)
    o['sledge'] = H.prism('sledge', [(-.4, .03), (.4, .03), (.4, .05), (.33, .072), (-.33, .072), (-.4, .05)], .044, face='side', bevel=.005)
    o['foot'] = H.lathe('foot', [(.026, 0), (.026, .01), (.012, .014), (.012, .034)], 8)
    for k, (h, d) in enumerate(DECKS):
        o[f'arm_{k}'] = H.prism(f'arm_{k}', [(-d, h - .035), (-.02, h - .06), (-.02, h + .07), (-.07, h + .062), (-d, h - .005)], .012, face='side')
    o['rail'] = H.prism('rail', [(-.012, -.036), (-.003, -.042), (.011, .024), (.004, .032)], .9, face='side')
    o['stub'] = H.prism('stub', [(-.012, -.036), (-.003, -.042), (.011, .024), (.004, .032)], .34, face='side')
    o['gate'] = run('gate', [(0, -.3, 0), (0, -.3, .13), (0, .3, .13), (0, .3, 0)], R)
    return o


def coat(o):
    s = Coat(list(o.values()), SMALL, rays=0)
    wires = [k for k in o if k.split('_')[0] in ('rib', 'long', 'stem', 'gate')]
    w = s.of(*wires)
    f = fine(WIRE, 4)
    s.paint(f, 11, w, form=3.6, edge=0, dither=0)
    s.line(f, 7, w & (s.blotch(.06, 6) > .8))
    s.paint(f, 16.6, s.of('lip'), form=3, edge=0, dither=0)
    for k, sd in (('b', 11), ('c', 23)):
        m = s.of('rib_0' + k, 'rib_1' + k, 'long_' + k)
        s.rust(m, .16, .035, sd)
    bend = np.zeros_like(w)
    for k, (h, d) in enumerate(DECKS):                         # the coat always cracks at the bends
        bend |= s.of(*[f'rib_{k}{v}' for v in 'abc']) & (np.hypot(np.abs(s.y) - d, s.z - h + R) < .03)
    s.line('wood', 2.6, bend & (s.blotch(.02, 3) > .45))
    p = s.of('post')
    s.paint(f, 12, p, form=3, contact=1, edge=4, dither=0)
    slot = p & (np.abs(np.where(np.abs(s.ny) > .7, s.x, s.y)) < .0075) & (np.mod(np.floor(s.px(s.z)), 5) < 3) & (s.z > .1)
    s.line(f, 3.5, slot)
    s.line('wood', 2.4, p & (s.z < .12) & (s.blotch(.03, 5) > .5))
    s.paint('teal', 2, s.of('cap'), form=.8, edge=1, dither=0)
    s.paint(f, 10.5, s.of('sledge'), form=3, edge=4, dither=0)
    s.line('wood', 2.2, s.of('sledge') & (s.blotch(.05, 8) > .66))
    s.paint('slate', .8, s.of('foot'), form=.6, edge=.4, dither=0)
    s.paint(f, 12, s.of('arm_0', 'arm_1'), form=2.6, edge=3, dither=0)
    r = s.of('rail', 'stub')
    s.paint('teal', 2.3, r, form=.7, edge=1.2, dither=0)
    s.line('teal', 4.2, r & (s.z > .0215) & (s.ny < -.5))
    s.line('teal', 1, r & (s.z < -.034) & (s.ny < -.5))
    s.done('rack')


def assemble(o):
    out = []
    put = lambda k, x=0.0, y=0.0, z=0.0, **kw: out.append(lay(o[k], (x, y, z), **kw))
    g = random.Random(2)
    n = 14
    for k, (h, d) in enumerate(DECKS):
        for i in range(n):
            put(f'rib_{k}' + g.choice('aaaabc'), -.9 + 1.8 * i / (n - 1))
        for y, z in ((-d, h - R), (d, h - R), (-.12, h - 3 * R), (.12, h - 3 * R)):
            put('long_' + g.choice('aabc'), 0, y, z)
        for y in (-d, d):
            put('lip', 0, y, h + FENCE - R)
        for x in (-W, 0, W):
            put(f'arm_{k}', x)
            put(f'arm_{k}', x, turn=180)
        put('gate', 0, 0, h)
    for x in (-W, 0, W):
        put('post', x)
        put('cap', x)
        put('sledge', x)
        for y in (-.35, .35):
            put('foot', x, y)
    for i in range(8):
        x = -W + W * (i % 4 + 1) / 5 + (i > 3) * W
        put('stem', x)
        put('stem_top', x)
    for h in (.36, .49, .8, .92, 1.03):
        put('long_' + g.choice('abc'), 0, 0, h)
    put('long_a', 0, 0, .075)
    # price rails: seven and a bit out of eight
    for k, (h, d) in enumerate(DECKS):
        for i, x in enumerate((-.4725, .4725)):
            put('rail', x, -d - .012, h)
            if (k, i) != (0, 0):
                put('rail', x, d + .012, h, turn=180)
    put('stub', -.72, DECKS[0][1] + .012, .23, turn=180)
    for v in o.values():
        bpy.data.objects.remove(v)
    return weld(out, 'rack')


def bent(o):
    """The corner nearest the stockroom door: pushed down and in by something on wheels."""
    ease = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t)))
    for v in o.data.vertices:
        x, y, z = v.co
        if z < .36 and z > .1:
            k = ease((x - .7) / .26) * ease((-y - .12) / .3)
            v.co = (x - .035 * k, y + .05 * k, z - .062 * k)
    o.data.update()
    return o


def dress(paper, flag):
    """Tickets on the rack itself. The jokes are objects of their own, named once_*: a shop may
    have eight racks, and only the first of them says NEW."""
    out = []
    lean = 12
    y0, y1 = -DECKS[0][1] - .024, -DECKS[1][1] - .024
    put = lambda k, x, y, z, **kw: out.append(paper.upright('ticket', k, (x, y, z), lean=lean, density=136, **kw))
    for i, (x, k) in enumerate(((-.8, 0), (-.42, 1), (-.13, 3), (.2, 1), (.52, 2))):
        put(f'ticket_{k}', x, y0, .224)
    for i, (x, k) in enumerate(((-.72, 3), (.3, 0), (.72, 1), (.86, 3))):
        put(f'ticket_{k}', x, y1, .654)
    new = weld([paper.upright('ticket', 'scrawl', (-.3, y1 - .004, .643), lean=lean, w=16 / 50, h=11 / 50, roll=-5)], 'once_new')
    for x, z, k in ((.55, .654, 2), (-.35, .654, 0), (.3, .224, 1), (.76, .224, 0)):
        d = DECKS[z > .5][1] + .024
        out.append(paper.upright('ticket', f'ticket_{k}', (x, d, z), face=180, lean=lean, density=136))
    each = weld([paper.upright('ticket', 'one_each', (-.47, y0 - .002, .109), w=35 / SOUTH[0], h=8 / SOUTH[1])], 'once_one_each')
    # carton under one place; an object of its own, for about half of the racks
    o = paper.sheet('liner', 'liner', w=.86, h=.76, at=(.475, 0, .2345), n=6)
    for v in o.data.vertices:
        v.co.z += .006 * math.sin(v.co.y * 9 + 1) * (abs(v.co.y) > .1) + .012 * max(0, abs(v.co.y) - .3) * 4 * (v.co.x > .5)
    liner = weld([o], 'some_liner')
    a = weld(out, 'papers')
    # the thing that sticks out so that you walk into it
    f = flag.upright('talker', 'talker', (.115, y1 - .05, .7), face=90, w=.13, h=.13)
    stem = flag.carton('stem', .012, .07, .012, 'stem', at=(.115, y1 - .012, .652))
    return [a, liner, new, each, weld([f, stem], 'once_talker')]


def empties(paper):
    """What a place looks like when it has sold out: the tray they came in, and a card."""
    out = []
    for p, x in enumerate((-.48, .48)):
        o = []
        h = DECKS[1][0] + .004
        tray = paper.sheet('tray', 'crushed', w=.42, h=.24, at=(0, 0, 0))
        lip = [paper.upright('lip', 'card', (0, -.12, .026), w=.42, h=.05, lean=-14), paper.upright('lip', 'card_dark', (0, .12, .034), w=.42, h=.07, lean=-8), paper.upright('lip', 'card', (-.21, 0, .02), face=-90, w=.24, h=.04, lean=-20), paper.upright('lip', 'card_dark', (.21, 0, .03), face=-90, w=.24, h=.06, lean=6)]
        back = [paper.upright('lip', 'card', (0, .121, .034), face=180, w=.42, h=.07, lean=8), paper.upright('lip', 'card', (.211, 0, .03), face=90, w=.24, h=.06, lean=-6)]
        for q in [tray, *lip, *back]:
            q.data.transform(Matrix.Translation((x + (.1 if p else -.09), -.17, h)) @ Matrix.Rotation(math.radians(13 if p else -9), 4, 'Z'))
            o.append(q)
        for y, face in ((-.016, 0), (.016, 180)):
            for z in (.86, .44):
                o.append(paper.upright('gone', 'gone', (x + (.05 if z > .5 else -.12), y, z), face=face, w=21 / SOUTH[0], h=12 / SOUTH[1], roll=0))
        o = weld(o, f'empty_{p}', origin=(x, 0, 0))
        out.append(o)
    return out


def build():
    H.begin()
    o = pieces()
    coat(o)
    rack = bent(assemble(o))
    paper = Papers('rack_papers', prints.rack_sheet())
    flag = Papers('rack_flag_cut_two', {'talker': prints.talker(), 'stem': Pix(3, 3, ('mint', 3))})
    return [rack, *dress(paper, flag)], empties(paper), slots('rack')


if __name__ == '__main__':
    fixed, gone, marks = build()
    bpy.context.view_layer.update()
    print(H.stats(fixed + gone + marks))
    full = stock('rack', [('crisps', 8), ('candles', 5)])
    near = Shot('corner', (.6, -.35, .35), 28, 35, .9, 6, 64)
    peek('rack', fixed, [Shot('play', k=5), Shot('turned', yaw=28 + 90, k=5), Shot('behind', yaw=208, k=5), Shot('front', (0, 0, .5), 8, 14, 1.25, 4, 128, 2.2), near])
    peek('rack_full', fixed + full, [Shot('play', k=5), Shot('turned', yaw=28 + 90, k=5), Shot('front', (0, 0, .5), 8, 14, 1.25, 4, 128, 2.2)])
    for o in full:
        bpy.data.objects.remove(o)
    half = stock('rack', [('crisps', 6), None])
    peek('rack_gone', fixed + half + gone[1:], [Shot('play', k=5), Shot('turned', yaw=28 + 90, k=5), Shot('front', (0, 0, .5), 8, 14, 1.25, 4, 128, 2.2)])
    for o in half:
        bpy.data.objects.remove(o)
    if 'ship' in ARGS:
        ship('rack', fixed + gone + marks)
    else:
        trial('rack', fixed + marks)
