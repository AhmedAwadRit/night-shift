"""The shelves behind the till.   python tools/native/bl.py art/fixtures/backbar.py [ship]

Three luggage racks out of a scrapped N12, screwed to the wall one above another: cast arms,
ash slats, two rails to stop cases sliding, the reading lamps still under the lowest. They
come from next door, they are the right depth, and they were free.

They hang as they do in the game, so do not turn them: the wall is x = 0, goods face +x, and
the origin is on the floor at the middle of a unit (z = 1.6 + 1.12 i). What makes the second
and third unit different from the first is in unit_0, unit_1 and unit_2: show one, hide two.

Nothing pinned between .8 and the lowest rack can be seen in play: the rack is in front of it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prints
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
DECKS = (1.335, 1.775, 2.2)
SPOTS = [(.17, h, z) for h in DECKS[:2] for z in (-.3, 0, .3)]      # src/view/shell.ts, backWall
ARM = [(0, -.17), (.028, -.17), (.058, -.1), (.15, -.052), (.3, -.034), (.348, -.012), (.357, .06), (.333, .064), (.322, .012), (.3, 0), (0, 0)]


def rack():
    o = []
    for z in (-.4, .4):
        o.append(T.slab('batten', (.001, .02), (1.12, 2.32), (z - .03, z + .03), bevel=.004))
    for h in DECKS:
        for z in (-.485, .485):
            o.append(H.prism('arm', [(x, y - .018) for x, y in ARM], .024, at=T.at(0, h, z), face='front', bevel=.004))
        for i in range(3):
            o.append(T.slab('slat', (.022 + .097 * i, .107 + .097 * i), (h - .018, h), (-.515, .515)))
        for x, y in ((.345, .042), (.338, .006)):
            o.append(H.tube('rail', [T.at(x, h + y, .53), T.at(x, h + y, -.53)], .0115, seg=6))
    o.append(T.slab('lamps', (.09, .25), (DECKS[0] - .062, DECKS[0] - .02), (-.3, .3), bevel=.008))
    return o


def coat_rack(o):
    s = Coat(o, 96, T, rays=14, reach=.12)
    f = fine('slate', 4)
    s.paint(f, 14.5, s.of('arm'), form=3.6, contact=5, edge=4, dither=0)
    s.line(f, 9, s.of('arm') & (s.blotch(.05, 3) > .74))
    s.paint(f, 16, s.of('rail'), form=4, contact=3, edge=0, dither=0)
    g = fine('wood', 4)
    w = s.of('slat')
    i = np.floor((s.gx - .015) / .097) + 3 * np.floor(s.z * 1.9)
    s.paint(g, 14.6 + np.sin(i * 2.3) * 1.2, w, form=2.6, contact=2.6, edge=1.2, dither=0)
    s.line(g, 12.6, w & (np.mod(np.floor(s.px(s.gx) + np.sin(s.gz * 5 + i) * 1.4), 5) == 0) & (s.blotch(.16, 6) > .6))         # grain, a little
    s.line(g, 16.5, w & (s.gx > .29) & (s.blotch(.06, 4) > .5))                   # varnish worn off where cases came down
    s.paint(g, 8.6, s.of('batten'), form=2, contact=2, edge=2, dither=0)
    for h in DECKS:
        s.line(f, 16, s.of('batten') & (s.nx > .5) & (np.hypot(np.abs(s.gz) - .4, s.z - h + .1) < .011))
    s.paint(f, 12.5, s.of('lamps'), form=3, contact=3, edge=3, dither=0)
    s.done('backbar')


def placed(objs, name, x, h, z, face):
    """Weld in its own frame, then stand it somewhere: its axes stay its own."""
    o = weld(objs, name, origin=(0, 0, 0))
    o.location, o.rotation_euler = T.at(x, h, z), (0, 0, math.radians(face))
    return o


def fan():
    """Kept for three weeks of the year and dusted for none."""
    base = [H.lathe('base', [(.078, 0), (.08, .012), (.034, .032), (.017, .05)], 10), H.box('neck', .028, .03, .1, at=(0, .012, .045))]
    motor = H.lathe('motor', [(0, 0), (.042, .004), (.046, .05), (.03, .085), (0, .09)], 8)
    motor.data.transform(Matrix.Translation((0, 0, .195)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    ring = [(.128 * math.sin(math.tau * i / 14), -.022, .195 + .128 * math.cos(math.tau * i / 14)) for i in range(15)]
    band = H.tube('band', ring, .0105, seg=4, caps=False)
    blades = []
    for k in range(3):
        b = H.surface('blade', lambda u, v, a=k * math.tau / 3: ((.02 + .088 * v) * math.sin(a + (u - .5) * (.9 + .5 * math.sin(v * 3))), -.022 + (u - .5) * .036, (.02 + .088 * v) * math.cos(a + (u - .5) * (.9 + .5 * math.sin(v * 3)))), 3, 3)
        b.data.materials.append(bpy.data.materials.get('fan_blade_two') or H.mat('fan_blade_two', color='#2c625c'))
        blades.append(b)
    s = Coat(base + [motor, band], SMALL, rays=10, reach=.05)
    s.paint('bone', 2.7, form=1.0, contact=.9, edge=1.0, dither=0)
    s.line('putty', 3, s.on & (s.nz > .5) & (s.blotch(.03, 4) > .55))            # dust
    s.done('fan')
    g = Papers('fan_grille_cut_two', {'g': prints.grille()})
    wires = [g.upright('grille', 'g', (0, y, .195), w=.255, h=.255) for y in (-.05, .012)]
    f = placed(base + [motor, band, *wires], 'fan', .175, DECKS[2], .1, 38)
    bpy.context.view_layer.update()
    b = weld(blades, 'fan_blades', origin=(0, 0, 0))
    b.parent, b.location = f, (0, 0, .195)
    return f


def monitor():
    """It watches the bay. Somebody has to."""
    c = [H.box('case', .3, .075, .262, at=(0, -.05, .016), bevel=.012), H.box('case', .27, .21, .22, at=(0, 0, 0), top=(.62, .6))]
    c[1].data.transform(Matrix.Translation((0, -.015, .147)) @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Translation((0, 0, 0)))
    c += [H.box('foot', .03, .1, .018, at=(x, 0, 0)) for x in (-.1, .1)]
    s = Coat(c, SMALL, rays=12, reach=.07)
    f = fine('putty', 4)
    s.paint(f, 15, form=3, contact=4, edge=3.5, dither=0)
    front = s.of('case') & (s.ny < -.9)
    s.line('slate', .6, front & (np.abs(s.x + .012) < .118) & (np.abs(s.z - .156) < .098))
    for h in (.2, .17):
        s.line('slate', 1.5, front & (np.hypot(s.x - .126, s.z - h) < .011))
    s.line('leaf', 4, front & (np.abs(s.x - .126) < .006) & (np.abs(s.z - .085) < .006))
    s.line(f, 10, s.of('case') & (np.abs(s.nx) > .6) & (s.y > .03) & (np.mod(np.floor(s.px(s.z)), 4) == 0) & (np.abs(s.z - .15) < .06))
    s.paint('slate', 1, s.of('foot'), form=.5, dither=0)
    s.done('monitor')
    pic = Papers('cctv_emit', {'c': prints.dim(prints.cctv(), .9)})
    m = placed(c + [pic.upright('screen', 'c', (-.012, -.0885, .156), w=.225, h=.18)], 'monitor', .165, DECKS[2], .08, 44)
    bpy.context.view_layer.update()
    p = m.matrix_world @ Vector((.03, .2, .14))
    return m, cord('cable', [p, p + Vector((-.02, .05, .0)), T.at(.012, 2.38, -.26), T.at(.012, 2.68, -.27)], .009, 4, curly=False)


def supplies(paper):
    """Paper cups, bought by the thousand from somebody who was closing down."""
    a = paper.carton('carton', 17 / 56.5, .2, 12 / 52.4, 'cups', 'cups_top', 'card', at=(0, 0, 0))
    a = placed([a], 'carton', .15, DECKS[2], .22, 36)
    st = [H.lathe('cup', [(.043, 0), (.041, .012), (.036, .05), (.036, .3), (.031, .37)], 8)]
    st.append(H.lathe('cup', [(.043, 0), (.041, .012), (.036, .05), (.036, .16), (.031, .23)], 8, at=(.095, .02, 0)))
    s = Coat(st, SMALL, rays=8, reach=.05)
    s.paint('bone', 3.2, form=.9, contact=.8, edge=.4, dither=0)
    s.line('bone', 1.8, s.on & (np.mod(np.floor(s.px(s.z)), 4) == 0) & (s.z > .05))
    s.line('orange', 3, s.on & (s.z < .045) & (s.z > .015))
    s.done('cups')
    return [a, placed(st, 'cups', .17, DECKS[2], -.16, 90)]


def keys():
    """Hip height, because eye height is taken. Whatever hung on the fourth hook is not back yet."""
    o = [T.slab('board', (.002, .018), (.69, .76), (-.28, .28), bevel=.004)]
    hang_ = ((-.21, 'a', .02), (-.1, 'b', -.03), (.02, 'a', .0), (.13, None, 0), (.22, 'c', .04))
    for z, k, t in hang_:
        o.append(T.slab('hook', (.016, .034), (.705, .72), (z - .008, z + .008)))
        if k:
            o.append(T.slab('fob_' + k, (.024, .034), (.625, .7), (z - .022 + t * .3, z + .022 + t * .3)))
            o.append(T.slab('key', (.026, .032), (.55, .625), (z - .01 + t * .6, z + .01 + t * .6)))
    s = Coat(o, SMALL, T, rays=8, reach=.05)
    s.paint('wood', 2.2, s.of('board'), form=.6, contact=1, edge=.8, dither=0)
    s.paint('slate', 3.6, s.of('hook', 'key'), form=.7, edge=.8, dither=0)
    for k, r, v in (('a', 'orange', 3), ('b', 'mint', 3), ('c', 'amber', 3)):
        s.paint(r, v, s.of('fob_' + k), form=.5, edge=.6, dither=0)
        s.line('bone', 4, s.of('fob_' + k) & (s.nx > .5) & (np.abs(s.z - .655) < .012))
    s.done('keys')
    return o


def build():
    H.begin()
    o = rack()
    coat_rack(o)
    paper = Papers('backbar_papers', prints.backbar_sheet())
    for k, h, z in ((0, DECKS[0], -.21), (1, DECKS[1], .16)):
        o.append(paper.upright('ticket', f'ticket_{k}', T.at(.3595, h + .02, z), face=90, w=.19, h=.082))
    o.append(paper.upright('bell', 'bell', T.at(.3605, DECKS[0] + .022, .4), face=90, w=.07, h=.07))
    lens = H.mat('reading_emit', color='#c08a3e')
    o.append(T.slab('lens', (.2495, .252), (DECKS[0] - .054, DECKS[0] - .03), (-.25, .25), mat=lens))
    out = [weld(o, 'backbar', origin=(0, 0, 0))]
    # three ways of finishing it
    u0 = weld([paper.upright('rota', 'rota', T.at(.014, .63, -.08), face=90, w=19 / EAST[0], h=15 / EAST[1], lean=-3)], 'unit_0', origin=(0, 0, 0))
    hang(fan(), u0)
    plate = [T.slab('back', (.001, .014), (.53, .79), (-.36, .36), mat=paper.mat), paper.upright('hold', 'hold', T.at(.015, .66, 0), face=90, w=21 / EAST[0], h=13 / EAST[1])]
    x, y = paper.at['card_dark']
    uv = plate[0].data.uv_layers.new(name='UVMap').data
    for l in uv:
        l.uv = ((x + 2) / paper.pix.w, 1 - (y + 2) / paper.pix.h)
    u1 = weld(plate, 'unit_1', origin=(0, 0, 0))
    m, cable = monitor()
    hang(m, u1)
    hang(cable, u1)
    u2 = weld(keys(), 'unit_2', origin=(0, 0, 0))
    for q in supplies(paper):
        hang(q, u2)
    # sold out
    # at the front edge: any further back, and the rack above is in front of them
    e = [paper.upright('gone', 'gone', T.at(.3, h + .098, z), face=90, w=17 / EAST[0], h=9 / EAST[1], lean=8) for h, z in ((DECKS[0], .02), (DECKS[1], -.05))]
    tray = paper.sheet('tray', 'crushed', w=.42, h=.2, at=(0, 0, 0))
    lip = [paper.upright('lip', 'card', (0, -.1, .022), w=.42, h=.044, lean=-12), paper.upright('lip', 'card_dark', (0, .1, .026), w=.42, h=.05, lean=6), paper.upright('lip', 'card', (.211, 0, .022), face=90, w=.2, h=.044, lean=-8), paper.upright('lip', 'card_dark', (-.209, 0, .022), face=90, w=.2, h=.044, lean=8)]
    for q in [tray, *lip]:
        q.data.transform(Matrix.Translation(T.at(.15, DECKS[0] + .003, -.06)) @ Matrix.Rotation(math.radians(96), 4, 'Z'))
        e.append(q)
    gone = weld(e, 'empty_0', origin=(0, 0, 0))
    marks = [H.empty(f'slot_0_{i:02d}', T.at(*p)) for i, p in enumerate(SPOTS)] + [H.empty('light_0', T.at(.2, 1.22, 0))]
    return out[0], [u0, u1, u2], gone, marks


if __name__ == '__main__':
    body, units, gone, marks = build()
    bpy.context.view_layer.update()
    print(H.stats([body, *units, gone, *marks]))
    # a bit of wall to see it against, and three in a row as in the shop
    wall = H.mesh('wall', [T.at(0, 0, 2.2), T.at(0, 0, -2.2), T.at(0, 2.7, -2.2), T.at(0, 2.7, 2.2)], [(0, 1, 2, 3)], mat=H.mat('wall', color='#8fc3aa'))
    row = []
    for i, z in enumerate((-1.12, 0, 1.12)):
        for q in (body, units[i]) + ((gone,) if i == 1 else ()):
            for r in H.tree([q]):
                if r.type == 'MESH':
                    c = lay(r, name='row')
                    c.matrix_world = Matrix.Translation(T.at(0, 0, z)) @ r.matrix_world
                    row.append(c)
    old = set(bpy.data.objects)
    goods = []
    for p, off in (('crisps', -1.12), ('socks', 1.12)):
        was = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(H.ROOT / f'native/assets/models/stand_in/products/{p}.glb'))
        g = weld([q for q in bpy.data.objects if q not in was and q.type == 'MESH'], p)
        goods += [lay(g, T.at(x, h, z + off), turn=90) for x, h, z in SPOTS[:5]]
        bpy.data.objects.remove(g)
    bpy.context.view_layer.update()
    peek('backbar', [wall, *row, *goods], [Shot('play', T.at(.2, 1.55, 0), k=4, view=4.6, wide=4.4), Shot('first', T.at(.2, 1.6, -1.12), k=7, view=2.2, wide=2.0), Shot('second', T.at(.2, 1.6, 0), k=7, view=2.2, wide=2.0), Shot('third', T.at(.2, 1.6, 1.12), k=7, view=2.2, wide=2.0),
                                           Shot('near', T.at(.2, 1.8, -1.12), 60, 14, 1.5, 4, 128, 1.6), Shot('near 2', T.at(.2, 1.8, .4), 60, 14, 1.5, 4, 128, 2.6)])
    if 'ship' in ARGS:
        for q in [wall, *row, *goods]:
            bpy.data.objects.remove(q)
        ship('backbar', [body, *units, gone, *marks])
    else:
        H.export(r'C:/Users/ghost/AppData/Local/Temp/claude/s/456369044899/scratchpad/fixtures/backbar.glb', [body, units[0]])
