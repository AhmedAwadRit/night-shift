"""Run a Blender script in the background, three at a time across everybody.

    python tools/native/bl.py [--blend file.blend] [--mpfb] script.py [args for the script]

--mpfb turns on the human-body add-on. The script finds art/lib on its import path
and its own arguments in sys.argv after '--'. Exits with the script's own result.

Render with Cycles (processor) or Workbench. EEVEE crashes on this machine's driver."""
import os
import subprocess
import sys
import time

from turns import ROOT, slot

BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
a = sys.argv[1:]
blend, addons = [], []
while a and a[0].startswith('--'):
    k = a.pop(0)
    if k == '--blend':
        blend = [os.path.abspath(a.pop(0))]
    elif k == '--mpfb':
        addons = ['--python-expr', "import bpy; bpy.ops.preferences.addon_enable(module='bl_ext.blender_org.mpfb')"]
    else:
        sys.exit(f'unknown option {k}')
if not a:
    sys.exit(__doc__)
env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(ROOT / 'art' / 'lib'), os.environ.get('PYTHONPATH', '')]), PYTHONIOENCODING='utf-8')
cmd = [BLENDER, *blend, '--background', '--factory-startup', *addons, '--python-use-system-env', '--python-exit-code', '3', '--python', os.path.abspath(a[0]), '--', *a[1:]]
with slot('blender', int(os.environ.get('NS_BLENDER', 3))):
    t = time.time()
    p = subprocess.Popen(cmd, env=env, cwd=os.getcwd(), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    for line in p.stdout:
        s = line.rstrip()
        # Blender talks a lot. Keep what a person would want to read.
        if s and not s.startswith(('Blender 5', 'Fra:', 'Read blend', 'Blender quit', 'INFO: Draco', 'Info: Saved', 'Saved:', 'Time:', 'glTF export', '00:0', '[INFO ] services.locationservice', 'Modules Installed')) and '| INFO: ' not in s:
            print(s, flush=True)
    p.wait()
    print(f'[blender {time.time() - t:.0f}s, exit {p.returncode}]')
sys.exit(p.returncode)
