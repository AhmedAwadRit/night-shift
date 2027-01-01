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


# ------------------------------------------------------------------ the one who knocks

# Taps talks in Morse, and a knock is over as soon as it has begun. So a dot is one knuckle on the
# counter, and a dash is the same knuckle set down and drawn over the wood for three times as long:
# to the ear as different as they are on paper. Both begin with the silence every syllable has in
# front of it (throats.gd), so that they can be started early and fall exactly on the beat.
LEAD = 0.12
BEAT = 0.11  # Morse.BEAT, seconds of a dot


def knuckle(i, r=1.0):
    """One knuckle on a counter that is hollow underneath. Gone before the beat is."""
    g = rng(200 + i)
    d = BEAT * 0.9
    top = modes(d, [(f * r * g.uniform(0.97, 1.03), s, l + g.uniform(-1, 1)) for f, s, l in [(128, 0.07, 0), (236, 0.06, -1), (417, 0.04, -5), (835, 0.024, -9), (1660, 0.014, -14)]], tap(1.8, i, 0.55), i)
    return fade(mix((level(top, 0), 0, 0), (fit(knock(WOOD, i, 0.82 * r, 5200, 120), n(d)), 0, -4)), 0.0005, 0.03)


@sound('knock', bus='voices', loud=-27, takes=6, vary=(0.3, 1), limit=4, gap=0, weight=3, when='Taps, a dot: one knuckle on the counter', made='A knock on wood, recorded, on a counter worked out from how it rings')
def knock_dot(i):
    return np.concatenate([silence(LEAD), knuckle(i)])


@sound('knock_long', bus='voices', loud=-27, takes=5, vary=(0.3, 1), limit=4, gap=0, weight=3, when='Taps, a dash: the knuckle set down and drawn over the wood, three times as long', made='The same knock, and wood drawn over wood')
def knock_dash(i):
    d = BEAT * 3
    g = rng(230 + i)
    s = t(d)
    # Skin on varnish holds and lets go some eighty times a second.
    f = np.interp(s, [0, d], [88 + 4 * i, 70 + 3 * i]) * (1 + 0.12 * (slow(d, 30, i) - 0.5))
    catch = 0.35 + 0.65 * (1 - (np.cumsum(f) / SR) % 1) ** 1.6
    skin = shaped(d, [(90, -26), (240, -7), (520, -1), (1100, 0), (2300, -6), (5200, -17), (12000, -32)], 240 + i) * catch
    wood = fit(speed(bit([(188204, 0.5, 26.0)], 0.42, i * 2 + 1, 160), 1.1), n(d))
    rub = mix((level(skin, 0), 0, 0), (level(wood, 0), 0, -4))[:n(d)]
    rub = even(rub, 0.05, 0.6) * env([(0, 0), (0.025, 0.6), (0.07, 1), (d - 0.05, 0.9), (d - 0.012, 0.75), (d, 0)], d)
    return np.concatenate([silence(LEAD), mix((knuckle(i + 9, 0.92), 0, -3), (level(rub, 0), 0, -3))[:n(d)]])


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


@sound('under_oldman', bus='ambience', loud=-46, takes=3, vary=(1, 2), limit=1, gap=2, weight=0, when='Cardigan waits, and the floor is clean enough to show what he was', made='A bus that will not turn over, a long way down')
def under_oldman(i):
    x = clip(54909, 1.0 + 2.2 * i, 4.4 + 2.2 * i)
    turns = 3 + i % 2
    y = speed(x, np.interp(np.linspace(0, 1, 60), [0, 1], [0.62, 0.5]))[:n(2.6)]
    s = t(2.6)[:len(y)]
    push = np.zeros(len(y))
    for k in range(turns):
        a = 0.12 + k * (0.52 + 0.05 * k)
        push = np.maximum(push, np.interp(s, [a, a + 0.07, a + 0.24, a + 0.46], [0, 1, 0.55, 0], 0, 0) * (1 - 0.16 * k))
    return under(y * push, 420)


@sound('under_headland', bus='ambience', loud=-46, takes=3, vary=(1, 2), limit=1, gap=2, weight=0, when='Taps waits, and the floor is clean enough to show where they stand', made='One wave on a great many stones')
def under_headland(i):
    d = 3.0
    wave = shaped(d, [(60, -16), (160, -3), (420, 0), (1000, -6), (2600, -18)], 300 + i) * env([(0, 0), (0.9 + 0.1 * i, 1), (1.3, 0.55), (2.2, 0.25), (d, 0)], d)
    stones = grains(d, lambda k, r: modes(0.05, [(r.uniform(420, 1300), 0.02, 0)], tap(1.5, k, 0.8)) * r.uniform(0.1, 1) ** 2, [0, 10, 90, 150, 70, 10], 310 + i)
    return under(mix((level(wave, 0), 0, 0), (level(stones, 0), 0, -12)), 1200)


@sound('under_biscuit', bus='ambience', loud=-46, takes=3, vary=(1, 2), limit=1, gap=2, weight=0, when='Anyone waits, and the floor is clean enough to show them', made='The corner of a sheet of paper in the wind')
def under_biscuit(i):
    x = speed(bit([(382654, 0.4, 16.8)], 1.1, i * 2, 260), 0.8)
    return under(x, 2400)


@sound('under_ditto', bus='ambience', loud=-46, takes=3, vary=(1, 2), limit=1, gap=2, weight=0, when='Ditto waits, and the floor is clean enough to show them', made='A coat, handled: first backwards, then the right way round')
def under_ditto(i):
    x = soft(bit(CLOTH, 0.46, i * 4 + 1, 180, r=0.85), 3.0)
    return under(mix((fade(x[::-1], 0.12, 0.01), 0, -2), (x, len(x) / SR - 0.01, 0)), 1500)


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
