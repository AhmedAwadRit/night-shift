"""Try the Mac version the way it is handed out. Runs on a Mac:

    python3 tools/native/mac_try.py NightShift-Mac.dmg OUT [x86_64]

Opens the disk image, copies the game to Applications, plays it unseen with the bot and takes
pictures, then once more in a real window. With x86_64 the Intel half is run, on an Apple chip
through Rosetta. What was said and how long it took is written to OUT/report.txt."""
import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import time

dmg, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
half = sys.argv[3] if len(sys.argv) > 3 else ''
out.mkdir(parents=True, exist_ok=True)
report = open(out / 'report.txt', 'w')


def say(*a):
    print(*a, flush=True)
    print(*a, file=report, flush=True)


def ask(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


app = pathlib.Path('/Applications/Night Shift.app')
mount = pathlib.Path('/Volumes/Night Shift')
say(platform.mac_ver()[0], platform.machine(), half or 'as it comes', ask('sysctl', '-n', 'machdep.cpu.brand_string'))
say(ask('bash', '-c', "system_profiler SPDisplaysDataType | grep -E 'Chipset|Metal|Vendor' | tr -s ' '"))
subprocess.run(['hdiutil', 'attach', '-nobrowse', '-readonly', dmg], check=True, stdout=subprocess.DEVNULL)
say('on the disk:', sorted(os.listdir(mount)))
shutil.rmtree(app, ignore_errors=True)
subprocess.run(['ditto', str(mount / app.name), str(app)], check=True)
shutil.copy(mount / '.DS_Store', out / 'window.bin') if (mount / '.DS_Store').exists() else None
subprocess.run(['hdiutil', 'detach', '-quiet', str(mount)])
say('signature:', ask('codesign', '--verify', '--deep', '--strict', '--verbose=1', str(app)))
exe = next((app / 'Contents' / 'MacOS').iterdir())
start = (['arch', '-x86_64'] if half else []) + [str(exe)]
bad = 0
RUNS = {
    'title': ['--title', '--after', '4'],
    'fresh': ['--fresh', '--until', 'note', '--after', '1'],
    'day': ['--day', '3', '--after', '3'],
    'night1': ['--night', '1', '--bot', 'decent', '--after', '30'],
    'serving': ['--night', '5', '--bot', 'expert', '--fast', '2', '--until', 'serve', '--after', '25'],
    'receipt': ['--night', '3', '--bot', 'decent', '--fast', '6', '--until', 'receipt', '--after', '5'],
}
for name, args in RUNS.items():
    began = time.time()
    p = subprocess.Popen([*start, '--audio-driver', 'Dummy', '--', '--quiet-window', *args, '--shot', str(out / f'{name}.png'), '--saves', f'/tmp/saves_{name}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    try:
        text = p.communicate(timeout=420)[0]
    except subprocess.TimeoutExpired:
        p.kill()
        text = p.communicate()[0] + '\nnever finished'
    said = [re.sub(r'\x1b\[[0-9;]*m', '', l).rstrip() for l in text.splitlines() if l.strip()]
    (out / f'{name}.txt').write_text('\n'.join(said))
    wrong = [s for s in said if re.search(r'ERROR|mvk-error|so a box|never finished', s) and 'leaked at exit' not in s and 'never freed' not in s]
    fine = p.returncode == 0 and (out / f'{name}.png').exists()
    bad += not fine
    say(f'{name}: exit {p.returncode}, {time.time() - began:.0f}s, picture {(out / f"{name}.png").exists()}, {len(wrong)} complaints')
    if name == 'title':
        say('  ', *[s for s in said if re.search(r'Vulkan|Metal|OpenGL|MoltenVK', s)][:4], sep='\n   ')
    for w in list(dict.fromkeys(wrong))[:8]:
        say('     ', w[:300])

# As a person starts it: a window of its own, settings and saves where they belong.
home = pathlib.Path.home() / 'Library' / 'Application Support' / 'Night Shift'
shutil.rmtree(home, ignore_errors=True)
subprocess.run(['open', *(['--arch', 'x86_64'] if half else []), '-a', str(app)], check=False)
time.sleep(40)
say('in a window:', 'running' if ask('pgrep', '-f', str(exe)) else 'NOT RUNNING')
subprocess.run(['screencapture', '-x', str(out / 'window.png')])
say('asked to quit:', ask('osascript', '-e', 'with timeout of 15 seconds', '-e', 'tell application "Night Shift" to quit', '-e', 'end timeout') or 'yes')
time.sleep(5)
say('afterwards:', 'STILL RUNNING' if ask('pgrep', '-f', str(exe)) else 'gone', sorted(os.listdir(home)) if home.exists() else 'nothing kept')
log = home / 'logs' / 'godot.log'
if log.exists():
    shutil.copy(log, out / 'window_log.txt')
subprocess.run(['pkill', '-f', str(exe)])
crashes = sorted((pathlib.Path.home() / 'Library/Logs/DiagnosticReports').glob('Night*'))
say('crash reports:', len(crashes))
for c in crashes[:3]:
    shutil.copy(c, out / ('crash_' + c.name.replace(' ', '_') + '.txt'))
sys.exit(bool(bad))
