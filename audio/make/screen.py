"""Menus and papers. They are the counter's own things: keys, till roll, cards, switches, a pencil."""
import numpy as np
from parts import *
from shelf import clip, orig, sound

PRESS = [0.95, 1.515, 2.185, 2.805, 3.295, 6.165, 7.505, 10.865]


def key(i, a=0.0, b=0.12):
    p = PRESS[i % len(PRESS)]
    return hp(clip(181257, p - 0.03 + a, p + b, 0.003, 0.04), 140)


def _ui(name, loud, takes, when, made, vary=(0.6, 1), gap=0.02, limit=2):
    return sound(name, bus='interface', loud=loud, takes=takes, vary=vary, limit=limit, gap=gap, weight=2, near=True, when=when, made=made)


@_ui('ui_move', -39, 6, 'the choice moves', 'The top of a calculator key, not pressed all the way')
def ui_move(i):
    return lp(speed(key(i, 0, 0.03), 1.35), 6000, 1)


@_ui('ui_press', -32, 6, 'something is chosen', 'A calculator key, all the way down')
def ui_press(i):
    return key(i)


@_ui('ui_back', -34, 4, 'one step back', 'The same keys, lower, coming up')
def ui_back(i):
    return speed(key(i + 3), 0.78)


@_ui('ui_tab', -33, 4, 'another page of the same thing', 'An index card flicked past')
def ui_tab(i):
    return mix((bit(PAGES, 0.12, i, 500), 0, 0), (key(i, 0, 0.03), 0.02, -9))


PAGES = [(382654, 0.4, 16.8), (332112, 0.2, 3.2)]


@_ui('ui_open', -31, 3, 'a panel or a paper comes up', 'A line of till roll, and the paper lifted')
def ui_open(i):
    a = [1.02, 1.49, 3.02][i]
    line = high_shelf(hp(clip(345054, a, a + 0.085, 0.003, 0.02), 200), 7000, -5)
    return mix((level(line, 0), 0, -4), (bit(PAGES, 0.26, i * 2, 350), 0.05, 0))


@_ui('ui_shut', -33, 3, 'it goes away again', 'Paper laid down')
def ui_shut(i):
    return mix((bit(PAGES, 0.2, i * 2 + 1, 350, r=0.88), 0, 0), (knock(SET, i, 1.2, 1500), 0.09, -7))


@_ui('ui_page', -31, 5, 'a page of the notebook turns', 'Pages turned')
def ui_page(i):
    return bit(PAGES, 0.42, i, 260, 14)


@_ui('ui_pencil', -36, 5, 'something is written in the notebook', 'A pencil on paper', gap=0.05)
def ui_pencil(i):
    x = hp(clip(428338, 0.25, 1.5), 450)
    a = [0.0, 0.18, 0.36, 0.55, 0.74][i]
    return speed(cut(x, a, a + 0.2, 0.015, 0.05), [1.3, 1.5, 1.2, 1.6, 1.4][i])


@_ui('ui_slider', -42, 5, 'a slider passes a notch', 'The click of a calculator key letting go', gap=0.035)
def ui_slider(i):
    p = PRESS[i % len(PRESS)]
    x = hp(clip(181257, p + 0.045, p + 0.1, 0.002, 0.02), 900)
    return speed(x, 1.2)


@_ui('ui_on', -34, 2, 'a setting is switched on', 'A light switch')
def ui_on(i):
    return hp(speed(clip(249931, [0.70, 0.705][i], 0.84, 0.001, 0.04), [1.1, 1.18][i]), 250)


@_ui('ui_off', -35, 2, 'a setting is switched off', 'The same switch, the other way')
def ui_off(i):
    return hp(speed(clip(249931, [1.055, 1.06][i], 1.17, 0.001, 0.04), [0.92, 0.97][i]), 220)


@_ui('ui_no', -26, 1, 'the machine says no', 'The browser version\'s two low notes, out of the back of a till')
def ui_no(i):
    x = trim(mono(orig('ref/dry/no.1')), -50)
    return mix((level(small_speaker(x, 120, 2600, 1.4), 0), 0, 0), (key(2, 0, 0.05), 0, -13))


@_ui('ui_stamp', -27, 3, 'something is settled', 'A rubber stamp: wood, rubber, paper')
def ui_stamp(i):
    thud = level(modes(0.2, [(118, 0.09, 0), (236, 0.06, -4), (520, 0.04, -10)], tap(4, i, 0.6)), 0)
    return mix((knock(WOOD, i + 5, 0.8, 2200), 0, -3), (thud, 0.002, -2), (bit(PAGES, 0.12, i, 400), 0.01, -13), (knock(SET, i, 1.3, 3500), 0.15, -14))


@_ui('ui_clock_in', -28, 1, 'the time card goes into the clock', 'Card into a slot, a small motor, and a hammer coming down')
def ui_clock_in(i):
    s = t(0.24)
    motor = lp(sum(np.sin(TAU * 96 * k * s + k) * lin(-3 * k) for k in range(1, 14)), 1800, 1) * env([(0, 0), (0.02, 1), (0.22, 1), (0.24, 0)], 0.24)
    return mix((bit([(334214, 0.1, 4.9)], 0.16, 2, 400), 0, -6), (level(motor, 0), 0.17, -13), (knock(HEAVY, 1, 1.6, 3500), 0.42, 0), (knock(WOOD, 0, 0.9, 5000), 0.42, -4), (level(modes(0.7, [(1980, 0.5, 0), (4010, 0.3, -8), (6700, 0.12, -14)], tap(0.4, 1)), 0), 0.423, -17))


# ------------------------------------------------------------------ the supplier's computer


@_ui('computer_on', -33, 2, 'the old computer is switched on', 'A rocker switch, the glass pulling itself together, a disk that looks for something, one beep', vary=(0.2, 1))
def computer_on(i):
    s = t(0.7)
    glass = sum(np.sin(TAU * (50 * k + 0.6 * np.sin(TAU * 5 * s)) * s + k) * lin(-2.4 * k) for k in range(1, 12)) * np.exp(-s / 0.14) * np.minimum(1, s / 0.006)
    switch_ = level(clip(249931, 0.70, 0.84, 0.001, 0.03), 0)
    beep = level(small_speaker(np.sign(np.sin(TAU * 980 * t(0.07))) * env([(0, 0), (0.003, 1), (0.064, 1), (0.07, 0)], 0.07), 500, 4200, 1.0), 0)
    return mix((speed(switch_, 0.8), 0, 0), (level(glass, 0), 0.03, -9), *seek(i, 0.42, 6), (beep, 0.86, -17))


def seek(i, a, many):
    """A disk drive stepping from place to place."""
    g = rng(600 + i)
    return [(level(modes(0.03, [(f * g.uniform(0.95, 1.05), d, l) for f, d, l in [(310, 0.012, 0), (720, 0.01, -2), (1650, 0.006, -8)]], tap(1.2, k, 0.8), k), 0), a + b, -17 + g.uniform(-2, 1)) for k, b in enumerate(np.cumsum(g.choice([0.021, 0.021, 0.03, 0.07], many)))]


def keycap(i, r=1.0, d=0.12):
    """A key of an old keyboard: down on rubber, and up again."""
    g = rng(620 + i)
    down = modes(d, [(f * r * g.uniform(0.95, 1.05), s, l + g.uniform(-1.5, 1.5)) for f, s, l in [(196, 0.03, 0), (455, 0.026, -1), (1080, 0.018, -3), (2450, 0.012, -6), (4900, 0.007, -11)]], tap(1.3, i, 0.8), i)
    up = modes(0.05, [(1420 * r, 0.01, 0), (3100 * r, 0.008, -2), (5600, 0.005, -7)], tap(0.6, i + 50, 0.9))
    return mix((level(down, 0), 0, 0), (level(up, 0), g.uniform(0.055, 0.08), -11))


@_ui('computer_key', -35, 8, 'a key of the old computer', 'Keys on rubber over a hollow case, worked out', vary=(0.8, 1.5))
def computer_key(i):
    return keycap(i)


@_ui('computer_page', -35, 4, 'another page on the old computer', 'A long key, and the disk fetching it')
def computer_page(i):
    return mix((keycap(i + 20, 0.82), 0, 0), *seek(i + 4, 0.09, 4 + i % 2))


@_ui('computer_send', -32, 2, 'the order goes off down the telephone', 'The big key, then two machines agreeing on a tone', vary=(0.1, 1), limit=1)
def computer_send(i):
    s = t(1.15)
    f = np.interp(s, [0, 0.16, 0.161, 0.36, 0.361, 0.5, 0.501, 1.15], [1070, 1070, 2025, 2025, 1270, 1270, 2225, 2225])
    tone = np.sin(TAU * np.cumsum(f) / SR)
    g = rng(640 + i)
    bits_ = np.repeat(g.integers(0, 2, 400), n(0.0033))[:len(s)]
    talk = np.sin(TAU * np.cumsum(np.where(bits_ > 0, 1270, 1070)) / SR) * (s > 0.56) * (s < 1.0)
    line = level(small_speaker((tone * 0.5 + talk) * env([(0, 0), (0.01, 1), (1.05, 1), (1.15, 0)], 1.15) + 0.03 * white(1.15, 9), 600, 3000, 1.2), 0)
    return mix((keycap(i + 30, 0.7, 0.16), 0, 0), (line, 0.22, -15))


@_ui('computer_off', -35, 2, 'and off', 'The switch back, and the picture falling in on itself')
def computer_off(i):
    s = t(0.42)
    fall = np.sin(TAU * np.cumsum(np.interp(s, [0, 0.42], [5200, 240]) * np.exp(-s / 0.25)) / SR) * np.exp(-s / 0.1)
    dust = np.zeros(len(s))
    g = rng(650 + i)
    for _ in range(60):
        a = int(g.beta(1, 3) * (len(s) - 30))
        dust[a:a + 9] += g.normal() * np.hanning(9)
    return mix((speed(level(clip(249931, 0.70, 0.84, 0.001, 0.03), 0), 0.74), 0, 0), (level(fall, 0), 0.02, -20), (level(hp(dust, 2500), 0), 0.03, -21))
