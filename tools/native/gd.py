"""Run Godot 4.8 on the native project without getting in anybody's way.

    python tools/native/gd.py import                       bring new files into the project
    python tools/native/gd.py headless res://tests/x.gd [args]   run a script with no picture
    python tools/native/gd.py shot res://dev/viewer.tscn [args]  run a scene in a window off screen
    python tools/native/gd.py play [args]                  run the game where the owner can see it
    python tools/native/gd.py export [debug|release]       build the Windows program

Two run at a time. Importing and exporting wait for the others and then run alone.
`shot` is silent and unfocused. Scripts see their arguments in OS.get_cmdline_user_args().
Set NS_PROJECT to use another Godot project folder."""
import os
import re
import subprocess
import sys
import time

from turns import ROOT, alone, slot

GODOT = r'C:\Users\ghost\Tools\Godot-4.8\Godot_v4.8-stable_win64_console.exe'
PROJECT = os.environ.get('NS_PROJECT', str(ROOT / 'native'))
N = 2
ANSI = re.compile(r'\x1b\[[0-9;]*m')
NOISE = ('Godot Engine v', 'Vulkan 1.', '[   ', '[  ', '[ DONE', 'OpenGL API')


def run(args, limit):
    t = time.time()
    p = subprocess.Popen([GODOT, '--path', PROJECT, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    bad = 0
    try:
        for line in p.stdout:
            s = ANSI.sub('', line).rstrip()
            if not s or s.startswith(NOISE):
                continue
            bad += 'ERROR' in s
            print(s, flush=True)
            if time.time() - t > limit:
                raise subprocess.TimeoutExpired('godot', limit)
        p.wait(limit)
    except subprocess.TimeoutExpired:
        p.kill()
        print(f'[stopped after {limit}s]')
    print(f'[godot {time.time() - t:.0f}s, exit {p.returncode}, {bad} error lines]')
    return p.returncode or 0


mode, rest = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
limit = int(os.environ.get('NS_LIMIT', 600))
if mode == 'import':
    with alone('godot import', 'godot', N):
        code = run(['--headless', '--import'], limit)
elif mode == 'headless':
    with slot('godot', N, 'godot import'):
        code = run(['--headless', '-s', rest[0], '--', *rest[1:]], limit)
elif mode == 'shot':
    with slot('godot', N, 'godot import'):
        code = run(['--audio-driver', 'Dummy', '--position', '-6000,-6000', rest[0], '--', '--quiet-window', *rest[1:]], limit)
elif mode == 'play':
    code = run([*rest], 86400)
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
