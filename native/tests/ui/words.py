"""python native/tests/ui/words.py [-v]

Every word the browser version's interface can show has to be somewhere in the native one: in the interface itself, or
in the data it reads. Pulls every string out of the TypeScript, leaves out what is markup, sound or key names, and looks
for the rest. What was changed on purpose stands in CHANGED, with what it became and why. Exits with 1 if anything is
missing."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCES = sorted((ROOT / 'src/ui').glob('*.ts')) + [ROOT / 'src/coach.ts', ROOT / 'src/game.ts']

# Browser words -> (what stands there now, why). The new words must be found natively.
CHANGED = {
    'Leave for the title screen. Tonight starts again next time': ('Tonight starts again next time', 'the second sentence stands under the first, smaller'),
    ' right first time  +': ('right first time', 'the sum it is worth is printed beside it'),
    'Q  next item': ('next item', 'the key is drawn, from whatever it is bound to'),
}
# Nobody sees these.
NOT_WORDS = {
    # Key caps: natively drawn from whatever an action is bound to.
    'Enter', 'WASD',
    # What a screen reader is told about a page, and a message for whoever writes the program.
    ' of 3', 'A note from Odete', 'Receipt for night ', 'no night', 'Before the shift', 'Name on the sign',
    # The names of a style and of a style's function.
    'warn notch', 'translate(',
}


def strings(src):
    """Quoted text and the fixed parts of templates, without comments."""
    src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
    src = re.sub(r'(?m)(?<![:\'"`])//.*$', '', src)
    src = re.sub(r'(?m)^import .*$', '', src)
    # Names of styles and of elements.
    src = re.sub(r"\bclass:\s*(?:'[^'\n]*'|`[^`]*`)", '', src)
    src = re.sub(r"(?:className|querySelector(?:All)?(?:<\w+>)?|matchMedia)\s*(?:=|\()\s*(?:'[^'\n]*'|`[^`]*`)", '', src)
    src = re.sub(r"\bh\('\w+'", '', src)
    for m in re.finditer(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`", src):
        s = next(g for g in m.groups() if g is not None)
        if m.group(3) is not None:
            # A template may hold another one, inside ${ }. Take that first, then what is around it.
            yield from strings(' '.join(re.findall(r'\$\{(.*?)\}', s, flags=re.S)))
            for part in re.split(r'\$\{(?:[^{}]|\{[^{}]*\})*\}', s):
                yield part
        else:
            yield s


def is_words(s):
    s = s.strip()
    if len(s) < 2 or not re.search(r'[A-Za-z]{2}', s):
        return False
    if re.search(r'[{}<>;=]|^\.|^#|^https?:|^[a-z-]+:|\bvar\(|px\b|deg\b', s):
        return False
    # Class names, ids, sounds, keys: one lower-case word, or several with dashes and dots.
    if re.fullmatch(r'[a-z0-9_.:-]+( [a-z0-9_.-]+)?', s) and ' ' not in s.replace('  ', ' ').strip():
        return False
    if re.fullmatch(r'[A-Z][A-Za-z]*(Up|Down|Left|Right|Lock)?', s) and s in {
            'Escape', 'Space', 'Tab', 'KeyE', 'KeyR', 'KeyQ', 'KeyM', 'KeyN', 'KeyP', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ShiftLeft', 'ShiftRight', 'Shift', 'Esc'}:
        return False
    return True


def plain(s):
    """One kind of apostrophe, no marks, no doubled spaces: the same words can be set in different ways."""
    s = s.replace('%%', ' ').replace('% ', ' ').replace('’', "'").replace('‘', "'").replace('\\n', ' ').replace('\\', '')
    return re.sub(r'\s+', ' ', re.sub(r'\[/?b\]|\{\w+\}|%0?\d*\.?\d*[sdf]|%%', ' ', s)).strip().lower()


def native():
    """Everything written in the native interface, its data and the rules' own words."""
    out = []
    for p in list((ROOT / 'native/ui').rglob('*.gd')) + list((ROOT / 'native/sim').glob('*.gd')):
        out += [m.group(1) for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"', p.read_text('utf8'))]
    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            for k, q in v.items():
                walk(q)
        elif isinstance(v, list):
            for q in v:
                walk(q)
    for p in list((ROOT / 'native/data').glob('*.json')) + list((ROOT / 'native/ui').rglob('*.json')):
        walk(json.loads(p.read_text('utf8')))
    return out


def main():
    have = [plain(s) for s in native()]
    blob = '\n'.join(have)
    missing = []
    seen = 0
    for p in SOURCES:
        for s in dict.fromkeys(strings(p.read_text('utf8'))):
            if not is_words(s) or s in NOT_WORDS or re.fullmatch(r'[a-z]+[A-Z]\w*', s):
                continue
            want = CHANGED[s][0] if s in CHANGED else s
            k = plain(want).strip(' .,:·')
            if len(k) < 2:
                continue
            seen += 1
            if k not in blob:
                missing.append((p.relative_to(ROOT).as_posix(), s))
            elif '-v' in sys.argv:
                print('ok      ', s)
    for f, s in missing:
        print('missing ', f, repr(s))
    print(seen, 'pieces of text,', len(missing), 'missing')
    return 1 if missing else 0


sys.exit(main())
