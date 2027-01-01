"""The shop door, the shutter, the lights and the mains."""
import numpy as np
from parts import *
from shelf import clip, orig, sound

# ------------------------------------------------------------------ the door


def runner(i, out):
    """Glass on rails, and the motor that pulls it."""
    a, b = [(0.62, 2.7), (3.6, 5.8)][0 if out else 1]
    glass = speed(clip(378866, a, b, 0.06, 0.2), 1.75 + 0.1 * i)
    motor = speed(hp(clip(257908, 1.35, 3.6, 0.1, 0.2), 80), 1.8 + 0.1 * i)
    m = min(len(glass), len(motor))
    return mix((level(hp(glass, 180), 0), 0, -3), (level(motor[:m], 0), 0, -2))


@sound('door_open', loud=-32, takes=2, vary=(0.4, 1), limit=1, gap=0.4, when='the doors slide apart', made='A sliding glass door and a lift\'s door motor, both quicker than recorded')
def door_open(i):
    x = runner(i, True)
    return mix((knock(SET, i, 0.8, 1800), 0, -7), (x, 0.02, 0), (knock(WOOD, i + 5, 0.75, 1600), len(x) / SR - 0.16, -5))


@sound('door_shut', loud=-32, takes=2, vary=(0.4, 1), limit=1, gap=0.4, when='the doors slide together', made='The same, and the rubber edges meeting')
def door_shut(i):
    x = runner(i, False)
    return mix((x, 0, 0), (knock(HEAVY, i + 1, 1.5, 1000), len(x) / SR - 0.2, 0), (level(coloured(0.12, -4, i) * decay(0.12, 0.03, 0.01), 0), len(x) / SR - 0.19, -9))


@sound('chime', loud=-26, takes=1, vary=(0, 0.5), limit=2, gap=0.6, weight=3, stereo=True, when='somebody comes off the bus, and the shop is told', made='The browser version\'s two notes, unchanged')
def chime(i):
    return orig('ref/room/chime.1')


SHOP = room(src=(4.2, 2.0, 0.6), ear=(4.5, 1.7, 5.5), rt=0.45, seed=6)[:, 0]


@sound('shutter_up', loud=-22, takes=1, vary=(0.2, 1), limit=1, weight=3, when='the shop is opened up for the night', made='Sheet metal struck slat by slat, a drum turning, and the browser version\'s own shutter underneath')
def shutter_up(i):
    out, a = [], 0.0
    g = rng(5)
    for k in range(17):
        r = 0.9 + 0.028 * k
        slat = modes(0.2, [(f * r * g.uniform(0.97, 1.03), d, l) for f, d, l in [(310, 0.10, 0), (587, 0.09, -2), (905, 0.08, -3), (1420, 0.06, -5), (2230, 0.05, -8), (3480, 0.035, -11), (5200, 0.02, -15)]], tap(1.4, k, 0.9), k)
        out.append((level(slat, 0), a + g.uniform(0, 0.006), -7 + g.uniform(-3, 1.5)))
        if k % 2 == 0:
            out.append((knock([(104364, 0.0, 0.2), (104364, 0.19, 0.4)], k // 2, 1.15 + 0.03 * k, 5000), a + 0.004, -10))
        a += 0.062 - 0.0016 * k
    rumble = coloured(a + 0.1, -6, 9, lo=60) * env([(0, 0), (0.08, 1), (a, 0.7), (a + 0.1, 0)], a + 0.1)
    out += [(level(rumble, 0), 0, -11), (knock(HEAVY, 2, 0.95, 3500, 45), a + 0.02, 0), (bit(WIRE, 0.3, 2, 500), a + 0.03, -11), (level(orig('ref/dry/open-up.1'), 0)[:n(1.6)], 0, -12)]
    return wet(mix(*out), SHOP, 0.5)[:n(1.9)]


@sound('shutter_down', loud=-22, takes=1, vary=(0.2, 1), limit=1, weight=3, when='the shop is shut for the day', made='The same slats running out by their own weight, the bar at the bottom meeting the floor, and the curtain shaking after it')
def shutter_down(i):
    out, a = [], 0.0
    g = rng(11)
    for k in range(18):
        r = 1.32 - 0.02 * k
        slat = modes(0.2, [(f * r * g.uniform(0.97, 1.03), d, l) for f, d, l in [(310, 0.10, 0), (587, 0.09, -2), (905, 0.08, -3), (1420, 0.06, -5), (2230, 0.05, -8), (3480, 0.035, -11), (5200, 0.02, -15)]], tap(1.2, k + 40, 0.9), k + 40)
        out.append((level(slat, 0), a + g.uniform(0, 0.005), -10 + g.uniform(-3, 1.5) + 0.12 * k))
        if k % 2:
            out.append((knock([(104364, 0.0, 0.2), (104364, 0.19, 0.4)], k // 2, 1.3 - 0.02 * k, 5000), a + 0.003, -13))
        a += 0.0305
    # The bar lands where the picture stops, and everything above it shakes itself still.
    foot = 0.55
    out.append((level(coloured(foot + 0.05, -6, 12, lo=60) * env([(0, 0), (0.05, 0.6), (foot, 1), (foot + 0.05, 0)], foot + 0.05), 0), 0, -13))
    out += [(knock(HEAVY, 4, 0.8, 3000, 40), foot, 1), (knock(HEAVY, 1, 0.62, 900, 40), foot + 0.004, -3), (bit(WIRE, 0.3, 3, 400), foot + 0.01, -9)]
    for k, (at, db) in enumerate([(0.05, -11), (0.083, -14), (0.13, -13), (0.171, -18), (0.236, -20), (0.33, -25)]):
        slat = modes(0.18, [(f * g.uniform(0.92, 1.1), d, l) for f, d, l in [(310, 0.08, 0), (587, 0.07, -2), (905, 0.06, -3), (1420, 0.05, -5), (2230, 0.04, -9), (3480, 0.03, -13)]], tap(1.0, k + 80, 0.9), k + 80)
        out.append((level(slat, 0), foot + at, db))
    return wet(mix(*out), SHOP, 0.5)[:n(1.45)]


# ------------------------------------------------------------------ electricity


def buzz(secs, seed=0, tone=0.0, top=30):
    """The ballast behind a strip light: twice the mains, and everything above it."""
    s = t(secs)
    r = rng(seed)
    out = np.zeros(len(s))
    for k in range(1, top):
        g = -3.4 * np.log2(k) - 0.35 * k + (6 if k in (5, 6, 7, 11) else 0) + (-7 if k % 2 == 0 else 0) + tone * np.log2(k)
        out += lin(g + r.uniform(-3, 3)) * np.sin(TAU * 100 * k * s + r.uniform(0, 6.28))
    return out


def plink(i, f=1.0):
    """Gas catching in a glass tube."""
    r = rng(30 + i)
    return level(modes(0.12, [(q * f * r.uniform(0.98, 1.02), d, g) for q, d, g in [(2350, 0.07, 0), (3920, 0.055, -4), (5480, 0.04, -7), (7900, 0.025, -10), (1180, 0.03, -9)]], tap(0.25, i, 0.9), i), 0)


@sound('tube_on', loud=-31, takes=3, vary=(0.6, 1), limit=3, gap=0.04, weight=2, when='a strip light catches', made='Glass ticking two or three times, then the ballast taking up its note')
def tube_on(i):
    g = rng(40 + i)
    out, a = [], 0.0
    for k in range(2 + i % 2):
        out += [(plink(i * 4 + k, 0.95 + 0.05 * k), a, -3 * (k == 0)), (level(bp(buzz(0.05, k, 2), 300, 5000, 1) * decay(0.05, 0.02), 0), a + 0.002, -14)]
        a += g.uniform(0.09, 0.2)
    hum = bp(buzz(0.9, i, 1), 180, 3600, 1) * env([(0, 0), (0.03, 1), (0.25, 0.4), (0.9, 0)], 0.9)
    return mix((level(modes(0.05, [(700, 0.03, 0), (1600, 0.02, -4)], tap(0.8, i)), 0), 0, -12), *[(x, b + 0.03, d) for x, b, d in out], (plink(i + 20, 1.1), a + 0.03, -2), (level(hum, 0), a + 0.035, -10))


@sound('tube_off', loud=-31, takes=3, vary=(0.6, 1), limit=4, gap=0.04, weight=2, when='a strip light goes out', made='A relay, and the glass cooling')
def tube_off(i):
    r = rng(50 + i)
    relay = level(clip(249931, [0.70, 1.06, 0.71][i], [0.82, 1.16, 0.80][i], 0.001, 0.04), 0)
    return mix((relay, 0, -2), (plink(i + 9, 0.8), 0.006, -6), (plink(i + 13, 1.2), r.uniform(0.18, 0.3), -17), (plink(i + 17, 1.3), r.uniform(0.34, 0.5), -22))


@sound('tube_hum', bus='ambience', loud=-43, loop=True, vary=(0.05, 0), limit=8, when='under every lit strip light', made='Mains hum worked out note by note, with an old fridge\'s electrics behind it')
def tube_hum(i):
    s = t(9)
    x = np.zeros(len(s))
    r = rng(3)
    for k in range(1, 34):
        g = -3.0 * np.log2(k) - 0.28 * k + (6 if k in (5, 7, 11, 13) else 0) + (-6 if k % 2 == 0 else 0)
        x += lin(g + r.uniform(-3, 3)) * np.sin(TAU * 100 * k * s + r.uniform(0, 6.28)) * (1 + 0.25 * (slow(9, 0.7, k) - 0.5))
    fizz = bp(white(9, 4), 5000, 9000, 1) * (0.5 + 0.5 * np.abs(np.sin(TAU * 50 * s))) ** 3
    k = n(0.5)
    fizz[:k] = fizz[:k] * np.linspace(0, 1, k) + fizz[-k:] * 0  # the ends are silent on purpose
    fizz[-k:] *= np.linspace(1, 0, k)
    real = loop(even(hp(clip(434344, 3.2, 15.9), 80), 0.5, 0.8), 9, 2)
    return mix((level(around(x, lambda q: peak(q, 700, 1.2, 4)), 0), 0, 0), (level(real, 0), 0, -9), (level(fizz, 0), 0, -25))


@sound('tube_flicker', bus='ambience', loud=-38, takes=5, vary=(0.8, 1.5), limit=2, gap=0.1, weight=0, when='a lamp cannot make up its mind', made='The same glass and the same hum, broken into pieces')
def tube_flicker(i):
    g = rng(60 + i)
    out, a = [], 0.0
    for k in range(3 + i % 3):
        d = g.uniform(0.02, 0.09)
        out += [(level(bp(buzz(d + 0.02, i + k, 2), 250, 5200, 1) * env([(0, 0), (0.003, 1), (d, 0.8), (d + 0.02, 0)], d + 0.02), 0), a, -4 + g.uniform(-5, 0)), (plink(i * 5 + k, g.uniform(0.9, 1.2)), a, -10 + g.uniform(-6, 0))]
        a += d + g.uniform(0.02, 0.12)
    return mix(*out)


@sound('switch', loud=-30, takes=2, vary=(0.4, 1), limit=2, when='a switch on the wall or on a machine', made='A light switch')
def switch(i):
    return hp(clip(249931, [0.70, 1.055][i], [0.86, 1.18][i], 0.001, 0.05), 150)


@sound('power_off', loud=-19, takes=1, vary=(0.2, 0.5), limit=1, weight=3, when='the mains goes, and every machine in the shop runs down together', made='A breaker, then a building\'s ventilation being switched off, faster')
def power_off(i):
    thunk = hp(clip(262510, 7.12, 7.75, 0.003, 0.3), 45)
    air = hp(clip(395881, 6.2, 15.0, 0.25, 1.0), 50)
    air = speed(air, np.concatenate([np.full(4, 2.1), np.linspace(2.1, 1.0, 20)]))
    air = level(air, 0)
    down = level(speed(clip(433998, 3.0, 4.6), np.linspace(1.0, 0.16, 30)), 0)
    down *= np.interp(np.linspace(0, 1, len(down)), [0, 0.02, 0.5, 1], [0, 1, 0.5, 0])
    glass = [(plink(k + 2, 0.7 + 0.1 * k), 0.09 + 0.07 * k * (1 + 0.2 * k), -20 - 2 * k) for k in range(4)]
    return mix((level(thunk, 0), 0, 0), (air[:n(4.2)], 0.02, -7), (down[:n(3.0)], 0.04, -9), *glass)


@sound('power_on', loud=-22, takes=1, vary=(0.2, 0.5), limit=1, weight=3, when='the mains comes back', made='The breaker again, and every machine finding its note')
def power_on(i):
    thunk = hp(clip(262510, 7.12, 7.6, 0.003, 0.25), 45)
    up = speed(clip(433998, 6.0, 9.5), np.concatenate([np.geomspace(0.2, 1, 12), np.ones(14)]))
    up = level(up, 0)[:n(2.8)]
    up *= np.interp(np.linspace(0, 1, len(up)), [0, 0.03, 0.35, 0.6, 1], [0, 0.6, 1, 0.6, 0])
    lights = [(tube_on(k % 3), 0.18 + a, -13 - k) for k, a in enumerate((0.0, 0.13, 0.31, 0.42))]
    return mix((level(thunk, 0), 0, 0), (up, 0.05, -9), *lights)


# ------------------------------------------------------------------ the shift begins


@sound('punch_clock', loud=-22, takes=2, vary=(0.2, 1), limit=1, gap=1, weight=3, when='the card goes in and the shift begins: the card, the lever, the hammer, and one stroke of the bell', made='Card in a slot, a ratchet, heavy iron coming down, a spring, and a bell lower than the till\'s')
def punch_clock(i):
    g = rng(400 + i)
    iron = modes(0.34, [(83, 0.12, 0), (149, 0.11, -1), (287, 0.08, -4), (611, 0.06, -8), (1290, 0.04, -13), (2740, 0.02, -19)], tap(2.6, i, 0.7), i)
    teeth = [(level(modes(0.04, [(1150 * r, 0.014, 0), (2600 * r, 0.01, -3), (4700 * r, 0.006, -8)], tap(0.5, k, 0.9), k), 0), 0.018 + 0.017 * k, -17 + k) for k, r in enumerate(1 + 0.03 * np.arange(4))]
    spring = modes(0.24, [(392 * g.uniform(0.98, 1.02), 0.12, 0), (931, 0.1, -3), (1777, 0.07, -6), (3120, 0.04, -12)], tap(1.1, i, 0.8), i + 3)
    ding = modes(1.5, [(1318.5, 1.1, 0), (1323, 0.9, -8), (2639, 0.6, -9), (3560, 0.45, -11), (5290, 0.25, -17), (7410, 0.14, -22)], tap(0.5, 3, 0.8), 2)
    return wet(mix((bit([(334214, 0.1, 4.9)], 0.11, i * 3 + 2, 500), 0, -11), *teeth, (level(iron, 0), 0.088, 0), (knock(HEAVY, 1 + i, 1.5, 3600), 0.088, -4), (level(spring, 0), 0.205, -11), (knock(SET, i, 1.25, 4200), 0.21, -9), (fade(level(ding, 0), 0.0005, 0.3), 0.235, -12)), SHOP, 0.35)[:n(1.9)]


@sound('unlock', loud=-30, takes=2, vary=(0.4, 1), limit=1, gap=1, weight=2, when='the shop is open: the bolt of the front door is drawn', made='A steel bolt in two turns, and the glass it holds')
def unlock(i):
    def turn(k, a, d):
        x = modes(0.2, [(f * (1 + 0.03 * k) , s, l) for f, s, l in [(188, 0.07, 0), (430, 0.06, -2), (1080, 0.045, -4), (2210, 0.03, -7), (4300, 0.018, -12)]], tap(1.0, 410 + i * 5 + k, 0.85), k)
        return (level(x, 0), a, d)
    slide_ = bit([(188204, 0.5, 26.0)], 0.12, i + 7, 700, r=1.5)
    glass = level(modes(0.4, [(141, 0.16, 0), (263, 0.14, -3), (577, 0.08, -9)], tap(5, i, 0.5)), 0)
    return mix(turn(0, 0, -7), (slide_, 0.02, -14), turn(1, 0.13, -3), turn(2, 0.34, -6), (slide_, 0.36, -15), turn(3, 0.47, 0), (glass, 0.475, -7))
