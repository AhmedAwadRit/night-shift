"""Writes sound in the "Quite OK Audio" format (qoaformat.org), which Godot plays as it is: a
fifth of the size of plain samples, no delay, next to no work.

A frame of 5120 samples carries its own beginning with it. So instead of one frame after
another, all frames of all sounds are written side by side, one sample of each at a time."""
import struct

import numpy as np

FRAME, SLICE = 5120, 20
WARM = 1200  # samples of the frame before, to have the right weights to begin with
SCALE = np.array([1, 7, 21, 45, 84, 138, 211, 304, 421, 562, 731, 928, 1157, 1419, 1715, 2048], np.int64)
UNDER = np.array([65536, 9363, 3121, 1457, 781, 475, 311, 216, 156, 117, 90, 71, 57, 47, 39, 32], np.int64)
QUANT = np.array([7, 7, 7, 5, 5, 3, 3, 1, 0, 0, 2, 2, 4, 4, 6, 6, 6], np.int64)
STEPS = np.array([0.75, -0.75, 2.5, -2.5, 4.5, -4.5, 7, -7])
BACK = (np.sign(STEPS) * np.floor(np.abs(SCALE[:, None] * STEPS) + 0.5)).astype(np.int64)
SF = np.arange(16)


def _run(x, hist, w, keep):
    """x: frames by samples. Goes through them all at once and leaves hist and w as they end."""
    many = len(x)
    out = np.empty(x.shape, np.int16) if keep else None
    words = np.zeros((many, x.shape[1] // SLICE), np.uint64) if keep else None
    rows = np.arange(many)
    for s in range(0, x.shape[1], SLICE):
        # Sixteen ways to do each slice; the one with the least error stays.
        h = np.repeat(hist[:, None], 16, 1)
        k = np.repeat(w[:, None], 16, 1)
        rank = np.zeros((many, 16))
        rec = np.empty((SLICE, many, 16), np.int32)
        q = np.empty((SLICE, many, 16), np.int8)
        for i in range(SLICE):
            y = x[:, s + i, None]
            guess = (h * k).sum(-1) >> 13
            rest = y - guess
            n = (rest * UNDER + 32768) >> 16
            n += np.sign(rest) - np.sign(n)
            c = QUANT[np.clip(n, -8, 8) + 8]
            d = BACK[SF, c]
            r = np.clip(guess + d, -32768, 32767)
            heavy = np.maximum(((k * k).sum(-1) >> 18) - 0x8ff, 0).astype(float)
            rank += (y - r).astype(float) ** 2 + heavy * heavy
            step = (d >> 4)[..., None]
            k += np.where(h < 0, -step, step)
            h[..., :3] = h[..., 1:]
            h[..., 3] = r
            rec[i], q[i] = r, c
        best = rank.argmin(1)
        hist, w = h[rows, best], k[rows, best]
        if keep:
            out[:, s:s + SLICE] = rec[:, rows, best].T
            word = best.astype(np.uint64)
            for i in range(SLICE):
                word = (word << np.uint64(3)) | q[i, rows, best].astype(np.uint64)
            words[:, s // SLICE] = word
    return hist, w, out, words


def encode(sounds, rate=44100, batch=900):
    """sounds: arrays of 16-bit samples, one channel or samples by two. Gives back, for each,
    the bytes and how much weaker than the sound the error is, in decibels."""
    lanes, plan = [], []
    for a in sounds:
        a = np.asarray(a, np.int16)
        a = a.reshape(len(a), -1)
        n = len(a)
        frames = max(1, -(-n // FRAME))
        for c in range(a.shape[1]):
            full = np.concatenate([np.zeros(WARM, np.int64), a[:, c].astype(np.int64), np.zeros(frames * FRAME - n, np.int64)])
            lanes += [full[f * FRAME:f * FRAME + WARM + FRAME] for f in range(frames)]
        plan.append((n, frames, a.shape[1]))
    recs, words, heads = [], [], []
    for b in range(0, len(lanes), batch):
        x = np.stack(lanes[b:b + batch])
        many = len(x)
        h0 = np.zeros((many, 4), np.int64)
        w0 = np.tile(np.array([0, 0, -8192, 16384], np.int64), (many, 1))
        _, w, _, _ = _run(x[:, :WARM], h0, w0, False)
        quiet = ~x[:, :WARM].any(1)
        w[quiet] = w0[quiet]
        w = np.clip(w, -32768, 32767)
        h = x[:, WARM - 4:WARM].copy()
        heads.append(np.concatenate([h, w], 1))
        _, _, r, q = _run(x[:, WARM:], h, w, True)
        recs.append(r)
        words.append(q)
    heads, recs, words = np.concatenate(heads).astype('>i2'), np.concatenate(recs), np.concatenate(words)
    out, at = [], 0
    for a, (n, frames, ch) in zip(sounds, plan):
        a = np.asarray(a, np.int64).reshape(n, ch)
        data = [b'qoaf', struct.pack('>I', n)]
        err = 0.0
        for f in range(frames):
            here = min(FRAME, n - f * FRAME)
            slices = -(-here // SLICE)
            lane = [at + c * frames + f for c in range(ch)]
            data.append(struct.pack('>I', ch << 24 | rate) + struct.pack('>HH', here, 8 + ch * 16 + slices * 8 * ch))
            data += [heads[l].tobytes() for l in lane]
            data.append(words[lane, :slices].T.astype('>u8').tobytes())
            for c, l in enumerate(lane):
                err += float(((a[f * FRAME:f * FRAME + here, c] - recs[l, :here]) ** 2).sum())
        at += frames * ch
        out.append((b''.join(data), 10 * np.log10(max(float((a.astype(float) ** 2).sum()), 1) / max(err, 1e-3))))
    return out


def decode(b):
    """What a player makes of it: written after the reference, one sample after another, slow."""
    n = struct.unpack('>I', b[4:8])[0]
    at, out = 8, []
    while at < len(b):
        ch, here = b[at], struct.unpack('>H', b[at + 4:at + 6])[0]
        size = struct.unpack('>H', b[at + 6:at + 8])[0]
        p, lms = at + 8, []
        for _ in range(ch):
            v = struct.unpack('>8h', b[p:p + 16])
            lms.append((list(v[:4]), list(v[4:])))
            p += 16
        got = [[] for _ in range(ch)]
        for _ in range(-(-here // SLICE)):
            for c in range(ch):
                word = struct.unpack('>Q', b[p:p + 8])[0]
                p += 8
                h, w = lms[c]
                for i in range(SLICE):
                    d = int(BACK[word >> 60][word >> (57 - 3 * i) & 7])
                    r = max(-32768, min(32767, (sum(x * y for x, y in zip(h, w)) >> 13) + d))
                    for j in range(4):
                        w[j] += -(d >> 4) if h[j] < 0 else d >> 4
                    h[:] = [*h[1:], r]
                    got[c].append(r)
        out.append(np.array([g[:here] for g in got], np.int16).T)
        assert p == at + size
        at += size
    x = np.concatenate(out)
    assert len(x) == n
    return x[:, 0] if x.shape[1] == 1 else x
