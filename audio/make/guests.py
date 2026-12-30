"""The people. The first half is what anybody does. The second half is only ever played under
somebody whose reflection can already be made out, and comes from below the floor."""
import numpy as np
import soundfile as sf
from parts import *
from shelf import OUT, clip, orig, sound


@sound('cloth', loud=-43, takes=8, vary=(1, 2.5), limit=3, gap=0.05, weight=0, when='somebody moves in their coat', made='A winter coat, handled')
def cloth(i):
    return lp(bit(CLOTH, 0.42, i, 180, r=0.9), 5000, 1)


@sound('sniff', loud=-43, takes=2, vary=(1.5, 2), limit=1, gap=5, weight=0, when='somebody has come in out of the rain', made='A sniff, recorded')
def sniff(i):
    return lp(hp(clip(412854, *[(0.6, 1.08), (2.98, 3.38)][i], 0.05, 0.1), 300), 6500, 1)


@sound('throat', loud=-42, takes=2, vary=(2, 2), limit=1, gap=8, weight=0, when='somebody would like to be served', made='A throat being cleared, recorded')
def throat(i):
    x = lp(clip(432095, 0.02, 0.48, 0.01, 0.1), 4200, 1)
    return speed(x, [0.94, 1.12][i])


@sound('pocket', loud=-42, takes=4, vary=(1.5, 2), limit=2, gap=1, weight=0, when='somebody goes through their pockets', made='Keys and change inside cloth')
def pocket(i):
    x = bit([(405698, 0.0, 1.7), 336572, 336575, 336577], 0.4, i, 400)
    return mix((lp(x, 4200, 1), 0, -7), (bit(CLOTH, 0.45, i + 9, 200), 0.0, 0))


@sound('sip', loud=-42, takes=2, vary=(1.5, 2), limit=1, gap=3, weight=0, when='somebody starts on their coffee without waiting', made='A cup lifted and put down')
def sip(i):
    return mix((level(coloured(0.22, 2, i) * env([(0, 0), (0.15, 1), (0.2, 0.4), (0.22, 0)], 0.22), 0), 0, -14), (knock(CUP, i, 1.0, 3000), 0.55, 0))


# ------------------------------------------------------------------ under the floor


def under(x, f):
    """Through a sheet of floor."""
    return lp(lp(x, f, 2), f * 1.7, 1)


@sound('under_moth', bus='ambience', loud=-46, takes=4, vary=(1, 2), limit=1, gap=2, weight=0, when='a moth waits, and the floor is clean enough to show it', made='A pigeon\'s wings, much faster and much smaller')
def under_moth(i):
    a = [0.3, 0.75, 1.05, 0.5][i]
    x = speed(hp(clip(129355, a, min(1.8, a + 0.75), 0.05, 0.15), 180), 1.75)
    s = np.arange(len(x)) / SR
    return under(x * (0.35 + 0.65 * (0.5 + 0.5 * np.sin(TAU * 27 * s)) ** 2), 2200)


@sound('under_pigeons', bus='ambience', loud=-46, takes=4, vary=(1, 2), limit=1, gap=2, weight=0, when='pigeons wait, and the floor is clean enough to show them', made='Doves in a coop, from the other side of a coat')
def under_pigeons(i):
    a, d = [(1.1, 1.5), (5.2, 1.3), (8.6, 1.7), (12.0, 1.4)][i]
    return under(hp(clip(271038, a, a + d, 0.15, 0.4), 190), 620)


@sound('under_reservoir', bus='ambience', loud=-46, takes=5, vary=(1, 2), limit=1, gap=2, weight=0, when='a reservoir waits, and the floor is clean enough to show it', made='Water moving in a closed vessel, slowed')
def under_reservoir(i):
    a, b = [(1.38, 2.4), (2.5, 3.6), (5.6, 6.72), (3.5, 4.5), (7.45, 8.2)][i]
    return under(speed(hp(clip(411761, a, b, 0.05, 0.3), 120), 0.68), 760)


@sound('under_statue', bus='ambience', loud=-46, takes=4, vary=(1, 2), limit=1, gap=2, weight=0, when='a statue waits, and the floor is clean enough to show it', made='Marble moved a very little: grit, and a tick as it cools')
def under_statue(i):
    r = rng(i)
    ticks = [(level(modes(0.12, [(860 * r.uniform(0.95, 1.05), 0.03, 0), (1730 * r.uniform(0.95, 1.05), 0.02, -3), (3300, 0.012, -9), (240, 0.05, -4)], tap(0.7, k + i)), 0), a, -2 * k) for k, a in enumerate(np.cumsum(r.uniform(0.22, 0.55, 2 + i % 2)))]
    grit = speed(clip(390858, *[(1.2, 1.5), (0.35, 0.6), (0.75, 1.0), (1.25, 1.6)][i], 0.05, 0.1), 0.7)
    return under(mix((level(hp(grit, 300), 0), 0, -8), *ticks), 2600)


@sound('under_frost', bus='ambience', loud=-46, takes=4, vary=(1, 2), limit=1, gap=2, weight=0, when='a frost waits, and the floor is clean enough to show it', made='Ice, trodden on a long way off')
def under_frost(i):
    g = rng(70 + i)
    x = [(speed(bit([(405632, 0.0, 1.9), (405633, 0.0, None), (405634, 0.0, None)], 0.16, i * 4 + k, 700), 0.62), a, -3 * k) for k, a in enumerate(np.cumsum(g.uniform(0.1, 0.4, 3)))]
    s = t(1.6)
    glint = np.sin(TAU * [2217, 2960, 1976, 2637][i] * s) * np.exp(-s / 0.35) * np.minimum(1, s / 0.08)
    return under(mix(*x, (glint, 0.1, -24)), 3000)


@sound('under_beetroot', bus='ambience', loud=-46, takes=4, vary=(1, 2), limit=1, gap=2, weight=0, when='a beetroot waits, and the floor is clean enough to show it', made='Grit and dry leaves, turned over slowly')
def under_beetroot(i):
    x = speed(bit([(422743, 0.0, 0.9), (422747, 0.0, None)], 0.42, i, 200), 0.62)
    leaf = speed(bit([(429508, 1.3, 27.0)], 0.5, i * 2, 500), 0.7)
    return under(mix((x, 0, 0), (leaf, 0.1, -7)), 1500)


@sound('under_fossil', bus='ambience', loud=-46, takes=4, vary=(1, 2), limit=1, gap=2, weight=0, when='a fossil waits, and the floor is clean enough to show it', made='Small bones slowed until they are big ones')
def under_fossil(i):
    g = rng(80 + i)
    x = [(speed(bit([(249811, 0.7, 4.1)], 0.12, i * 3 + k, 300), 0.36), a, -3 * k) for k, a in enumerate(np.cumsum(g.uniform(0.15, 0.5, 2 + i % 2)))]
    return under(mix(*x, (knock(HEAVY, i, 0.55, 400), 0.3, -10)), 900)


PROGRAMME = [('allotments', 'lead', 12.0), ('coldStores', 'lead', 22.0), ('bayFour', 'comp', 9.0), ('reservoir', 'lead', 31.0)]


@sound('under_signal', bus='ambience', loud=-46, takes=4, vary=(0.3, 2), limit=1, gap=3, weight=0, when='a signal waits, and the floor is clean enough to show it', made='Tape hiss, and a few seconds of one of the shop\'s own tunes coming in from somewhere else')
def under_signal(i):
    song, part, a = PROGRAMME[i]
    f = f'{OUT}/music/{song}/{part}.ogg'
    d = 2.6
    x, _ = sf.read(f, start=n(a), frames=n(d))
    x = level(small_speaker(mono(x), 480, 2100, 1.5), 0)
    s = t(d)
    x = speed(x, 1 + 0.006 * np.sin(np.linspace(0, 9, 40)))
    x = fit(x, n(d))
    hold = np.interp(np.linspace(0, 1, len(s)), [0, 0.18, 0.3, 0.55, 0.62, 0.7, 1], [0, 0.1, 0.8, 1, 0.15, 0.7, 0])
    voice = fit(small_speaker(speed(trim(mono(orig(f'ref/call/{(i * 2 + 1) % 8}.11')), -40), 1.05), 480, 2100, 1.5), n(d))
    hiss = coloured(d, 1.0, i, lo=300) * env([(0, 0), (0.25, 1), (2.2, 0.8), (d, 0)], d)
    sweep = np.sin(TAU * np.cumsum(np.interp(s, [0, 0.5, d], [2900, 900, 720])) / SR) * env([(0, 0), (0.1, 1), (0.5, 0.1), (0.7, 0), (d, 0)], d)
    return lp(mix((level(hiss, 0), 0, -7), (x * hold, 0, 0), (level(voice, 0) * hold[::-1], 0, -9), (sweep, 0, -20)), 3400, 1)
