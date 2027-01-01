"""What the third brief put into the shop: machines one works by hand, things that break and are mended, the telephone,
three lamps, somebody at the window, and what is heard when the last lamp goes out."""
import numpy as np
from parts import *
from shelf import clip, sound

PAPER = [(429508, 1.3, 27.0), (332112, 0.2, 2.4)]
CRINKLE = [(391128, 0.4, 3.6), 388572]
ICE = [(406250, 0.15, 1.65), (406248, 0.9, 3.5)]
SLOSH = [(235625, 0.3, 7.6)]
DRIPS = [(433887, 0.0, None), (389693, 0.0, None)]
WET = [(79390, 0.0, 2.4), (50755, 2.0, 11.0), (388014, 1.0, 12.0)]
GRAIN = [(235561, 0.1, 10.2)]


def bubble(f, d=0.05, up=1.35, tau=0.012):
    s = t(d)
    q = f * (1 + (up - 1) * np.minimum(1, s / (d * 0.7)))
    return fade(np.sin(TAU * np.cumsum(q) / SR) * np.exp(-s / tau) * np.minimum(1, s / 0.0012), 0, d * 0.45)


def metal(i, table, d=0.4, ms=0.7, hard=0.9, r=1.0, wob=0.03):
    g = rng(500 + i)
    return level(modes(d, [(f * r * g.uniform(1 - wob, 1 + wob), s, l) for f, s, l in table], tap(ms, i, hard), i), 0)


TIN = [(412, 0.11, -2), (873, 0.16, 0), (1540, 0.12, -3), (2710, 0.09, -7), (4650, 0.05, -12)]
IRON = [(196, 0.16, -2), (455, 0.3, 0), (1180, 0.34, -5), (2240, 0.22, -9), (3900, 0.12, -14)]
CHINA = [(2150, 0.05, 0), (3480, 0.045, -2), (5600, 0.03, -6), (1020, 0.02, -7)]
PLASTIC = [(310, 0.03, 0), (760, 0.028, -2), (1720, 0.016, -6), (3300, 0.009, -12)]


def creak(d, i, lo=180, hi=420, wood=(430, 980, 1900)):
    """Something dry that turns under a load: slips and sticks, slower and faster."""
    rate = slow(d, 3, i, lo, hi) * env([(0, 0.6), (d * 0.5, 1.15), (d, 0.7)], d)
    ph = np.cumsum(rate) / SR
    hits = np.diff(np.floor(ph), prepend=0) > 0
    x = hits * rng(i).uniform(0.4, 1.0, len(hits))
    out = sum(ring(x, f, 9) * lin(-4 * k) for k, f in enumerate(wood))
    return level(fade(out * env([(0, 0), (d * 0.15, 1), (d * 0.7, 0.8), (d, 0)], d), 0.01, 0.05), 0)


def squelch(i, d=0.3, lo=1.0):
    """Wet, soft and close."""
    g = rng(700 + i)
    x = moving(coloured(d, -3, 700 + i), np.interp(np.linspace(0, 1, 10), np.linspace(0, 1, 4), g.uniform(300, 1500, 4) * lo), 'bp', 2.2) * slow(d, 26, i, 0.1, 1.0)
    pops = grains(d, lambda k, r: bubble(r.uniform(160, 720) * lo, 0.05, r.uniform(0.7, 1.7), r.uniform(0.005, 0.014)) * r.uniform(0.2, 1), 60, 710 + i)
    return level(fade(level(x, 0) * 0.8 + level(pops, 0), 0.008, d * 0.4), 0)


def cracks(i, secs=0.35, count=7, r=1.0):
    """Bone: dry wood broken, slowed, and a short low body under each."""
    g = rng(800 + i)
    at = np.sort(g.uniform(0, secs, count))
    return mix(*[(speed(bit(ICE, 0.08, i * 7 + k, 300), r * g.uniform(0.7, 1.05)), a, g.uniform(-9, 0)) for k, a in enumerate(at)], *[(metal(i * 7 + k, [(210, 0.03, 0), (520, 0.03, -3), (1250, 0.015, -6)], 0.1, 1.0), a, g.uniform(-8, -2)) for k, a in enumerate(at)])


# ------------------------------------------------------------------ made by hand


@sound('bench_beep', loud=-35, vary=(0, 0.5), when='a button of the oven is pressed', made='A cheap buzzer in a plastic case')
def bench_beep(i):
    s = t(0.085)
    return small_speaker(fade(np.sign(np.sin(TAU * 1975 * s)) * 0.5 + np.sin(TAU * 1975 * s), 0.002, 0.006), 700, 5200, 1.4)


@sound('bench_ding', loud=-31, vary=(0, 0.3), when='the oven is done', made='The same buzzer, three times')
def bench_ding(i):
    b = lambda d: small_speaker(fade(np.sign(np.sin(TAU * 1975 * t(d))) * 0.5 + np.sin(TAU * 1975 * t(d)), 0.002, 0.008), 700, 5200, 1.4)
    return mix((b(0.16), 0), (b(0.16), 0.3), (b(0.34), 0.6))


@sound('bench_hum', loud=-38, loop=True, vary=(0, 0), limit=1, weight=2, when='while the oven is on', made='A transformer, its fan, and a glass plate going round on three little wheels')
def bench_hum(i):
    d = 4.0
    s = t(d)
    hum = sum(np.sin(TAU * f * s + f) * lin(g) for f, g in [(50, -9), (100, 0), (200, -7), (300, -12), (400, -17), (600, -21)])
    fan = loop(shaped(d + 1, [(60, -20), (180, -4), (420, 0), (900, -8), (2600, -18), (8000, -34)], 21), d, 0.5)
    plate = grains(d, lambda k, r: metal(k % 5, CHINA, 0.05, 0.5) * r.uniform(0.1, 0.6), 7, 22, loop=True)
    return mix((level(hum, 0), 0, 0), (level(fan, 0), 0, -5), (level(plate, 0), 0, -19))


@sound('bench_fork', loud=-34, vary=(0.6, 1), when='a fork goes through the film, four times', made='Four small holes in tight plastic')
def bench_fork(i):
    one = lambda k: mix((level(bubble(330 + 40 * k, 0.05, 0.6, 0.009), 0), 0, 0), (fade(bit(CRINKLE, 0.07, k * 3 + 1, 1200), 0.001, 0.05), 0.0, -5), (metal(k, CHINA, 0.05, 0.4), 0.004, -15))
    return mix(*[(one(k), 0.2 + 0.14 * k, -0.8 * k) for k in range(4)])


@sound('bench_door', loud=-32, takes=3, vary=(0.6, 1), when='the oven door opens', made='A latch on two springs, and a hollow door stopping')
def bench_door(i):
    return mix((metal(i, PLASTIC, 0.1, 1.2), 0, 0), (metal(i + 9, TIN, 0.2, 0.9), 0.012, -11), (metal(i + 3, PLASTIC, 0.12, 2.2, 0.6, 0.7), 0.2, -7))


@sound('bench_shut', loud=-30, takes=3, vary=(0.6, 1), when='the oven door shuts', made='A hollow door meeting its case, and two hooks')
def bench_shut(i):
    return mix((knock(HEAVY, i, 1.7, 2600), 0, -3), (metal(i, PLASTIC, 0.12, 1.5), 0.0, 0), (metal(i + 5, TIN, 0.2, 0.8), 0.022, -9), (metal(i + 2, PLASTIC, 0.06, 0.8), 0.04, -5))


@sound('bench_burst', loud=-27, takes=2, vary=(0.5, 1), when='something has gone off in the oven', made='A wet pop in a tin box')
def bench_burst(i):
    box = [(f, s, l) for f, s, l in [(190, 0.12, 0), (340, 0.1, -3), (780, 0.07, -7)]]
    return mix((metal(i, box, 0.3, 6, 0.6), 0, 0), (squelch(i, 0.34, 1.3), 0.004, -1), (squelch(i + 4, 0.5), 0.14, -9))


@sound('bench_slush', loud=-36, loop=True, vary=(0, 0), limit=1, weight=2, when='while a tap of the slush machine is open', made='Crushed ice coming out of a pipe in lumps')
def bench_slush(i):
    d = 3.0
    ice = grains(d, lambda k, r: speed(bit(ICE, 0.05, k % 24, 800), r.uniform(0.8, 1.5)) * r.uniform(0.1, 0.8), 30, 31, loop=True)
    blobs = grains(d, lambda k, r: bubble(r.uniform(110, 330), 0.11, r.uniform(0.6, 1.5), r.uniform(0.012, 0.03)) * r.uniform(0.3, 1), 17, 32, loop=True)
    wet_ = loop(shaped(d + 1, [(80, -18), (260, 0), (700, -4), (1900, -12), (6000, -22)], 33) * slow(d + 1, 7, 34, 0.1, 1.0), d, 0.5)
    return mix((level(ice, 0), 0, -6), (level(blobs, 0), 0, 0), (level(wet_, 0), 0, -7))


@sound('bench_batter', loud=-38, loop=True, vary=(0, 0), limit=1, weight=2, when='while batter runs into the iron', made='Something thick, falling on something hot')
def bench_batter(i):
    d = 3.0
    thick = grains(d, lambda k, r: bubble(r.uniform(130, 420), 0.09, r.uniform(0.7, 1.3), r.uniform(0.01, 0.022)) * r.uniform(0.2, 1), 34, 41, loop=True)
    hot = patch(slices(even(hp(clip(417995, 2.0, 7.0, 0.05, 0.1), 1200), 0.2, 0.9), 0.6, 0.16), d, 0.2, 42)
    return mix((level(thick, 0), 0, 0), (level(hot, 0), 0, -7))


@sound('bench_iron', loud=-29, takes=3, vary=(0.5, 1), when='the waffle iron shuts', made='Cast iron coming down on cast iron, and the batter answering')
def bench_iron(i):
    hot = fade(hp(clip(417995, 2.4 + i, 3.6 + i), 1400), 0.03, 0.9)
    return mix((metal(i, IRON, 0.5, 1.6), 0, 0), (knock(HEAVY, i, 1.4, 2200), 0, -6), (metal(i + 4, IRON, 0.3, 1.0, 0.9, 1.3), 0.06, -12), (level(hot, 0), 0.03, -11))


@sound('bench_turn', loud=-31, takes=2, vary=(0.5, 1), when='the waffle iron is turned over', made='An axle that wants oil, and its stop')
def bench_turn(i):
    return mix((creak(0.3, 60 + i, 90, 210, (620, 1450, 2700)), 0, -5), (metal(i + 2, IRON, 0.4, 1.2), 0.3, 0))


@sound('bench_open', loud=-31, takes=2, vary=(0.5, 1), when='the waffle iron is opened', made='A lid let go by what stuck to it, and steam')
def bench_open(i):
    steam = fade(shaped(0.7, [(300, -30), (1500, -8), (4200, 0), (9000, -6)], 70 + i) * env([(0, 0), (0.06, 1), (0.3, 0.35), (0.7, 0)], 0.7), 0.01, 0.2)
    return mix((metal(i + 7, IRON, 0.3, 0.9), 0, 0), (squelch(i + 20, 0.16, 1.6), 0.02, -10), (creak(0.16, 64 + i, 120, 200, (720, 1650)), 0.04, -12), (level(steam, 0), 0.05, -12))


@sound('bench_nest', loud=-33, takes=3, vary=(0.6, 1.2), when='dry noodles go into the pot', made='Dry sticks in a hand, and then under water')
def bench_nest(i):
    dry = grains(0.22, lambda k, r: modes(0.03, [(r.uniform(1500, 3600), 0.01, 0), (r.uniform(4000, 7000), 0.006, -4)], tap(0.5, k, 0.9)) * r.uniform(0.2, 1), 90, 80 + i)
    return mix((level(dry, 0), 0, -7), (fade(bit(WET, 0.3, i * 3, 200), 0.004, 0.15), 0.3, 0), *[(level(bubble(f, 0.1, 1.5, 0.02), 0), 0.34 + 0.07 * k, -6 - 3 * k) for k, f in enumerate([320, 420, 380, 510])])


@sound('bench_basket', loud=-33, takes=2, vary=(0.5, 1), when='the basket comes up out of the pot, is shaken and emptied', made='Water let go of by wire, two shakes, and something soft')
def bench_basket(i):
    return mix((fade(bit(WET, 0.4, i * 2 + 1, 300), 0.04, 0.2), 0, -3), (chatter(WIRE, 90 + i, 4, 0.1, 600), 0.14, -3), (chatter(WIRE, 92 + i, 4, 0.08, 600), 0.3, -5), (squelch(i + 30, 0.2, 0.8), 0.44, -2), *[((fade(bit(DRIPS, 0.09, i + k, 500, 6), 0.001, 0.05)), 0.5 + 0.09 * k, -9 - 2 * k) for k in range(4)])


@sound('bench_scrape', loud=-34, loop=True, vary=(0, 0), limit=1, weight=2, when='while ice is scraped off the coil', made='A steel edge over ice and fins, to and fro')
def bench_scrape(i):
    d = 1.48
    beat = 0.5 - 0.5 * np.cos(TAU * t(d) / (d / 4))
    grit = grains(d, lambda k, r: speed(bit(ICE, 0.05, k % 24, 1000), r.uniform(1.0, 1.7)) * r.uniform(0.15, 1), 70, 51, loop=True)
    edge = loop(shaped(d + 0.5, [(300, -30), (1700, -8), (3100, 0), (5200, -3), (9000, -14)], 52), d, 0.3)
    fins = grains(d, lambda k, r: metal(k % 6, TIN, 0.06, 0.4, 0.9, 1.9) * r.uniform(0.1, 0.6), 26, 53, loop=True)
    return mix((level(grit, 0) * (0.3 + 0.7 * beat), 0, 0), (level(edge, 0) * beat ** 1.5, 0, -8), (level(fins, 0) * beat, 0, -8))


@sound('bench_chunk', loud=-31, takes=3, vary=(0.6, 1.2), when='a lump of ice comes away', made='Ice breaking, and its pieces on the floor')
def bench_chunk(i):
    return mix((bit(ICE, 0.16, i * 2, 200), 0, 0), *[(speed(bit(ICE, 0.07, i * 4 + k, 700), 1.2), 0.24 + a, -5 - 2 * k) for k, a in enumerate([0, 0.05, 0.11, 0.2])])


@sound('bench_plug', loud=-32, takes=2, vary=(0.5, 1), when='a plug goes in, or comes out', made='Two pins in a socket')
def bench_plug(i):
    return mix((metal(i, PLASTIC, 0.09, 1.3), 0, 0), (metal(i + 2, TIN, 0.07, 0.4, 0.9, 2.1), 0.008, -10), (metal(i + 4, PLASTIC, 0.08, 1.6, 0.8, 0.8), 0.05, -3))


@sound('bench_thump', loud=-25, takes=3, vary=(0.6, 1), when='the fridge is thumped', made='A rubber mallet on a tin wall, and every bottle behind it')
def bench_thump(i):
    wall = [(74, 0.24, 0), (131, 0.2, -2), (262, 0.14, -6), (610, 0.09, -12)]
    return mix((metal(i, wall, 0.5, 9, 0.5), 0, 0), (knock(HEAVY, i, 0.9, 1800), 0, -3), (chatter(JARS, 110 + i, 7, 0.35, 900), 0.02, -12))


@sound('bench_fuse_out', loud=-34, takes=2, vary=(0.6, 1), when='a fuse is unscrewed', made='Porcelain turning in a brass thread')
def bench_fuse_out(i):
    turns = grains(0.24, lambda k, r: metal(k % 5, CHINA, 0.03, 0.3, 0.9, 0.7) * r.uniform(0.2, 0.7), 60, 120 + i)
    return mix((creak(0.24, 122 + i, 260, 520, (1500, 2900, 4300)), 0, -6), (level(turns, 0), 0, -5), (metal(i, CHINA, 0.09, 0.6), 0.26, 0))


@sound('bench_fuse_in', loud=-33, takes=2, vary=(0.6, 1), when='a fuse is screwed in', made='The same thread the other way, and the end of it')
def bench_fuse_in(i):
    turns = grains(0.2, lambda k, r: metal(k % 5, CHINA, 0.03, 0.3, 0.9, 0.7) * r.uniform(0.2, 0.7), 60, 130 + i)
    return mix((metal(i + 3, CHINA, 0.08, 0.6), 0.18, -4), (level(turns, 0), 0.19, -6), (creak(0.17, 132 + i, 320, 700, (1700, 3200, 4600)), 0.19, -8), (metal(i + 1, CHINA, 0.08, 0.9, 0.9, 0.6), 0.37, 0))


@sound('bench_pop', loud=-24, takes=2, vary=(0.5, 1), when='the wrong fuse goes', made='A short circuit in a tin box')
def bench_pop(i):
    zap = fade(hp(white(0.12, 140 + i), 900) * decay(0.12, 0.018), 0, 0.03)
    after = shaped(0.5, [(400, -20), (2600, 0), (7000, -3)], 142 + i) * slow(0.5, 70, i, 0, 1) ** 3 * np.exp(-t(0.5) / 0.12)
    return mix((level(zap, 0), 0, 0), (metal(i, TIN, 0.4, 2.0), 0, -4), (level(after, 0), 0.02, -12))


@sound('bench_switch', loud=-27, takes=2, vary=(0.4, 1), when='the big switch is thrown', made='A spring, a copper blade, and the box it is in')
def bench_switch(i):
    return mix((metal(i, PLASTIC, 0.1, 1.5), 0, -3), (metal(i + 1, TIN, 0.4, 1.3), 0.03, 0), (knock(HEAVY, i, 1.6, 2400), 0.03, -4))


@sound('bench_tin', loud=-33, takes=2, vary=(0.5, 1), when='the door of the fuse box is opened', made='A small tin door with a dry hinge')
def bench_tin(i):
    return mix((metal(i, TIN, 0.2, 0.7), 0, -4), (creak(0.34, 150 + i, 240, 620, (1250, 2350, 3900)), 0.05, -4), (metal(i + 2, TIN, 0.4, 1.5), 0.38, 0))


@sound('bench_grate', loud=-29, takes=2, vary=(0.5, 1), when='the grate of the drain is lifted off, or put back', made='Cast iron out of its frame, over tiles, and down')
def bench_grate(i):
    drag = level(fade(speed(hp(clip(188204, 2.0 + 3 * i, 2.5 + 3 * i), 200), 0.8), 0.05, 0.15), 0)
    return mix((metal(i, IRON, 0.5, 1.1), 0, -2), (drag, 0.08, -9), (metal(i + 3, IRON, 0.6, 1.5, 0.9, 0.85), 0.34, 0), (metal(i + 5, IRON, 0.3, 1.0), 0.4, -9))


@sound('bench_plunge', loud=-27, takes=4, vary=(0.8, 1.2), when='the plunger goes down', made='A rubber bell on water: pressed, and let go')
def bench_plunge(i):
    g = rng(160 + i)
    gulp = mix((level(bubble(92 + 8 * i, 0.24, 1.9, 0.08), 0), 0, 0), (level(bubble(150 + 10 * i, 0.16, 1.7, 0.05), 0), 0.15, -3))
    return mix((squelch(i + 40, 0.24, 0.6), 0, -3), (gulp, 0.03, 0), (fade(bit(WET, 0.3, i * 2, 200), 0.01, 0.18), 0.12, -6), *[(level(bubble(g.uniform(260, 520), 0.07, 1.4, 0.014), 0), 0.3 + 0.07 * k, -9 - 2 * k) for k in range(3)])


@sound('bench_air', loud=-31, takes=3, vary=(0.8, 1.2), when='the plunger only finds air', made='The same bell, sucking')
def bench_air(i):
    x = moving(coloured(0.3, -2, 170 + i), [260, 900, 420, 700], 'bp', 4.0) * env([(0, 0), (0.05, 1), (0.2, 0.5), (0.3, 0)], 0.3)
    return mix((level(x, 0), 0, 0), (level(bubble(210 + 20 * i, 0.12, 0.6, 0.03), 0), 0.05, -2), (squelch(i + 50, 0.12, 1.4), 0.22, -6))


@sound('bench_find', loud=-28, takes=2, vary=(0.5, 1), when='something comes up out of the drain', made='The pipe letting go of it')
def bench_find(i):
    return mix((level(bubble(70, 0.34, 2.6, 0.13), 0), 0, 0), (squelch(i + 60, 0.5, 0.7), 0.1, -1), (fade(bit(WET, 0.5, i + 4, 200), 0.02, 0.3), 0.2, -4))


@sound('drain_away', loud=-31, vary=(0.3, 1), when='the drain takes its water again', made='Water going down a pipe, and the air after it')
def drain_away(i):
    d = 1.7
    x = moving(coloured(d, -2, 180), [1100, 700, 480, 360, 620], 'bp', 1.6) * env([(0, 0), (0.15, 1), (1.1, 0.7), (1.45, 0.25), (d, 0)], d)
    suck = grains(d, lambda k, r: bubble(r.uniform(150, 480), 0.09, r.uniform(0.6, 1.5), r.uniform(0.012, 0.03)) * r.uniform(0.2, 1), [20, 40, 70, 90, 14], 181)
    return mix((level(x, 0), 0, -4), (level(fade(suck, 0.05, 0.3), 0), 0, 0))


# ------------------------------------------------------------------ what happens in the night


@sound('lamp_low', loud=-30, vary=(0.3, 1), when='a lamp over the counter goes down to half', made='A filament singing, and the lamp swinging on its flex')
def lamp_low(i):
    d = 1.1
    s = t(d)
    sing = (np.sin(TAU * 2960 * s) + 0.6 * np.sin(TAU * 4430 * s + 1)) * np.exp(-s / 0.28)
    buzz = np.sign(np.sin(TAU * 100 * s)) * slow(d, 23, 2, 0, 1) ** 2 * env([(0, 1), (0.5, 0.5), (d, 0)], d)
    return mix((level(sing, 0), 0, -7), (level(bp(buzz, 200, 2600), 0), 0, -2), (creak(0.4, 190, 60, 130, (520, 1300)), 0.5, -13))


@sound('lamp_out', loud=-21, vary=(0.3, 0.5), weight=3, when='a lamp over the counter goes out', made='A bulb bursting, its glass on the counter, and a low note that stays a while')
def lamp_out(i):
    d = 2.2
    s = t(d)
    bang = fade(lp(white(0.09, 200), 5200) * decay(0.09, 0.012), 0, 0.03)
    glass = [(speed(knock(GLASS, k, 1.5 + 0.13 * k, 12000, 1200), 1.0), a, -6 - 1.6 * k) for k, a in enumerate([0.012, 0.19, 0.23, 0.31, 0.36, 0.47, 0.6])]
    low = (np.sin(TAU * 55 * s) + 0.5 * np.sin(TAU * 58.3 * s) + 0.25 * np.sin(TAU * 110 * s)) * env([(0, 0), (0.05, 1), (0.8, 0.6), (d, 0)], d)
    return mix((level(bang, 0), 0, 0), *glass, (level(low, 0), 0, -7))


@sound('lamp_up', loud=-30, vary=(0.2, 0.5), when='a lamp over the counter comes back', made='A switch, and a warm glass note coming up')
def lamp_up(i):
    d = 1.3
    s = t(d)
    note = sum(np.sin(TAU * f * s + f) * lin(g) for f, g in [(392, 0), (588, -4), (784, -7), (1176, -13)]) * env([(0, 0), (0.25, 1), (0.7, 0.5), (d, 0)], d)
    return mix((metal(3, PLASTIC, 0.08, 0.9), 0, -5), (level(note, 0), 0.03, 0))


@sound('phone_ring', loud=-27, takes=2, vary=(0, 0.5), limit=1, weight=2, when='the telephone rings, once for each ring', made='Two brass bells and a hammer between them, in a plastic case')
def phone_ring(i):
    d = 1.9
    g = rng(210 + i)
    bell = lambda f, k: modes(0.9, [(f, 0.8, 0), (f * 2.76, 0.5, -6), (f * 5.4, 0.26, -12), (f * 8.9, 0.12, -19)], tap(0.35, k, 0.9), k)
    hits = [(bell(1046 if k % 2 else 1318, k % 7) * g.uniform(0.8, 1.0), 0.046 * k, 0) for k in range(24)]
    x = fit(mix(*hits), n(d))
    return fade(level(x, 0) * env([(0, 1), (1.1, 1), (d, 0)], d), 0.001, 0.3)


@sound('phone_up', loud=-32, takes=2, vary=(0.4, 1), when='the receiver is taken up', made='Hard plastic off two springs')
def phone_up(i):
    return mix((metal(i, PLASTIC, 0.1, 1.0), 0, 0), (metal(i + 2, TIN, 0.16, 0.5, 0.9, 1.6), 0.02, -12), (metal(i + 4, PLASTIC, 0.08, 1.4, 0.8, 1.2), 0.09, -5))


@sound('phone_down', loud=-30, takes=2, vary=(0.4, 1), when='the receiver is put down', made='Hard plastic on two springs, and a bell that felt it')
def phone_down(i):
    return mix((metal(i + 1, PLASTIC, 0.12, 1.5), 0, 0), (metal(i + 3, PLASTIC, 0.1, 1.1), 0.05, -3), (modes(0.7, [(1318, 0.6, 0), (3640, 0.3, -8)], tap(0.4, i)), 0.05, -20))


@sound('phone_line', loud=-35, takes=3, vary=(0.6, 1), limit=1, when='somebody is on the line who should not be', made='A bad line, breath, and a voice that is only the shape of one')
def phone_line(i):
    d = 2.6
    s = t(d)
    g = rng(220 + i)
    f0 = slow(d, 3, 221 + i, 70, 104) * env([(0, 1.1), (d, 0.86)], d)
    ph = np.cumsum(f0) / SR
    buzz = (ph % 1.0) * 2 - 1
    talk = sum(moving(buzz, g.uniform(lo, hi, 9), 'bp', 7) * lin(k) for lo, hi, k in [(300, 750, 0), (900, 1900, -4), (2200, 2900, -9)]) * slow(d, 5, 222 + i, 0, 1) ** 1.3
    breath = moving(coloured(d, -1, 223 + i), [700, 1500, 900, 1800, 800], 'bp', 1.2) * slow(d, 1.2, 224 + i, 0.1, 1)
    crack = grains(d, lambda k, r: white(0.002, k) * r.uniform(0.1, 1), 24, 225 + i)
    return fade(small_speaker(level(talk, 0) + 0.5 * level(breath, 0) + 0.5 * level(crack, 0), 420, 3000, 1.6), 0.08, 0.5)


@sound('glass_tap', loud=-31, loop=True, vary=(0, 0), limit=1, weight=2, when='while somebody taps at the window', made='One fingernail on a big pane, twice, and a rest')
def glass_tap(i):
    d = 1.7
    pane = [(168, 0.14, -6), (412, 0.12, -2), (930, 0.09, 0), (1870, 0.06, -4), (3600, 0.03, -8)]
    a = metal(2, pane, 0.3, 0.8, 0.9)
    return fit(mix((a, 0.11, 0), (metal(4, pane, 0.3, 0.9, 0.9, 1.03), 0.41, -2)), n(d))


@sound('fault_fuse', loud=-23, vary=(0.2, 0.5), weight=3, when='a fuse goes, and the lights with it', made='A crack in the wall, and everything that hums running down')
def fault_fuse(i):
    d = 1.5
    s = t(d)
    f = 100 * np.exp(-s / 0.55)
    down = (np.sign(np.sin(TAU * np.cumsum(f) / SR)) * 0.5 + np.sin(TAU * np.cumsum(f) / SR)) * np.exp(-s / 0.5)
    return mix((bench_pop(0), 0, 0), (level(lp(down, 900), 0), 0.03, -4), (knock(HEAVY, 1, 0.8, 1500), 0.02, -3))


@sound('fault_drain', loud=-27, takes=2, vary=(0.4, 1), when='the drain gives something back', made='A pipe bringing up air and then what was under it')
def fault_drain(i):
    g = rng(230 + i)
    at = np.cumsum(g.uniform(0.07, 0.19, 8))
    return mix(*[(level(bubble(g.uniform(62, 130), 0.22, g.uniform(1.3, 2.2), 0.07), 0), a, g.uniform(-7, 0)) for a in at], (fade(bit(WET, 0.6, i + 2, 200), 0.05, 0.3), at[-1] * 0.7, -4), (squelch(i + 70, 0.5, 0.6), at[-1] * 0.8, -5))


@sound('lodger_there', loud=-33, takes=3, vary=(0.8, 1), limit=1, when='somebody who did not come in through the door is standing in the far corner', made='Something heavy and wet put down slowly, a long way off')
def lodger_there(i):
    d = 1.6
    drag = level(speed(lp(clip(188204, 5.0 + 4 * i, 6.2 + 4 * i), 700), 0.55), 0)
    low = lp(coloured(d, -5, 240 + i), 180) * env([(0, 0), (0.5, 1), (d, 0)], d)
    return fade(mix((fit(drag, n(d)), 0, -2), (level(low, 0), 0, -3), (squelch(i + 80, 0.4, 0.5), 0.9, -6)), 0.2, 0.5)


@sound('lodger_under', loud=-27, takes=2, vary=(0.5, 1), limit=1, weight=2, when='the one from the corner is under the floor, where the clerk stands', made='Knuckles on the underside of a floor')
def lodger_under(i):
    board = [(58, 0.3, 0), (96, 0.24, -2), (171, 0.16, -5), (320, 0.08, -10)]
    return mix(*[(metal(i * 4 + k, board, 0.5, 7, 0.5), a, v) for k, (a, v) in enumerate([(0, -4), (0.19, -2), (0.38, 0)])], (lp(chatter(JARS, 250 + i, 5, 0.5, 900), 3000), 0.02, -17))


@sound('rule', loud=-29, vary=(0.2, 0.5), limit=1, when='one of Odete\'s rules has been broken', made='A pin coming out of cork, and the piano in the flat upstairs')
def rule(i):
    d = 1.5
    s = t(d)
    key = lambda f: sum(np.sin(TAU * f * k * np.sqrt(1 + 0.0004 * k * k) * s) * np.exp(-s * (1.6 + 0.8 * k)) / k ** 1.3 for k in range(1, 9))
    return mix((level(lp(key(73.4) + 0.9 * key(77.8), 1900), 0), 0.05, 0), (metal(2, PLASTIC, 0.05, 0.5, 0.9, 1.6), 0, -7))


@sound('hour', loud=-31, vary=(0.1, 0.3), limit=2, when='one stroke of the clock on the wall', made='A steel rod struck inside a small case')
def hour(i):
    return fade(modes(2.4, [(311, 2.2, 0), (622, 1.5, -6), (933, 0.9, -9), (1704, 0.5, -11), (2790, 0.25, -15)], tap(1.1, 4, 0.7)), 0, 0.8)


@sound('case_latch', loud=-31, vary=(0.3, 1), when='the inspector has come in, and has a case', made='Two brass latches, one after the other')
def case_latch(i):
    one = lambda k: mix((metal(k, TIN, 0.1, 0.5, 0.9, 1.7), 0, 0), (metal(k + 2, PLASTIC, 0.06, 0.8), 0.003, -4))
    return mix((one(1), 0, 0), (one(4), 0.17, -1))


@sound('doom', loud=-22, vary=(0, 0), limit=1, weight=3, when='the last lamp is out', made='The shop\'s own hum going down an octave, and the blood in one\'s ears')
def doom(i):
    d = 5.5
    s = t(d)
    f = np.interp(s, [0, 0.9, d], [100, 50, 46])
    p = TAU * np.cumsum(f) / SR
    hum = sum(np.sin(p * k + k) * lin(-5 * (k - 1)) for k in range(1, 6)) * env([(0, 0.4), (0.9, 1), (3.5, 0.7), (d, 0)], d)
    heart = lambda g: metal(1, [(41, 0.22, 0), (63, 0.17, -3), (112, 0.08, -10)], 0.4, 14, 0.3) * lin(g)
    beats = [(heart(0), 0.5 + 0.72 * k, 0) for k in range(6)] + [(heart(-4), 0.72 + 0.72 * k, 0) for k in range(6)]
    high = (np.sin(TAU * 1480 * s) + np.sin(TAU * 1571 * s)) * env([(0, 0), (2.5, 0.5), (4.4, 1), (d, 0)], d)
    return fade(mix((level(hum, 0), 0, -2), *beats, (level(high, 0), 0, -27)), 0.02, 0.5)


# ------------------------------------------------------------------ the last thing that happens tonight


@sound('kill_split', loud=-25, vary=(0.4, 1), when='what they wore opens', made='A coat torn down its length, and something wet under it')
def kill_split(i):
    d = 0.55
    rip = mix(*[(bit([(208689, 2.0, 15.3)], 0.05, k, 900, 16), a, g) for k, (a, g) in enumerate(zip(np.cumsum(np.linspace(0.05, 0.022, 14)) - 0.05, np.linspace(-8, 0, 14)))])
    return mix((rip, 0, 0), (squelch(90, d, 0.7), 0.16, -3), (metal(2, [(82, 0.2, 0), (140, 0.15, -4)], 0.4, 12, 0.4), 0.1, -5))


@sound('kill_bite', loud=-22, takes=3, vary=(0.8, 1), gap=0.1, when='teeth, or what it has instead', made='Cracks and something wet, both at once')
def kill_bite(i):
    return mix((cracks(i, 0.16, 5, 0.9), 0.01, 0), (squelch(i + 100, 0.34, 0.8), 0, -1), (metal(i, [(95, 0.15, 0), (180, 0.1, -4)], 0.3, 8, 0.5), 0, -3))


@sound('kill_crunch', loud=-23, takes=3, vary=(0.8, 1), gap=0.1, when='bone goes', made='Dry wood broken, slowed, with a body under it')
def kill_crunch(i):
    return mix((cracks(i + 10, 0.34, 9, 0.75), 0, 0), (squelch(i + 110, 0.3, 0.6), 0.05, -8))


@sound('kill_drink', loud=-27, takes=3, vary=(0.8, 1), when='it drinks', made='A swallow, from close by')
def kill_drink(i):
    suck = moving(coloured(0.34, -2, 260 + i), [500, 1400, 800], 'bp', 3) * env([(0, 0), (0.2, 1), (0.34, 0)], 0.34)
    return mix((level(suck, 0), 0, -3), (level(bubble(120 + 12 * i, 0.16, 1.8, 0.05), 0), 0.32, 0), (squelch(i + 120, 0.16, 0.8), 0.3, -4))


@sound('kill_gulp', loud=-25, vary=(0.6, 1), when='it swallows', made='One big swallow')
def kill_gulp(i):
    return mix((level(bubble(66, 0.4, 2.2, 0.14), 0), 0, 0), (level(bubble(104, 0.26, 1.8, 0.08), 0), 0.22, -2), (squelch(130, 0.4, 0.5), 0.04, -5))


@sound('kill_squeeze', loud=-25, takes=2, vary=(0.6, 1), when='something is wrung out', made='Cloth and water twisted together until there is nothing left in it')
def kill_squeeze(i):
    d = 0.9
    x = grains(d, lambda k, r: bubble(r.uniform(150, 640), 0.05, r.uniform(0.7, 1.6), r.uniform(0.005, 0.016)) * r.uniform(0.2, 1), [20, 90, 160, 60], 270 + i)
    return mix((level(x, 0), 0, 0), (creak(d, 272 + i, 50, 140, (260, 540, 1100)), 0, -4), (fade(bit(WET, 0.5, i, 200), 0.05, 0.2), 0.35, -5))


@sound('kill_grab', loud=-23, takes=2, vary=(0.6, 1), when='it has hold of you', made='A hand closing on a coat with somebody in it')
def kill_grab(i):
    return mix((bit(CLOTH, 0.25, i, 200), 0, 0), (metal(i, [(88, 0.14, 0), (150, 0.1, -3), (300, 0.06, -8)], 0.3, 9, 0.5), 0, 0))


@sound('kill_fall', loud=-22, takes=2, vary=(0.4, 1), when='somebody heavy is on the floor', made='A great soft weight arriving, and the shelves answering')
def kill_fall(i):
    return mix((metal(i, [(52, 0.3, 0), (88, 0.22, -2), (160, 0.12, -7)], 0.6, 16, 0.4), 0, 0), (knock(HEAVY, i + 1, 0.7, 1400), 0.01, -2), (bit(CLOTH, 0.3, i + 2, 200), 0.02, -7), (chatter(JARS, 280 + i, 6, 0.5, 900), 0.03, -19))


@sound('kill_scrape', loud=-26, takes=3, vary=(0.6, 1), when='fingers, claws or stone over the floor', made='A heavy thing dragged, slowed')
def kill_scrape(i):
    x = speed(clip(188204, 8.0 + 3 * i, 8.9 + 3 * i), 0.7)
    return mix((level(fade(x, 0.08, 0.3), 0), 0, 0), (creak(0.9, 290 + i, 40, 110, (700, 1900, 3300)), 0.1, -9))


@sound('kill_wings', loud=-26, takes=2, vary=(0.5, 1), when='a great many wings, or two big ones', made='Dry cloth beaten, slow and then fast')
def kill_wings(i):
    beat = lambda k: level(lp(bit(CLOTH, 0.12, k + i * 5, 150, r=0.7), 2600), 0)
    at = np.cumsum([0.0, 0.15, 0.13, 0.11, 0.1, 0.09, 0.085, 0.08, 0.08, 0.08])
    return mix(*[(beat(k), a, -5 + 0.5 * k) for k, a in enumerate(at)], *[(metal(k, [(70, 0.1, 0), (120, 0.07, -4)], 0.2, 12, 0.4), a, -7) for k, a in enumerate(at)])


@sound('kill_peck', loud=-27, takes=5, vary=(1.5, 2), gap=0.03, when='beaks', made='Small hard taps on something that gives')
def kill_peck(i):
    g = rng(300 + i)
    return mix(*[(mix((metal(i * 3 + k, [(880, 0.02, 0), (2300, 0.014, -3)], 0.06, 0.7), 0, 0), (squelch(i * 3 + k + 140, 0.07, 1.3), 0.003, -3)), a, g.uniform(-6, 0)) for k, a in enumerate(np.cumsum(g.uniform(0.03, 0.09, 5)))])


@sound('kill_flood', loud=-22, vary=(0.3, 0.5), weight=3, when='the shop fills up', made='A great deal of water arriving at once')
def kill_flood(i):
    d = 3.2
    roar = shaped(d, [(40, -6), (120, 0), (400, -3), (1200, -6), (4000, -13), (12000, -26)], 310) * env([(0, 0), (0.25, 1), (1.6, 0.8), (d, 0)], d)
    spl = grains(d, lambda k, r: speed(bit(WET, 0.3, k % 18, 150), r.uniform(0.6, 1.1)) * r.uniform(0.2, 1), [16, 26, 16, 5], 311)
    return fade(mix((level(roar, 0), 0, -2), (level(spl, 0), 0, 0)), 0.02, 0.6)


@sound('kill_under', loud=-28, vary=(0.3, 1), when='under water, the last air goes up', made='Everything through a wall of water, and bubbles')
def kill_under(i):
    d = 2.4
    hum = lp(coloured(d, -5, 320), 220) * env([(0, 0), (0.3, 1), (d, 0)], d)
    up = grains(d, lambda k, r: bubble(r.uniform(120, 420), 0.12, r.uniform(1.3, 2.2), r.uniform(0.02, 0.04)) * r.uniform(0.2, 1), [26, 14, 9, 2], 321)
    return fade(mix((level(hum, 0), 0, -2), (level(lp(up, 1300), 0), 0, 0)), 0.1, 0.5)


@sound('kill_roar', loud=-21, vary=(0.3, 0.5), weight=3, when='it roars, and is sorry afterwards', made='A bus that will not turn over, slowed, and a throat as big as the door')
def kill_roar(i):
    d = 1.5
    s = t(d)
    f = np.interp(s, [0, 0.25, 0.9, d], [58, 96, 84, 44]) * (1 + 0.05 * slow(d, 19, 330, -1, 1))
    ph = np.cumsum(f) / SR
    buzz = ((ph % 1) ** 3) * 2 - 0.6
    x = sum(moving(buzz + 0.35 * white(d, 331), [a, b, a], 'bp', 2.4) * lin(g) for a, b, g in [(190, 420, 0), (480, 1100, -3), (1500, 2600, -9)])
    return fade(mix((level(soft(level(x, 0) * env([(0, 0), (0.18, 1), (0.9, 0.9), (d, 0)], d), 3), 0), 0, 0), (level(lp(coloured(d, -6, 332), 160) * env([(0, 0), (0.3, 1), (d, 0)], d), 0), 0, -2)), 0.03, 0.3)


@sound('kill_frost', loud=-27, vary=(0.4, 1), when='ice goes over everything, and then over you', made='Hundreds of small cracks running outwards')
def kill_frost(i):
    d = 1.5
    x = grains(d, lambda k, r: speed(bit(ICE, 0.05, k % 24, 700), r.uniform(0.9, 2.0)) * r.uniform(0.1, 1), [12, 60, 130, 90, 20], 340)
    breath = moving(coloured(d, -1, 341), [900, 2200, 1500, 3000], 'bp', 1.1) * env([(0, 0), (0.5, 1), (d, 0)], d)
    return mix((level(x, 0), 0, 0), (level(breath, 0), 0, -9))


@sound('kill_shatter', loud=-21, vary=(0.4, 0.5), weight=3, when='what was frozen falls to pieces', made='Ice and glass, all of it at once, and then the last of it')
def kill_shatter(i):
    g = rng(350)
    bits_ = [(speed(bit(ICE, 0.1, k, 300), g.uniform(0.6, 1.3)), a, g.uniform(-9, 0) - 9 * a) for k, a in enumerate(np.sort(g.uniform(0, 1.0, 34) ** 2))]
    glass = [(knock(GLASS, k, g.uniform(1.0, 1.7), 12000, 900), a, -6 - 8 * a) for k, a in enumerate(np.sort(g.uniform(0, 1.1, 12) ** 2))]
    return mix((knock(HEAVY, 2, 0.8, 1800), 0, -2), *bits_, *glass)


@sound('kill_static', loud=-27, vary=(0.2, 0.5), when='the picture goes, with you in it', made='A set between two stations')
def kill_static(i):
    d = 1.3
    x = hp(white(d, 360), 500) * (0.25 + 0.75 * (slow(d, 30, 361, 0, 1) > 0.45))
    s = t(d)
    tone = np.sign(np.sin(TAU * 15.6 * s)) * np.sin(TAU * 1040 * s)
    return fade(mix((level(x, 0), 0, 0), (level(tone, 0), 0, -14)), 0.01, 0.08)


@sound('kill_cut', loud=-25, takes=3, vary=(0.5, 1), when='a piece of the picture is moved aside', made='A switch thrown inside a tube')
def kill_cut(i):
    s = t(0.3)
    zip_ = np.sin(TAU * np.cumsum(np.interp(s, [0, 0.07, 0.3], [5200, 340 + 60 * i, 90])) / SR) * np.exp(-s / 0.07)
    return mix((level(zip_, 0), 0, 0), (level(hp(white(0.05, 370 + i), 1500) * decay(0.05, 0.01), 0), 0, -3), (metal(i, [(70, 0.14, 0), (126, 0.1, -3)], 0.3, 9, 0.4), 0.0, -4))


@sound('kill_creak', loud=-29, takes=2, vary=(0.6, 1), when='something hangs, or bends, and is heavy', made='Wood and rope under a load')
def kill_creak(i):
    return creak(1.1, 380 + i, 24, 80, (310, 740, 1500))


@sound('kill_rattle', loud=-27, takes=2, vary=(0.6, 1), when='loose bones', made='Dry wood in a box, a lot of it')
def kill_rattle(i):
    g = rng(390 + i)
    return mix(*[(knock(WOOD, k, g.uniform(0.9, 1.6), 7000), a, g.uniform(-10, 0) - 5 * a) for k, a in enumerate(np.sort(g.uniform(0, 0.8, 16)))])


@sound('kill_drip', loud=-31, takes=3, vary=(1, 1.5), when='one drop, and where it lands', made='A drop in a quiet room')
def kill_drip(i):
    return mix((level(bubble(620 - 60 * i, 0.12, 1.7, 0.026), 0), 0.01, 0), (fade(bit(DRIPS, 0.12, i, 400, 6), 0.001, 0.06), 0, -3))


@sound('kill_roots', loud=-26, vary=(0.4, 1), when='something has taken root', made='Earth pushed aside, and green wood bending')
def kill_roots(i):
    d = 1.4
    earth = grains(d, lambda k, r: lp(bit(GRAIN, 0.05, k % 12, 500), 1600) * r.uniform(0.1, 1), [20, 70, 90, 30], 400)
    return mix((level(earth, 0), 0, -3), (creak(d, 401, 30, 95, (220, 610, 1300)), 0, 0), (squelch(150, 0.5, 0.6), 0.6, -7))


@sound('kill_stone', loud=-23, takes=2, vary=(0.5, 1), when='stone moves, or breaks', made='Marble dragged over marble, slowed, with a crack in it')
def kill_stone(i):
    x = speed(clip(188204, 14.0 + 4 * i, 14.9 + 4 * i), 0.5)
    return mix((level(fade(lp(x, 2600), 0.05, 0.4), 0), 0, 0), (speed(bit(ICE, 0.2, i, 200), 0.5), 0.3, -2), (metal(i, [(61, 0.3, 0), (104, 0.2, -3)], 0.6, 14, 0.4), 0.32, -3))
