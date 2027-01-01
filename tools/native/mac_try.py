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
home = pathlib.Path.home() / 'Library' / 'Application Support' / 'Night Shift'
kept = home / 'logs' / 'godot.log'
plain = lambda t: [re.sub(r'\x1b\[[0-9;]*m', '', l).rstrip() for l in t.splitlines() if l.strip()]
alive = lambda: bool(ask('pgrep', '-f', str(exe)))
for name, args in RUNS.items():
    began, shot = time.time(), out / f'{name}.png'
    p = subprocess.Popen([*start, '--audio-driver', 'Dummy', '--', '--quiet-window', *args, '--shot', str(shot), '--saves', f'/tmp/saves_{name}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    try:
        said = plain(p.communicate(timeout=420)[0])
    except subprocess.TimeoutExpired:
        p.kill()
        said = plain(p.communicate()[0]) + ['never finished']
    again = any('drawing the plain way' in l for l in said)
    if again:
        # It starts again by itself, as another program: wait for that one.
        time.sleep(4)
        while alive() and time.time() - began < 420:
            time.sleep(1)
        if alive():
            said += ['never finished']
            subprocess.run(['pkill', '-9', '-f', str(exe)])
        said += ['---- started again'] + plain(kept.read_text(errors='replace') if kept.exists() else 'no log')
    (out / f'{name}.txt').write_text('\n'.join(said))
    wrong = [l for l in said if re.search(r'ERROR|mvk-error|so a box|never finished', l) and not re.search('at exit|never freed|get_singleton..." is null', l)]
    fine = p.returncode == 0 and shot.exists() and 'never finished' not in said
    bad += not fine
    say(f'{name}: exit {p.returncode}, {time.time() - began:.0f}s, picture {shot.exists()}, {len(wrong)} complaints' + (', started again the plain way' if again else ''))
    for l in [l for l in said if re.search(r'^(Vulkan|Metal|OpenGL)|pictures in', l)][:3]:
        say('     ', l[-150:])
    for w in list(dict.fromkeys(wrong))[:8]:
        say('     ', w[:300])

# As a person starts it: a window of its own, settings and saves where they belong.
# The second time as if it had fallen over the time before: then the Intel half has to come up the plain way.
for name in 'window', 'after_a_fall':
    shutil.rmtree(home, ignore_errors=True)
    if name != 'window':
        home.mkdir()
        (home / 'drawing.txt').write_text('trying')
    subprocess.run(['open', *(['--arch', 'x86_64'] if half else []), '-a', str(app)], check=False)
    time.sleep(25)
    subprocess.run(['screencapture', '-x', str(out / f'{name}_early.png')])
    time.sleep(150)
    say(f'{name}:', 'running' if alive() else 'NOT RUNNING')
    subprocess.run(['screencapture', '-x', str(out / f'{name}.png')])
    say('   asked to quit:', ask('osascript', '-e', 'with timeout of 15 seconds', '-e', 'tell application "Night Shift" to quit', '-e', 'end timeout') or 'yes')
    time.sleep(8)
    say('   afterwards:', 'STILL RUNNING' if alive() else 'gone', sorted(os.listdir(home)) if home.exists() else 'nothing kept')
    if kept.exists():
        shutil.copy(kept, out / f'{name}_log.txt')
        say('     ', *[l for l in plain(kept.read_text(errors='replace')) if l.startswith(('Vulkan', 'Metal', 'OpenGL'))][:1])
    subprocess.run(['pkill', '-f', str(exe)])
    time.sleep(2)
crashes = sorted((pathlib.Path.home() / 'Library/Logs/DiagnosticReports').glob('Night*'))
say('crash reports:', len(crashes))
for c in crashes[:3]:
    shutil.copy(c, out / ('crash_' + c.name.replace(' ', '_') + '.txt'))
sys.exit(bool(bad))
