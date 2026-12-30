"""Tools for making sounds: arrays in, arrays out. Mono is shape (n,), stereo is (n, 2)."""
import numpy as np
from scipy import signal

SR = 44100
TAU = 2 * np.pi


def n(secs):
    return int(round(secs * SR))


def rng(seed):
    return np.random.default_rng(seed)


def db(v):
    return 20 * np.log10(np.maximum(v, 1e-12))


def lin(d):
    return 10 ** (np.asarray(d, dtype=float) / 20)


def semis(s):
    return 2 ** (np.asarray(s, dtype=float) / 12)


def t(secs):
    return np.arange(n(secs)) / SR


def silence(secs, ch=1):
    return np.zeros(n(secs)) if ch == 1 else np.zeros((n(secs), ch))


def fit(x, length):
    """Exactly this many samples: cut, or filled up with nothing."""
    if len(x) >= length:
        return x[:length]
    return np.concatenate([x, np.zeros((length - len(x), *x.shape[1:]))])


def mix(*parts):
    """Sum of (sound, start in seconds, dB) triples; dB and start may be left out."""
    parts = [p if isinstance(p, tuple) else (p,) for p in parts]
    parts = [(p[0], p[1] if len(p) > 1 else 0.0, p[2] if len(p) > 2 else 0.0) for p in parts]
    ch = max(p[0].ndim for p in parts)
    size = max(n(p[1]) + len(p[0]) for p in parts)
    out = np.zeros(size if ch == 1 else (size, 2))
    for x, at, g in parts:
        if ch == 2 and x.ndim == 1:
            x = np.stack([x, x], 1) * 0.7071
        a = n(at)
        out[a:a + len(x)] += x * lin(g)
    return out


def mono(x):
    return x if x.ndim == 1 else x.mean(1)


def pan(x, p):
    """-1 left, 1 right, same loudness everywhere."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


# ------------------------------------------------------------------ filters


def _sos(x, sos):
    return signal.sosfilt(sos, x, axis=0)


def hp(x, f, order=2):
    return _sos(x, signal.butter(order, min(f, SR * 0.49), 'high', fs=SR, output='sos'))


def lp(x, f, order=2):
    return _sos(x, signal.butter(order, min(f, SR * 0.49), 'low', fs=SR, output='sos'))


def bp(x, lo, hi, order=2):
    return _sos(x, signal.butter(order, [lo, min(hi, SR * 0.49)], 'band', fs=SR, output='sos'))


def _biquad(kind, f, q, g):
    a_ = 10 ** (g / 40)
    w = TAU * f / SR
    al = np.sin(w) / (2 * q)
    c = np.cos(w)
    if kind == 'peak':
        b, a = [1 + al * a_, -2 * c, 1 - al * a_], [1 + al / a_, -2 * c, 1 - al / a_]
    elif kind == 'low':
        s = 2 * np.sqrt(a_) * al
        b = [a_ * ((a_ + 1) - (a_ - 1) * c + s), 2 * a_ * ((a_ - 1) - (a_ + 1) * c), a_ * ((a_ + 1) - (a_ - 1) * c - s)]
        a = [(a_ + 1) + (a_ - 1) * c + s, -2 * ((a_ - 1) + (a_ + 1) * c), (a_ + 1) + (a_ - 1) * c - s]
    elif kind == 'high':
        s = 2 * np.sqrt(a_) * al
        b = [a_ * ((a_ + 1) + (a_ - 1) * c + s), -2 * a_ * ((a_ - 1) + (a_ + 1) * c), a_ * ((a_ + 1) + (a_ - 1) * c - s)]
        a = [(a_ + 1) - (a_ - 1) * c + s, 2 * ((a_ - 1) - (a_ + 1) * c), (a_ + 1) - (a_ - 1) * c - s]
    elif kind == 'band':
        b, a = [al, 0, -al], [1 + al, -2 * c, 1 - al]
    return np.array([*b, *a]) / a[0]


def peak(x, f, q, g):
    return _sos(x, _biquad('peak', f, q, g)[None])


def low_shelf(x, f, g, q=0.7):
    return _sos(x, _biquad('low', f, q, g)[None])


def high_shelf(x, f, g, q=0.7):
    return _sos(x, _biquad('high', f, q, g)[None])


def ring(x, f, q):
    """A band of the sound, as one resonance would let it through."""
    return _sos(x, _biquad('band', f, q, 0)[None])


def tilt(x, d, pivot=1000):
    """Darker (negative) or brighter by this many dB an octave, gently, round a pivot."""
    X = np.fft.rfft(x, axis=0)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 20)
    g = lin(np.clip(d * np.log2(f / pivot), -48, 24))
    return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), len(x), axis=0)


def moving(x, f, kind='lp', q=0.7, block=64):
    """A filter whose frequency moves: f is an array as long as the sound, or shorter and stretched."""
    f = np.interp(np.linspace(0, 1, len(x) // block + 1), np.linspace(0, 1, len(f)), f)
    out = np.empty_like(x)
    zi = np.zeros((1, 2))
    for i, a in enumerate(range(0, len(x), block)):
        w = TAU * min(float(f[min(i, len(f) - 1)]), SR * 0.45) / SR
        al, c = np.sin(w) / (2 * q), np.cos(w)
        b = {'lp': [(1 - c) / 2, 1 - c, (1 - c) / 2], 'hp': [(1 + c) / 2, -(1 + c), (1 + c) / 2], 'bp': [al, 0, -al]}[kind]
        sos = np.array([[*b, 1 + al, -2 * c, 1 - al]]) / (1 + al)
        out[a:a + block], zi = signal.sosfilt(sos, x[a:a + block], zi=zi)
    return out


# ------------------------------------------------------------------ shapes in time


def fade(x, a=0.002, b=0.01):
    x = x.copy()
    i, o = min(n(a), len(x)), min(n(b), len(x))
    r = lambda k: (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)))
    s = (slice(None),) + (None,) * (x.ndim - 1)
    if i:
        x[:i] *= r(i)[s]
    if o:
        x[len(x) - o:] *= r(o)[::-1][s]
    return x


def cut(x, a, b=None, fi=0.002, fo=0.01):
    """A piece from a to b seconds, with soft ends."""
    return fade(x[n(a):None if b is None else n(b)], fi, fo)


def env(points, secs):
    """Straight lines between (time, level) points."""
    p = np.array(points, dtype=float)
    return np.interp(t(secs), p[:, 0], p[:, 1])


def decay(secs, tau, a=0.0005):
    """An attack and then a natural fall."""
    x = t(secs)
    return np.minimum(1, x / max(a, 1e-6)) * np.exp(-np.maximum(0, x - a) / tau)


def follow(x, secs=0.01):
    """How loud it is, moment to moment."""
    k = max(1, n(secs))
    return np.sqrt(np.maximum(0, signal.fftconvolve(mono(x) ** 2, np.hanning(k + 2)[1:-1] / np.hanning(k + 2)[1:-1].sum(), 'same')))


def speed(x, r):
    """Faster and higher (r above 1) or slower and lower, like tape. r may be an array."""
    if np.ndim(r) == 0:
        at = np.arange(int((len(x) - 1) / r)) * r
    else:
        at = np.cumsum(np.interp(np.linspace(0, 1, int(len(x) / np.mean(r))), np.linspace(0, 1, len(r)), r))
        at = at[at < len(x) - 1]
    if np.max(r) > 1.02:
        x = lp(x, SR * 0.46 / np.max(r), 6)
    k = np.arange(len(x))
    if x.ndim == 1:
        return np.interp(at, k, x)
    return np.stack([np.interp(at, k, x[:, c]) for c in range(x.shape[1])], 1)


def trim(x, floor=-50, lead=0.002, tail=0.02):
    """Drop what is quieter than `floor` dB under the loudest moment at both ends."""
    e = follow(x, 0.003)
    on = np.flatnonzero(e > e.max() * lin(floor))
    return fade(x[max(0, on[0] - n(lead)):on[-1] + n(tail)], lead / 2, tail)


def level(x, d=-3.0):
    return x * (lin(d) / max(1e-9, np.abs(x).max()))


def soft(x, drive=1.0):
    """Round off the peaks, as anything loud and close does."""
    return np.tanh(x * drive) / np.tanh(drive)


# ------------------------------------------------------------------ raw material


def white(secs, seed=0, ch=1):
    r = rng(seed)
    return r.standard_normal(n(secs)) if ch == 1 else r.standard_normal((n(secs), ch))


def coloured(secs, slope, seed=0, ch=1, lo=20, hi=20000):
    """Noise that falls by `slope` dB an octave (0 white, -3 pink, -6 brown)."""
    x = white(secs, seed, ch)
    X = np.fft.rfft(x, axis=0)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1)
    g = lin(slope * np.log2(np.maximum(f, lo) / 1000)) * (f > lo * 0.5) * (f < hi)
    x = np.fft.irfft(X * (g if ch == 1 else g[:, None]), len(x), axis=0)
    return x / np.sqrt((x ** 2).mean())


def shaped(secs, points, seed=0, ch=1):
    """Noise with a drawn spectrum: (hz, dB) points, joined on a logarithmic scale."""
    x = white(secs, seed, ch)
    X = np.fft.rfft(x, axis=0)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1)
    p = np.array(points, dtype=float)
    g = lin(np.interp(np.log2(f), np.log2(p[:, 0]), p[:, 1]))
    x = np.fft.irfft(X * (g if ch == 1 else g[:, None]), len(x), axis=0)
    return x / np.sqrt((x ** 2).mean())


def slow(secs, hz, seed=0, lo=0.0, hi=1.0):
    """A value that wanders between lo and hi, about `hz` times a second. Joins its own start."""
    k = max(4, int(round(secs * hz)))
    v = rng(seed).uniform(0, 1, k)
    v = np.concatenate([v, v[:3]])
    x = np.arange(n(secs)) / n(secs) * k
    i = x.astype(int)
    f = x - i
    a, b, c, d = v[(i - 1) % k], v[i % k], v[(i + 1) % k], v[(i + 2) % k]
    y = b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
    return lo + (hi - lo) * np.clip(y, 0, 1)


def modes(secs, table, hit=None, seed=0):
    """Something solid being struck: (hz, seconds to fall 60 dB, dB) for each way it rings."""
    x = t(secs)
    r = rng(seed)
    out = np.zeros(len(x))
    for f, t60, g in table:
        if f < SR * 0.45:
            out += lin(g) * np.exp(-6.91 * x / t60) * np.sin(TAU * f * x + r.uniform(0, 0.6))
    if hit is not None:
        out = signal.fftconvolve(out, hit)[:len(x)]
    return out


def tap(ms=1.0, seed=0, hard=1.0):
    """The blow itself. Short and hard, or long and soft."""
    k = max(8, n(ms / 1000))
    w = np.hanning(k + 2)[1:-1]
    x = w * (1 - hard * 0.4) + w * rng(seed).standard_normal(k) * hard * 0.6
    return x / np.sqrt((x ** 2).sum())


def grains(secs, piece, per_second, seed=0, loop=False, spread=0.0):
    """Scatter small sounds in time. `piece(i, r)` gives each; `per_second` is a rate or a curve."""
    r = rng(seed)
    size = n(secs)
    rate = np.full(size, float(per_second)) if np.ndim(per_second) == 0 else np.interp(np.linspace(0, 1, size), np.linspace(0, 1, len(per_second)), per_second)
    total = np.cumsum(rate) / SR
    k = r.poisson(total[-1])
    at = np.searchsorted(total, np.sort(r.uniform(0, total[-1], k)))
    pad = n(1.5)
    out = np.zeros((size + pad, 2)) if spread else np.zeros(size + pad)
    for i, a in enumerate(at):
        p = piece(i, r)
        if spread:
            p = pan(p, r.uniform(-spread, spread))
        p = p[:size + pad - a]
        out[a:a + len(p)] += p
    if loop:
        out[:pad] += out[size:]
    return out[:size]


# ------------------------------------------------------------------ joining and cleaning


def loop(x, secs, over=0.5, start=0.0):
    """A stretch of a recording that runs back into itself without a seam."""
    a, k, o = n(start), n(secs), n(over)
    if a + k + o > len(x):
        raise ValueError(f'needs {(a + k + o) / SR:.2f} s, has {len(x) / SR:.2f}')
    y = x[a:a + k + o].copy()
    w = np.sin(np.linspace(0, np.pi / 2, o))
    w = w if x.ndim == 1 else w[:, None]
    y[:o] = y[:o] * w + y[k:] * w[::-1]
    return y[:k]


def around(x, f):
    """Put a loop through a filter that is already running when the loop begins, so the ends still meet."""
    return f(np.concatenate([x, x]))[len(x):]


def widen(pieces, secs, over=0.8, seed=0):
    """A long, wide loop from several stretches of one mono recording: left and right never match."""
    out = []
    for side in range(2):
        order = rng(seed + side).permutation(len(pieces))
        y = np.zeros(0)
        i = 0
        while len(y) < n(secs) + n(over):
            p = pieces[order[i % len(pieces)]]
            i += 1
            if not len(y):
                y = p.copy()
                continue
            o = min(n(over), len(y) // 2, len(p) // 2)
            w = np.sin(np.linspace(0, np.pi / 2, o))
            y[-o:] = y[-o:] * w[::-1] + p[:o] * w
            y = np.concatenate([y, p[o:]])
        out.append(loop(y, secs, over))
    return np.stack(out, 1)


def clean(x, noise, amount=1.0, floor=-24, size=2048):
    """Take steady background noise out, given a stretch of it. Gentle, so nothing gurgles."""
    f, _, N = signal.stft(noise, SR, nperseg=size)
    prof = np.sqrt((np.abs(N) ** 2).mean(1))[:, None]
    _, _, X = signal.stft(x, SR, nperseg=size)
    m = np.abs(X)
    p = signal.convolve2d(m ** 2, np.ones((3, 3)) / 9, 'same', 'symm')
    g = np.sqrt(np.maximum(0, 1 - (1.6 * amount * prof) ** 2 / np.maximum(p, 1e-20)))
    g = np.maximum(signal.convolve2d(g, np.ones((5, 3)) / 15, 'same', 'symm'), lin(floor))
    _, y = signal.istft(X * g, SR, nperseg=size)
    return fit(y, len(x))


def even(x, secs=0.5, amount=0.8):
    """Level out slow changes in loudness, so a loop does not pulse as it goes round."""
    e = follow(x, secs)
    g = (np.median(e) / np.maximum(e, np.median(e) * 0.1)) ** amount
    return x * (g if x.ndim == 1 else g[:, None])


def room(size=(9.0, 2.7, 8.0), src=(3, 1.1, 3), ear=(5, 1.6, 6), rt=0.45, seed=1, bright=0.6, secs=0.6, ch=2):
    """The shop's own echo: the first bounces off its real walls, and a short dense tail."""
    r = rng(seed)
    out = np.zeros((n(secs), ch))
    c = 343.0
    for i in range(-2, 3):
        for j in range(-2, 3):
            for k in range(-2, 3):
                m = abs(i) + abs(j) + abs(k)
                if not 0 < m <= 4:
                    continue
                p = [q * s + (o if q % 2 == 0 else s - o) for q, s, o in zip((i, j, k), size, src)]
                d = np.array(p) - np.array(ear)
                dist = np.sqrt((d ** 2).sum())
                at = n(dist / c)
                if at < len(out) - 4:
                    g = 0.72 ** m / max(1, dist)
                    side = d[0] / max(0.1, np.hypot(d[0], d[2]))
                    for q in range(ch):
                        out[at + r.integers(0, 3), q] += g * (1 + (side if q else -side) * 0.6) * r.choice([1, 1, -1])
    x = t(secs)
    for q in range(ch):
        tail = white(secs, seed + 10 + q) * np.exp(-6.91 * x / rt) * np.minimum(1, x / 0.02) * 0.02
        out[:, q] = lp(out[:, q] + tail, 3000 + 9000 * bright, 1)
    return out if ch > 1 else out[:, 0]


def wet(x, ir, amount):
    y = signal.fftconvolve(x, ir if ir.ndim == x.ndim else ir[:, 0] if x.ndim == 1 else np.stack([ir, ir], 1), axes=0)
    return fit(x, len(y)) + y * amount


# ------------------------------------------------------------------ measuring


def _k(x):
    """The ear's curve, as broadcasters agreed on it (BS.1770), for 44.1 kHz."""
    a = [1.0, -1.6636551132560204, 0.7125954280732254]
    b = [1.5308412300503478, -2.6509799951547297, 1.1690790799215869]
    y = signal.lfilter(b, a, x, axis=0)
    a = [1.0, -1.9891696736297957, 0.9891990357870394]
    b = [0.9995600645425144, -1.999120129085029, 0.9995600645425144]
    return signal.lfilter(b, a, y, axis=0)


def loud(x, window=0.4):
    """Loudest moment of this length, LUFS. A mono sound is measured as it plays: in both ears."""
    y = _k(np.concatenate([x, np.zeros((n(window), *x.shape[1:]))]))
    p = 2 * (y ** 2) * 0.5 if y.ndim == 1 else (y ** 2).sum(1)
    c = np.cumsum(np.concatenate([[0], p]))
    k = n(window)
    m = (c[k:] - c[:-k]) / k
    return -0.691 + 10 * np.log10(max(m.max(), 1e-12))


def lufs(x):
    """Loudness of the whole thing, with the quiet stretches left out, the standard way."""
    y = _k(x)
    p = (y ** 2) if y.ndim == 1 else (y ** 2).sum(1)
    k, s = n(0.4), n(0.1)
    c = np.cumsum(np.concatenate([[0], p]))
    i = np.arange(0, max(1, len(p) - k), s)
    m = (c[np.minimum(i + k, len(p))] - c[i]) / k
    l = -0.691 + 10 * np.log10(np.maximum(m, 1e-12))
    g = l > -70
    if not g.any():
        return -99.0
    rel = -0.691 + 10 * np.log10(m[g].mean()) - 10
    g &= l > rel
    return float(-0.691 + 10 * np.log10(m[g].mean()))


def true_peak(x):
    return float(db(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max()))


def centre(x):
    """Where the middle of its spectrum is, Hz."""
    X = np.abs(np.fft.rfft(mono(x))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return float((X * f).sum() / max(1e-20, X.sum()))


def seam(x):
    """How much bigger the jump from the end to the start is than an ordinary step. Under 1.5 is fine."""
    y = x if x.ndim > 1 else x[:, None]
    d = np.abs(np.diff(y, axis=0))
    near = np.concatenate([d[-n(0.02):], d[:n(0.02)]])
    return float((np.abs(y[0] - y[-1]) / np.maximum(near.max(0), 1e-9)).max())


def events(x, floor=-34, gap=0.06):
    """Where things happen in a recording: start, end, peak dB, middle of the spectrum."""
    e = follow(x, 0.008)
    on = e > e.max() * lin(floor)
    k = n(gap)
    idx = np.flatnonzero(on)
    if not len(idx):
        return []
    out = []
    a = p = idx[0]
    for i in idx[1:]:
        if i - p > k:
            out.append((a, p))
            a = i
        p = i
    out.append((a, p))
    return [(round(a / SR, 3), round((b + 1) / SR, 3), round(float(db(np.abs(mono(x)[a:b + 1]).max())), 1), round(centre(x[a:b + 1]))) for a, b in out if b - a > 40]
