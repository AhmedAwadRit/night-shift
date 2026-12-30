"""Where every sound is defined, made, levelled and written down.

    @sound('till_key', bus='effects', loud=-28, takes=6, when='a key of the till goes down', made='…')
    def till_key(i):
        return cut(clip(181257), ...)

`loud` is how loud it should be at the ear, on the same scale the browser version's own
effects were measured on (loudest tenth of a second, LUFS, before any volume slider). The
file itself is written as hot as it can be; the difference goes into the library as `db`.

The files are written to audio/out, which is not in git, and from there into one bank for each
family (bank.py), which is what the game has."""
import hashlib
import json
import os
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
import bank
import snd as S

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
OUT = f'{ROOT}/audio/out'
BANKS = f'{ROOT}/native/assets/audio'
DATA = f'{ROOT}/native/audio/data'
CLIPS = f'{ROOT}/audio/outside/clips'
SOURCES = f'{ROOT}/audio/outside/sources.json'
CACHE = os.environ.get('NS_CLIPS', '')
ORIG = os.environ.get('NS_ORIG', '')

LIB = {}
_family = ['']
_now = {'clips': set(), 'orig': False}
_mem = {}


def family(name):
    _family[0] = name


def sound(name, bus='effects', loud=-30.0, takes=1, when='', made='', vary=(0.6, 1.5), limit=3, gap=0.04, weight=1, loop=False, stereo=False, near=False, q=0.4, window=0.1, keep=False):
    """vary: how far pitch (semitones) and level (dB) may wander each time. limit: how many at
    once. gap: least seconds between two. weight: 0 goes first when it gets crowded, 3 never
    does. near: always the same loudness, wherever it happens."""
    def add(f):
        LIB[name] = dict(name=name, family=_family[0], f=f, bus=bus, loud=loud, takes=takes, when=when, made=made, vary=vary, limit=limit, gap=gap, weight=weight, loop=loop, stereo=stereo, near=near, q=q, window=window, keep=keep)
        return f
    return add


def clip(k, a=None, b=None, fi=0.002, fo=0.01):
    """Part of an outside recording. Only ones listed as CC0 can be had."""
    k = str(k)
    if k not in _mem:
        p = f'{CLIPS}/{k}.flac'
        if not os.path.exists(p):
            src = f'{CACHE}/{k}.wav'
            if not os.path.exists(src):
                raise SystemExit(f'{k} is not in {CLIPS}. Fetch it: python audio/outside/fsd50k.py <cache> get {k}, then set NS_CLIPS')
            p = src
        x, sr = sf.read(p)
        assert sr == S.SR
        _mem[k] = S.mono(x)
    _now['clips'].add(k)
    x = _mem[k]
    return x.copy() if a is None and b is None else S.cut(x, a or 0, b, fi, fo)


def orig(path):
    """A render of the browser version's own code (audio/browser/render.mjs)."""
    _now['orig'] = True
    x, sr = sf.read(f'{ORIG}/{path}.wav')
    assert sr == S.SR
    return x


def write(path, x, q=0.4):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if path.endswith('.wav'):
        sf.write(path, np.clip(x, -1, 1), S.SR, subtype='PCM_16')
    else:
        with sf.SoundFile(path, 'w', S.SR, 1 if x.ndim == 1 else 2, format='OGG', subtype='VORBIS', compression_level=1 - q) as f:
            for i in range(0, len(x), 65536):
                f.write(x[i:i + 65536])


def pack(lib, fresh):
    """fresh: {family/name of a take: (file, goes round)}. The rest stays as it is in the bank."""
    new = bank.take_in(fresh)
    for fam in sorted({f.split('/')[0] for f in fresh}):
        keep = [os.path.basename(f) for d in lib.values() for f in d['files'] if f.startswith(fam + '/')]
        bank.update(f'{BANKS}/{fam}.bank', {os.path.basename(f): e for f, e in new.items() if f.startswith(fam + '/')}, keep)


def pack_all():
    """Every bank anew from what lies in audio/out."""
    lib, fresh = read_json(f'{DATA}/sounds.json', {}), {}
    for d in lib.values():
        for f in d['files']:
            p = next((q for q in (f'{OUT}/{f}.wav', f'{OUT}/{f}.ogg') if os.path.exists(q)), None)
            if p is None:
                raise SystemExit(f'{f} is not in audio/out: make it first')
            fresh[f] = (p, d.get('loop', False))
    pack(lib, fresh)


def read_json(p, other):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else other


def save_json(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(d, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write('\n')


def entry(d, files, got, secs):
    """What the game needs to know. `got` is how loud the files are by themselves."""
    e = {'bus': d['bus'], 'files': files, 'db': round(float(d['loud'] - got), 1), 'vary': list(d['vary']), 'limit': d['limit'], 'gap': d['gap'], 'weight': d['weight'], 'secs': round(secs, 3)}
    e.update({k: True for k, v in (('loop', d['loop']), ('near', d['near']), ('wide', d['stereo'])) if v})
    return e


def table(names):
    """Write the table again without making any sound again: for a new loudness, limit or bus."""
    lib = read_json(f'{DATA}/sounds.json', {})
    info = read_json(f'{ROOT}/audio/made.json', {})
    for n in names:
        if n not in lib:
            continue
        d, i = LIB[n], info[n]
        was = lib[n]
        lib[n] = entry(d, was['files'], i['loud'] - was['db'], was['secs'])
        if lib[n] != was:
            print(n, {k: (was.get(k), v) for k, v in lib[n].items() if was.get(k) != v})
        i.update({'loud': d['loud'], 'when': d['when'], 'made': d['made']})
    for n in [n for n in lib if n not in LIB]:
        print('no longer made:', n)
    save_json(f'{DATA}/sounds.json', lib)
    save_json(f'{ROOT}/audio/made.json', info)


def make(names, keep_for_sheet=None):
    lib = read_json(f'{DATA}/sounds.json', {})
    info = read_json(f'{ROOT}/audio/made.json', {})
    fresh = {}
    for name in names:
        d = LIB[name]
        _now['clips'], _now['orig'] = set(), False
        takes = []
        for i in range(d['takes']):
            x = np.asarray(d['f'](i), dtype=float)
            if not np.isfinite(x).all():
                raise SystemExit(f'{name} {i}: not a number somewhere')
            if x.ndim == 2 and not d['stereo']:
                x = S.mono(x)
            x = x - x.mean(0)
            if not d['loop']:
                x = S.hp(x, 24)
                x = S.fade(x, 0.0015, 0.012)
            takes.append(x)
        # Takes of one sound are equally loud to the ear, and the loudest of them fills the file.
        ls = [S.loud(x, d['window']) if not d['loop'] else S.lufs(np.concatenate([x, x])[:S.n(20)]) for x in takes]
        if not d['keep']:
            takes = [x * S.lin(np.mean(ls) - l) for x, l in zip(takes, ls)]
        top = max(np.abs(x).max() for x in takes)
        g = S.lin(-1.5) / top
        got = np.mean(ls) + S.db(g)
        files = []
        ext = 'ogg' if d['loop'] or max(len(x) for x in takes) > S.n(4) or d['stereo'] else 'wav'
        for i, x in enumerate(takes):
            rel = f"{d['family']}/{name}{'_' + str(i + 1) if d['takes'] > 1 else ''}"
            for other in ('wav', 'ogg'):
                if other != ext and os.path.exists(f'{OUT}/{rel}.{other}'):
                    os.remove(f'{OUT}/{rel}.{other}')
            write(f'{OUT}/{rel}.{ext}', x * g, d['q'])
            files.append(rel)
            fresh[rel] = (f'{OUT}/{rel}.{ext}', d['loop'])
        lib[name] = entry(d, files, got, max(len(x) for x in takes) / S.SR)
        how = ('original' if _now['orig'] else '') + ('+' if _now['orig'] and _now['clips'] else '') + ('recorded' if _now['clips'] else '')
        info[name] = {'family': d['family'], 'when': d['when'], 'made': d['made'], 'from': how or 'synthesised', 'clips': sorted(_now['clips'], key=int), 'loud': d['loud'], 'takes': d['takes'], 'secs': lib[name]['secs'], 'peak': round(float(S.db(top * g)), 1), 'seam': round(max(S.seam(x) for x in takes), 2) if d['loop'] else None}
        if keep_for_sheet is not None:
            for i, x in enumerate(takes):
                keep_for_sheet.append((f'{name}{i + 1}' if d['takes'] > 1 else name, x * g))
        print(f"{name:22s} {d['takes']}x {lib[name]['secs']:6.2f}s  file {got:6.1f}  wanted {d['loud']:6.1f}  db {lib[name]['db']:6.1f}  centre {S.centre(takes[0]):6.0f}" + (f"  seam {info[name]['seam']}" if d['loop'] else ''), flush=True)
    pack(lib, fresh)
    save_json(f'{DATA}/sounds.json', lib)
    save_json(f'{ROOT}/audio/made.json', info)
    return lib


def keep_clips():
    """Everything used from outside goes into the repository, with who made it and its terms."""
    info = read_json(f'{ROOT}/audio/made.json', {})
    used = {}
    for name, d in info.items():
        for k in d['clips']:
            used.setdefault(k, []).append(name)
    src = read_json(SOURCES, {})
    meta = None
    os.makedirs(CLIPS, exist_ok=True)
    for k in sorted(used, key=int):
        p = f'{CLIPS}/{k}.flac'
        if not os.path.exists(p):
            x, sr = sf.read(f'{CACHE}/{k}.wav', dtype='int16')
            sf.write(p, x, sr, format='FLAC', subtype='PCM_16')
        if k not in src:
            meta = meta or json.load(open(f'{CACHE}/../clips.json', encoding='utf-8'))
            m = meta[k]
            assert m['license'] == 'http://creativecommons.org/publicdomain/zero/1.0/', k
            src[k] = {'title': m['title'], 'by': m['uploader'], 'licence': 'CC0 1.0', 'link': f'https://freesound.org/s/{k}/', 'got_from': 'FSD50K, https://zenodo.org/records/4060432', 'sha256': hashlib.sha256(open(f'{CACHE}/{k}.wav', 'rb').read()).hexdigest()}
        src[k]['used_in'] = sorted(used[k])
    for k in list(src):
        if k not in used:
            del src[k]
            if os.path.exists(f'{CLIPS}/{k}.flac'):
                os.remove(f'{CLIPS}/{k}.flac')
    save_json(SOURCES, src)
    print(len(src), 'outside recordings kept')
