"""A coffee, a tea or a hot dog, made by hand. The camera is close, so these are small and dry, and
what is in the cup decides how it sounds: an empty one clicks, a full one swallows."""
import numpy as np
from parts import *
from shelf import clip, sound

PAPER = [(429508, 1.3, 27.0), (332112, 0.2, 2.4)]
CARD = [(334214, 0.1, 4.9), (364734, 0.05, 2.1)]
THIN = [(390175, 0.15, 1.6), (390171, 0.2, 1.3), (391500, 1.0, 9.0)]
SLOSH = [(235625, 0.3, 7.6)]
GRAIN = [(235561, 0.1, 10.2)]
DRIPS = [(433887, 0.0, None), (389693, 0.0, None)]


def grille(i, d=0.3):
    """The steel bars a cup stands on."""
    g = rng(40 + i)
    return level(modes(d, [(f * g.uniform(0.98, 1.02), s, l) for f, s, l in [(742, 0.06, -4), (1630, 0.11, 0), (2710, 0.12, -3), (4190, 0.07, -8), (6350, 0.04, -14)]], tap(0.7, i, 0.8), i), 0)


def cup(i, r=1.0, d=0.18):
    """Stiff paper, hollow, tapped at the bottom."""
    g = rng(60 + i)
    return level(modes(d, [(f * r * g.uniform(0.96, 1.04), s, l) for f, s, l in [(305, 0.05, 0), (690, 0.045, -2), (1340, 0.025, -8), (2550, 0.013, -15)]], tap(2.0, i, 0.55), i), 0)


def bubble(f, d=0.05, up=1.35, tau=0.012):
    """One bubble closing: a note that climbs as the surface lets it go."""
    s = t(d)
    q = f * (1 + (up - 1) * np.minimum(1, s / (d * 0.7)))
    return fade(np.sin(TAU * np.cumsum(q) / SR) * np.exp(-s / tau) * np.minimum(1, s / 0.0012), 0, d * 0.45)


def drop(i, f=950.0):
    """A drop falling into something: a real one, and the note of the cup under it."""
    return mix((fade(bit(DRIPS, 0.09, i, 500, 6), 0.001, 0.05), 0, -3), (level(bubble(f, 0.07, 1.5, 0.014), 0), 0.004, -4))


@sound('prep_cup', loud=-31, takes=4, vary=(0.6, 1.5), when='a paper cup comes off the stack and is stood under the tap', made='Paper sliding out of paper, a hollow cup on steel bars')
def prep_cup(i):
    slip = fade(bit(PAPER, 0.15, i * 2 + 1, 900), 0.05, 0.03)
    return mix((slip, 0, -8), (cup(i), 0.20, 0), (grille(i), 0.201, -13), (cup(i + 7, 1.08), 0.262, -9))


@sound('prep_bun', loud=-34, takes=3, vary=(0.8, 1.5), when='a bun is laid open on its paper', made='Greaseproof paper, and something soft landing on it')
def prep_bun(i):
    soft_ = level(modes(0.16, [(96, 0.06, 0), (171, 0.05, -4), (330, 0.03, -12)], tap(12, i, 0.8)), 0)
    return mix((fade(bit(PAPER, 0.24, i * 3, 500), 0.03, 0.08), 0, -3), (soft_, 0.19, -1), (bit(THIN, 0.16, i, 700), 0.2, -11))


@sound('prep_pour', loud=-37, loop=True, vary=(0, 0), limit=2, weight=2, when='while a tap is open. It climbs as the cup fills', made='Coffee poured into a cup, recorded, with the cup\'s own air and some hundreds of bubbles worked out under it')
def prep_pour(i):
    d = 4.0
    # The air left in a half-full cup has a note, and the stream wakes it.
    bed = shaped(d + 1, [(60, -40), (500, -14), (900, -2), (1250, 0), (1700, -5), (3200, -12), (7000, -20), (14000, -34)], 3)
    drops = grains(d, lambda k, r: bubble(r.uniform(620, 1900), 0.05, r.uniform(1.1, 1.5), r.uniform(0.005, 0.016)) * r.uniform(0.15, 1) ** 2, 260, 7, loop=True)
    real = hp(clip(432775, 3.1, 4.4, 0.05, 0.1), 260)
    real = patch(slices(even(real, 0.1, 0.9), 0.5, 0.13), d, 0.16, 6)
    bed = loop(bed * slow(d + 1, 9, 4, 0.72, 1.0), d, 0.5)
    return mix((level(bed, 0), 0, -4), (level(drops, 0), 0, -1), (level(real, 0), 0, -3))


@sound('prep_squeeze', loud=-41, loop=True, vary=(0, 0), limit=2, weight=2, when='while sauce comes out of the bottle', made='A wet thread with air in it, out of a soft bottle')
def prep_squeeze(i):
    d = 2.4
    wet_ = loop(shaped(d + 1, [(80, -34), (300, -8), (620, 0), (1100, -6), (2400, -11), (6000, -24)], 11) * slow(d + 1, 17, 12, 0.35, 1.0), d, 0.4)
    pops = grains(d, lambda k, r: bubble(r.uniform(240, 620), 0.04, r.uniform(0.8, 1.2), r.uniform(0.004, 0.01)) * r.uniform(0.2, 1), 46, 13, loop=True)
    return mix((level(wet_, 0), 0, 0), (level(pops, 0), 0, -3))


@sound('prep_stop', loud=-35, takes=4, vary=(0.8, 2), when='the tap shuts, and lets go of its last drops', made='A small valve, then two or three drops, recorded, with the note of the cup')
def prep_stop(i):
    g = rng(20 + i)
    valve = level(modes(0.08, [(520, 0.03, 0), (1460, 0.022, -3), (3100, 0.012, -8)], tap(0.9, i, 0.8)), 0)
    drops = [(drop(i * 3 + k, g.uniform(780, 1150)), a, -3 - 4 * k) for k, a in enumerate(np.cumsum(g.uniform(0.09, 0.2, 2 + i % 2)))]
    return mix((valve, 0, -2), *drops)


@sound('prep_let_go', loud=-38, takes=3, vary=(1, 2), when='the sauce bottle is let go and takes its breath', made='Air going back into a soft bottle')
def prep_let_go(i):
    x = coloured(0.2, -2, 30 + i)
    x = moving(x, np.linspace(520, [1500, 1250, 1750][i], 12), 'bp', 3.0) * env([(0, 0), (0.05, 1), (0.14, 0.5), (0.2, 0)], 0.2)
    return mix((level(x, 0), 0, 0), (level(bubble(300 + 60 * i, 0.05, 0.7, 0.01), 0), 0.0, -8))


@sound('prep_drop', loud=-34, takes=5, vary=(1, 2), when='sugar goes into the coffee', made='One bubble closing over a small thing, and what it threw up coming down')
def prep_drop(i):
    g = rng(50 + i)
    f = [620, 700, 560, 760, 660][i]
    return mix((level(bubble(f, 0.11, 1.75, 0.026), 0), 0.012, -2), (fade(bit(DRIPS, 0.11, i + 5, 400, 6, r=0.8), 0.001, 0.06), 0.004, -2), (level(hp(white(0.03, i), 2500) * decay(0.03, 0.006), 0), 0, -13), *[(level(bubble(g.uniform(1500, 2600), 0.03, 1.3, 0.006), 0), a, -13 - 2 * k) for k, a in enumerate(0.07 + np.cumsum(g.uniform(0.02, 0.06, 3)))])


@sound('prep_drop_dry', loud=-36, takes=3, vary=(1, 2), when='sugar goes into a cup with nothing in it', made='A lump of sugar on paper, twice')
def prep_drop_dry(i):
    return mix((cup(i + 20, 1.9, 0.08), 0, 0), (cup(i + 23, 2.2, 0.08), 0.062 + 0.01 * i, -8), (cup(i + 26, 2.3, 0.08), 0.1 + 0.012 * i, -14))


@sound('prep_bag', loud=-37, takes=3, vary=(1, 2), when='a tea bag is hung in the cup', made='A paper tag on a thread, and a bag landing in a cup')
def prep_bag(i):
    return mix((fade(bit(PAPER, 0.13, i * 2 + 9, 1200), 0.02, 0.05), 0, -3), (lp(cup(i + 30, 0.8), 1100, 1), 0.15, 0), (cup(i + 33, 2.1, 0.07), 0.24, -11))


@sound('prep_pinch', loud=-38, takes=3, vary=(1, 2), when='salt goes in, for those who ask', made='A pinch of salt, recorded')
def prep_pinch(i):
    return fade(hp(bit(GRAIN, 0.26, i * 2, 1200), 1500), 0.03, 0.12)


@sound('prep_glug', loud=-33, takes=3, vary=(0.8, 1.5), when='something goes in out of a can or a bottle that was not meant for it', made='A metal can tipped: two gulps of air going in')
def prep_glug(i):
    g = rng(70 + i)
    gulp = lambda f, d: level(bubble(f, d, 1.6, d * 0.33), 0)
    can = level(modes(0.4, [(214, 0.12, 0), (487, 0.16, -5), (1130, 0.1, -12)], tap(5, i, 0.5)), 0)
    a = 0.19 + g.uniform(0, 0.04)
    return mix((gulp(168 + 14 * i, 0.16), 0, 0), (gulp(196 + 14 * i, 0.15), a, -2), (can, 0.004, -13), (can, a, -15), (level(bubble(900, 0.05, 1.4, 0.01), 0), a + 0.16, -12))


@sound('prep_onions', loud=-37, takes=3, vary=(1, 2), when='a spoon of fried onions goes on', made='Small dry crumbs')
def prep_onions(i):
    def crumb(k, r):
        return modes(0.03, [(r.uniform(900, 2400), 0.01, 0), (r.uniform(2800, 5200), 0.006, -4)], tap(1.0, k, 0.9)) * r.uniform(0.2, 1) ** 1.5
    x = grains(0.34, crumb, [30, 190, 120, 20], 80 + i)
    return mix((level(fade(x, 0.01, 0.08), 0), 0, 0), (level(modes(0.1, [(1870, 0.05, 0), (3320, 0.05, -4)], tap(0.5, i)), 0), 0.36, -13))


@sound('prep_sausage', loud=-33, takes=3, vary=(0.8, 1.5), when='the tongs take one off the rollers', made='Steel tongs, a little hot fat, and a sausage finding its bun')
def prep_sausage(i):
    g = rng(90 + i)
    tong = lambda k: level(modes(0.14, [(f * g.uniform(0.97, 1.03), d, l) for f, d, l in [(1210, 0.05, 0), (2240, 0.07, -2), (3870, 0.05, -6), (6100, 0.03, -12)]], tap(0.5, k, 0.9), k), 0)
    fat = level(fade(hp(clip(417995, 2.6 + i, 2.95 + i), 1500), 0.04, 0.2), 0)
    land = level(modes(0.14, [(118, 0.05, 0), (205, 0.04, -4)], tap(9, i, 0.8)), 0)
    return mix((tong(i), 0, -6), (tong(i + 5), 0.07, -3), (fat, 0.09, -12), (land, 0.44, 0), (bit(PAPER, 0.12, i, 700), 0.44, -12))


@sound('prep_cut', loud=-35, takes=3, vary=(0.8, 1.5), when='the crusts come off a sandwich, one side after the other', made='A bread knife through four edges, and the board under it')
def prep_cut(i):
    g = rng(100 + i)
    out = []
    for k in range(4):
        d = 0.125
        s = t(d)
        teeth = 0.45 + 0.55 * np.abs(np.sin(TAU * g.uniform(21, 26) * s)) ** 1.5
        saw = moving(coloured(d, -3, 100 + i * 4 + k), np.linspace(1500, 2300 + 200 * (k % 2), 8), 'bp', 1.6) * teeth * env([(0, 0), (0.02, 1), (0.1, 0.8), (d, 0)], d)
        board = level(modes(0.1, [(232 + 14 * k, 0.035, 0), (540, 0.022, -5), (1120, 0.012, -11)], tap(4, i * 4 + k, 0.8)), 0)
        out += [(level(saw, 0), 0.05 + 0.138 * k, -5), (board, 0.05 + 0.138 * k + d, -2 if k == 3 else -7)]
    return mix(*out)


@sound('prep_crisps', loud=-35, takes=3, vary=(0.8, 1.5), when='crisps go into a sandwich', made='A handful of thin dry plates landing on each other')
def prep_crisps(i):
    def flake(k, r):
        return modes(0.035, [(r.uniform(1300, 3000), 0.007, 0), (r.uniform(3200, 6800), 0.005, -2)], tap(0.6, k, 0.95)) * r.uniform(0.25, 1) ** 1.4
    x = grains(0.36, flake, [60, 320, 240, 70, 20], 110 + i)
    return mix((level(fade(x, 0.01, 0.1), 0), 0, 0), (fade(bit(THIN, 0.2, i, 1100), 0.02, 0.08), 0.03, -9))


@sound('prep_lid', loud=-32, takes=4, vary=(0.6, 1.5), when='the lid is pressed on, all the way round', made='Thin plastic snapping over a rim, a hollow cup under it')
def prep_lid(i):
    g = rng(110 + i)
    snap = lambda k, r: level(modes(0.07, [(f * r * g.uniform(0.95, 1.05), d, l) for f, d, l in [(980, 0.02, -2), (1900, 0.02, 0), (3650, 0.014, -3), (6400, 0.008, -8)]], tap(0.6, k, 0.9), k), 0)
    at = np.cumsum([0.0, g.uniform(0.045, 0.06), g.uniform(0.04, 0.055), g.uniform(0.07, 0.09)])
    return mix((fade(bit(THIN, 0.1, i, 900), 0.02, 0.04), 0, -12), *[(snap(i * 4 + k, [1.0, 1.1, 1.05, 0.86][k]), 0.05 + a, [-7, -5, -6, 0][k]) for k, a in enumerate(at)], (cup(i + 40, 0.82), 0.05 + at[-1] + 0.002, -3))


@sound('prep_wrap', loud=-33, takes=3, vary=(0.8, 1.5), when='the paper is folded over a hot dog', made='Greaseproof paper, folded twice and pressed')
def prep_wrap(i):
    return mix((bit(PAPER, 0.24, i * 3 + 2, 500, r=1.1), 0, -2), (bit(PAPER, 0.2, i * 3 + 5, 500, r=1.15), 0.21, 0), (bit(THIN, 0.14, i + 2, 900), 0.38, -7), (lp(cup(i + 50, 0.5), 700, 1), 0.42, -9))


@sound('prep_take', loud=-33, takes=3, vary=(0.8, 1.5), when='the full cup is lifted off the machine', made='A cup leaving steel bars, and what is in it catching up')
def prep_take(i):
    return mix((grille(i + 9, 0.22), 0, -10), (cup(i + 60, 0.9), 0, -3), (lp(bit(SLOSH, 0.34, i * 2, 200), 2600, 1), 0.03, -7), (bit(PAPER, 0.12, i * 2 + 3, 700), 0.01, -11))


@sound('prep_spill', loud=-29, takes=3, vary=(0.6, 1.5), limit=1, weight=2, when='it has run over the edge', made='Liquid over a rim, down the outside and into the tray, and the hot plate having its say')
def prep_spill(i):
    d = 1.25
    sheet = shaped(d, [(80, -30), (350, -6), (900, 0), (2600, -6), (7000, -16)], 120 + i) * env([(0, 0), (0.05, 1), (0.25, 0.7), (0.7, 0.12), (d, 0)], d)
    tray = grains(d, lambda k, r: modes(0.05, [(r.uniform(700, 1500), 0.025, 0), (r.uniform(2200, 4200), 0.015, -5)], tap(1.2, k, 0.7)) * r.uniform(0.1, 1) ** 2, [70, 260, 110, 30, 8, 2], 130 + i)
    hiss = hp(clip(153290, 1.7 + 0.1 * i, 2.5, 0.05, 0.5), 2600)
    splash = level(hp(clip(269009, 0.0, 0.3, 0.002, 0.15), 300), 0)
    return mix((splash, 0, -6), (level(sheet, 0), 0, -2), (level(tray, 0), 0.02, -4), (level(hiss, 0), 0.16, -15))


@sound('prep_clear', loud=-32, takes=3, vary=(0.6, 1.5), limit=1, when='it is tipped away to start again', made='A cup emptied through a grille and dropped into the bin')
def prep_clear(i):
    d = 0.6
    pour = shaped(d, [(80, -30), (300, -3), (640, 0), (1500, -8), (5000, -18)], 140 + i) * env([(0, 0), (0.06, 1), (0.3, 0.55), (d, 0)], d) * slow(d, 16, i, 0.4, 1)
    tail = [(level(bubble(f, 0.07, 0.7, 0.018), 0), a, g) for f, a, g in [(320, 0.5, -9), (270, 0.6, -11), (240, 0.72, -14)]]
    bin_ = level(modes(0.3, [(88, 0.12, 0), (171, 0.1, -3), (402, 0.05, -8)], tap(8, i, 0.6)), 0)
    return mix((level(pour, 0), 0, -3), *tail, (cup(i + 70, 1.1), 0.8, -3), (bin_, 0.805, -1), (bit(THIN, 0.16, i + 1, 700), 0.81, -13))


@sound('prep_bin', loud=-34, takes=2, vary=(0.8, 1.5), limit=1, when='a hot dog that went wrong goes into the bin', made='Paper crumpled, and something soft at the bottom of a bin')
def prep_bin(i):
    bin_ = level(modes(0.3, [(82, 0.12, 0), (160, 0.1, -3), (390, 0.05, -9)], tap(11, i, 0.6)), 0)
    return mix((bit(PAPER, 0.3, i * 4 + 1, 400), 0, -2), (bin_, 0.4, 0), (bit(THIN, 0.16, i, 700), 0.41, -12))
