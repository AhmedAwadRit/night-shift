"""Renders of the original code that the family scripts are built on.

    python audio/make/lines.py <scratch folder> [effects|treads|speech|birds ...]
    python audio/make/lines.py <scratch folder> whole        five scenes and two nights from end to
                                                             end, to measure the native mix against

Everything lands in <scratch folder>/orig, which is what NS_ORIG should point at."""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')).replace('\\', '/')
SECS = {'keepsake': 5, 'dawn': 5.5, 'reveal': 5, 'bus-in': 4.6, 'bus-out': 5, 'start': 3, 'trust': 3.4, 'streak': 3, 'incident-frost': 3.2, 'incident-signal': 2.4, 'incident-fossil': 3, 'incident-statue': 2.6, 'incident-beetroot': 2.6, 'incident-pigeons': 2.4, 'incident-reservoir': 2.8, 'incident-moth': 2.4, 'strand': 2.4, 'learned': 2.4, 'power-on': 2, 'power-off': 2, 'open-up': 1.8, 'chime': 2, 'perfect': 2.2, 'help': 2, 'ready': 1.6, 'buy': 1.4, 'sell': 1.4, 'till': 1.2, 'honk': 1.4, 'bus-stop': 2.4, 'bus-shut': 1.6}
# What the terminus says to nobody. It is spoken in vowels, like everybody else.
CALLS = ['the number seven to the reservoir', 'is now boarding at stand three', 'please keep hold of your belongings', 'the last service to lampworks', 'will not be calling at the coldstores', 'would the owner of the blue suitcase', 'come back to the information desk', 'this is a final announcement']


def render(scratch, jobs):
    os.makedirs(f'{scratch}/orig', exist_ok=True)
    f = f'{scratch}/jobs_lines.json'
    json.dump(jobs, open(f, 'w'))
    return subprocess.run(['node', f'{ROOT}/audio/browser/render.mjs', f, f'{scratch}/orig', scratch, '5231']).returncode


def main():
    scratch = sys.argv[1].rstrip('/\\').replace('\\', '/')
    want = sys.argv[2:] or ['effects', 'treads', 'speech', 'birds']
    known = f'{scratch}/orig/facts.json'
    if not os.path.exists(known):
        # The page tells what there is before it does anything. One short sound is enough to ask.
        render(scratch, [{'id': 'first', 'kind': 'sfx', 'name': 'till', 'secs': 1}])
    facts = json.load(open(known, encoding='utf-8'))
    jobs = []
    if 'effects' in want:
        for name in facts['sfx']:
            for k in range(1, 5):
                jobs.append({'id': f'ref/dry/{name}.{k}', 'kind': 'sfx', 'name': name, 'secs': SECS.get(name, 1.0), 'seed': k})
            jobs.append({'id': f'ref/room/{name}.1', 'kind': 'sfx', 'name': name, 'secs': SECS.get(name, 1.0) + 0.6, 'seed': 1, 'room': True})
        for step in range(13):
            jobs.append({'id': f'ref/room/perfect-{step}', 'kind': 'sfx', 'name': 'perfect', 'secs': 2.4, 'seed': 1, 'room': True, 'o': {'step': step}})
    if 'treads' in want:
        for sp in facts['ids']:
            for k in range(1, 9):
                jobs.append({'id': f'ref/tread/{sp}.{k}', 'kind': 'tread', 'sp': sp, 'secs': 0.45, 'seed': k})
    if 'speech' in want:
        for i, text in enumerate(CALLS):
            for v in (3, 11):
                jobs.append({'id': f'ref/call/{i}.{v}', 'kind': 'speak', 'sp': 'person', 'text': text, 'voice': v, 'secs': 2.6})
    if 'birds' in want:
        jobs.append({'id': 'ref/now/birds', 'kind': 'now', 'what': 'birds', 'args': [1.0], 'secs': 25, 'seed': 3, 'room': True})
    if 'whole' in want:
        for sc, more, secs in [('title', {'door': 0.0}, 64), ('dawn', {'dawn': 0.8}, 50), ('day', {}, 50), ('ending', {}, 60), ('night', {'night': 1}, 30)]:
            jobs.append({'id': f'ref/scene/{sc}', 'kind': 'scene', 'scene': sc, 'secs': secs, 'seed': 4, **more})
        for n in (4, 8):
            jobs.append({'id': f'ref/night/{n}', 'kind': 'night', 'night': n, 'secs': 300, 'seed': 2})
    sys.exit(render(scratch, jobs))


main()
