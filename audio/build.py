"""Make the game's sounds.

    python audio/build.py [family or sound ...] [--look picture.png]
    python audio/build.py --table [family or sound ...]     only loudness, limits and buses
    python audio/build.py --pack                            only the banks, from audio/out

With no names, everything. The families are the scripts in audio/make. Needs numpy, scipy,
soundfile and matplotlib. Two settings, both only for work on the sounds themselves:
NS_ORIG points at renders of the original code, NS_CLIPS at freshly fetched recordings."""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, f'{HERE}/lib')
sys.stdout.reconfigure(encoding='utf-8')
import shelf  # noqa: E402

FAMILIES = ['till', 'goods', 'making', 'fittings', 'floor', 'doors', 'bus', 'world', 'guests', 'cues', 'screen', 'third']


def main():
    args = sys.argv[1:]
    pic = None
    if '--look' in args:
        i = args.index('--look')
        pic = args[i + 1]
        del args[i:i + 2]
    only_table = '--table' in args
    if '--pack' in args:
        return shelf.pack_all()
    args = [a for a in args if a != '--table']
    for f in FAMILIES:
        p = f'{HERE}/make/{f}.py'
        if os.path.exists(p):
            shelf.family(f)
            spec = importlib.util.spec_from_file_location(f'make_{f}', p)
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
    names = [n for n, d in shelf.LIB.items() if not args or d['family'] in args or n in args or any(a.endswith('*') and n.startswith(a[:-1]) for a in args)]
    if not names:
        sys.exit('nothing by that name')
    if only_table:
        return shelf.table(names)
    seen = [] if pic else None
    shelf.make(names, seen)
    if pic:
        import look
        look.sheet(seen, pic, cols=6)
    if shelf.CACHE:
        shelf.keep_clips()


main()
