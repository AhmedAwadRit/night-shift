"""The bus. All of it is heard from inside a shop: the game takes the top off when the door is shut."""
import numpy as np
from parts import *
from shelf import clip, orig, sound


def engine(secs, start=0.5, r=1.0):
    """A bus standing still with its engine running."""
    x = clip(54909, start, start + secs * np.mean(r) + 0.3)
    y = speed(x, r) if np.ndim(r) or r != 1 else x
    return fit(hp(y, 38), n(secs))


def tyres(secs, seed=0):
    x = hp(clip(396489, 1.0 + seed, 13.0), 300)
    return patch(slices(even(x, 0.5, 0.9), 3.0, 1.1), secs, 0.8, seed)


@sound('bus_in', loud=-22, takes=1, vary=(0.2, 0.8), limit=1, weight=3, when='a bus turns in and slows down. It stops 3.4 seconds later', made='A bus engine slowing, wet tyres, and brakes with a note in them')
def bus_in(i):
    s = 4.2
    r = np.interp(np.linspace(0, 1, 60), [0, 0.35, 0.42, 0.62, 0.68, 0.82, 1], [1.55, 1.18, 1.42, 1.05, 1.16, 0.98, 1.0])
    e = level(engine(s, 0.6, r), 0)
    e = moving(e, np.interp(np.linspace(0, 1, 40), [0, 0.5, 0.8, 1], [260, 1200, 3200, 3600]), 'lp', 0.6)
    e *= env([(0, 0), (0.8, 0.12), (2.0, 0.42), (3.0, 0.95), (3.5, 0.9), (s, 0.0)], s)
    w = moving(tyres(s, 1), np.interp(np.linspace(0, 1, 30), [0, 0.6, 1], [500, 3800, 2600]), 'lp', 0.6)
    w = level(w, 0) * env([(0, 0), (0.7, 0.1), (2.2, 0.55), (2.9, 0.6), (3.35, 0.0), (s, 0)], s)
    q = t(1.35)
    f = np.interp(q, [0, 0.5, 1.1, 1.35], [1510, 1430, 1290, 1190]) + 9 * np.sin(TAU * 7 * q)
    squeal = (np.sin(TAU * np.cumsum(f) / SR) + 0.35 * np.sin(TAU * 2.01 * np.cumsum(f) / SR)) * (0.6 + 0.4 * slow(1.35, 26, 2)) * env([(0, 0), (0.35, 0.8), (0.9, 1), (1.2, 0.5), (1.35, 0)], 1.35)
    squeal += 0.5 * bp(white(1.35, 2), 1100, 2100, 1) * env([(0, 0), (0.4, 0.4), (1.35, 0)], 1.35)
    return mix((e, 0, 0), (w, 0, -5), (level(squeal, 0), 2.0, -27))


@sound('bus_idle', bus='ambience', loud=-22, loop=True, vary=(0, 0), limit=1, weight=3, when='while a bus stands at the stop', made='A bus standing with its engine running, recorded')
def bus_idle(i):
    x = hp(clip(54909, 0.3, 11.6), 34)
    low = lp(clip(107273, 0.1, 3.2), 150)
    low = patch(slices(even(low, 0.4, 0.9), 1.4, 0.4), 9, 0.5, 3)
    return mix((level(loop(even(x, 1.0, 0.7), 9, 2), 0), 0, 0), (level(low, 0), 0, -4))


def air(i, d=0.7):
    """Air let out of the brakes: a pop, then a long breath with grit in it."""
    pop = hp(clip([263116, 393663][i % 2], [2.13, 0.52][i % 2], [2.95, 1.05][i % 2], 0.003, 0.35), 240)
    hiss = speed(clip(379368, 0.05, 0.35, 0.02, 0.12), 0.5)
    x = mix((level(pop, 0), 0, 0), (level(hiss, 0), 0.02, -6))
    return level(high_shelf(x[:n(d + 0.3)], 9000, -5), 0) * env([(0, 1), (d * 0.7, 0.8), (d + 0.3, 0)], min(len(x) / SR, d + 0.3))[:len(x[:n(d + 0.3)])]


def leaves(shut=False):
    """Folding doors, worked by air."""
    x = hp(clip(379372, 0.03, 1.95, 0.03, 0.2), 150)
    if not shut:
        return level(x, 0)
    y = hp(clip(133050, 10.35, 13.0, 0.05, 0.4), 170)
    return level(speed(y, 1.55), 0)


@sound('bus_stop', loud=-20, takes=2, vary=(0.2, 0.8), limit=1, weight=3, when='the bus has stopped: brakes, then doors', made='Air brakes and a bus\'s doors, recorded; the little bell is the browser version\'s')
def bus_stop(i):
    s = t(1.0)
    bell = sum(np.sin(TAU * 784 * m * s) * np.exp(-s / d) * lin(g) for m, d, g in [(1, 0.3, 0), (4, 0.07, -11), (9.8, 0.012, -20)])
    return mix((air(i), 0, 0), (leaves(), 0.34, -3), (knock(HEAVY, 1, 1.05, 1500), 0.36, -8), (fade(bell, 0.001, 0.2), 0.68, -19))


@sound('bus_shut', loud=-24, takes=2, vary=(0.2, 0.8), limit=1, weight=3, when='the doors of the bus close', made='The same doors going the other way, and the brakes coming off')
def bus_shut(i):
    return mix((leaves(True)[:n(1.3)], 0, 0), (knock(HEAVY, 3, 1.0, 1600), 0.52, -3), (air(i + 1, 0.32), 0.62, -7))


@sound('bus_out', loud=-22, takes=1, vary=(0.2, 0.8), limit=1, weight=3, when='the bus pulls away', made='The same engine taking the weight, changing up once, and going off in the wet')
def bus_out(i):
    s = 5.4
    r = np.interp(np.linspace(0, 1, 80), [0, 0.06, 0.4, 0.45, 0.8, 1], [0.98, 1.05, 1.72, 1.2, 1.66, 1.74])
    e = level(engine(s, 0.5, r), 0)
    e = soft(e * 1.5, 1.2)
    e = moving(e, np.interp(np.linspace(0, 1, 40), [0, 0.15, 0.45, 0.75, 1], [3600, 4200, 2200, 700, 240]), 'lp', 0.6)
    e *= env([(0, 0.0), (0.12, 0.6), (0.9, 1), (1.9, 0.9), (2.2, 0.62), (3.4, 0.4), (s, 0)], s)
    w = moving(tyres(s, 2), np.interp(np.linspace(0, 1, 30), [0, 0.4, 1], [1800, 4200, 500]), 'lp', 0.6)
    w = level(w, 0) * env([(0, 0), (0.6, 0.08), (2.0, 0.6), (3.2, 0.45), (s, 0)], s)
    return mix((e, 0, 0), (w, 0, -6))


@sound('bus_honk', loud=-23, takes=1, vary=(0.1, 0.5), limit=1, weight=3, when='the driver will not wait much longer', made='A horn recorded, taken down to the size of a bus, twice')
def bus_honk(i):
    x = clip(371833, 0.09, 0.95, 0.004, 0.02)
    y = clip(371833, 0.09, 0.95, 0.004, 0.02)
    h = mix((speed(x, 0.80), 0, 0), (speed(y, 0.635), 0, -1))
    h = lp(h, 3800, 1)
    a = fade(h[n(0.02):n(0.13)], 0.006, 0.035)
    b = fade(h[n(0.02):n(0.36)], 0.006, 0.06)
    out = mix((a, 0, 0), (b, 0.2, 0))
    street = np.zeros(n(1.1))
    g = rng(4)
    for _ in range(60):
        k = int(g.uniform(0.02, 1.0) * SR)
        street[k] += g.normal() * np.exp(-k / SR / 0.22)
    return wet(fit(out, n(1.5)), lp(street, 2600, 1), 0.22)[:n(1.6)]


@sound('bus_wipers', bus='ambience', loud=-41, loop=True, vary=(0, 0), limit=1, weight=0, when='on a standing bus while it rains', made='Windscreen wipers, recorded')
def bus_wipers(i):
    x = hp(clip(349188, 3.0, 21.0), 90)
    e = follow(x, 0.05)
    k = n(8.0)
    # Whole sweeps only: the length that lines the sound up best with itself.
    best = max(range(k, k + n(3.0), 200), key=lambda q: float((e[:n(5)] * e[q:q + n(5)]).sum() / np.sqrt((e[q:q + n(5)] ** 2).sum())))
    return loop(lp(x, 6000, 1), best / SR, 0.25)


@sound('car_pass', bus='ambience', loud=-41, takes=5, vary=(1, 2), limit=1, gap=6, weight=0, when='a car goes by in the rain, every so often', made='Cars passing, recorded, with wet tyres laid over them')
def car_pass(i):
    k, a, b = [(387991, 2.6, 8.0), (387991, 7.3, 11.4), (387991, 10.4, 16.8), (344573, 1.3, 7.2), (387991, 2.9, 7.6)][i]
    x = hp(clip(k, a, b, 0.9, 1.4), 60)
    if i == 4:
        x = speed(x, 0.86)
    e = follow(x, 0.25)
    e = (e / e.max()) ** 1.5
    w = fit(tyres(len(x) / SR + 0.1, i % 4), len(x)) * e
    return mix((level(x, 0), 0, 0), (level(w, 0), 0, -5))


# ------------------------------------------------------------------ the supplier's van


def small(secs, start, r):
    """The same engine, four cylinders and a good deal less iron."""
    return hp(peak(engine(secs, start, r), 210, 1.2, 4), 62)


@sound('van_in', loud=-31, takes=2, vary=(0.4, 1), limit=1, gap=4, weight=2, when='the supplier\'s van draws up outside, five seconds before the boxes are in', made='A diesel engine, smaller, slowing in the wet; brakes; the engine shaken off')
def van_in(i):
    s = 4.6
    k = np.linspace(0, 1, 60)
    r = np.interp(k, [0, 0.3, 0.36, 0.6, 0.66, 0.78, 0.9, 1], [2.35, 1.75, 2.1, 1.5, 1.7, 1.38, 1.36, 0.7])
    e = level(small(s, 0.5 + i, r), 0)
    e = moving(e, np.interp(np.linspace(0, 1, 40), [0, 0.5, 0.75, 1], [300, 1500, 3000, 2600]), 'lp', 0.6)
    e *= env([(0, 0), (0.8, 0.12), (1.9, 0.5), (2.9, 1), (3.9, 0.8), (4.15, 0.6), (4.4, 0)], s)
    w = moving(tyres(s, i), np.interp(np.linspace(0, 1, 30), [0, 0.6, 1], [500, 3600, 2400]), 'lp', 0.6)
    w = level(w, 0) * env([(0, 0), (0.7, 0.15), (2.0, 0.7), (2.7, 0.6), (3.15, 0), (s, 0)], s)
    q = t(0.5)
    squeak = np.sin(TAU * np.cumsum(np.interp(q, [0, 0.5], [2280 + 90 * i, 2050])) / SR) * (0.5 + 0.5 * slow(0.5, 30, i)) * env([(0, 0), (0.15, 1), (0.4, 0.5), (0.5, 0)], 0.5)
    ratchet = [(knock(WOOD, k_, 1.9, 6000, 500), 3.55 + 0.045 * k_, -21) for k_ in range(5)]
    return mix((e, 0, 0), (w, 0, -3), (squeak, 2.75, -25), *ratchet)


@sound('van_door', loud=-31, takes=2, vary=(0.5, 1), limit=1, gap=1, weight=2, when='the side of the van slides open', made='A steel door on a rail, and its stop')
def van_door(i):
    roll = speed(clip(378866, 0.8 + 0.2 * i, 2.1, 0.05, 0.12), 1.35)
    roll = low_shelf(hp(roll, 90), 400, 5)
    tin = modes(0.5, [(92, 0.2, 0), (173, 0.18, -2), (331, 0.14, -6), (742, 0.08, -11)], tap(4, i, 0.7))
    return mix((level(modes(0.1, [(640, 0.03, 0), (1480, 0.02, -4)], tap(0.8, i)), 0), 0, -7), (level(roll, 0), 0.06, -5), (level(tin, 0), len(roll) / SR - 0.02, 0), (knock(HEAVY, i + 1, 1.3, 2500), len(roll) / SR - 0.02, -3))


@sound('van_out', loud=-32, takes=2, vary=(0.4, 1), limit=1, gap=4, weight=1, when='and drives off', made='The same engine, started and sent away')
def van_out(i):
    s = 5.0
    k = np.linspace(0, 1, 80)
    r = np.interp(k, [0, 0.1, 0.14, 0.2, 0.46, 0.5, 0.8, 1], [0.55, 0.6, 1.5, 1.4, 2.3, 1.7, 2.2, 2.3])
    e = level(small(s, 0.5 + 0.7 * i, r), 0)
    q = t(s)
    crank = np.where(q < 0.55, 0.5 + 0.5 * np.sin(TAU * 7.5 * q), 1.0)
    e = moving(e * crank, np.interp(np.linspace(0, 1, 40), [0, 0.2, 0.5, 0.8, 1], [1800, 3200, 2200, 700, 260]), 'lp', 0.6)
    e *= env([(0, 0), (0.05, 0.4), (0.5, 0.4), (0.7, 0.9), (1.2, 0.7), (2.0, 1), (3.0, 0.55), (s, 0)], s)
    w = moving(tyres(s, 2 + i), np.interp(np.linspace(0, 1, 30), [0, 0.5, 1], [1800, 3800, 500]), 'lp', 0.6)
    w = level(w, 0) * env([(0, 0), (1.3, 0), (2.4, 0.6), (3.2, 0.45), (s, 0)], s)
    return mix((e, 0, 0), (w, 0, -5))
