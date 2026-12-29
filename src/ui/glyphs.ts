// Hand-set 9x9 pictures for the five things anybody ever wants.
import type { Need } from '../sim/data/species';
import { h } from './el';

const ART: Record<Need | 'mop' | 'book' | 'swap' | 'pause' | 'hand', string[]> = {
  hungry: ['..#...##.', '#.#.#.###', '#.#.#.###', '#.#.#.###', '.###..##.', '..#....#.', '..#....#.', '..#....#.', '..#....#.'],
  thirsty: ['....#....', '....#....', '...###...', '...###...', '..#####..', '.##.####.', '.##.####.', '.###..##.', '..#####..'],
  freezing: ['....#....', '.#.###.#.', '..#.#.#..', '.#.###.#.', '#########', '.#.###.#.', '..#.#.#..', '.#.###.#.', '....#....'],
  sore: ['......##.', '.....####', '....##.##', '...##.##.', '..##.##..', '.##.##...', '##.##....', '####.....', '.##......'],
  bored: ['.........', '.#######.', '#.......#', '#.#.#.#.#', '#.......#', '#########', '#########', '.##...##.', '..#...#..'],
  mop: ['.......##', '......##.', '.....##..', '....##...', '...##....', '.####....', '######...', '#####....', '#.#.#....'],
  book: ['.........', '####.####', '#..###..#', '#...#...#', '#...#...#', '#...#...#', '#..###..#', '####.####', '.........'],
  swap: ['..#......', '.##......', '########.', '.##......', '..#..#...', '.....##..', '.########', '.....##..', '.....#...'],
  pause: ['.........', '.###.###.', '.###.###.', '.###.###.', '.###.###.', '.###.###.', '.###.###.', '.###.###.', '.........'],
  hand: ['...#.....', '...#.....', '...#.#.#.', '...#.#.#.', '.#.#.#.#.', '.#######.', '..######.', '..#####..', '...####..'],
};

const cache = new Map<string, string>();

/** One-colour picture as a data URL. */
export function glyph(id: keyof typeof ART, colour: string): string {
  const k = id + colour;
  let v = cache.get(k);
  if (!v) {
    const c = document.createElement('canvas');
    c.width = c.height = 9;
    const g = c.getContext('2d')!;
    g.fillStyle = colour;
    ART[id].forEach((row, y) => [...row].forEach((ch, x) => ch === '#' && g.fillRect(x, y, 1, 1)));
    cache.set(k, (v = c.toDataURL()));
  }
  return v;
}

export const glyphImg = (id: keyof typeof ART, colour = '#0d1f1b', cls = 'glyph'): HTMLImageElement => h('img', { src: glyph(id, colour), alt: '', class: cls, draggable: 'false' });
