"""Run Godot 4.8 on the native project without getting in anybody's way.

    python tools/native/gd.py import                       bring new files into the project
    python tools/native/gd.py headless res://tests/x.gd [args]   run a script with no picture
    python tools/native/gd.py check res://x.gd             does this script parse? No waiting
    python tools/native/gd.py shot res://dev/viewer.tscn [args]  run a scene in a window nobody sees
    python tools/native/gd.py play [args]                  run the game where the owner can see it
    python tools/native/gd.py export [debug|release]       build the Windows program

Two pictures are drawn at a time, and three scripts run beside them. Importing and
exporting wait for the pictures, not for the scripts.
`shot` is silent and runs on a desktop of its own, so nothing reaches the screen. Scripts see their arguments in OS.get_cmdline_user_args().
NS_LIMIT is the longest a run may take, in seconds (600, or 240 for a shot). NS_PROJECT uses another project folder."""
import os
import re
import sys
import threading
import time

from turns import ROOT, alone, slot, start

GODOT = r'C:\Users\ghost\Tools\Godot-4.8\Godot_v4.8-stable_win64_console.exe'
PROJECT = os.environ.get('NS_PROJECT', str(ROOT / 'native'))
N = 2
ANSI = re.compile(r'\x1b\[[0-9;]*m')
NOISE = ('Godot Engine v', 'Vulkan 1.', '[   ', '[  ', '[ DONE', 'OpenGL API')


def run(args, limit, unseen=True):
    t, bad, doomed = time.time(), 0, None
    p = start([GODOT, '--path', PROJECT, *args], limit, unseen)
    for line in p.stdout:
        s = ANSI.sub('', line).rstrip()
        if s and not s.startswith(NOISE):
            bad += 'ERROR' in s
            print(s, flush=True)
            if 'Failed to load script' in s and not doomed:
                # A scene without its script waits for ever and keeps everybody else out.
                doomed = threading.Timer(25, p.stop, ['a script does not parse'])
                doomed.daemon = True
                doomed.start()
    p.wait()
    print(f'[godot {time.time() - t:.0f}s, exit {p.returncode}, {bad} error lines]')
    return p.returncode or 0


mode, rest = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
limit = int(os.environ.get('NS_LIMIT', 240 if mode == 'shot' else 600))
if mode == 'import':
    with alone('godot import', 'godot', N):
        code = run(['--headless', '--import'], limit)
elif mode == 'headless':
    with slot('script', 3):
        code = run(['--headless', '-s', rest[0], '--', *rest[1:]], limit)
elif mode == 'check':
    code = max(run(['--headless', '--check-only', '-s', f], 60) for f in rest)
elif mode == 'shot':
    with slot('godot', N):
        code = run(['--audio-driver', 'Dummy', rest[0], '--', '--quiet-window', *rest[1:]], limit)
elif mode == 'play':
    code = run([*rest], 86400, unseen=False)
elif mode == 'export':
    kind = rest[0] if rest else 'release'
    out = ROOT / 'builds' / ('NightShift.exe' if kind == 'release' else 'NightShift-debug.exe')
    out.parent.mkdir(exist_ok=True)
    with alone('godot import', 'godot', N):
        code = run(['--headless', f'--export-{kind}', 'Windows', str(out)], limit)
    print(out, f'{out.stat().st_size >> 20} MB' if out.exists() else 'was not made')
else:
    sys.exit(__doc__)
sys.exit(code)
