"""Build the Windows program from the last commit, never from half-finished files, and try it.

    python tools/native/demo.py COPY_FOLDER [--no-try]

COPY_FOLDER is a git worktree that holds only native/ (made once with `git worktree add
--detach --no-checkout` and `git sparse-checkout set native`). The result is
builds/NightShift.exe. It is then copied to an empty folder and run there by itself, on the
unseen desktop: title, day and a night with the bot. Pictures land beside it."""
import os
import pathlib
import re
import shutil
import subprocess
import sys

from turns import ROOT, start

copy = pathlib.Path(sys.argv[1])
git = lambda *a, at=copy: subprocess.run(['git', *a], cwd=at, check=True, capture_output=True, text=True).stdout.strip()
git('checkout', '-q', '--force', '--detach', git('rev-parse', 'refs/heads/native', at=ROOT))
print('building', git('log', '-1', '--format=%h %s')[:100], flush=True)
r = subprocess.run([sys.executable, 'tools/native/gd.py', 'export', 'release'], cwd=ROOT, env=dict(os.environ, NS_PROJECT=str(copy / 'native')))
if r.returncode or '--no-try' in sys.argv:
    sys.exit(r.returncode)
bare = copy.parent / 'try'
shutil.rmtree(bare, ignore_errors=True)
bare.mkdir()
exe = shutil.copy2(ROOT / 'builds' / 'NightShift.exe', bare)
bad = 0
for name, args in {'title': ['--title', '--after', '4'], 'fresh': ['--fresh', '--until', 'note', '--after', '1'], 'day': ['--day', '3', '--after', '3'], 'night1': ['--night', '1', '--bot', 'good', '--after', '30'], 'night6': ['--night', '6', '--seed', '3', '--bot', 'good', '--after', '52']}.items():
    p = start([exe, '--audio-driver', 'Dummy', '--', '--quiet-window', *args, '--shot', str(bare / f'{name}.png'), '--saves', str(bare / f'saves_{name}')], 150, True, cwd=str(bare))
    said = [re.sub(r'\x1b\[[0-9;]*m', '', l).rstrip() for l in p.stdout]
    p.wait()
    wrong = [s for s in said if 'ERROR' in s or 'so a box' in s]
    bad += len(wrong) + (p.returncode != 0)
    print(f'{name}: exit {p.returncode}, {len(wrong)} complaints, picture {(bare / f"{name}.png").exists()}', *wrong[:6], sep='\n   ', flush=True)
sys.exit(bool(bad))
