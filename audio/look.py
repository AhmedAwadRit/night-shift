"""Pictures of sounds, for someone who can not play them: the wave on top, what it is made of below.

    python audio/look.py <picture.png> <name or part of a name ...>     any of the game's sounds
    python audio/look.py <picture.png> <file.wav ...>

Up is higher, brighter is louder, and each row has its own scale of time."""
import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/')
sys.path[0] = f'{ROOT}/audio/lib'
import soundfile as sf  # noqa: E402
import look  # noqa: E402

out, want = sys.argv[1], sys.argv[2:]
lib = json.load(open(f'{ROOT}/native/audio/data/sounds.json', encoding='utf-8'))
rows = []
for w in want:
    if os.path.exists(w):
        rows.append((os.path.basename(w), sf.read(w)[0]))
        continue
    for name in sorted(lib):
        if name == w or (w.endswith('*') and name.startswith(w[:-1])):
            for f in lib[name]['files']:
                p = (glob.glob(f'{ROOT}/audio/out/{f}.wav') + glob.glob(f'{ROOT}/audio/out/{f}.ogg'))[0]
                rows.append((f.split('/')[1], sf.read(p)[0]))
look.sheet(rows, out, cols=6)
print(len(rows), 'sounds in', out)
