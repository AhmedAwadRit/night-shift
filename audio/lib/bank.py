"""Many sounds in one file, because Godot wants four files for every sound it brings in and a
game with seven hundred of them takes a quarter of an hour to start.

A bank is: NSBANK1 and a line feed, four bytes that say how long the list is (small end first),
the list, and the sounds one after another. The list is JSON:

    {"till_key_1": {"at": 0, "size": 3232, "as": "qoa", "rate": 44100, "channels": 1,
                    "frames": 7938, "loop": [0, 7938]}, ...}

`at` counts from the end of the list. `as` is pcm (16-bit samples), qoa or ogg, each just as
Godot takes it. `loop` is only there for what goes round. native/audio/bank.gd reads them."""
import json
import os
import struct

import soundfile as sf

import qoa

MAGIC = b'NSBANK1\n'
CLEAN = 26  # decibels. What comes out of the small format worse than this keeps its plain samples


def read(path):
    if not os.path.exists(path):
        return {}
    with open(path, 'rb') as f:
        b = f.read()
    assert b[:8] == MAGIC, path
    n = struct.unpack('<I', b[8:12])[0]
    index, body = json.loads(b[12:12 + n]), 12 + n
    return {k: (e, b[body + e['at']:body + e['at'] + e['size']]) for k, e in index.items()}


def write(path, entries):
    index, body, at = {}, [], 0
    for k, (e, data) in entries.items():
        index[k] = {'at': at, 'size': len(data), **{a: e[a] for a in ('as', 'rate', 'channels', 'frames', 'loop') if a in e}}
        body.append(data)
        at += len(data)
    head = json.dumps(index, separators=(',', ':')).encode()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.new', 'wb') as f:
        f.write(MAGIC + struct.pack('<I', len(head)) + head)
        f.writelines(body)
    os.replace(path + '.new', path)
    return 12 + len(head) + at


def take_in(files):
    """files: {name: (path, goes round)} or {name: (16-bit samples, goes round)}. Give it as many
    as there are at once: they are all written side by side, and two take as long as two hundred."""
    out, plain = {}, {}
    for k, (p, loop) in files.items():
        if isinstance(p, str) and p.endswith('.ogg'):
            i = sf.info(p)
            with open(p, 'rb') as f:
                out[k] = ({'as': 'ogg', 'rate': i.samplerate, 'channels': i.channels, 'frames': i.frames}, f.read())
        else:
            plain[k] = sf.read(p, dtype='int16')[0] if isinstance(p, str) else p
            out[k] = None
    if plain:
        for (k, x), (data, clean) in zip(plain.items(), qoa.encode(list(plain.values()))):
            small = clean >= CLEAN
            out[k] = ({'as': 'qoa' if small else 'pcm', 'rate': 44100, 'channels': 1 if x.ndim == 1 else 2, 'frames': len(x)}, data if small else x.astype('<i2').tobytes())
    for k, (_, loop) in files.items():
        if loop:
            out[k][0]['loop'] = [0, out[k][0]['frames']]
    return out


def update(path, new, keep):
    """Put new sounds (from take_in) into a bank and take out what is no longer in `keep`."""
    old = read(path)
    have = {k: new.get(k) or old.get(k) for k in keep}
    gone = [k for k, v in have.items() if v is None]
    if gone:
        raise SystemExit(f'{path}: nothing to put in for {gone[:5]}')
    size = write(path, have)
    kinds = [e['as'] for e, _ in have.values()]
    print(f'{os.path.basename(path):20s} {len(have):4d} sounds {size / 1e6:6.2f} MB  ' + '  '.join(f'{k} {kinds.count(k)}' for k in ('pcm', 'qoa', 'ogg') if k in kinds), flush=True)
