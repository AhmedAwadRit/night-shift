// Reads the written-out tunes and complains about bars that don't add up and
// long notes that fight the chord underneath. Run with: npx tsx tests/tunes.ts
import { NAMES, note, SONGS } from '../src/audio/music';

/** Notes that sit comfortably over each kind of chord, counted up from the root. */
const EASY: Record<string, number[]> = {
  maj7: [0, 2, 4, 6, 7, 9, 11], '6': [0, 2, 4, 6, 7, 9, 11], m7: [0, 2, 3, 5, 7, 9, 10], m9: [0, 2, 3, 5, 7, 9, 10], m6: [0, 2, 3, 5, 7, 9, 11],
  '9': [0, 2, 4, 6, 7, 9, 10], '13': [0, 2, 4, 6, 7, 9, 10], '7b9': [0, 1, 3, 4, 6, 7, 8, 10], m7b5: [0, 2, 3, 5, 6, 8, 10], sus: [0, 2, 5, 7, 9, 10],
};

export function complaints(): string[] {
  const out: string[] = [];
  for (const [id, song] of Object.entries(SONGS)) for (const part of ['A', 'B'] as const) {
    if (song[part].length !== 8) out.push(`${id} ${part}: ${song[part].length} bars`);
    song[part].forEach(([chords, tune], i) => {
      const cs = chords.split(' ');
      let at = 0;
      for (const w of tune.split(' ')) {
        if (w[0] === '-') {
          at += Number(w.slice(1));
          continue;
        }
        const [n, l] = w.split(':');
        const len = Number(l);
        const c = cs[Math.min(cs.length - 1, Math.floor((at / song.bar) * cs.length))];
        const acc = c[1] === '#' ? 1 : c[1] === 'b' ? -1 : 0;
        const kind = c.slice(acc ? 2 : 1);
        if (!EASY[kind]) out.push(`${id} ${part}${i + 1}: no such chord ${c}`);
        else {
          const above = (((note(n) - NAMES[c[0]] - acc) % 12) + 12) % 12;
          if (len >= 2 && !EASY[kind].includes(above)) out.push(`${id} ${part}${i + 1}: ${n} for ${len} over ${c}`);
        }
        const midi = note(n);
        if (midi < 60 || midi > 86) out.push(`${id} ${part}${i + 1}: ${n} is out of range`);
        at += len;
      }
      if (at !== song.bar) out.push(`${id} ${part}${i + 1}: ${at} eighths, not ${song.bar}`);
    });
  }
  return out;
}

if (process.argv[1]?.endsWith('tunes.ts')) console.log(complaints().join('\n') || 'every bar adds up, nothing clashes');
