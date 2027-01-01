"""Shelves, fridges, machines, crates, and moving the furniture about."""
import numpy as np
from parts import *
from shelf import clip, orig, sound

# ------------------------------------------------------------------ fridges


def seal(i, out=True):
    """The rubber lip letting go of the frame, or finding it again."""
    x = coloured(0.16, -3, 70 + i)
    f = np.linspace(260, 1500, 20) if out else np.linspace(1300, 240, 20)
    return level(moving(x, f, 'bp', 1.6) * env([(0, 0), (0.02, 1), (0.05, 0.5), (0.16, 0)], 0.16), 0)


OPEN = [(427089, 1.21, 1.9, (2.2, 4.2)), (344364, 0.47, 0.8, (1.2, 2.2)), (265024, 0.12, 0.66, (3.0, 5.2))]
SHUT = [(427089, 4.40, 4.86, (2.2, 4.2)), (426363, 0.09, 0.64, None), (11582, 0.21, 0.8, None)]


def door(table, i, lo=60):
    k, a, b, air = table[i % len(table)]
    x = clip(k, a, b, 0.004, 0.12)
    if air:
        x = clean(np.concatenate([x, silence(0.1)]), clip(k, *air), 1.2)
    return level(low_shelf(hp(x, lo), 180, -2), 0)


@sound('fridge_open', loud=-27, takes=3, vary=(0.5, 1.5), limit=2, gap=0.2, when='a glass fridge is opened', made='Fridge doors recorded, the rubber seal letting go, bottles shivering')
def fridge_open(i):
    return mix((seal(i), 0.0, -8), (door(OPEN, i), 0.03, 0), (chatter(JARS, i, 4, 0.22, 1200), 0.12, -19))


@sound('fridge_shut', loud=-25, takes=3, vary=(0.5, 1.5), limit=2, gap=0.2, when='the fridge swings shut by itself', made='Fridge doors recorded, the seal, bottles settling')
def fridge_shut(i):
    return mix((door(SHUT, i), 0, 0), (seal(i + 5, False), 0.02, -10), (chatter(JARS, i + 4, 6, 0.3, 1200), 0.04, -15))


def slide(a, b, r):
    return level(hp(speed(clip(378866, a, b, 0.05, 0.12), r), 120), 0)


@sound('freezer_open', loud=-29, takes=2, vary=(0.5, 1.5), limit=2, gap=0.2, when='the lid of the chest freezer slides back', made='A sliding glass door, quicker, and its stop')
def freezer_open(i):
    x = slide(0.8 + 0.2 * i, 2.1, 1.7)
    return mix((x, 0, 0), (knock(SET, i, 0.9, 3000), len(x) / SR - 0.13, -3))


@sound('freezer_shut', loud=-28, takes=2, vary=(0.5, 1.5), limit=2, gap=0.2, when='and back again', made='A sliding glass door, quicker, and a soft meeting of rubber')
def freezer_shut(i):
    x = slide(3.7 + 0.25 * i, 5.2, 1.8)
    return mix((x, 0, -1), (level(door(SHUT, 1), 0), len(x) / SR - 0.12, -4))


def compressor(secs, start=2.0):
    """An old kitchen fridge: the hum under it, and the air through its grille."""
    hum = hp(clip(433998, start, start + secs), 42)
    air = bp(clip(413566, 0.5, 0.5 + min(secs, 15.0)), 180, 3500, 1)
    air = np.concatenate([air] * int(np.ceil(len(hum) / len(air))))[:len(hum)]
    # The recordings were made with small microphones: the motor's own turning is put back under
    # them. It turns a little slower than the mains, and a whole number of times in twelve seconds.
    s = t(secs)[:len(hum)]
    turning = np.sin(TAU * 49.25 * s) * (1 + 0.08 * np.sin(TAU * 0.75 * s))
    return level(mix((level(lp(hum, 2600, 1), 0), 0, 0), (level(turning, 0), 0, -3), (level(air, 0), 0, -9)), -3)


@sound('fridge_run', bus='ambience', loud=-38.5, loop=True, vary=(0, 0), limit=4, when='while a fridge is cooling', made='Two old fridges recorded: one for the hum, one for the air')
def fridge_run(i):
    return even(loop(compressor(14.4), 12, 2), 1.0, 0.7)


@sound('fridge_start', bus='ambience', loud=-38, takes=2, vary=(0.4, 1), limit=2, gap=0.5, when='the compressor cuts in', made='A relay, then the same motor brought up to speed, shuddering')
def fridge_start(i):
    x = compressor(5.0, 4.0 + 3 * i)
    r = np.concatenate([np.linspace(0.3, 0.92, 12), np.linspace(0.92, 1.0, 10), np.ones(30)])
    y = speed(x, r)[:n(3.0)]
    s = t(3.0)
    shake = 1 + 0.7 * np.exp(-s / 0.35) * np.sin(TAU * np.cumsum(9 + 6 * np.minimum(1, s)) / SR)
    y = level(y, 0) * env([(0, 0), (0.03, 0.9), (0.4, 1.1), (1.2, 0.8), (2.0, 0.75), (3.0, 0)], 3.0) * shake
    relay = modes(0.06, [(640, 0.03, 0), (1500, 0.02, -3), (3400, 0.01, -8)], tap(0.6, i))
    return mix((level(relay, 0), 0, -9), (y, 0.012, 0), (chatter(JARS, 20 + i, 7, 0.55, 1400), 0.05, -24))


@sound('fridge_stop', bus='ambience', loud=-37, takes=2, vary=(0.4, 1), limit=2, gap=0.5, when='the compressor cuts out, and the shop is quieter than you thought', made='The same motor running down, knocking on its springs')
def fridge_stop(i):
    x = compressor(1.0, 6.0 + 3 * i)
    y = level(speed(x, np.concatenate([np.ones(7), np.linspace(1, 0.2, 16)])), 0)
    y *= np.interp(np.linspace(0, 1, len(y)), [0, 0.05, 0.3, 0.65, 1], [0, 0.75, 0.8, 0.55, 0])
    knocks = [(level(modes(0.4, [(47, 0.3, 0), (74, 0.2, -2), (128, 0.12, -7), (390, 0.05, -16)], tap(7, k + i, 0.4)), 0), 0.55 + 0.135 * k + 0.012 * k * k, -4 - 3.2 * k) for k in range(5)]
    relay = modes(0.06, [(580, 0.03, 0), (1350, 0.02, -3), (3100, 0.01, -8)], tap(0.6, i + 9))
    return mix((level(relay, 0), 0.05, -14), (y, 0, 0), *knocks, (chatter(JARS, 30 + i, 9, 0.7, 1400), 0.5, -21))


@sound('freezer_run', bus='ambience', loud=-41, loop=True, vary=(0, 0), limit=2, when='while a chest freezer is on', made='An old freezer, recorded from inside it')
def freezer_run(i):
    return even(loop(low_shelf(hp(clip(200978, 1.0, 16.5), 45), 120, -3), 12, 2.5), 1.0, 0.7)


# ------------------------------------------------------------------ shelves and stock


@sound('shelf_wire', loud=-34, takes=4, vary=(1, 2), gap=0.05, when='a wire rack is touched', made='A wire basket, knocked')
def shelf_wire(i):
    return mix((bit(WIRE, 0.22, i, 500), 0, 0), (bit(WIRE, 0.16, i + 6, 900), 0.07, -6))


@sound('restock', loud=-26, takes=5, vary=(0.6, 1.5), gap=0.08, weight=2, when='a shelf is filled from the crate', made='Tins, boxes and jars set down on wire, one after another')
def restock(i):
    g = rng(80 + i)
    out, a = [], 0.0
    for j in range(4 + i % 2):
        what = [SET, WOOD, GLASS, SET, WOOD][(i + j) % 5]
        out.append((knock(what, i * 3 + j, g.uniform(0.95, 1.3), 5200), a, g.uniform(-4, 0)))
        out.append((bit(CANS if (i + j) % 2 else JARS, 0.09, i * 4 + j, 900), a + 0.004, g.uniform(-19, -13)))
        out.append((bit(WIRE, 0.12, i * 5 + j, 700), a + 0.006, g.uniform(-15, -10)))
        a += g.uniform(0.065, 0.11)
    return mix(*out)


@sound('crate_lift', loud=-24, takes=3, vary=(0.6, 1.5), gap=0.1, weight=2, when='the clerk picks up the crate', made='Fingers under a box, its weight coming off the floor, and what is in it')
def crate_lift(i):
    scrape = bit([(188204, 0.5, 26.0)], 0.2, i + 3, 180)
    return mix((knock(WOOD, i + 5, 0.62, 3200), 0, -4), (lp(scrape, 3200, 1), 0.05, -9), (chatter(CANS + JARS, 40 + i, 9, 0.34), 0.06, -8), (knock(HEAVY, i + 1, 1.25, 1200), 0.02, -5))


@sound('crate_set', loud=-20, takes=3, vary=(0.5, 1.5), gap=0.1, weight=2, when='the crate is put down', made='Heavy boxes landing, and everything inside landing after them')
def crate_set(i):
    return mix((knock(HEAVY, i, 1.0, 3800, 45), 0, 0), (knock(WOOD, i + 5, 0.7, 4000), 0.004, -6), (chatter(CANS + JARS, 50 + i, 12, 0.3), 0.012, -10))


@sound('box_open', loud=-30, takes=3, vary=(0.6, 1.5), limit=1, gap=0.2, when='behind the curtain: a new box is opened', made='Parcel tape coming off in one pull, then the flaps')
def box_open(i):
    a, b = [(7.12, 7.46), (0.94, 1.24), (7.34, 7.7)][i]
    tape = hp(clip(405586, a, b, 0.01, 0.05), 300)
    return mix((level(tape, 0), 0, -4), (bit(CARD, 0.24, i * 2, 160), 0.27, -1), (bit(CARD, 0.22, i * 2 + 3, 160), 0.45, -3))


def hollow(i, r=1.0, d=0.16):
    """The side of a plastic crate."""
    g = rng(300 + i)
    return level(modes(d, [(f * r * g.uniform(0.96, 1.04), s, l) for f, s, l in [(232, 0.05, 0), (498, 0.05, -1), (955, 0.034, -4), (1730, 0.022, -8), (3150, 0.012, -13)]], tap(1.6, i, 0.7), i), 0)


@sound('crate_fold', loud=-29, takes=3, vary=(0.8, 1.5), limit=2, gap=0.1, when='the crate is empty and folds up', made='Four thin plastic sides going down one on the other')
def crate_fold(i):
    g = rng(310 + i)
    at = np.cumsum([0.0, g.uniform(0.09, 0.12), g.uniform(0.07, 0.09), g.uniform(0.09, 0.12)])
    return mix(*[(hollow(i * 4 + k, [1.12, 1.2, 1.0, 0.82][k]), a, [-5, -6, -4, 0][k]) for k, a in enumerate(at)], (bit(SCRAPE, 0.14, i + 2, 300), 0.03, -14))


@sound('curtain', loud=-33, takes=5, vary=(0.8, 1.5), limit=2, gap=0.25, when='somebody goes through the curtain of the stockroom', made='Seven heavy plastic strips, parted, and each finding its neighbour again')
def curtain(i):
    g = rng(320 + i)
    out = []
    drag = shaped(0.5, [(100, -18), (400, -3), (1100, 0), (3000, -7), (8000, -20)], 330 + i) * env([(0, 0), (0.1, 1), (0.26, 0.5), (0.5, 0)], 0.5) * slow(0.5, 22, i, 0.3, 1)
    out.append((level(drag, 0), 0, -12))
    for k in range(7 + 5):
        back = k >= 7
        a = g.uniform(0.0, 0.24) if not back else 0.42 + (k - 7) * g.uniform(0.07, 0.13)
        slap = lp(white(0.05, 40 * i + k), g.uniform(1500, 3200)) * decay(0.05, g.uniform(0.005, 0.011))
        body = modes(0.1, [(g.uniform(120, 190), 0.035, 0), (g.uniform(300, 420), 0.025, -4)], tap(4, k, 0.7))
        out.append((mix((level(slap, 0), 0, -2), (level(body, 0), 0, -4)), a, g.uniform(-6, 0) - (4 + 2.5 * (k - 7) if back else 0)))
    return mix(*out)


CARD = [(334214, 0.1, 4.9), (364734, 0.05, 2.1)]


@sound('cardboard', loud=-32, takes=4, vary=(0.8, 2), when='cardboard is handled', made='Card, handled')
def cardboard(i):
    return bit(CARD, 0.34, i, 160)


# ------------------------------------------------------------------ machines


@sound('coffee_start', loud=-31, takes=1, vary=(0.4, 1), limit=2, when='the coffee machine is set going', made='A switch and a small pump taking hold')
def coffee_start(i):
    s = t(0.9)
    hum = sum(np.sin(TAU * 100 * k * s + k) * lin(-5 * k) for k in range(1, 9)) * env([(0, 0), (0.05, 1), (0.25, 0.7), (0.9, 0)], 0.9)
    pump = level(hp(clip(333450, 0.6, 1.5, 0.05, 0.3), 200), 0)
    click = level(clip(249931, 0.70, 0.80, 0.001, 0.03), 0)
    return mix((click, 0, -8), (level(hum, 0), 0.05, -9), (pump, 0.06, -4))


@sound('coffee_brew', bus='ambience', loud=-41, loop=True, vary=(0, 0), limit=2, when='while a cup is being made', made='Three coffee makers bubbling away, recorded')
def coffee_brew(i):
    x = hp(clip(244797, 4.6, 20.2), 160)
    x = even(x, 0.7, 0.7)
    e = follow(x, 0.02)
    x = x * np.minimum(1, (np.median(e) * 3.2) / np.maximum(e, 1e-9))
    return loop(high_shelf(x, 5000, -4), 12, 2)


@sound('coffee_pour', loud=-33, takes=2, vary=(0.5, 1), limit=1, when='the last of it running into the cup', made='Coffee poured into a cup, and the machine letting off a little steam')
def coffee_pour(i):
    pour = hp(clip(432775, [0.75, 3.0][i], [1.95, 4.5][i], 0.05, 0.25), 220)
    steam = hp(clip(153290, 1.6, 2.3, 0.05, 0.5), 1800)
    return mix((level(pour, 0), 0, 0), (level(steam, 0), len(pour) / SR - 0.35, -15))


@sound('grill_sizzle', bus='ambience', loud=-45, loop=True, vary=(0, 0), limit=2, when='while there are hot dogs on the grill', made='Food frying, recorded')
def grill_sizzle(i):
    x = even(hp(clip(417995, 2.5, 7.0), 400), 0.4, 0.9)
    x = high_shelf(lp(x, 9000, 1), 5000, -5)
    e = follow(x, 0.01)
    x = x * np.minimum(1, (np.median(e) * 2.6) / np.maximum(e, 1e-9))
    return patch(slices(x, 1.6, 0.47), 12, 0.5, 4)


@sound('tank_bubbles', bus='ambience', loud=-46, loop=True, vary=(0, 0), limit=1, when='next to the fish tank', made='Bubbles in water, and its little pump')
def tank_bubbles(i):
    x = hp(clip(420869, 2.0, 11.2), 260)
    x = even(x, 0.5, 0.8)
    b = lp(patch(slices(x, 2.6, 0.9), 14, 0.8, 5), 5200, 1)
    s = t(14)
    hum = sum(np.sin(TAU * 50 * k * s + k) * lin(-4 * k) for k in (2, 4, 6, 8))
    return mix((level(b, 0), 0, 0), (level(hum, 0), 0, -23))


@sound('cat_purr', bus='ambience', loud=-47, loop=True, vary=(0, 0), limit=1, when='near the shop cat', made='A cat, recorded')
def cat_purr(i):
    return loop(lp(hp(clip(401825, 0.3, 14.9), 38), 3500, 1), 12.4, 0.9, 0.4)


@sound('drying_fan', bus='ambience', loud=-43, loop=True, vary=(0, 0), limit=2, when='near the drying fan', made='A desk fan, recorded')
def drying_fan(i):
    x = clip(330265, 3.0, 20.0)
    return loop(peak(lp(hp(x, 90), 4200, 1), 420, 1.2, 4), 12, 2)


PRESS = [0.95, 1.515, 2.185, 2.805, 3.295, 6.165, 7.505, 10.865]


@sound('gumball', loud=-32, takes=3, vary=(0.6, 1.5), limit=2, when='somebody turns the handle of the gumball machine', made='A ratchet, then a ball finding its way down and hitting the flap')
def gumball(i):
    g = rng(60 + i)
    teeth = [(level(hp(clip(181257, p - 0.004, p + 0.05, 0.001, 0.03), 500), 0), 0.055 * k + g.uniform(0, 0.01), -9 + g.uniform(-4, 1)) for k, p in enumerate(g.permutation(PRESS)[:7])]
    a, ball = 0.5, []
    step = 0.1
    while step > 0.035:
        ball.append((knock(WOOD, int(g.integers(0, 99)), g.uniform(2.1, 2.5), 7000, 300), a, -15 + 9 * (0.1 - step) / 0.065 + g.uniform(-3, 0)))
        a += step * g.uniform(0.85, 1.15)
        step *= 0.88
    return mix(*teeth, *ball, (knock(SET, i, 1.5, 6000), a + 0.02, -5))


@sound('claw', loud=-34, takes=2, vary=(0.4, 1), limit=1, when='somebody has a go on the claw machine', made='A small motor up and down, and the claw letting go')
def claw(i):
    s = t(1.9)
    f = np.interp(s, [0, 0.15, 0.8, 0.86, 1.0, 1.8, 1.9], [120, 208, 212, 90, 236, 240, 100])
    ph = np.cumsum(f) / SR
    buzz = sum(np.sin(TAU * k * ph + k * k) * lin(-3.2 * k) for k in range(1, 16)) * env([(0, 0), (0.06, 1), (0.8, 1), (0.86, 0), (0.98, 0), (1.04, 0.9), (1.8, 0.9), (1.9, 0)], 1.9)
    whirr = lp(peak(level(buzz, 0) + 0.12 * coloured(1.9, -3, i) * (np.abs(buzz) > 1e-3), 1400, 1.5, 7), 3800, 1)
    return mix((level(whirr, 0), 0, 0), (knock(WOOD, i, 1.7, 7000), 0.87, -2), (bit(WIRE, 0.2, i + 2, 900), 0.88, -9), (knock(SET, i, 0.8, 1800), 1.86, 0))


@sound('photo_flash', loud=-30, takes=1, vary=(0.3, 1), limit=1, when='the photo booth takes a picture', made='A camera shutter, a flash going off, and its whine as it fills again')
def photo_flash(i):
    s = t(1.6)
    f = 2600 + 7000 * (1 - np.exp(-s / 0.7))
    whine = np.sin(TAU * np.cumsum(f) / SR) * env([(0, 0), (0.1, 1), (1.0, 0.6), (1.6, 0)], 1.6)
    pop = lp(white(0.05, 3), 2400) * decay(0.05, 0.008)
    return mix((level(clip(403069), 0), 0, 0), (level(pop, 0), 0.03, -4), (whine, 0.12, -26))


@sound('record_change', loud=-36, takes=2, vary=(0.4, 1), limit=1, when='the jukebox fetches the next record', made='A small motor, a record dropping, the needle finding the edge')
def record_change(i):
    g = rng(90 + i)
    s = t(0.7)
    arm = level(lp(sum(np.sin(TAU * 118 * k * s + k) * lin(-3 * k) for k in range(1, 12)) * env([(0, 0), (0.05, 1), (0.6, 1), (0.7, 0)], 0.7), 1500, 1), 0)
    dust = np.zeros(n(1.1))
    for _ in range(26):
        a = g.integers(0, len(dust) - 40)
        dust[a:a + 12] += g.normal(0, 1) * np.hanning(12) * g.uniform(0.1, 1) ** 2
    dust = bp(dust, 900, 7000, 1) + 0.03 * coloured(1.1, -3, i) * env([(0, 0), (0.05, 1), (1.1, 0)], 1.1)
    return mix((arm, 0, -14), (knock(SET, i, 0.75, 2600), 0.68, 0), (knock(CUP, 1, 0.6, 900), 1.0, -9), (level(dust, 0), 1.02, -14))


# ------------------------------------------------------------------ the day: moving the furniture


@sound('lift', loud=-28, takes=3, vary=(0.6, 1.5), limit=2, when='a fitting is picked up', made='Feet of a chair leaving the floor, and things on it shifting')
def lift(i):
    return mix((lp(bit([(188204, 0.5, 26.0)], 0.24, i, 140), 4200, 1), 0, -3), (knock(HEAVY, i + 2, 1.35, 1400), 0.03, -4), (bit(WIRE, 0.2, i + 3, 700), 0.1, -13))


@sound('place', loud=-18, takes=3, vary=(0.5, 1.5), limit=2, when='a fitting is put down', made='Something heavy meeting the floor, one side and then the other')
def place(i):
    return mix((knock(HEAVY, i, 0.92, 4200, 40), 0, 0), (knock(HEAVY, i + 3, 1.15, 3600, 60), 0.085 + 0.02 * i, -7), (bit(WIRE, 0.26, i, 600), 0.012, -13), (chatter(JARS, 60 + i, 5, 0.25, 1300), 0.03, -20))


SCRAPE = [(188204, 0.5, 26.0)]


@sound('nudge', loud=-34, takes=5, vary=(1, 2), limit=2, gap=0.05, when='a fitting is moved by one place', made='Furniture feet on a floor')
def nudge(i):
    return mix((bit(SCRAPE, 0.13, i + 4, 160), 0, 0), (knock(SET, i, 0.7, 900), 0.05, -8))


@sound('turn', loud=-31, takes=3, vary=(0.6, 1.5), limit=2, when='a fitting is turned round', made='Furniture feet on a floor, walked round')
def turn(i):
    return mix(*[(bit(SCRAPE, 0.12, i * 3 + j, 170), 0.085 * j, -2 * j) for j in range(3)], (knock(SET, i, 0.7, 1200), 0.27, -4))


@sound('paint', loud=-34, takes=3, vary=(0.6, 1.5), limit=2, when='a new colour goes on', made='A brush on canvas and bristles on a wall, there and back')
def paint(i):
    a = [(0.1, 0.45), (0.45, 0.8), (0.75, 1.1)][i]
    return mix((level(hp(clip(409608, *a, 0.03, 0.12), 200), 0), 0, -2), (bit([(209657, 0.2, 5.8)], 0.26, i * 2, 300), 0.02, -5), (bit([(209657, 0.2, 5.8)], 0.26, i * 2 + 1, 300, r=1.12), 0.2, -4))
