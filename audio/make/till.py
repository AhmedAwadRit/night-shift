"""The counter: keys, drawer, bell, scanner, receipt, coins, card."""
import numpy as np
from shelf import clip, orig, sound
from snd import *

# Presses on an old desk calculator, each at its loudest.
PRESS = [0.95, 1.515, 2.185, 2.805, 3.295, 6.165, 7.505, 10.865]


def press(i):
    p = PRESS[i % len(PRESS)]
    return hp(clip(181257, p - 0.04, p + 0.14, 0.004, 0.04), 110)


def bell(secs=0.9, top=0.0):
    """A small brass bell on a spring. The three lowest notes are the browser version's."""
    x = modes(secs, [(2093, 0.75, 0), (2099, 0.6, -9), (2637, 0.5, -4), (4186, 0.34, -9 + top), (5641, 0.2, -15 + top), (7930, 0.11, -19 + top), (10350, 0.06, -22 + top)], tap(0.35, 3, 0.9), 4)
    return fade(x, 0.0005, 0.1)


SHOP = room(src=(1.5, 1.1, 3.0), ear=(4.5, 1.7, 6.5), rt=0.4, seed=4)[:, 0]


@sound('till_key', loud=-30, takes=8, vary=(0.7, 2), gap=0.03, when='a key of the till goes down', made='Single presses on an old desk calculator, recorded close')
def till_key(i):
    return press(i)


DRAWER = [(378272, 0.685, 1.45, 0), (387992, 1.945, 2.75, -2), (403542, 0.755, 1.55, -3)]


def drawer(i, secs=0.6):
    k, a, b, g = DRAWER[i % 3]
    x = clip(k, a, min(b, a + secs), 0.003, 0.2)
    quiet = {378272: (2.65, 3.0), 387992: (0.05, 0.6), 403542: (1.95, 2.35)}[k]
    x = clean(np.concatenate([x, silence(0.1)]), clip(k, *quiet), 1.2)
    return level(low_shelf(hp(x, 70), 250, 2), -3) * lin(g)


@sound('till_open', loud=-22, takes=3, vary=(0.4, 1), gap=0.15, weight=2, when='the drawer springs open', made='Three real cash drawers opening, the noise behind them taken out, coins shivering in the tray')
def till_open(i):
    coins = hp(clip([336572, 336575, 336577][i], 0.02, 0.4), 1500)
    return mix((press(i + 3), 0, -7), (drawer(i), 0.03, 0), (level(coins, -3), 0.10, -19))


SHUT = [(378269, 0.86, 1.32), (32903, 8.86, 9.35), (403542, 4.42, 4.94)]


@sound('till_shut', loud=-24, takes=3, vary=(0.4, 1), gap=0.15, weight=2, when='the drawer goes home', made='Three real cash drawers closing')
def till_shut(i):
    k, a, b = SHUT[i]
    x = level(hp(clip(k, a, b, 0.02, 0.15), 60), -3)
    coins = hp(clip([336577, 336572, 336575][i], 0.02, 0.35), 1800)
    return mix((x, 0, 0), (level(coins, -3), 0.03 + 0.05 * i, -20))


@sound('till', loud=-24, takes=3, vary=(0.3, 1), gap=0.08, weight=3, when='a sale: key, latch and drawer in one', made='Calculator key, then the same drawers cut short')
def till(i):
    return mix((press(i), 0, -3), (press(i + 4), 0.055, -6), (fade(drawer(i, 0.34), 0.002, 0.14), 0.085, -1))


@sound('till_bell', loud=-21, takes=2, vary=(0, 1), gap=0.05, weight=3, when='with every sale; climbs as the streak grows', made='A brass bell worked out from its modes, on the notes of the browser version')
def till_bell(i):
    return wet(bell(top=-1.5 * i), SHOP, 0.5)[:n(1.0)]


@sound('scan', loud=-28, takes=1, vary=(0, 0.5), gap=0.08, weight=2, when='the scanner reads a barcode', made='A square tone through a coin-sized loudspeaker in a plastic case')
def scan(i):
    s = t(0.085)
    x = np.sign(np.sin(TAU * 2350 * s)) * 0.5 + np.sin(TAU * 2350 * s)
    x *= np.minimum(1, s / 0.002) * np.minimum(1, (0.085 - s) / 0.006)
    x = ring(x, 2600, 1.2) + 0.5 * ring(x, 4900, 3) + 0.25 * ring(x, 7300, 4)
    click = modes(0.03, [(900, 0.01, 0), (2300, 0.008, -4)], tap(0.5, 1))
    return wet(mix((level(click, 0), 0, -16), (level(fit(x, n(0.16)), 0), 0.012, 0)), SHOP, 0.35)[:n(0.35)]


@sound('card_tap', loud=-31, takes=3, when='a card touches the terminal', made='Plastic on plastic: struck modes and a key press')
def card_tap(i):
    r = rng(20 + i)
    x = modes(0.12, [(f * r.uniform(0.95, 1.05), d, g) for f, d, g in [(410, 0.04, 0), (980, 0.035, -2), (1750, 0.03, -5), (3300, 0.018, -8), (5200, 0.012, -12)]], tap(0.8, i, 0.8))
    return mix((level(x, 0), 0, 0), (level(press(i + 2), 0), 0.004, -14))


@sound('card_ok', loud=-29, takes=1, vary=(0, 0.5), weight=2, when='the terminal agrees', made='Two notes through a very small loudspeaker')
def card_ok(i):
    out = silence(0.4)
    for f, a in ((1760, 0.0), (2349, 0.11)):
        s = t(0.09)
        y = (np.sin(TAU * f * s) + 0.25 * np.sin(TAU * 3 * f * s)) * np.minimum(1, s / 0.003) * np.minimum(1, (0.09 - s) / 0.02)
        out[n(a):n(a) + len(y)] += ring(y, 2300, 0.8)
    return wet(out, SHOP, 0.4)[:n(0.42)]


# ------------------------------------------------------------------ paper

PRINT = [(345054, 1.02, 1.62, 345053), (345057, 2.10, 2.60, 345055), (345056, 0.72, 1.40, 345056), (345055, 3.00, 3.52, 345057)]
ENDS = {345053: 4.33, 345055: 5.72, 345056: 4.62, 345057: 6.32}
HISS = (4.80, 4.90)


def printer(x):
    """The recordings were made in an airport. This leaves the machine."""
    air = clip(345053, *HISS)
    return hp(clean(x, np.tile(air, 6), 1.1, -20), 160, 3)


@sound('receipt_print', loud=-31, takes=4, vary=(0.3, 1), limit=1, gap=0.3, weight=2, when='a receipt comes out: printing, feed, cut', made='A real till printer, its lines and its blade put closer together')
def receipt_print(i):
    k, a, b, e = PRINT[i]
    run = clip(k, a, b, 0.004, 0.02)
    end = clip(e, ENDS[e], ENDS[e] + 1.0, 0.02, 0.12)
    return printer(high_shelf(mix((run, 0, 0), (end, b - a - 0.02, 0)), 7000, -5))


@sound('print_line', loud=-34, takes=6, vary=(0.4, 1.5), limit=2, gap=0.03, when='one line of the shift receipt', made='Single lines from the same till printer')
def print_line(i):
    a = [1.02, 1.49, 2.36, 3.02, 3.71, 4.33][i]
    return printer(high_shelf(clip(345054, a, a + 0.085, 0.003, 0.02), 7000, -4))


TEAR = [(397449, 0.17, 0.80), (397451, 0.02, 0.72), (406399, 0.055, 0.42), (397450, 0.42, 1.15)]


@sound('receipt_tear', loud=-29, takes=4, vary=(0.8, 1.5), limit=2, gap=0.1, when='the receipt is torn off', made='Four sheets of paper torn against an edge')
def receipt_tear(i):
    k, a, b = TEAR[i]
    x = hp(clip(k, a, b, 0.008, 0.05), 260)
    return speed(x, [1.5, 1.7, 1.15, 1.6][i])


# ------------------------------------------------------------------ coins

COINS = [(423331, 0.62), (423332, 0.55), (423333, 0.75), (423334, 0.60), (423336, 0.62), (423337, 0.45), (423339, 0.80), (423344, 0.60)]


@sound('coin_counter', loud=-27, takes=8, vary=(1, 2), gap=0.03, when='a coin is put down on the counter', made='Coins dropped on a wooden desk, one take each')
def coin_counter(i):
    k, b = COINS[i]
    x = clip(k, 0.0, b, 0.001, 0.2)
    return high_shelf(peak(hp(x, 180), 500, 0.8, 2), 9000, -5)


@sound('coin_hand', loud=-34, takes=3, vary=(1, 2), when='somebody finds the change in a pocket', made='Coins turned over inside cloth')
def coin_hand(i):
    return high_shelf(hp(clip([336572, 336575, 336577][i], 0.0, 0.5, 0.005, 0.12), 300), 8000, -6)


@sound('coins_in', loud=-28, takes=3, vary=(1, 2), when='coins go into the tray', made='Coins landing on coins')
def coins_in(i):
    k, a, b = [(400113, 0.30, 0.62), (400112, 0.07, 0.36), (349277, 0.095, 0.5)][i]
    return high_shelf(hp(clip(k, a, b, 0.001, 0.15), 200), 9000, -4)


@sound('coin', loud=-24, takes=3, vary=(0.3, 1), gap=0.05, weight=2, when='money you did not expect: under the grime, or something bought on the way out', made='The browser version\'s two notes, on top of a real coin')
def coin(i):
    k, b = COINS[[2, 5, 0][i]]
    real = high_shelf(hp(clip(k, 0.0, 0.4, 0.001, 0.2), 900), 9000, -4)
    return mix((orig(f'ref/dry/coin.{i + 1}'), 0, 0), (level(real, -14), 0.02, -6))[:n(0.6)]


@sound('buy', loud=-22, takes=2, vary=(0, 1), gap=0.1, weight=2, when='something bought from the catalogue', made='Till, bell and a rubber stamp')
def buy(i):
    thump = modes(0.3, [(92, 0.12, 0), (171, 0.08, -4), (330, 0.05, -9), (760, 0.03, -14)], tap(4, 6, 0.5))
    return mix((till(i), 0, 0), (level(bell(0.7), -3), 0.09, -10), (level(thump, -3), 0.26, -3))


@sound('sell', loud=-24, takes=2, vary=(0.2, 1), gap=0.1, weight=2, when='something sold back', made='Three coins, each lower than the last')
def sell(i):
    return mix(*[(speed(coin_counter(j + i)[:n(0.4)], 1.05 - 0.13 * k), 0.09 * k, -k) for k, j in enumerate((1, 4, 5))])
