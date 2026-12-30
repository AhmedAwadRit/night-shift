"""Pictures of sound, for somebody who cannot hear it: waveform over spectrogram, many to a page."""
import os
import sys

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(__file__))
import snd as S


def sheet(items, path, cols=6, secs=None, top=16000, width=3.1, height=1.9):
    """items: (label, sound) pairs. Colour runs from 80 dB under each sound's own loudest to that."""
    rows = int(np.ceil(len(items) / cols))
    fig, ax = plt.subplots(rows * 2, cols, figsize=(cols * width, rows * height * 1.35), gridspec_kw={'height_ratios': [1, 3.2] * rows, 'hspace': 0.12, 'wspace': 0.08}, squeeze=False)
    for a in ax.flat:
        a.axis('off')
    for i, (name, x) in enumerate(items):
        r, c = divmod(i, cols)
        x = S.mono(np.asarray(x, dtype=float))
        dur = secs or len(x) / S.SR
        w, s = ax[r * 2][c], ax[r * 2 + 1][c]
        w.axis('on')
        s.axis('on')
        k = max(1, len(x) // 700)
        m = np.abs(x[:len(x) // k * k]).reshape(-1, k).max(1)
        w.fill_between(np.arange(len(m)) * k / S.SR, -m, m, color='#2b6', lw=0)
        pk = max(1e-6, m.max())
        w.set_ylim(-pk, pk)
        w.set_xlim(0, dur)
        w.set_xticks([])
        w.set_yticks([])
        w.set_title(f'{name}  {len(x) / S.SR:.2f}s  {S.db(pk):.0f}dB', fontsize=7, pad=2)
        size = 512 if dur < 1.5 else 1024 if dur < 6 else 2048
        f, tt, Z = signal.spectrogram(np.concatenate([x, np.zeros(size)]), S.SR, nperseg=size, noverlap=size * 3 // 4, mode='magnitude')
        d = S.db(Z)
        d -= d.max()
        s.pcolormesh(tt, np.maximum(f, 1), d, vmin=-80, vmax=0, cmap='magma', shading='nearest', rasterized=True)
        s.set_yscale('log')
        s.set_ylim(60, top)
        s.set_xlim(0, dur)
        s.set_yticks([100, 300, 1000, 3000, 10000])
        s.set_yticklabels(['100', '300', '1k', '3k', '10k'] if c == 0 else [], fontsize=6)
        s.tick_params(axis='x', labelsize=6, pad=1)
        s.minorticks_off()
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    fig.savefig(path, dpi=100, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
