"""The small things one puts up: behind the till, on the counter, in the window. Models for native/view/room/hung.gd.
    python tools/native/bl.py art/fixtures/small.py [names] [ship]

Each has the origin of what it replaces. A poster looks along +x from its middle, as the three on the wall do; a clock
looks forward from the middle of its hands, which are the shop's own and stay; what stands on the counter stands on its
foot; a neon sign hangs from its middle and looks into the shop."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'shop'))
import small_prints as D
from kit import *
from peek import Shot, peek

T = Tiles(0, 0)
DECOR = 'native/assets/models/decor'


# ---------------------------------------------------------------- posters

def poster(name):
    """A sheet, and for the two that came in one, a frame."""
    framed = name in ('moths', 'pigeons')
    C = Papers(f'decor_{name}', {name: D.POSTERS[name]()})
    roll = dict(ferns=.6, reservoir=-1.2, moths=.4, n2=0, film=1.4, pigeons=-.5, morse=-2.2, notice=.3)[name]
    o = [C.upright(name, name, (.018 if framed else 0, 0, 0), face=90, w=.75, h=.82, roll=roll)]
    if framed:
        bars = [T.slab('bar', (-.01, .03), (h0, h1), (z0, z1), bevel=.005) for h0, h1, z0, z1 in ((.385, .425, -.39, .39), (-.425, -.385, -.39, .39), (-.385, .385, -.39, -.352), (-.385, .385, .352, .39))]
        for b in bars:
            b.data.transform(Matrix.Rotation(math.radians(roll), 4, 'X'))
        s = Coat(bars, BIG, T, rays=8, reach=.05)
        s.paint('amber' if name == 'pigeons' else 'wood', 1.7 if name == 'pigeons' else 2.0, form=1, contact=1, edge=1, dither=0)
        s.done(f'{name}_frame')
        o += bars
    return [weld(o, 'sheet', origin=(0, 0, 0))]


# ---------------------------------------------------------------- clocks

def _front(o):
    """What was turned upright on the floor looks at us."""
    for q in o if isinstance(o, list) else [o]:
        q.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
    return o


def station():
    """Two rings, and a second hand with something to say."""
    case = _front([H.lathe('case', [(0, 0), (.222, 0), (.238, .012), (.238, .045), (.226, .058), (.208, .062), (.2, .05), (0, .05)], 22)])
    s = Coat(case, 64, rays=10, reach=.05)
    s.paint(fine('slate', 4), 15, form=5, contact=4, edge=4, dither=0)
    r = np.hypot(s.x, s.z)
    s.line('red', 2.4, (r > .209) & (r < .2215))
    s.done('station_case')
    C = Papers('station_dial_cut', dict(dial=D.dial(24, '#f1efe2', '#14191a', 4)))
    body = weld(case + [C.upright('dial', 'dial', (0, -.051, 0), w=.41, h=.41)], 'body', origin=(0, 0, 0))
    m = H.mat('second', color='#c2281e')
    n = 10
    disc = [(.021 * math.sin(math.tau * k / n), 0, .125 + .021 * math.cos(math.tau * k / n)) for k in range(n)]
    hand_ = H.mesh('hand_second', [(-.0055, 0, -.05), (.0055, 0, -.05), (.0055, 0, .11), (-.0055, 0, .11)] + disc, [(0, 1, 2, 3), tuple(range(4 + n - 1, 3, -1))], mat=m)
    hand_.location = (0, -.071, 0)
    return [body, hand_]


def flip():
    """Orange, from a bedroom. `figures` is black: the game draws the time on it."""
    o = [T.slab('shell', (-.25, .25), (-.1, .1), (0, .12), bevel=.03, seg=2), T.slab('foot', (-.15, .15), (-.115, -.095), (.02, .1), bevel=.004),
         T.slab('lip', (-.215, .215), (-.068, .068), (.115, .124), bevel=.004)]
    o.append(H.lathe('knob', [(.018, 0), (.02, .01), (.016, .024), (0, .026)], 8, at=T.at(.25, .03, .06)))
    o[-1].data.transform(Matrix.Translation(T.at(.25, .03, .06)) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Translation(-T.at(.25, .03, .06)))
    s = Coat(o, 80, T, rays=12, reach=.06)
    f = fine('orange', 4)
    s.paint(f, 12.4, s.of('shell'), form=4, contact=4, edge=3, dither=0)
    s.paint('slate', .8, s.of('lip', 'foot'), form=.8, contact=.8, edge=1, dither=0)
    s.paint('slate', 4, s.of('knob'), form=1, edge=.6, dither=0)
    s.done('flip_shell')
    fig = H.mesh('figures', [(-.2, 0, -.055), (.2, 0, -.055), (.2, 0, .055), (-.2, 0, .055)], [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], mat=H.mat('flip_figures_emit', Pix(24, 7, '#0c0f10')))
    fig.location = T.at(0, 0, .1255)
    return [weld(o, 'body', origin=(0, 0, 0)), fig]


def loft():
    """A shed for one clock and whoever is on duty. `peeks` comes out of the hatch along z."""
    o = [T.slab('front', (-.21, .21), (-.47, .2), (0, .11), bevel=.006), T.slab('roof', (-.27, .27), (.2, .232), (0, .17), bevel=.005),
         T.slab('board', (-.1, .1), (-.385, -.368), (.1, .2), bevel=.004)]
    o += [T.slab('post', (x - .012, x + .012), (-.47, .2), (.105, .118), bevel=.003) for x in (-.198, .198)]
    o.append(H.tube('ring', [(.181 * math.sin(math.tau * k / 20), -.114, .181 * math.cos(math.tau * k / 20)) for k in range(21)], .0105, seg=5, caps=False))
    o += [H.tube('weight', [T.at(x, -.47, .06), T.at(x, h, .06)], .004, seg=4) for x, h in ((-.07, -.6), (.08, -.54))]
    o += [H.lathe('cone', [(0, 0), (.016, .012), (.02, .05), (.008, .066), (0, .07)], 7, at=T.at(x, h - .06, .06)) for x, h in ((-.07, -.6), (.08, -.54))]
    s = Coat(o, 80, T, rays=14, reach=.1)
    w = fine('wood', 4)
    i, v, d = s.boards(.07, seed=3, start=-.21, axis=s.gx)
    s.paint(w, 9 + v * 1.1, form=4, contact=5, edge=3.4, dither=0)
    s.line(w, 3, s.of('front') & (d < 1) & (np.abs(s.ny) > .8))
    s.paint(fine('teal', 4), 8, s.of('roof', 'post'), form=4, contact=5, edge=4, dither=0)
    s.paint('amber', 2, s.of('ring'), form=1.2, contact=1, edge=1, dither=0)
    s.paint('slate', 2, s.of('cone', 'weight'), form=1, edge=.6, dither=0)
    hatch = s.of('front') & (np.abs(s.ny) > .8) & (((np.abs(s.gx) < .062) & (s.z > -.368) & (s.z < -.28)) | (np.hypot(s.gx, s.z + .28) < .062))
    s.line('petrol', 0, hatch)
    s.line('bone', 3.4, s.of('board') & (s.nz > .5) & (s.blotch(.02, 5) > .74))                 # they are not tidy
    s.done('loft_shed')
    C = Papers('loft_dial_cut', dict(dial=D.dial(18, '#ece3c6', '#3a2413', 3)))
    bird = [H.lathe('bird', [(0, 0), (.034, .01), (.042, .035), (.034, .062), (.02, .078), (.024, .094), (.02, .112), (0, .12)], 8, at=(0, 0, -.365))]
    bird.append(H.prism('beak', [(-.006, -.008), (.006, -.008), (0, .008)], .03, at=(0, -.03, -.268)))
    b = Coat(bird, 110, rays=8, reach=.04)
    b.paint('slate', 3.2, form=1.2, contact=1, edge=.6, dither=0)
    b.line('teal', 4, b.of('bird') & (np.abs(b.z + .292) < .012))
    b.line('plum', 3, b.of('bird') & (np.abs(b.z + .306) < .006))
    b.line('orange', 3, b.of('bird') & (np.abs(np.abs(b.x) - .016) < .006) & (np.abs(b.z + .266) < .006) & (b.ny < 0))
    b.paint('amber', 2, b.of('beak'), form=.6, edge=0, dither=0)
    b.done('loft_bird')
    e = H.empty('peeks', (0, .03, 0))
    bird = weld(bird, 'bird')
    bird.parent = e
    return [weld(o + [C.upright('dial', 'dial', (0, -.113, 0), w=.345, h=.345)], 'body', origin=(0, 0, 0)), e]


# ---------------------------------------------------------------- on the counter

def radio():
    """Gets one station."""
    o = [T.slab('case', (-.15, .15), (.012, .2), (-.055, .055), bevel=.018, seg=2)]
    o += [T.slab('foot', (x - .02, x + .02), (0, .014), (-.04, .04)) for x in (-.11, .11)]
    o += [_at(H.lathe('knob', [(.02, 0), (.022, .008), (.018, .02), (0, .021)], 9), (.105, h, .053)) for h in (.06, .12)]
    o.append(H.tube('aerial', [T.at(-.12, .19, -.03), T.at(-.2, .46, -.05)], [.006, .003], seg=4))
    o.append(H.lathe('tip', [(0, 0), (.008, .008), (0, .016)], 5, at=T.at(-.2, .455, -.05)))
    o.append(H.tube('grip', [T.at(-.1, .195, 0), T.at(-.095, .235, 0), T.at(.095, .235, 0), T.at(.1, .195, 0)], .008, seg=5))
    s = Coat(o, 128, T, rays=12, reach=.05)
    w = fine('wood', 4)
    s.paint(w, 9.5 + np.where(s.blotch(.06, 3) > .6, -1, 0), s.of('case'), form=4, contact=4, edge=4, dither=0)
    face = s.of('case') & (s.ny < -.8)
    g = face & (s.gx > -.135) & (s.gx < .065) & (s.z > .03) & (s.z < .145)
    s.line('cream', 2, g)
    s.line('cream', .6, g & (np.mod(np.floor(s.px(s.z)), 2) < 1))
    s.paint('bone', 3, s.of('knob'), form=1.3, contact=1, edge=.8, dither=0)
    s.paint('slate', 4, s.of('aerial', 'tip', 'grip'), form=1.3, edge=.4, dither=0)
    s.paint('slate', .6, s.of('foot'), form=.5, edge=0, dither=0)
    s.done('radio')
    C = Papers('radio_dial_emit', dict(t=D.tuning()))
    return [weld(o, 'body', origin=(0, 0, 0)), _named(C.upright('glow_dial', 't', T.at(-.035, .168, .0565), w=.19, h=.034), 'glow_dial')]


def _at(o, at, tilt=90):
    """Something turned on a lathe, now looking forward from a place in the game's axes."""
    o.data.transform(Matrix.Translation(T.at(*at)) @ Matrix.Rotation(math.radians(tilt), 4, 'X'))
    return o


def _named(o, name):
    o.name = o.data.name = name
    return o


def globe():
    """The terminus, and the last bus, and weather."""
    o = [H.lathe('foot', [(.088, 0), (.092, .01), (.084, .034), (.074, .048), (.07, .056), (0, .056)], 14)]
    o.append(H.lathe('snow', [(.068, .056), (.074, .07), (.05, .078), (0, .082)], 12))
    o += [T.slab('bus', (-.046, .034), (.088, .124), (-.008, .026), bevel=.006), T.slab('pole', (.047, .051), (.078, .16), (.0, .004)), T.slab('flag', (.041, .057), (.146, .164), (-.001, .005))]
    o += [_at(H.lathe('wheel', [(.0085, 0), (.0085, .004), (0, .004)], 6), (x, .09, .026)) for x in (-.028, .018)]
    s = Coat(o, 150, T, rays=10, reach=.04)
    s.paint(fine('wood', 4), 7, s.of('foot'), form=4, contact=4, edge=4, dither=0)
    s.line('amber', 3, s.of('foot') & (np.abs(s.z - .022) < .004))
    s.paint('bone', 4, s.of('snow'), form=1, contact=.8, edge=0, dither=0)
    s.paint('orange', 3, s.of('bus'), form=1, contact=1, edge=.8, dither=0)
    s.line('water', 4, s.of('bus') & (s.z > .104) & (s.z < .117) & (s.ny < -.5) & (np.mod(s.gx, .016) > .004))
    s.line('bone', 4, s.of('bus', 'flag') & (s.nz > .6))
    s.paint('slate', .6, s.of('pole', 'wheel'), form=.6, edge=0, dither=0)
    s.paint('red', 3, s.of('flag'), form=.6, edge=0, dither=0)
    s.done('globe')
    p = Pix(40, 32)
    p.a[:] = (205, 235, 235, 26)
    for y in range(6, 20):
        p.a[y, 7 + y // 4:10 + y // 4] = (245, 255, 250, 130)
    g = random.Random(3)
    for _ in range(46):
        p.a[g.randrange(4, 30), g.randrange(40)] = (255, 255, 255, 235)
    r, ce = .1, .128
    v, f, uv = [], [], []
    n, rows = 14, 8
    for j in range(rows + 1):
        e = -.86 + 2.4 * j / rows
        for i in range(n + 1):
            a = math.tau * i / n - 1.2
            v.append(T.at(r * math.cos(e) * math.sin(a), ce + r * math.sin(e), r * math.cos(e) * math.cos(a)))
    for j in range(rows):
        for i in range(n):
            q = j * (n + 1) + i
            f.append((q, q + 1, q + n + 2, q + n + 1))
            uv += [(i / n, j / rows), ((i + 1) / n, j / rows), ((i + 1) / n, (j + 1) / rows), (i / n, (j + 1) / rows)]
    return [weld(o, 'body', origin=(0, 0, 0)), H.smoothed(H.mesh('dome', v, f, uvs=uv, mat=H.mat('globe_dome_glass', p)), 80)]


def fern():
    """In a jar that had gherkins in it."""
    o, g = [H.lathe('soil', [(.0, .008), (.066, .008), (.07, .03), (.068, .075), (0, .082)], 10)], random.Random(4)
    o.append(H.lathe('lid', [(.052, 0), (.056, .004), (.056, .016), (.05, .02), (0, .02)], 10, at=T.at(.11, 0, .03)))
    fronds = []
    for i in range(9):
        az, L, up = i * 2.4 + g.uniform(-.2, .2), g.uniform(.2, .3), g.uniform(.62, 1.1)
        v, f, n = [], [], 7
        for k in range(n + 1):
            t = k / n
            a = up + .5 - t * 1.5
            r = L * t * math.cos(up) * 1.1
            h = .08 + L * (math.sin(up) * t * 1.5 - .75 * t * t)
            w = .034 * math.sin(math.pi * min(1, .12 + t * .86)) * (1 if k % 2 else .55)
            c, s_ = math.cos(az), math.sin(az)
            v += [T.at(c * r - s_ * w, h - .006 + .004 * a, s_ * r + c * w), T.at(c * r, h + .006, s_ * r), T.at(c * r + s_ * w, h - .006 + .004 * a, s_ * r - c * w)]
        for k in range(n):
            for j in (0, 1):
                f.append((3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3))
        q = H.smoothed(H.mesh('frond', v, f), 60)
        if sum(p.normal.z for p in q.data.polygons) < 0:
            q.data.flip_normals()
        fronds.append(q)
    s = Coat(o, 110, T, rays=10, reach=.05)
    s.paint('wood', 1.2, s.of('soil'), form=.8, contact=.6, edge=0, dither=.6)
    s.line('bone', 2, s.of('soil') & (s.z < .03) & (s.blotch(.02, 5) > .4))
    s.paint('red', 2.6, s.of('lid'), form=1, contact=1, edge=1, dither=0)
    s.done('fern_soil')
    s = Coat(fronds, 110, T, rays=10, reach=.08)
    lf = fine(['#123420', '#1f5a30', '#338347', '#57a854', '#93cf70'], 4)
    s.paint(lf, 8 + np.clip((s.z - .12) * 26, -3, 4), form=4, contact=3, edge=1, dither=0)
    s.done('fern_leaf_two')
    p = Pix(32, 24)
    p.a[:] = (200, 232, 220, 22)
    p.a[:, 5:7] = (245, 255, 250, 110)
    p.a[3:12, 9:10] = (245, 255, 250, 90)
    p.a[:3] = (225, 245, 235, 120)
    p.a[21:] = (210, 235, 225, 80)
    n, prof = 12, [(.076, .002), (.08, .02), (.08, .14), (.062, .165), (.06, .19)]
    v, f, uv = [], [], []
    for i in range(n + 1):
        a = math.tau * i / n - .9
        v += [T.at(r * math.sin(a), h, r * math.cos(a)) for r, h in prof]
    m = len(prof)
    for i in range(n):
        for k in range(m - 1):
            q = m * i + k
            f.append((q, q + m, q + m + 1, q + 1))
            uv += [(i / n, k / (m - 1)), ((i + 1) / n, k / (m - 1)), ((i + 1) / n, (k + 1) / (m - 1)), (i / n, (k + 1) / (m - 1))]
    return [weld(o, 'body', origin=(0, 0, 0)), weld(fronds, 'leaves', origin=T.at(0, .08, 0)), H.smoothed(H.mesh('jar', v, f, uvs=uv, mat=H.mat('fern_jar_glass', p)), 60)]


def lamp_small():
    """Out of a bank. The chain is for somebody else's hand."""
    o = [H.lathe('foot', [(.092, 0), (.1, .008), (.096, .02), (.05, .032), (.022, .046), (.014, .06)], 14), H.lathe('stem', [(.012, .05), (.011, .15), (.018, .158), (.018, .17), (.01, .178), (.009, .31)], 8)]
    o.append(H.tube('arm', [T.at(-.1, .305, 0), T.at(-.07, .322, 0), T.at(.07, .322, 0), T.at(.1, .305, 0)], .007, seg=5))
    o += [H.lathe('bead', [(0, 0), (.005, .005), (0, .01)], 4, at=T.at(.06, .2 + i * .014, .045)) for i in range(5)]
    s = Coat(o, 128, T, rays=10, reach=.06)
    s.paint(fine(['#3a2208', '#6b450f', '#99691c', '#c4922f', '#e4bd5c', '#fbe6a2'], 4), 10, form=6, contact=4, edge=3, dither=0)
    s.done('desk_lamp')
    n, v, f, uv = 9, [], [], []
    for i in range(n + 1):                                  # a trough upside down: the long way is x
        a = math.radians(-78 + 156 * i / n)
        for k, x in enumerate((-.15, -.13, .13, .15)):
            r = .068 if k in (1, 2) else .05
            v.append(T.at(x, .26 + r * math.cos(a) * 1.05, r * math.sin(a) * 1.25))
    for i in range(n):
        for k in range(3):
            q = 4 * i + k
            f.append((q, q + 4, q + 5, q + 1))
            uv += [(k / 3, i / n), (k / 3, (i + 1) / n), ((k + 1) / 3, (i + 1) / n), ((k + 1) / 3, i / n)]
    p = Pix(24, 18, '#1f7a4c')
    p.rect(0, 0, 24, 2, '#8fe0a0').rect(0, 2, 24, 2, '#4fb878').rect(0, 14, 24, 2, '#4fb878').rect(0, 16, 24, 2, '#8fe0a0').rect(4, 8, 9, 1, '#a9f0c0')
    shade = H.smoothed(H.mesh('glow_shade', v, f, uvs=uv, mat=H.mat('desk_shade_two_emit', p)), 60)
    bulb = T.slab('bulb', (-.1, .1), (.262, .284), (-.014, .014), mat=H.mat('desk_bulb_emit', color='#ffeebc'))
    return [weld(o, 'body', origin=(0, 0, 0)), shade, _named(bulb, 'glow_bulb'), H.empty('light_0', T.at(0, .24, .03))]


def bell_push():
    """A hand's breadth of the pole from the N2, sawn off with care, on a piece of a seat back."""
    o = [T.slab('block', (-.085, .085), (0, .034), (-.065, .065), bevel=.008)]
    o.append(H.lathe('pole', [(.019, .03), (.019, .33), (.014, .334), (0, .334)], 10))
    o.append(T.slab('box', (-.045, .045), (.14, .25), (-.03, .05), bevel=.01, seg=2))
    o.append(_at(H.lathe('push', [(.027, 0), (.027, .004), (.022, .014), (.01, .018), (0, .019)], 10), (0, .185, .049)))
    s = Coat(o, 150, T, rays=12, reach=.05)
    s.paint(fine('wood', 4), 9, s.of('block'), form=4, contact=4, edge=4, dither=0)
    s.paint(fine('amber', 4), 10.5, s.of('pole'), form=4, contact=4, edge=3, dither=0)
    s.line('amber', 1, s.of('pole') & (s.blotch(.03, 6) > .72))
    s.paint('slate', 2.1, s.of('box'), form=1.3, contact=1, edge=1.3, dither=0)
    s.paint('red', 3.1, s.of('push'), form=1.4, contact=1, edge=.8, dither=0)
    s.done('bell_push')
    C = Papers('bell_word_emit', dict(s=D.stopping()))
    return [weld(o, 'body', origin=(0, 0, 0)), _named(C.upright('glow_word', 's', T.at(0, .228, .0515), w=.078, h=.03), 'glow_word')]


# ---------------------------------------------------------------- in the window

def _neon(name, strokes, board, hooks):
    """strokes: (colour, points, radius) with x and h as the ROAD sees them: in here it is the wrong way round."""
    back = [T.slab('rail', (-board / 2, board / 2), (h - .011, h + .011), (-.012, .0), bevel=.003) for h in hooks]
    back += [H.tube('hang', [T.at(x, hooks[-1], -.006), T.at(x, .5, -.006)], .0035, seg=3) for x in (-board * .36, board * .36)]
    back.append(T.slab('box', (board / 2 - .12, board / 2 - .02), (hooks[0] - .05, hooks[0] - .012), (-.02, .012), bevel=.005))
    s = Coat(back, BIG, T, rays=8, reach=.05)
    s.paint('slate', .9, form=.9, contact=1, edge=1, dither=0)
    s.done(f'{name}_rail')
    out, by = [weld(back, 'body', origin=(0, 0, 0))], {}
    for c, pts, r in strokes:
        by.setdefault(c, []).append(H.tube('t', [T.at(-x, h, .022) for x, h in pts], r, seg=6))
    for i, (c, o) in enumerate(by.items()):
        m = H.mat(f'neon_{i}_emit', color=c, emit=1.0)
        for q in o:
            q.data.materials.clear()
            q.data.materials.append(m)
        out.append(weld(o, f'glow_{i}', origin=(0, 0, 0)))
    return out


def _arc(x, h, rx, rh, a0, a1, n=12):
    return [(x + rx * math.sin(math.radians(a0 + (a1 - a0) * i / n)), h + rh * math.cos(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def neon_open():
    c, r, w = '#ff6f4d', .0135, .25
    s = [(c, _arc(-.36, 0, .085, .135, 0, 360, 16), r)]
    s.append((c, [(-.215, -.135), (-.215, .135), (-.13, .13), (-.095, .07), (-.13, .01), (-.212, .005)], r))
    s.append((c, [(.1, .135), (-.01, .135), (-.01, -.135), (.1, -.135)], r))
    s.append((c, [(-.01, .0), (.075, .0)], r))
    s += [(c, [(.19, -.135), (.19, .135)], r), (c, [(.19, .135), (.34, -.135)], r), (c, [(.34, -.135), (.34, .135)], r)]
    s.append(('#7fe8d0', [(-.47, -.21), (.43, -.21)], .011))
    s.append(('#7fe8d0', [(-.47, .21), (.43, .21)], .011))
    return _neon('neon_open', s, 1.0, (-.09, .09))


def neon_cup():
    w, s = '#ffe2b0', []
    s.append((w, [(-.17, .06), (-.14, -.17), (-.1, -.2), (.1, -.2), (.14, -.17), (.17, .06), (-.17, .06)], .0135))
    s.append((w, _arc(.165, -.05, .09, .075, 20, 165, 10), .0125))
    s.append(('#ff8a4a', [(-.24, -.245), (.24, -.245)], .0125))
    for i, x in enumerate((-.085, 0, .085)):
        s.append(('#8fe4ff', [(x, .1), (x + .025, .14), (x - .02, .19), (x + .02, .24), (x, .29 - .02 * (i == 1))], .0105))
    return _neon('neon_cup', s, .6, (-.13, .03))


def neon_moon():
    m, t = '#ffe9a0', '#9fd0ff'
    s = [(m, _arc(0, 0, .22, .22, -20, 200, 18) + _arc(-.075, -.02, .165, .175, 150, 8, 12), .014)]
    for x, h, k in ((-.2, .14, .035), (-.27, -.05, .024), (.27, -.2, .026)):
        s += [(t, [(x - k, h), (x + k, h)], .009), (t, [(x, h - k * 1.3), (x, h + k * 1.3)], .009)]
    return _neon('neon_moon', s, .66, (-.1, .1))


ALL = {**{k: (lambda k=k: poster(k)) for k in D.POSTERS}, **dict(station=station, flip=flip, loft=loft, radio=radio, globe=globe, fern=fern, lamp_small=lamp_small, bell_push=bell_push,
       neon_open=neon_open, neon_cup=neon_cup, neon_moon=neon_moon)}

if __name__ == '__main__':
    for name in [a for a in ARGS if a in ALL] or list(ALL):
        H.begin()
        o = ALL[name]()
        bpy.context.view_layer.update()
        st = H.stats(o)
        print('MADE', name, {k: v for k, v in st.items() if k in ('tris', 'inside_out', 'zero_faces', 'size (w, h, d)', 'base')})
        on_wall = name in D.POSTERS
        peek(f'small_{name}', o, floor=name in ('radio', 'globe', 'fern', 'lamp_small', 'bell_push'), shots=[Shot('play', k=6, yaw=28, density=64), Shot('near', yaw=70 if on_wall else 15, pitch=12, k=3, density=190)])
        if 'ship' in ARGS:
            H.export(f'{DECOR}/{name}.glb', o)
            H.keep(f'art/fixtures/blend/small_{name}.blend')
