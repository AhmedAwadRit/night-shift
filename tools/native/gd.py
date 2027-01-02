"""Run Godot 4.8 on the native project without getting in anybody's way.

    python tools/native/gd.py import                       bring new files into the project
    python tools/native/gd.py headless res://tests/x.gd [args]   run a script with no picture
    python tools/native/gd.py check res://x.gd             does this script parse? No waiting
    python tools/native/gd.py shot res://dev/viewer.tscn [args]  run a scene in a window nobody sees
    python tools/native/gd.py play [args]                  run the game where the owner can see it
    python tools/native/gd.py export [debug|release]       build the Windows program

Two pictures are drawn at a time, three scripts run beside them, and one import beside
both. Nobody needs an import to look at a model: the viewer and the bench read .glb and
.png straight from the disk. An import is for new class_name scripts, fonts, sounds and
the finished game. Everybody who asks for one while another waits shares it, and when no
file has changed since the last one there is none.
`shot` is silent and runs on a desktop of its own, so nothing reaches the screen. Scripts see their arguments in OS.get_cmdline_user_args().
NS_LIMIT is the longest a run may take, in seconds (600, or 240 for a shot; imports take
the time they need). NS_PROJECT uses another project folder,
NS_GODOT another Godot (the Mac version is made with 4.6.3: tools/native/mac.py)."""
import json
import os
import pathlib
import re
import sys
import threading
import time

from turns import LOCKS, ROOT, Lock, alone, slot, start

# Not the _console one: that only starts this one, which would not get its priority.
GODOT = os.environ.get('NS_GODOT', r'C:\Users\ghost\Tools\Godot-4.8\Godot_v4.8-stable_win64.exe')
PROJECT = os.environ.get('NS_PROJECT', str(ROOT / 'native'))
N = 2
ANSI = re.compile(r'\x1b\[[0-9;]*m')
NOISE = ('Godot Engine v', 'Vulkan 1.', '[   ', '[  ', '[ DONE', 'OpenGL API')


def run(args, limit, unseen=True, keep=None):
    t, bad, doomed = time.time(), 0, None
    p = start([GODOT, '--path', PROJECT, *args], limit, unseen)
    for line in p.stdout:
        s = ANSI.sub('', line).rstrip()
        if s and not s.startswith(NOISE):
            bad += 'ERROR' in s
            print(s, flush=True)
            if keep is not None:
                keep.append(s)
            if 'Failed to load script' in s and not doomed:
                # A scene without its script waits for ever and keeps everybody else out.
                doomed = threading.Timer(25, p.stop, ['a script does not parse'])
                doomed.daemon = True
                doomed.start()
    p.wait()
    print(f'[godot {time.time() - t:.0f}s, exit {p.returncode}, {bad} error lines]')
    return p.returncode or 0


def newest():
    """When a file of the project was last changed, leaving out what Godot writes itself."""
    top, todo = 0, [PROJECT]
    while todo:
        for e in os.scandir(todo.pop()):
            if e.is_dir(follow_symlinks=False):
                if e.name != '.godot':
                    todo.append(e.path)
            elif not e.name.endswith(('.import', '.uid')):
                top = max(top, e.stat().st_mtime)
        # A file that was taken away changes only its folder, which is no reason to import.
    return top


def bring_in(limit):
    """Import once for everybody who is waiting for it."""
    asked = time.time()
    name = 'import-' + re.sub(r'\W+', '_', str(pathlib.Path(PROJECT).resolve()))[-60:]
    note = LOCKS / (name + '.json')

    def last():
        try:
            return json.loads(note.read_text('utf8'))
        except (OSError, ValueError):
            return {'from': 0, 'code': 1, 'said': []}

    said = False
    while True:
        l = last()
        if l['from'] >= asked:
            print(*l['said'][-40:], '[shared somebody else\'s import]', sep='\n')
            return l['code']
        gate = Lock(name)
        if gate.grab():
            break
        gate.f.close()
        if not said:
            print('[an import is running; the next one is shared by everybody who waits]', flush=True)
            said = True
        if time.time() - asked > 3000:
            sys.exit('gave up waiting for the import')
        time.sleep(0.6)
    try:
        l = last()
        if l['from'] >= asked:
            print(*l['said'][-40:], '[shared somebody else\'s import]', sep='\n')
            return l['code']
        if not l['code'] and newest() < l['from'] - 2:
            print('[nothing has changed since the last import]')
            return 0
        since, out = time.time(), []
        code = run(['--headless', '--import'], limit, keep=out)
        note.write_text(json.dumps({'from': since, 'code': code, 'said': out}), 'utf8')
        return code
    finally:
        gate.drop()


mode, rest = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
limit = int(os.environ.get('NS_LIMIT', 240 if mode == 'shot' else 600))
# An import that is cut short leaves no index behind, so the next one starts from nothing.
IMPORT = 2700
if mode == 'import':
    code = bring_in(IMPORT)
elif mode == 'headless':
    with slot('script', 3):
        code = run(['--headless', '-s', rest[0], '--', *rest[1:]], limit)
elif mode == 'check':
    code = max(run(['--headless', '--check-only', '-s', f], 60) for f in rest)
elif mode == 'shot':
    with slot('godot', N):
        # A script (tests that need a graphics card) gets only its own arguments.
        shot = ['--audio-driver', 'Dummy', '-s', rest[0], '--', *rest[1:]] if rest[0].endswith('.gd') else ['--audio-driver', 'Dummy', rest[0], '--', '--quiet-window', *rest[1:]]
        code = run(shot, limit)
        if code == 0xC0000005:
            print('[Godot fell over; once more, in case it read a file that was being written]', flush=True)
            code = run(shot, limit)
elif mode == 'play':
    code = run([*rest], 86400, unseen=False)
elif mode == 'export':
    kind = rest[0] if rest else 'release'
    out = ROOT / 'builds' / ('NightShift.exe' if kind == 'release' else 'NightShift-debug.exe')
    out.parent.mkdir(exist_ok=True)
    bring_in(IMPORT)
    with alone('godot export'):
        code = run(['--headless', f'--export-{kind}', 'Windows', str(out)], IMPORT)
    print(out, f'{out.stat().st_size >> 20} MB' if out.exists() else 'was not made')
else:
    sys.exit(__doc__)
sys.exit(code)
