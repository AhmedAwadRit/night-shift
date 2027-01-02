"""What one can buy besides what the browser version had: the bargain bin, the open cooler, the table, the scales, and
three things to lie on the floor.
    python tools/native/bl.py art/fixtures/extra.py [bin cooler table scales mat runner rug] [ship]

Goods stand on the slot_<place>_<item> in here: nobody measured these anywhere else. Sizes are data/decor.json's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import small_prints as D
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)


def _slots(place, pts):
    out = []
    for i, p in enumerate(pts):
        e = H.empty(f'slot_{place}_{i:02d}', T.at(*p[:3]))
        if len(p) > 3:
            e.rotation_euler = tuple(math.radians(a) for a in p[3:])
        out.append(e)
    return out


# ---------------------------------------------------------------- the bargain bin

def bin_():
    """A laundry basket on a fruit crate. Things are thrown in, so they lie as they fell."""
    g = random.Random(7)
    box = [T.slab('slat', (-.36, .36), (h, h + .07), (z0, z1), bevel=.006) for h in (.03, .125) for z0, z1 in ((-.33, -.314), (.314, .33))]
    box += [T.slab('slat', (x0, x1), (h, h + .07), (-.314, .314), bevel=.006) for h in (.03, .125) for x0, x1 in ((-.36, -.344), (.344, .36))]
    box += [T.slab('corner', (x - .025, x + .025), (0, .22), (z - .025, z + .025), bevel=.004) for x in (-.32, .32) for z in (-.29, .29)]
    box.append(T.slab('top', (-.35, .35), (.2, .215), (-.32, .32)))
    L = [(round_rect(.34, .31, .1, 3), .22), (round_rect(.4, .37, .11, 3), .54)]
    wires = []
    n = len(L[0][0])
    for k in range(6):                                                      # hoops
        t = k / 5
        pts = [T.at(a[0] + (b[0] - a[0]) * t, .22 + .32 * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(L[0][0], L[1][0])]
        wires.append(wire('hoop', pts + [pts[0]], .0105 if k < 5 else .016, sides=4 if k < 5 else 6))
    for j in range(0, n):                                                   # uprights, and some between
        a, b = L[0][0][j], L[1][0][j]
        wires.append(wire('rib', [T.at(a[0], .22, a[1]), T.at(b[0], .54, b[1])], .0095))
        c, d = L[0][0][(j + 1) % n], L[1][0][(j + 1) % n]
        if math.hypot(c[0] - a[0], c[1] - a[1]) > .2:
            for q in range(1, 6):
                t = q / 6
                wires.append(wire('rib', [T.at(a[0] + (c[0] - a[0]) * t, .22, a[1] + (c[1] - a[1]) * t), T.at(b[0] + (d[0] - b[0]) * t, .54, b[1] + (d[1] - b[1]) * t)], .0095))
    wires.append(loft('floor', [(round_rect(.335, .305, .1, 3), .225), (round_rect(.345, .315, .1, 3), .24)], T, close=(True, True)))
    stick = [T.slab('stick', (-.345, -.325), (.3, .92), (-.33, -.316))]
    s = Coat(box + stick, BIG, T, near=wires, rays=14, reach=.12)
    w = fine('wood', 4)
    s.paint(w, 13 + (s.blotch(.12, 3) - .5) * 4, form=4, contact=6, edge=4, dither=0)
    s.line(w, 5, s.of('slat') & (np.abs(np.mod(s.gx * 1.7 + s.z * .3, .31)) < .008))
    s.done('bin_crate')
    s = Coat(wires, BIG, T, near=box, rays=10, reach=.1)
    f = fine('red', 4)
    s.paint(f, 11, form=5, contact=5, edge=2, dither=0)
    s.line('slate', 3.4, s.of('hoop') & (s.z > .53) & (s.blotch(.08, 4) > .62))            # hands
    s.done('bin_basket')
    C = Papers('bin_card', dict(c=D.reduced()))
    card = C.upright('card', 'c', T.at(-.235, .86, -.31), w=.34, h=.26, roll=-4)
    gone = Papers('bin_gone', dict(c=_empty())).upright('empty_0', 'c', T.at(.05, .3, .0), w=.3, h=.15, lean=62, roll=8)
    at = []
    for i in range(8):                                                      # the last is on top and goes first
        low = i < 5
        x, z = ((-.19, -.13), (.17, -.14), (.0, .02), (-.18, .15), (.18, .14), (-.08, -.06), (.11, .03), (-.05, .12))[i]
        at.append((x, .27 if low else .4, z, g.uniform(-24, 24), g.uniform(-24, 24), g.uniform(-60, 60)))
    return [weld(box + stick + wires + [card], 'body', origin=(0, 0, 0)), _named(gone, 'empty_0')] + _slots(0, at)


def _named(o, name):
    o.name = o.data.name = name
    return o


def _empty(w=26, h=13):
    p = paper(w, h, 'bone', 3)
    p.text((w - wide('EMPTY')) // 2, 4, 'EMPTY', ('red', 2))
    return p


# ---------------------------------------------------------------- the open cooler

def cooler():
    """From the market hall. It cools the whole shop a little, which nobody has asked it to do."""
    o = [T.slab('tub', (-.95, .95), (.06, .44), (-.4, .4), bevel=.02, seg=2), T.slab('kick', (-.9, .9), (0, .07), (-.36, .34)),
         T.slab('back', (-.95, .95), (.44, .9), (-.4, -.31), bevel=.014), T.slab('hood', (-.95, .95), (.86, .92), (-.4, -.08), bevel=.014),
         T.slab('bumper', (-.965, .965), (.2, .25), (.37, .425), bevel=.014)]
    o += [H.prism('cheek', [(-.4, .42), (.4, .42), (.4, .56), (-.06, .9), (-.4, .9)], .035, at=T.at(x, 0, 0), face='side', bevel=.008) for x in (-.935, .935)]
    for c in o[-2:]:                                                        # prism's side runs to the back; we want the low end in front
        c.data.transform(Matrix.Translation(Vector((0, 0, 0))) @ Matrix.Scale(-1, 4, (0, 1, 0)))
        c.data.flip_normals()
    o += [T.slab('well', (-.91, .91), (.4405, .452), (-.31, .36)), T.slab('divide', (-.012, .012), (.45, .58), (-.31, .36), bevel=.004)]
    o += [T.slab('grille', (.35, .8), (.1, .17), (.4, .406))]
    s = Coat(o, BIG, T, rays=16, reach=.16)
    m = fine('bone', 4)
    s.paint(m, 11.2, form=4, contact=6, edge=3, dither=0)
    s.paint(fine('water', 4), 7, s.of('tub') & (s.ny < -.7) & (s.z > .26) & (s.z < .41), form=2, contact=3, edge=1, dither=0)
    s.line('water', 4, s.of('tub') & (s.ny < -.7) & (np.abs(s.z - .335) < .012))
    s.paint(fine('slate', 4), 5, s.of('kick', 'grille'), form=3, contact=5, edge=2, dither=0)
    s.line('slate', 0, s.of('grille') & (np.mod(np.floor(s.px(s.z)), 2) < 1))
    s.paint('slate', 2.4, s.of('bumper'), form=1, contact=1, edge=1, dither=0)
    s.scratches(16, s.of('bumper'), s.gx, s.z, 'slate', 4, length=(.05, .2), lean=.1, seed=2)
    s.paint(fine(['#54707a', '#7f9ca3', '#a9c4c8', '#cfe4e4', '#edf8f6'], 4), 10, s.of('well', 'divide') | (s.of('back') & (s.ny < -.7)), form=3, contact=5, edge=2, dither=0)
    s.line('bone', 4, s.of('well') & (s.blotch(.06, 8) > .62))                              # frost
    s.rust(s.of('tub') & (s.z < .14), .22, .06, 5)
    s.done('cooler')
    C = Papers('cooler_sign_emit', dict(c=D.cold()))
    sign = _named(C.upright('glow_sign', 'c', T.at(0, .89, -.0785), w=1.78, h=.055), 'glow_sign')
    lamp_ = T.slab('glow_tube', (-.86, .86), (.842, .858), (-.2, -.17), mat=H.mat('cooler_tube_emit', color='#e6fbff'))
    p = Pix(64, 12)
    p.a[:] = (200, 235, 240, 24)
    for x in (12, 13, 15, 40, 41):
        p.a[:, x:x + 2] = (240, 255, 255, 52)
    p.a[:1] = (225, 245, 245, 160)
    glass = H.mesh('pane', [T.at(-.915, .44, .385), T.at(.915, .44, .385), T.at(.915, .6, .385), T.at(-.915, .6, .385)], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=H.mat('cooler_pane_glass_two', p))
    G = Papers('cooler_gone', dict(c=_empty()))
    out = [weld(o, 'body', origin=(0, 0, 0)), _named(weld([sign, lamp_], 'glow_sign'), 'glow_sign'), glass]
    for place, cx in enumerate((-.47, .47)):
        out.append(_named(G.upright('gone', 'c', T.at(cx, .55, .02), w=.34, h=.17, lean=24), f'empty_{place}'))
        out += _slots(place, [(cx + x, .455 + (.02 if z < 0 else 0), z) for z in (-.17, .12) for x in (-.3, -.1, .1, .3)])
    return out


# ---------------------------------------------------------------- the table

def table():
    """For two. Nobody has ever seen two at it."""
    o = [H.lathe('top', [(.0, .722), (.34, .722), (.352, .73), (.352, .752), (.344, .76), (0, .76)], 20), H.lathe('post', [(.24, 0), (.25, .012), (.2, .03), (.05, .05), (.034, .09), (.03, .68), (.07, .715), (.12, .722)], 14)]
    for x, z in ((-.68, .06), (.68, -.05)):
        o.append(H.lathe('seat', [(0, .44), (.158, .44), (.17, .452), (.17, .476), (.15, .49), (0, .494)], 14, at=T.at(x, 0, z)))
        o.append(H.lathe('leg', [(.15, 0), (.158, .01), (.13, .024), (.034, .04), (.024, .07), (.022, .41), (.06, .44)], 12, at=T.at(x, 0, z)))
        o.append(H.tube('rest', [T.at(x + .11 * math.sin(math.tau * k / 12), .17, z + .11 * math.cos(math.tau * k / 12)) for k in range(13)], .009, seg=5, caps=False))
    o += [H.lathe('sugar', [(.036, 0), (.04, .006), (.036, .09), (.03, .1), (.014, .12), (.01, .15), (0, .152)], 10, at=T.at(.1, .76, -.13)),
          H.lathe('tray', [(.05, 0), (.056, .014), (.05, .018), (.042, .006), (0, .006)], 10, at=T.at(-.17, .76, -.1)),
          H.tube('pencil', [T.at(.03, .766, .17), T.at(.13, .766, .1)], .005, seg=5)]
    s = Coat(o, 80, T, rays=16, reach=.14)
    c = fine('slate', 4)
    s.paint(c, 14, s.of('post', 'leg', 'rest'), form=6, contact=5, edge=3, dither=0)
    top = s.of('top')
    s.paint(fine('teal', 4), 12 + (s.blotch(.03, 2) > .6) * 1.0, top, form=2, contact=3, edge=0, dither=0)
    s.line(c, 16, top & (np.hypot(s.gx, s.gz) > .345))
    s.ring(s.gx + .05, s.gz - .12, .045, top & (s.nz > .8), fine('teal', 4), 8, w=1.3)
    s.ring(s.gx - .16, s.gz - .02, .04, top & (s.nz > .8), fine('teal', 4), 15, w=1.3, seed=3)
    s.paint(fine('red', 4), 10.5, s.of('seat'), form=4, contact=4, edge=3, dither=0)
    s.line('slate', 3.4, s.of('seat') & (np.abs(s.z - .464) < .009) & (np.abs(s.nz) < .5))
    s.line('slate', 1, s.of('seat') & (s.nz > .8) & (np.abs(s.gx - .68 - (s.gz + .05) * .5) < .009) & (np.abs(s.gz + .05) < .08))       # mended with tape
    s.paint('bone', 3.6, s.of('sugar'), form=1.2, contact=1, edge=.5, dither=0)
    s.line('slate', 4, s.of('sugar') & (s.z > .855))
    s.paint('amber', 2, s.of('tray'), form=1.4, contact=1, edge=.8, dither=0)
    s.paint('amber', 3, s.of('pencil'), form=.6, edge=0, dither=0)
    s.done('table')
    C = Papers('table_paper', dict(c=D.crossword()))
    return [weld(o + [C.sheet('crossword', 'c', w=.22, h=.17, at=T.at(.02, .7625, .12), turn=14)], 'body', origin=(0, 0, 0))]


# ---------------------------------------------------------------- the weighing machine

def scales():
    """Cast iron, from the pier, when there was a pier. The needle rests a little under nought."""
    o = [T.slab('base', (-.27, .27), (0, .07), (-.3, .36), bevel=.016, seg=2), T.slab('tread', (-.2, .2), (.07, .1), (-.04, .31), bevel=.01),
         T.slab('plinth', (-.15, .15), (.07, .26), (-.28, -.06), bevel=.016)]
    o.append(loft('column', [(round_rect(a, b, .03, 2), h) for a, b, h in ((.11, .08, .26), (.085, .062, .36), (.075, .055, .9), (.1, .07, 1.08), (.115, .08, 1.12))], Tiles(0, .17), close=(True, True)))
    head = H.lathe('head', [(0, 0), (.25, 0), (.27, .02), (.27, .14), (.255, .165), (.225, .165), (.215, .15), (0, .15)], 22)
    head.data.transform(Matrix.Translation(T.at(0, 1.4, -.255)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    o.append(head)
    crest = H.prism('crest', [(-.12, 1.655), (.12, 1.655), (.085, 1.7), (.03, 1.71), (0, 1.74), (-.03, 1.71), (-.085, 1.7)], .06, at=T.at(0, 0, -.18), bevel=.008)
    o.append(crest)
    o += [T.slab('coin', (-.05, .05), (.96, 1.06), (-.12, -.085), bevel=.008)]
    s = Coat(o, 72, T, rays=16, reach=.14)
    f = fine(['#1b0d10', '#3f161a', '#6b2024', '#98302d', '#bf5140', '#e08a68'], 4)
    s.paint(f, 10.4, form=6, contact=6, edge=4, dither=0)
    b = fine('amber', 4)
    s.paint(b, 9, s.of('crest', 'coin'), form=4, contact=4, edge=3, dither=0)
    s.line('slate', 0, s.of('coin') & (np.abs(s.gx) < .007) & (np.abs(s.z - 1.01) < .024) & (s.ny < -.5))
    s.line(b, 9, s.of('head') & (np.hypot(s.gx, s.z - 1.4) > .215) & (np.hypot(s.gx, s.z - 1.4) < .256) & (s.ny < -.5))
    s.paint(fine('slate', 4), 8, s.of('tread'), form=3, contact=4, edge=4, dither=0)
    s.line('slate', 1, s.of('tread') & (s.nz > .8) & ((np.mod(np.floor(s.px(s.gx + 2)), 5) == 0) | (np.mod(np.floor(s.px(s.gz + 2)), 5) == 0)))
    s.line('slate', 4, s.of('tread') & (s.nz > .8) & (s.blotch(.06, 5) > .6) & (np.hypot(s.gx, s.gz - .13) < .13))
    s.line('slate', 1.4, s.of('base', 'plinth', 'column') & (s.blotch(.05, 6) > .78))
    s.done('scales')
    C = Papers('scales_face_cut', dict(d=D.weight(), p=D.plate()))
    face = C.upright('face', 'd', T.at(0, 1.4, -.0995), w=.43, h=.43)
    plate = C.upright('plate', 'p', T.at(0, .66, -.104), w=.13, h=.075)
    a = math.radians(-150)
    nd = H.mesh('needle', [(-.009, 0, -.045), (.009, 0, -.045), (.003, 0, .165), (-.003, 0, .165)], [(0, 1, 2, 3)], mat=H.mat('scales_needle', color='#14181a'))
    nd.location = T.at(0, 1.4, -.094)
    nd.rotation_euler = (0, a, 0)
    return [weld(o + [face, plate], 'body', origin=(0, 0, 0)), nd]


# ---------------------------------------------------------------- what lies on the floor

def _flat(name, w, d, art, round_=False, fringe=None):
    """A mat with a top, and an edge as thick as a finger. Nothing underneath: only the floor sees that."""
    h = .016
    if round_:
        n = 30
        ring = [(w / 2 * math.sin(math.tau * i / n), w / 2 * math.cos(math.tau * i / n)) for i in range(n)]
    else:
        ring = [(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)]
    v = [T.at(x, 0, z) for x, z in ring] + [T.at(x * (1 - .012 / w), h, z * (1 - .012 / d)) for x, z in ring]
    n = len(ring)
    f = [tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    uv = [(x / w + .5, .5 - z / d) for x, z in ring]
    for i in range(n):
        q = uv[i], uv[(i + 1) % n]
        uv += [q[0], q[1], q[1], q[0]]
    uv = [(min(.995, max(.005, a)), min(.995, max(.005, b))) for a, b in uv]
    o = H.mesh(name, v, f, uvs=uv, mat=H.mat(f'{name}_top', art))
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    out = [o]
    for x in (-1, 1) if fringe else ():
        for i in range(25):
            z = -d / 2 + d * (i + .5) / 25
            out.append(H.mesh('fringe', [T.at(x * w / 2, .006, z - .011), T.at(x * w / 2, .006, z + .011), T.at(x * (w / 2 + .05), .003, z + .006 + .005 * (i % 3)), T.at(x * (w / 2 + .05), .003, z - .006 + .005 * (i % 3))], [(0, 1, 2, 3)], mat=H.mat('fringe_two', color=fringe)))
    return [weld(out, 'body', origin=(0, 0, 0))]


def mat():
    return _flat('mat', 1.8, .8, D.mat())


def runner():
    return _flat('runner', 2.86, .8, D.runner(), fringe='#d9cba6')


def rug():
    return _flat('rug', 1.9, 1.9, D.rug(), round_=True)


ALL = dict(bin=bin_, cooler=cooler, table=table, scales=scales, mat=mat, runner=runner, rug=rug)

if __name__ == '__main__':
    for name in [a for a in ARGS if a in ALL] or list(ALL):
        H.begin()
        o = ALL[name]()
        bpy.context.view_layer.update()
        print('MADE', name, {k: v for k, v in H.stats(o).items() if k in ('tris', 'inside_out', 'zero_faces', 'size (w, h, d)', 'base')})
        show = o
        if name in ('bin', 'cooler'):
            show = [q for q in o if not q.name.startswith('empty_')]
        peek(name, show, [Shot('play', k=6), Shot('near', yaw=12, pitch=22, k=3, density=150)])
        if 'ship' in ARGS:
            ship(name, o)
