"""Rain, wind, the road, the terminus, and the building itself."""
import json

import numpy as np
import soundfile as sf
from parts import *
from shelf import DATA, OUT, clip, orig, sound

# ------------------------------------------------------------------ rain, in layers


def bed(k, a, b, secs, seed, piece=5.0, step=1.7, lo=60, even_=0.8):
    """Left and right are the same rain at different moments, so it is all around."""
    x = even(hp(clip(k, a, b), lo), 0.8, even_)
    ps = slices(x, piece, step)
    return np.stack([patch(ps, secs, 1.2, seed), patch(ps, secs, 1.2, seed + 50)], 1)


@sound('rain_street', bus='ambience', loud=-18.7, loop=True, stereo=True, vary=(0, 0), limit=1, weight=3, q=0.45, when='always: rain on the road outside. The game takes the top off it when the door is shut', made='Rain on concrete and rain on wet ground, recorded')
def rain_street(i):
    a = bed(398738, 1.2, 12.6, 24, 1, 4.0, 1.4)
    b = bed(392980, 0.2, 9.5, 24, 2, 3.6, 1.1)
    c = bed(398737, 1.0, 21.0, 24, 3, 5.0, 2.0, 400, 0.6)
    x = mix((level(a, 0), 0, -2), (level(b, 0), 0, -7), (level(c, 0), 0, -10))
    # What gets through a shut door is mostly what lies about 300 Hz, and the recordings have a hole
    # there. The other two bring it to the browser version's rain, octave by octave.
    return around(x, lambda y: peak(peak(peak(y, 300, 0.7, 6.5), 125, 1.2, -3.5), 2100, 0.9, 3))


@sound('rain_glass', bus='ambience', loud=-42, loop=True, stereo=True, vary=(0, 0), limit=1, weight=1, when='always: drops on the shop window, from inside', made='Rain against a window pane, recorded indoors')
def rain_glass(i):
    a = bed(402549, 0.5, 13.0, 22, 4, 4.5, 1.6, 350, 0.9)
    b = bed(202636, 1.0, 25.0, 22, 5, 5.0, 2.2, 260, 0.9)
    e = np.abs(a)
    a = np.sign(a) * np.minimum(e, np.percentile(e, 99.97))
    return mix((level(a, 0), 0, 0), (level(b, 0), 0, -9))


@sound('rain_roof', bus='ambience', loud=-37, loop=True, stereo=True, vary=(0, 0), limit=1, weight=1, when='always: rain on the flat roof overhead', made='Rain on a tin roof, recorded from under it, with felt laid over the tin and the low drumming a wide flat roof adds')
def rain_roof(i):
    a = bed(415236, 0.2, 9.8, 20, 6, 3.8, 1.1, 70, 0.9)
    a = around(a, lambda x: low_shelf(high_shelf(lp(x, 2400, 1), 900, -5), 180, 3))
    drum = np.stack([loop(coloured(21.5, -3, 60 + c, lo=45, hi=170), 20, 1.4) for c in range(2)], 1)
    drum *= slow(20, 0.4, 3, 0.7, 1.0)[:, None]
    return mix((level(a, 0), 0, 0), (level(drum, 0), 0, -1))


@sound('rain_gutter', bus='ambience', loud=-45, loop=True, vary=(0, 0), limit=1, weight=0, when='always: the gutter at the corner of the shop', made='A gutter in the rain, from outside and through the metal')
def rain_gutter(i):
    x = even(hp(clip(394792, 1.0, 26.0), 260), 0.6, 0.8)
    y = hp(clip(432468, 0.3, 12.1), 300)
    return mix((level(patch(slices(x, 5, 2), 18, 1.0, 7), 0), 0, 0), (level(patch(slices(y, 4, 1.6), 18, 0.6, 8), 0), 0, -8))


@sound('drip', bus='ambience', loud=-49, takes=10, vary=(2, 3), limit=3, gap=0.08, weight=0, when='off the awning and the gutter, when the door is open or the clerk is outside', made='Dripping taps and pipes, single drops')
def drip(i):
    return bp(bit([(433887, 1.0, 19.0), (388507, 0.5, 12.5), (389693, 0.5, 10.8), (386440, 0.5, 9.5)], 0.17, i, 600), 600, 9000, 1)


# ------------------------------------------------------------------ wind and the road


@sound('wind', bus='ambience', loud=-43, loop=True, stereo=True, vary=(0, 0), limit=1, weight=0, when='always: wind across the forecourt', made='Noise with a slow gust drawn through it, over a letterbox in the wind')
def wind(i):
    d = 28
    out = []
    for side in range(2):
        g = slow(d, 0.16, 11) * 0.75 + slow(d, 0.5, 12 + side) * 0.25
        x = coloured(d + 1, -3, 20 + side, lo=60)
        x = np.concatenate([x[-n(1):], x])  # so that the filter is already running at the seam
        f = np.concatenate([(240 + 560 * g ** 1.4)[-n(1):], 240 + 560 * g ** 1.4, (240 + 560 * g ** 1.4)[:n(1)]])
        y = moving(x[:len(f)], f[::64], 'bp', 0.7)[n(1):]
        y = loop(y, d - 0.5, 0.5)
        out.append(y * (0.25 + g[:len(y)] ** 1.6))
    w = np.stack(out, 1)
    whistle = lp(hp(clip(361414, 0.5, 18.5), 230), 1100, 1)
    whistle = patch(slices(whistle, 6, 2.3), d - 0.5, 1.5, 9)
    e = slow(d - 0.5, 0.16, 11)
    return mix((level(w, 0), 0, 0), (level(whistle * e ** 3, 0), 0, -17))


@sound('gust', bus='ambience', loud=-41, takes=3, vary=(1, 2), limit=1, gap=8, weight=0, when='now and then, when the door opens on a bad night', made='The same wind, once')
def gust(i):
    s = 4.6
    g = np.interp(np.linspace(0, 1, 60), [0, 0.25, 0.5, 1], [0.05, 0.9, 0.6 + 0.1 * i, 0]) * (0.85 + 0.15 * np.sin(np.linspace(0, 19 + 4 * i, 60)))
    x = moving(coloured(s, -3, 90 + i, lo=60), 260 + 900 * g, 'bp', 0.8)
    whistle = hp(clip(422864, 0.3, 4.9, 0.8, 1.2), 200)
    a = np.interp(np.linspace(0, 1, len(x)), np.linspace(0, 1, 60), g)
    return mix((level(x * a, 0), 0, 0), (level(speed(whistle, 0.82 + 0.1 * i), 0), 0.2, -14))


@sound('traffic', bus='ambience', loud=-46, loop=True, stereo=True, vary=(0, 0), limit=1, weight=0, when='always: the ring road, a long way off', made='A motorway in the distance, recorded')
def traffic(i):
    a = bed(235541, 0.5, 9.5, 26, 12, 4.5, 1.1, 45, 0.9)
    b = bed(337635, 5.0, 23.0, 26, 13, 6.0, 2.4, 60, 0.6)
    return around(mix((level(a, 0), 0, 0), (level(b, 0), 0, -8)), lambda x: lp(x, 1500, 1))


HALL = np.stack([lp(white(2.6, 70 + c) * np.exp(-6.91 * t(2.6) / 2.4) * np.minimum(1, t(2.6) / 0.04), 1700, 1) for c in range(2)], 1) * 0.03


@sound('announcement', bus='ambience', loud=-47, takes=4, stereo=True, vary=(0.4, 1), limit=1, gap=20, weight=0, when='every few minutes, from the far end of the terminus', made='The browser version\'s own voices reading out nothing, through tin loudspeakers that do not agree about the time')
def announcement(i):
    ding = mix(*[(modes(1.0, [(f, 0.9, 0), (f * 2, 0.4, -14), (f * 3.01, 0.2, -20)]), a, 0) for f, a in [((587, 0), (494, 0.42)), ((523, 0), (440, 0.42)), ((587, 0), (494, 0.42)), ((494, 0), (587, 0.42))][i]])
    v = [3, 11, 3, 11][i]
    said, a = [], 1.35
    for k in range(3 if i % 2 else 2):
        x = trim(mono(orig(f'ref/call/{(i * 3 + k) % 8}.{v}')), -45)
        x = speed(x, 0.8 if v == 3 else 0.93)
        said.append((level(x, 0), a, 0))
        a += len(x) / SR + 0.42
    dry = mix((level(ding, 0), 0, -9), *said)
    dry = peak(bp(soft(level(dry, 0), 2.2), 420, 2500, 2), 1150, 1.2, 6)
    # Four posts along the platforms, each a little later and duller than the one before.
    posts = mix(*[(pan(lp(dry, f, 1), p), d, g) for d, g, p, f in [(0.0, -3, -0.5, 1900), (0.19, 0, 0.1, 1500), (0.41, -4, 0.6, 1100), (0.66, -8, 0.85, 800)]])
    y = wet(posts, HALL, 1.6)
    return fade(y[:n(a + 2.6)], 0.05, 1.6)


@sound('thunder', bus='ambience', loud=-38, takes=2, vary=(0.6, 1.5), limit=1, gap=30, weight=0, when='seldom, and never near', made='Distant thunder, recorded')
def thunder(i):
    a, b = [(5.0, 13.5), (16.4, 22.5)][i]
    return lp(hp(clip(434352, a, b, 0.3, 3.0), 35), 700, 1)


# ------------------------------------------------------------------ the building


@sound('settle', bus='ambience', loud=-46, takes=7, vary=(1.5, 3), limit=1, gap=4, weight=0, when='every so often, when it is quiet: the building getting comfortable', made='A floorboard, a radiator and a door, slowed down and heard through a wall')
def settle(i):
    if i < 2:
        x = clip(164494, *[(0.84, 1.1), (1.33, 1.66)][i], 0.01, 0.1)
        return lp(hp(speed(x, 0.7), 90), 1500, 1)
    if i < 4:
        x = clip(104370, *[(3.6, 4.6), (8.12, 8.5)][i - 2], 0.003, 0.4)
        return lp(speed(x, 0.8), 620, 1)
    x = clip(398746, *[(2.1, 2.42), (4.6, 5.0), (6.75, 7.05)][i - 4], 0.06, 0.12)
    return lp(hp(speed(x, 0.5), 120), 900, 1)


@sound('pipe_tick', bus='ambience', loud=-48, takes=6, vary=(1.5, 3), limit=1, gap=0.3, weight=0, when='for a while after the heating changes its mind', made='A tin tapped, slowed until it is a pipe, with the pipe\'s own ring added')
def pipe_tick(i):
    r = rng(i)
    x = speed(bit(CANS, 0.07, i * 3 + 1, 900), 0.62 + 0.05 * (i % 3))
    y = modes(0.3, [(1240 * r.uniform(0.97, 1.03), 0.16, 0), (2710 * r.uniform(0.97, 1.03), 0.09, -6), (610, 0.12, -7), (4380, 0.04, -14)], tap(0.8, i, 0.5))
    return lp(mix((level(x, 0), 0, 0), (level(y, 0), 0.001, -5)), 5000, 1)


@sound('clock_tick', bus='ambience', loud=-45, takes=5, vary=(0.1, 0.8), limit=1, gap=0.3, weight=0, when='the wall clock, every other second', made='A wall clock, recorded in a silent room')
def clock_tick(i):
    a = 0.215 + 2 * i + [0, 0.02, 0.01, 0.02, 0.02][i]
    return hp(clip(210571, a, a + 0.17, 0.004, 0.05), 130)


@sound('clock_tock', bus='ambience', loud=-47, takes=5, vary=(0.1, 0.8), limit=1, gap=0.3, weight=0, when='the wall clock, the seconds between', made='The same clock, the other half of its swing')
def clock_tock(i):
    a = 1.215 + 2 * i
    return hp(clip(210571, a, a + 0.18, 0.004, 0.05), 130)


@sound('ceiling_fan', bus='ambience', loud=-44, loop=True, vary=(0, 0), limit=1, weight=1, when='always: the ceiling fan, turning slowly', made='A desk fan recorded, chopped into slow blades, with a bearing that is not quite round')
def ceiling_fan(i):
    turn = 1.6  # seconds for one whole turn, three blades
    d = turn * 8
    x = bp(clip(330265, 2.0, 2.0 + d + 2), 90, 1500, 1)
    x = loop(even(x, 0.5, 0.9), d, 1.5)
    s = t(d)
    blade = (0.5 + 0.5 * np.sin(TAU * 3 / turn * s)) ** 2 * (0.85 + 0.15 * np.sin(TAU / turn * s))
    hum = sum(np.sin(TAU * 50 * k * s + k) * lin(-4 * k) for k in (2, 4, 6)) * (1 + 0.1 * np.sin(TAU / turn * s))
    bearing = np.zeros(len(s))
    r = rng(8)
    for k in range(8):
        for off, g in ((0.35, 1.0), (0.41, 0.4)):
            c = level(modes(0.09, [(980 * r.uniform(0.98, 1.02), 0.03, 0), (2150, 0.02, -5), (420, 0.05, -4)], tap(1.2, k, 0.7)), 0)
            a = n(k * turn + off + r.uniform(-0.01, 0.01))
            bearing[a:a + len(c)] += c * g * r.uniform(0.5, 1)
    return mix((level(x * (0.35 + blade), 0), 0, 0), (level(hum, 0), 0, -15), (bearing, 0, -20))


@sound('vent', bus='ambience', loud=-47, loop=True, stereo=True, vary=(0, 0), limit=1, weight=0, when='always: air through the grille over the door', made='Ventilation in a basement, recorded')
def vent(i):
    return around(bed(362431, 0.3, 16.4, 20, 14, 5.0, 1.8, 70, 0.8), lambda x: lp(x, 2600, 1))


# ------------------------------------------------------------------ morning


@sound('dawn_birds', bus='ambience', loud=-43, loop=True, stereo=True, vary=(0, 0), limit=1, weight=1, when='when it starts to get light', made='The browser version\'s own birds, with real ones further off')
def dawn_birds(i):
    own = hp(orig('ref/now/birds'), 1200, 4)[n(1.0):n(24.6)]
    own = np.concatenate([own, np.zeros((n(0.4), 2))])
    ps = slices(bp(clip(427085, 0.3, 23.7), 1400, 9000, 1), 6.0, 2.2)
    far = np.stack([patch(ps, 23, 1.5, 15), patch(ps, 23, 1.5, 65)], 1)
    far = wet(far, HALL, 2.0)[:n(23)]
    return mix((level(loop(own, 23, 0.9), 0), 0, 0), (level(loop(np.concatenate([far, far[:n(1.2)]]), 23, 1.0), 0), 0, -13))


@sound('town', bus='ambience', loud=-38, loop=True, stereo=True, vary=(0, 0), limit=1, weight=1, when='when it starts to get light: a town getting up', made='City streets at a distance, recorded')
def town(i):
    a = bed(235541, 0.5, 16.5, 24, 16, 5.0, 1.9, 45, 0.7)
    b = bed(344573, 5.0, 22.0, 24, 17, 6.0, 2.3, 60, 0.5)
    return around(mix((level(a, 0), 0, 0), (level(b, 0), 0, -4)), lambda x: lp(x, 1900, 1))


# ------------------------------------------------------------------ small things somebody has put up


@sound('flip_leaf', bus='ambience', loud=-46, takes=7, vary=(0.5, 1.2), limit=2, gap=0.06, weight=0, when='the flip clock, if it hangs there: a leaf for every minute of the night, and no ticking', made='A small sheet of plastic falling on the next')
def flip_leaf(i):
    g = rng(500 + i)
    leaf = lambda k, r: level(modes(0.05, [(f * r * g.uniform(0.96, 1.04), s, l) for f, s, l in [(610, 0.014, -3), (1480, 0.013, 0), (2950, 0.01, -2), (5400, 0.006, -7)]], tap(0.8, k, 0.9), k), 0)
    air_ = level(lp(white(0.03, i), 3000) * env([(0, 0), (0.026, 1), (0.03, 0)], 0.03), 0)
    return mix((leaf(i, 1.25), 0, -12), (air_, 0.012, -17), (leaf(i + 9, 1.0), 0.042, 0), (leaf(i + 20, 1.15), 0.064 + g.uniform(0, 0.01), -14))


@sound('loft_bird', bus='ambience', loud=-42, takes=3, vary=(0.1, 1), limit=1, gap=5, weight=1, when='the pigeon loft clock, on the hour. They take turns', made='A little wooden door, two breaths through a wooden pipe, the door again')
def loft_bird(i):
    g = rng(520 + i)
    door_ = lambda k, r: level(modes(0.08, [(f * r, s, l) for f, s, l in [(540, 0.03, 0), (1130, 0.022, -3), (2380, 0.012, -8)]], tap(1.0, k, 0.8), k), 0)
    def pipe(f, d, k):
        s = t(d)
        e = env([(0, 0), (0.035, 1), (d * 0.6, 0.85), (d, 0)], d)
        q = f * (1 + 0.014 * np.minimum(1, s / 0.05) - 0.02 * (s / d) ** 2)
        p = TAU * np.cumsum(q) / SR
        breath = bp(white(d, 530 + k), f * 1.5, f * 7, 1)
        return level((np.sin(p) + 0.05 * np.sin(2 * p) + 0.13 * np.sin(3 * p)) * e, 0) + 0.10 * level(breath, 0) * e
    f = [349.2, 392.0, 329.6][i]
    return wet(mix((door_(i, 1.0), 0, -9), (pipe(f, 0.17, i), 0.16, -2), (pipe(f * 0.89, 0.34, i + 5), 0.37, 0), (door_(i + 3, 0.86), 0.92, -7)), room(src=(0.2, 2.3, 5.3), ear=(4.5, 1.7, 5.5), rt=0.4, seed=9)[:, 0], 0.5)[:n(1.3)]


@sound('neon_buzz', bus='ambience', loud=-51, loop=True, vary=(0, 0), limit=1, weight=0, when='close to a neon sign in the window', made='Mains hum worked out note by note, thinner than a tube\'s, and never quite steady')
def neon_buzz(i):
    d = 8
    s = t(d)
    r = rng(540)
    x = np.zeros(len(s))
    for k in range(1, 40):
        g = -1.6 * np.log2(k) - 0.22 * k + (4 if k % 3 == 0 else 0) - (8 if k == 1 else 0)
        x += lin(g + r.uniform(-3, 3)) * np.sin(TAU * 100 * k * s + r.uniform(0, 6.28)) * (1 + 0.5 * (slow(d, 1.1, 50 + k) - 0.5))
    dips = 1 - 0.35 * np.clip(slow(d, 2.5, 77) * 4 - 3, 0, 1)
    return around(level(x, 0) * dips, lambda q: peak(hp(q, 240, 1), 1900, 1.0, 5))


SAYS = f'{OUT}/voices'


@sound('radio_hello', bus='ambience', loud=-43, takes=4, vary=(0.4, 1.5), limit=1, gap=20, weight=0, when='the small radio on the counter, seldom, and only to whoever stands at it. It gets one station', made='Two syllables of the browser version\'s ordinary voice, with the dial on either side of them, out of a loudspeaker the size of a coin')
def radio_hello(i):
    rows = json.load(open(f'{DATA}/voices.json', encoding='utf-8'))['person']['syllables']
    cuts = json.load(open(f'{SAYS}/cuts.json', encoding='utf-8'))['person']
    voice, _ = sf.read(f'{SAYS}/person.wav')
    def syl(v, z, long):
        k = min((j for j, r in enumerate(rows) if r[0] == v and r[2] == long and not r[3]), key=lambda j: abs(rows[j][1] - z))
        a, m = cuts[k]
        return level(voice[a:a + m], 0)
    z = [-2, 1.5, -5, 3][i]
    said = mix((syl(1, z, 0), 0, -3), (syl(3, z + [3, -2, 4, 2][i], 1), 0.15, 0))
    d = 1.5
    s = t(d)
    hiss = coloured(d, 0.5, 550 + i, lo=300) * env([(0, 0), (0.12, 1), (0.42, 0.35), (1.0, 0.3), (1.25, 0.9), (d, 0)], d)
    dial = np.sin(TAU * np.cumsum(np.interp(s, [0, 0.4, 1.0, d], [2600, 1180, 1120, 2300])) / SR) * env([(0, 0), (0.1, 1), (0.4, 0.12), (1.0, 0.1), (1.3, 0.8), (d, 0)], d)
    return mix((level(small_speaker(mix((level(hiss, 0), 0, -9), (said, 0.47, 0), (dial, 0, -19)), 520, 3000, 1.8), 0), 0, 0))[:n(d)]
