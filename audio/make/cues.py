"""How it is going. These are the browser version's own tunes and signals, played by its own code,
with real things happening underneath the ones that are about real things."""
import numpy as np
from parts import *
from shelf import clip, orig, sound


def room_of(name):
    return orig(f'ref/room/{name}')


def _same(name, was, loud, when, weight=3, made='The browser version\'s own, unchanged', **k):
    @sound(name, loud=loud, takes=1, vary=(0, 0.3), limit=2, gap=0.05, weight=weight, stereo=True, near=k.pop('near', False), when=when, made=made, **k)
    def one(i):
        return trim(room_of(was), -58, tail=0.2)


_same('start', 'start.1', -15, 'a shift begins', near=True)
_same('ready', 'ready.1', -23, 'the coffee or the hot dog is done')
_same('streak', 'streak.1', -18, 'every fifth perfect sale in a row')
_same('streak_lost', 'streak-lost.1', -28, 'a run of perfect sales ends', near=True)
_same('trust', 'trust.1', -19, 'a kind of customer trusts you a little more', near=True)
_same('keepsake', 'keepsake.1', -17, 'somebody leaves you something to remember them by', near=True)
_same('help', 'help.1', -20, 'somebody who missed the bus starts lending a hand')
_same('strand', 'strand.1', -25, 'the bus goes without them')
_same('dawn', 'dawn.1', -23, 'the sky starts to change', near=True)
_same('tick', 'tick.1', -36, 'each of the last five seconds before the bus leaves')
_same('no', 'no.1', -24, 'that cannot be done: empty shelf, full hands, no money', near=True)
_same('refuse', 'refuse.1', -26, 'somebody turns down what they were offered', weight=2)


@sound('perfect', loud=-21, takes=13, vary=(0, 0.3), limit=3, gap=0.05, weight=3, stereo=True, near=False, keep=True, when='a perfect sale; one rung higher for each in a row', made='The browser version\'s own, one file for each of its thirteen rungs')
def perfect(i):
    return trim(room_of(f'perfect-{i}'), -58, tail=0.2)


@sound('learned', loud=-22, takes=1, vary=(0, 0.3), limit=1, weight=3, stereo=True, near=True, when='you work out what a kind of customer needs, and write it down', made='A pencil on paper, then the browser version\'s two notes')
def learned(i):
    x = room_of('learned.1')
    pen = level(hp(clip(428338, 0.3, 0.75, 0.03, 0.08), 500), 0)
    y = x.copy()
    k = n(0.29)
    y[:k] *= 0.25
    return trim(mix((y, 0, 0), (speed(pen, 1.4), 0.01, -13), (speed(pen, 1.9), 0.17, -16)), -58, tail=0.2)


@sound('reveal', loud=-16, takes=1, vary=(0, 0), limit=1, weight=3, stereo=True, near=True, when='you see what somebody really is for the first time', made='The browser version\'s own: a held breath, and the floor answering')
def reveal(i):
    return trim(room_of('reveal.1'), -58, tail=0.3)


@sound('harm', loud=-21, takes=2, vary=(0.2, 1), limit=1, weight=3, when='somebody has been given the one thing they must not have', made='A tray dropped into sawdust: a dull weight and glass that does not break, over the browser version\'s own chord, quieter')
def harm(i):
    return mix((knock(HEAVY, i, 0.72, 1500, 35), 0, 0), (chatter(JARS, 70 + i, 5, 0.3, 900), 0.02, -15), (level(mono(orig(f'ref/dry/harm.{i + 1}')), 0), 0, -9))


# ------------------------------------------------------------------ when it goes wrong


def flock(secs, seed, count, lo=140, hi=3800):
    """A lot of wings, not together."""
    g = rng(seed)
    src = [(129355, 0.2, 1.8), (153277, 0.15, 1.1), (414671, 0.0, 1.3), (138029, 1.0, 6.0)]
    out = []
    for k in range(count):
        c, a, b = src[int(g.integers(0, len(src)))]
        d = min(b - a, g.uniform(0.5, 1.1))
        s0 = g.uniform(a, b - d)
        x = level(hp(clip(c, s0, s0 + d, 0.05, 0.15), lo), 0)
        out.append((lp(speed(x, g.uniform(0.9, 1.6)), hi, 1), g.uniform(0, max(0.05, secs - d)), g.uniform(-9, 0) - 5 * (k / count)))
    return mix(*out)


@sound('incident_person', loud=-31, takes=2, vary=(0.4, 1), limit=1, weight=3, when='an ordinary person is upset: they tut', made='The browser version\'s own, and a coat')
def incident_person(i):
    return mix((level(mono(orig(f'ref/dry/incident-person.{i + 1}')), 0), 0, 0), (bit(CLOTH, 0.5, i, 200), 0.1, -9))


@sound('incident_moth', loud=-22, takes=2, vary=(0.4, 1), limit=1, weight=3, when='a moth goes for the light', made='Wings recorded, many at once, and glass; the browser version\'s flutter among them')
def incident_moth(i):
    w = flock(1.7, 10 + i, 9)
    s = np.arange(len(w)) / SR
    w = w * (0.45 + 0.55 * (0.5 + 0.5 * np.sin(TAU * 24 * s)))
    return mix((level(w, 0), 0, 0), (level(mono(orig(f'ref/dry/incident-moth.{i + 1}')), 0), 0, -8), (chatter([(416285, 1.2, 3.0), (416288, 0.1, 1.2)], i, 5, 1.0, 1500), 0.2, -12))


@sound('incident_reservoir', loud=-20, takes=2, vary=(0.4, 1), limit=1, weight=3, when='a reservoir lets go of it all', made='A bucket emptied on a hard floor, and what bubbles up after; the browser version\'s drops among them')
def incident_reservoir(i):
    pour = hp(clip(417752, 0.24, 3.4, 0.01, 1.2), 70)
    late = speed(clip(411761, 9.0 + i * 1.3, 11.0 + i * 1.3, 0.1, 0.5), 0.9)
    return mix((level(speed(pour, 1.1 - 0.12 * i), 0), 0, 0), (level(late, 0), 0.9, -12), (level(mono(orig(f'ref/dry/incident-reservoir.{i + 1}')), 0), 0, -9), (knock(HEAVY, i, 0.7, 900, 35), 0, -4))


@sound('incident_beetroot', loud=-22, takes=2, vary=(0.4, 1), limit=1, weight=3, when='a beetroot wails', made='The browser version\'s own')
def incident_beetroot(i):
    return trim(mono(orig(f'ref/dry/incident-beetroot.{i + 1}')), -55)


@sound('incident_pigeons', loud=-22, takes=2, vary=(0.4, 1), limit=1, weight=3, when='the coat turns out to be mostly pigeons', made='Pigeons taking off, recorded in a square and in a bar; the browser version\'s among them')
def incident_pigeons(i):
    coo = lp(hp(clip(271038, 5.2, 6.4, 0.05, 0.3), 200), 1100, 1)
    return mix((level(flock(1.6, 30 + i, 14, 160, 5200), 0), 0, 0), (level(mono(orig(f'ref/dry/incident-pigeons.{i + 1}')), 0), 0, -8), (level(coo, 0), 1.0, -16))


@sound('incident_frost', loud=-24, takes=2, vary=(0.4, 1), limit=1, weight=3, when='the floor freezes', made='Ice cracking, spreading outwards; the browser version\'s glints over it')
def incident_frost(i):
    g = rng(50 + i)
    cr, a = [], 0.0
    for k in range(17):
        cr.append((speed(bit([(405632, 0.0, 1.9), (405633, 0.0, None), (405634, 0.0, None)], 0.15, i * 7 + k, 500), g.uniform(0.7, 1.35)), a, -0.7 * k + g.uniform(-5, 0)))
        a += 0.03 + 0.007 * k
    return mix(*cr, (level(mono(orig(f'ref/dry/incident-frost.{i + 1}')), 0), 0, -7))


@sound('incident_statue', loud=-22, takes=2, vary=(0.4, 1), limit=1, weight=3, when='a statue sits down on something', made='Marble dragged over marble, slowed, and a great weight arriving; the browser version\'s under it')
def incident_statue(i):
    drag = np.concatenate([clip(390858, 0.3, 1.7, 0.02, 0.05), clip(390858, 0.35, 1.72, 0.05, 0.1)])
    drag = speed(hp(drag, 90), 0.62)[:n(1.25)] * env([(0, 0), (0.1, 0.6), (0.9, 1), (1.1, 0.3), (1.25, 0)], 1.25)
    return mix((level(drag, 0), 0, -4), (knock(HEAVY, i, 0.6, 1600, 30), 1.0, 0), (knock(HEAVY, i + 2, 0.8, 2500, 40), 1.09, -7), (chatter(JARS, 80 + i, 8, 0.5, 900), 1.05, -15), (level(mono(orig(f'ref/dry/incident-statue.{i + 1}')), 0), 0, -9))


@sound('incident_fossil', loud=-22, takes=2, vary=(0.4, 1), limit=1, weight=3, when='a fossil remembers how to stamp', made='The browser version\'s own roar, with real weight and loose bone under the two steps')
def incident_fossil(i):
    x = level(mono(orig(f'ref/dry/incident-fossil.{i + 1}')), 0)
    steps = [(knock(HEAVY, i + k, 0.62, 1300, 30), a, -1 - k) for k, a in enumerate((0.9, 1.25))]
    bones = [(speed(bit([(249811, 0.7, 4.1)], 0.1, i * 5 + k, 300), 0.5), a, -13 - k) for k, a in enumerate((0.95, 1.05, 1.3, 1.42))]
    return mix((x, 0, -2), *steps, *bones, (chatter(JARS, 90 + i, 7, 0.4, 900), 0.95, -16))


@sound('incident_signal', loud=-24, takes=2, vary=(0.2, 1), limit=1, weight=3, when='a signal gets into everything electrical', made='The browser version\'s own, and every strip light in the shop answering')
def incident_signal(i):
    s = t(1.6)
    hum = sum(np.sin(TAU * 100 * k * s + k * k) * lin(-3 * k) for k in range(1, 24)) * (slow(1.6, 14, 5 + i) > 0.55)
    hum = lp(hum, 4000, 2)
    return mix((level(mono(orig(f'ref/dry/incident-signal.{i + 1}')), 0), 0, 0), (level(hum, 0) * env([(0, 0), (0.02, 1), (1.4, 0.7), (1.6, 0)], 1.6), 0, -14))
