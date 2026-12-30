"""Commit your own files, and only those, without tripping over anybody else.

    python tools/native/save.py "What changed, in plain words" path [path ...]

Name the folders or files you own. Never pushes."""
import subprocess
import sys

from turns import CO_AUTHOR, ROOT, alone

if len(sys.argv) < 3:
    sys.exit(__doc__)
msg, paths = sys.argv[1], sys.argv[2:]
git = lambda *a: subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
with alone('git'):
    if git('branch', '--show-current').stdout.strip() != 'native':
        sys.exit('not on the native branch, so nothing was saved')
    r = git('add', '-A', '--', *paths)
    if r.returncode:
        sys.exit(r.stderr)
    if not git('diff', '--cached', '--name-only', '--', *paths).stdout.strip():
        sys.exit('nothing new to save there')
    r = git('commit', '-m', f'{msg}\n\n{CO_AUTHOR}', '--', *paths)
    print((r.stdout or r.stderr).strip().splitlines()[0])
    sys.exit(r.returncode)
