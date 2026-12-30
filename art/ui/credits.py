"""Writes the people whose recordings are in the game into the credits. Run it again when sounds come or go:

    python art/ui/credits.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'native/ui/screens/credits.json'

clips = json.loads((ROOT / 'audio/outside/sources.json').read_text('utf8')).values()
names = sorted({c['by'] for c in clips}, key=str.lower)
parts = json.loads(OUT.read_text('utf8'))
part = next(p for p in parts if p['head'] == 'Recordings')
part['lines'] = [f'{len(clips)} of them, given away on freesound.org by', ', '.join(names)]
OUT.write_text('[\n' + ',\n'.join('\t' + json.dumps(p, ensure_ascii=False) for p in parts) + '\n]\n', 'utf8', newline='\n')
print(len(clips), 'recordings by', len(names))
