"""The floor: mops, water, feet."""
import numpy as np
from parts import *
from shelf import clip, orig, sound

# ------------------------------------------------------------------ mopping

WET = [(79390, 0.0, 2.4), (50755, 2.0, 11.0), (388014, 1.0, 12.0)]


def smear(secs, seed, wet_):
    """A mop head dragged about: many small wipes laid over each other."""
    def wipe(i, r):
        d = r.uniform(0.14, 0.34)
        if wet_:
            x = bit(WET, 0.36, int(r.integers(0, 60)), 220, 16)[:n(d)]
        else:
            x = bit(CLOTH, 0.36, int(r.integers(0, 60)), 300, 14)[:n(d)]
        w = np.sin(np.linspace(0, np.pi, len(x))) ** 1.3
        return speed(x * w, r.uniform(0.75, 1.2)) * lin(r.uniform(-9, 0))
    x = grains(secs, wipe, 13, seed, loop=True)
    y = grains(secs, lambda i, r: (lambda k: k * np.sin(np.linspace(0, np.pi, len(k))) ** 2)(coloured(r.uniform(0.2, 0.5), -4 if wet_ else -2, int(r.integers(0, 1 << 30)), lo=120)), 7, seed + 1, loop=True)
    return level(x, 0) + level(y, -9)


@sound('mop_wet', loud=-33, loop=True, vary=(0, 0), limit=1, when='the mop is moving over a wet floor', made='Hundreds of small wipes: a sponge squeezed, water in a sink and a bucket')
def mop_wet(i):
    return around(smear(8, 1, True), lambda x: lp(peak(x, 900, 0.8, 3), 6500, 1))


@sound('mop_dry', loud=-35, loop=True, vary=(0, 0), limit=1, when='the mop is moving over a dry floor', made='Hundreds of small wipes: heavy cloth rubbed on itself')
def mop_dry(i):
    return around(smear(8, 7, False), lambda x: lp(peak(x, 700, 0.8, 3), 5200, 1))


@sound('mop_down', loud=-32, takes=3, vary=(0.6, 1.5), limit=1, gap=0.3, when='the mop lands on the floor', made='A wet slap and the knock of the handle')
def mop_down(i):
    slap = hp(clip(269009, 0.19, 0.42, 0.002, 0.1), 260)
    return mix((level(speed(slap, 0.8 + 0.08 * i), 0), 0, 0), (knock(WOOD, i + 5, 0.8, 1600), 0.004, -8), (bit(WET, 0.28, i * 3, 300), 0.03, -9))


@sound('mop_squeak', loud=-41, takes=5, vary=(1.5, 2), limit=1, gap=0.4, when='now and then while mopping', made='Wet rubber catching on a smooth surface')
def mop_squeak(i):
    k, a, b, r = [(128316, 0.98, 1.34, 2.0), (128326, 0.98, 1.5, 2.1), (128331, 1.25, 1.7, 1.9), (128326, 1.12, 1.52, 1.75), (128316, 1.06, 1.36, 2.3)][i]
    x = speed(clip(k, a, b, 0.04, 0.05), r * np.linspace(0.9, 1.12, 8))
    return bp(x, 500, 5200, 1)


@sound('mop_wring', loud=-34, takes=2, vary=(0.4, 1), limit=1, when='the mop is wrung out', made='A sponge squeezed out over a sink')
def mop_wring(i):
    x = hp(clip(79390, 0.0, 2.5, 0.05, 0.4), 240)
    drops = [(bit([(388507, 0.5, 12.0)], 0.16, i * 6 + k, 500), 1.3 + 0.17 * k * (1 + 0.12 * k), -9 - 2 * k) for k in range(5)]
    return mix((level(speed(x, 0.92 + 0.14 * i), 0), 0, 0), (level(x, 0), 0.4, -7), *drops)


@sound('bucket', loud=-31, takes=3, vary=(0.5, 1.5), limit=1, when='the bucket is put down or knocked', made='Water sloshing in a bucket, and its foot on the floor')
def bucket(i):
    return mix((knock(HEAVY, i + 3, 1.7, 2600, 90), 0, -3), (knock(WOOD, i + 3, 0.75, 3500), 0.005, -6), (bit([(388014, 1.0, 16.0)], 0.75, i, 200), 0.05, 0))


@sound('splash', loud=-31, takes=4, vary=(1, 2), limit=2, when='water hits the floor', made='Small splashes recorded')
def splash(i):
    x = [clip(391948, 0.03, 0.4), clip(269009, 0.17, 0.6), clip(391948, 0.4, 0.62), bit([(388014, 1.0, 16.0)], 0.4, 7, 400)][i]
    return hp(x, 300)


@sound('buffer_run', loud=-34, loop=True, vary=(0, 0), limit=1, when='while the floor buffer is on', made='A small motor recorded, over its brush')
def buffer_run(i):
    m = clip(433874, 17.0, 28.0)
    m = mix((level(hp(m, 60), 0), 0, 0), (level(ring(m, 760, 6), 0), 0, -12))
    x = loop(even(m, 0.6, 0.8), 8, 1.6)
    b = grains(8, lambda k, r: (lambda q: q * np.sin(np.linspace(0, np.pi, len(q))) ** 2)(bp(white(0.12, int(r.integers(0, 1 << 30))), 700, 5200, 1)), 17, 3, loop=True)
    return mix((level(x, 0), 0, 0), (level(b, 0), 0, -13))


@sound('buffer_start', loud=-34, takes=1, vary=(0.3, 1), limit=1, when='the floor buffer is switched on', made='The same motor coming up to speed')
def buffer_start(i):
    y = speed(clip(433874, 18.0, 20.0), np.concatenate([np.linspace(0.2, 1, 14), np.ones(16)]))[:n(1.6)]
    return mix((level(clip(249931, 1.06, 1.15, 0.001, 0.03), 0), 0, -8), (level(y, 0) * env([(0, 0), (0.05, 0.5), (0.6, 1), (1.0, 0.9), (1.6, 0)], len(y) / SR)[:len(y)], 0.02, 0))


@sound('buffer_stop', loud=-34, takes=1, vary=(0.3, 1), limit=1, when='the floor buffer is switched off', made='The same motor running down')
def buffer_stop(i):
    y = speed(clip(433874, 20.0, 21.4), np.concatenate([np.ones(3), np.geomspace(1, 0.12, 22)]))
    y = level(y, 0) * np.interp(np.linspace(0, 1, len(y)), [0, 0.03, 0.4, 1], [0, 1, 0.5, 0])
    return mix((level(clip(249931, 0.70, 0.80, 0.001, 0.03), 0), 0, -9), (y[:n(2.4)], 0.01, 0))


# ------------------------------------------------------------------ feet

LINO = [(272548, 0.3, 18.0), (272549, 0.5, 20.0)]
TILE = [(50725, 2.4, 19.0)]
STREET = [(273110, 0.5, 20.0), (273109, 0.6, 20.0)]


def shoe(ks, i, dur=0.2, lo=90, hi=5200, r=1.0):
    return lp(bit(ks, dur, i, lo, 14, r), hi, 1)


@sound('step_lino', loud=-38, takes=12, vary=(1, 2.5), limit=4, gap=0.03, weight=0, when='a shoe on old lino', made='Light shoes on linoleum, single steps')
def step_lino(i):
    return shoe(LINO, i, 0.17, 100, 3800)


@sound('step_tile', loud=-38, takes=12, vary=(1, 2.5), limit=4, gap=0.03, weight=0, when='a shoe on tile, terrazzo or marble', made='Shoes on hard tiles, single steps, and the same steps brighter')
def step_tile(i):
    return high_shelf(shoe(TILE if i % 2 else LINO, i, 0.19, 120, 7500, 1.08), 2200, 5)


@sound('step_street', loud=-40, takes=10, vary=(1, 2.5), limit=4, gap=0.03, weight=0, when='a shoe on the pavement outside', made='Shoes on paving, with rain under them')
def step_street(i):
    return mix((shoe(STREET, i, 0.17, 90, 5000), 0, 0), (bit([(404472, 0.2, 7.0)], 0.2, i, 700), 0.01, -8))


@sound('step_wet', loud=-41, takes=8, vary=(1.5, 2.5), limit=3, gap=0.03, weight=0, when='under a step, when that bit of floor is wet', made='Steps on a wet road, and water let go of by a sole')
def step_wet(i):
    x = hp(bit([(404472, 0.2, 7.0)], 0.2, i, 900), 900)
    return mix((x, 0, 0), (bit([(391948, 0.02, 0.62), (50755, 12.0, 20.0)], 0.1, i, 900), 0.09, -7))


@sound('step_ice', loud=-37, takes=5, vary=(1, 2), limit=2, gap=0.05, weight=0, when='under a step, when that bit of floor is frozen', made='Ice, trodden on')
def step_ice(i):
    return bit([(405632, 0.0, 1.9), (405633, 0.0, None), (405634, 0.0, None)], 0.22, i, 500)


KINDS = {'person': -37.1, 'moth': -40.3, 'reservoir': -39.1, 'beetroot': -35.2, 'pigeons': -37.0, 'frost': -38.1, 'statue': -26.8, 'fossil': -22.8, 'signal': -44.6}


def _tread(sp, loud):
    @sound(f'tread_{sp}', loud=loud, takes=8, vary=(0.4, 1), limit=3, gap=0.02, weight=0, when=f'a step by {"an ordinary person" if sp == "person" else "one of the " + sp + " kind"}', made='The browser version\'s own step, eight of them')
    def one(i):
        return trim(orig(f'ref/tread/{sp}.{i + 1}'), -60)


for _sp, _l in KINDS.items():
    _tread(_sp, _l)


@sound('slip', loud=-28, takes=3, vary=(0.6, 1), limit=1, gap=0.3, weight=2, when='somebody loses their footing', made='A rubber sole letting go, a coat, and very quietly the browser version\'s whistle')
def slip(i):
    k, a, b, r = [(128316, 0.9, 1.4, 1.5), (128326, 0.95, 1.53, 1.6), (128331, 1.2, 1.75, 1.5)][i]
    sq = bp(speed(clip(k, a, b, 0.02, 0.06), r * np.linspace(0.85, 1.25, 10)), 260, 6000, 1)
    return mix((level(sq, 0), 0, 0), (bit(CLOTH, 0.34, i, 260), 0.06, -7), (level(orig('ref/dry/slip.1'), 0), 0.0, -17))


@sound('splat', loud=-39, takes=6, vary=(1.5, 2), limit=2, gap=0.05, weight=0, when='a wet foot comes down', made='Small splashes, darkened')
def splat(i):
    return lp(bit([(391948, 0.02, 0.62), (388014, 1.0, 16.0)], 0.13, i, 350), 4200, 1)


@sound('salt', loud=-28, takes=3, vary=(0.6, 1.5), limit=1, weight=2, when='salt goes down on the ice', made='Salt poured, and ice giving way under it')
def salt(i):
    pour = clip(344553, 1.0 + 1.5 * i, 1.75 + 1.5 * i, 0.04, 0.3)
    more = bit([(235561, 0.1, 10.2)], 0.4, i, 500)
    crack = [(bit([(405632, 0.0, 1.9), (405633, 0.0, None)], 0.18, i * 4 + j, 900), 0.45 + 0.16 * j, -14 - 2 * j) for j in range(4)]
    return mix((level(pour, 0), 0, 0), (more, 0.06, -3), *crack)


@sound('fall', loud=-24, takes=4, vary=(0.6, 1.5), limit=2, gap=0.08, weight=2, when='something is knocked off a shelf', made='Something light hitting the floor, turning over and lying still')
def fall(i):
    g = rng(400 + i)
    out, a, step, d = [], 0.0, g.uniform(0.17, 0.22), 0
    for j in range(5):
        out.append((knock(WOOD if (i + j) % 2 else SET, i * 3 + j, g.uniform(0.85, 1.15), 5200), a, d))
        a += step
        step *= g.uniform(0.55, 0.7)
        d -= g.uniform(4, 6)
    return mix(*out, (bit(CANS if i % 2 else JARS, 0.09, i, 900), 0.003, -13), (bit(CLOTH, 0.3, i, 300), 0.0, -18))
