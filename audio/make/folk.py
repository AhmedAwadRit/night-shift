"""Voices for the people who come back with a story of their own (native/data/talk.json, FOLK).

    python audio/make/folk.py

Three of them talk, and each has a throat made out of the ordinary person's, so they belong to the
same shop. Cardigan is large, slow and short of breath, with something in the chest that turns
over. Anyone is thin and dry, and rattles at the edges. Ditto says everything twice at the same
time and has not decided which of the two is meant. Taps has none: see `knock` in guests.py.

Written into voices.bank and voices.json beside the others, in the same order of syllables."""
import json
import os
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
sys.path.insert(0, f'{ROOT}/audio/lib')
import bank  # noqa: E402
from shelf import save_json, write  # noqa: E402
from snd import *  # noqa: E402,F403

OUT = f'{ROOT}/audio/out/voices'
BOOK = f'{ROOT}/native/audio/data/voices.json'
LEAD = 0.06


def grown(x, r):
    """The whole head larger (r under 1) or smaller, notes and all, but no longer and no shorter."""
    y = speed(x, r)
    if len(y) == len(x):
        return y
    # Stretched back by laying windows of it over each other, a whole number of its own waves apart.
    hop, size = n(0.012), n(0.024)
    out = np.zeros(len(x) + size)
    w = np.hanning(size + 2)[1:-1]
    sumw = np.zeros(len(out))
    last = None
    for a in range(0, len(x), hop):
        want = int(a * (len(y) - size) / max(1, len(x)))
        want = min(max(0, want), max(0, len(y) - size))
        if last is not None and len(y) > size * 2:
            follow_ = y[min(last + hop, len(y) - size):][:size]
            lo, hi = max(0, want - n(0.006)), min(len(y) - size, want + n(0.006))
            if hi > lo:
                score = np.correlate(y[lo:hi + size], follow_, 'valid')
                want = lo + int(score.argmax())
        p = y[want:want + size]
        out[a:a + len(p)] += p * w[:len(p)]
        sumw[a:a + len(p)] += w[:len(p)]
        last = want
    return (out / np.maximum(sumw, 0.2))[:len(x)]


def cardigan(x, i, vowel):
    if not vowel:
        return lp(x, 3600, 1) * 0.8
    y = grown(x, 0.80)
    s = np.arange(len(y)) / SR
    y = y * (1 - 0.22 * (0.5 + 0.5 * np.sin(TAU * 21 * s + i)))
    breath = bp(white(len(y) / SR + 0.01, 700 + i)[:len(y)], 500, 2600, 1) * follow(y, 0.02)
    return lp(y + 0.16 * breath * np.linspace(0.4, 1.4, len(y)), 2900, 1)


def anyone(x, i, vowel):
    if not vowel:
        return hp(x, 1500) * 0.9
    y = hp(grown(x, 1.12), 420, 2)
    s = np.arange(len(y)) / SR
    edge = bp(white(len(y) / SR + 0.01, 800 + i)[:len(y)], 1800, 6500, 1) * follow(y, 0.006) * (0.5 + 0.5 * np.sign(np.sin(TAU * 46 * s + i)))
    return y + 0.22 * edge


def ditto(x, i, vowel):
    if not vowel:
        return x
    a, b = grown(x, 1.06), grown(x, 0.95)
    k = n(0.009)
    b = np.concatenate([np.zeros(k), b])[:len(x)]
    return 0.62 * a + 0.55 * b


FOLK = {'oldman': cardigan, 'biscuit': anyone, 'ditto': ditto}


def main():
    book = json.load(open(BOOK, encoding='utf-8'))
    cuts = json.load(open(f'{OUT}/cuts.json', encoding='utf-8'))
    x, _ = sf.read(f'{OUT}/person.wav')
    rows, where = book['person']['syllables'], cuts['person']
    usual = None
    fresh = {}
    for who, f in FOLK.items():
        parts = []
        for i, ((a, m), row) in enumerate(zip(where, rows)):
            y = np.asarray(f(x[a:a + m], i, not isinstance(row[0], str)))[:m]
            parts.append(fade(y, 0.0006, 0.008))
        # As loud to the ear as anybody else, syllable for syllable on average.
        vowels = [i for i, r in enumerate(rows) if not isinstance(r[0], str)]
        ear = lambda ps: np.mean([loud(np.concatenate([p, silence(0.1)])) for p in ps])
        if usual is None:
            usual = ear([x[a:a + m] for a, m in (where[i] for i in vowels)])
        gain = usual - ear([parts[i] for i in vowels])
        top = max(np.abs(p).max() for p in parts)
        g = lin(-1.5) / top
        fresh.update({f'{who}/{i}': (np.concatenate([np.zeros(n(LEAD), np.int16), np.round(p * g * 32767).astype(np.int16)]), False) for i, p in enumerate(parts)})
        write(f'{OUT}/{who}.wav', np.concatenate(parts) * g)
        book[who] = {**book['person'], 'db': round(float(book['person']['db'] + gain - db(g)), 2)}
        print(f'{who:8s} {len(parts)} syllables  db {book[who]["db"]}', flush=True)
    names = [f'{w}/{i}' for w, b in book.items() for i in range(len(b['syllables']))]
    bank.update(f'{ROOT}/native/assets/audio/voices.bank', bank.take_in(fresh), names)
    save_json(BOOK, book)


main()
