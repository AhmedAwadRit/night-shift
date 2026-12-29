// The timetable: which buses run on which night, and who tends to be on them.
import { Rng } from '../rng';
import { PRODUCTS } from './products';
import { LINES, SPECIES, type Need, type Species } from './species';

export type RouteId = 'n1' | 'n12' | 'n4' | 'n7' | 'n22' | 'n9' | 'n15' | 'n20';

export interface Route {
  id: RouteId;
  no: string;
  name: string;
  night: number;
  mix: Partial<Record<Species, number>>;
}

export const ROUTES: Record<RouteId, Route> = {
  n1: { id: 'n1', no: 'N1', name: 'TOWN CENTRE', night: 1, mix: { person: 1 } },
  n12: { id: 'n12', no: 'N12', name: 'LAMP WORKS', night: 2, mix: { moth: 0.75, person: 0.25 } },
  n4: { id: 'n4', no: 'N4', name: 'RESERVOIR', night: 3, mix: { reservoir: 0.75, person: 0.25 } },
  n7: { id: 'n7', no: 'N7', name: 'ALLOTMENTS', night: 4, mix: { beetroot: 0.75, person: 0.25 } },
  n22: { id: 'n22', no: 'N22', name: 'BUS DEPOT', night: 5, mix: { pigeons: 0.75, person: 0.25 } },
  n9: { id: 'n9', no: 'N9', name: 'COLD STORES', night: 6, mix: { frost: 0.75, person: 0.25 } },
  n15: { id: 'n15', no: 'N15', name: 'MUSEUM', night: 7, mix: { statue: 0.45, fossil: 0.45, person: 0.1 } },
  n20: { id: 'n20', no: 'N20', name: 'RADIO MAST', night: 8, mix: { signal: 0.8, person: 0.2 } },
};

export interface Passenger {
  species: Species;
  need: Need;
  line: string;
  /** Picks the disguise. */
  seed: number;
  /** Trusts the shop enough not to bother with the coat. */
  open: boolean;
}

export interface BusPlan {
  route: Route;
  /** Seconds the doors stay open. */
  dwell: number;
  /** Quiet time before it turns up. */
  gap: number;
  pax: Passenger[];
}

/** Passengers per bus, night by night. */
const SHAPE: number[][] = [
  [1, 2, 1, 3],
  [2, 2, 3, 3],
  [2, 2, 3, 3, 3],
  [2, 3, 3, 3, 3],
  [3, 3, 3, 3, 4],
  [3, 3, 4, 3, 4],
  [3, 4, 3, 4, 4],
  [3, 3, 4, 4, 4, 4],
  [3, 4, 4, 4, 4, 4],
];

/** Route order, night by night. After these, the board is drawn at random. */
const RUN: RouteId[][] = [
  ['n1', 'n1', 'n1', 'n1'],
  ['n1', 'n12', 'n1', 'n12'],
  ['n12', 'n4', 'n1', 'n4', 'n12'],
  ['n4', 'n7', 'n12', 'n7', 'n1'],
  ['n7', 'n22', 'n4', 'n22', 'n12'],
  ['n22', 'n9', 'n7', 'n9', 'n4'],
  ['n9', 'n15', 'n12', 'n15', 'n22'],
  ['n15', 'n20', 'n4', 'n20', 'n9', 'n7'],
];

export const shapeOf = (night: number): number[] => {
  const s = [...SHAPE[Math.min(night, SHAPE.length) - 1]];
  // Past the campaign the buses slowly fill up.
  for (let i = SHAPE.length; i < night - 3 && i < 20; i++) s[i % s.length] = Math.min(6, s[i % s.length] + 1);
  return s;
};

/** Which meanings can be asked for, given what the supplier sells by now. */
export function needsOf(sp: Species, night: number): Need[] {
  return (Object.keys(SPECIES[sp].wants) as Need[]).filter((n) => {
    const w = SPECIES[sp].wants[n]!;
    return PRODUCTS[w.item].night <= night && (w.from ?? 1) <= night;
  });
}

export function dwellFor(night: number, pax: number): number {
  const n = Math.min(night, 14);
  return Math.round(24 - n * 0.6 + pax * (15.5 - n * 0.45));
}

/** Deals every species' needs from its own shuffled pile, so nothing repeats three times running. */
export class Deck {
  private piles = new Map<Species, Need[]>();
  private lines = new Map<Need, string[]>();
  constructor(private rng: Rng, private night: number) {}

  need(sp: Species): Need {
    let p = this.piles.get(sp);
    if (!p?.length) this.piles.set(sp, (p = this.rng.shuffle(needsOf(sp, this.night))));
    return p.pop()!;
  }

  line(n: Need): string {
    let p = this.lines.get(n);
    if (!p?.length) this.lines.set(n, (p = this.rng.shuffle([...LINES[n]])));
    return p.pop()!;
  }
}

const OPENING: ([Need, string] | undefined)[][] = [
  [['hungry', 'I could eat.']],
  [['freezing', 'Bit cold tonight.'], ['bored', 'Something for the journey?']],
  [['hungry', 'I could eat.']],
  [['thirsty', 'I\'m parched.'], ['bored', 'Long ride ahead.'], ['bored', 'Two hours on that bus.']],
];

export function planNight(night: number, rng: Rng, trust: (s: Species) => number): BusPlan[] {
  const deck = new Deck(rng, night);
  const shape = shapeOf(night);
  const live = (Object.values(ROUTES) as Route[]).filter((r) => r.night <= night);
  // After the introductions, the routes you know least about run most often.
  const pickRoute = (not: RouteId | null): RouteId => {
    const w: Partial<Record<RouteId, number>> = {};
    for (const r of live) {
      if (r.id === not || r.id === 'n1') continue;
      const reg = (Object.keys(r.mix) as Species[]).filter((s) => s !== 'person');
      w[r.id] = 0.35 + Math.max(...reg.map((s) => 3 - trust(s)));
    }
    return rng.weighted(w);
  };
  const run: RouteId[] = night <= RUN.length ? RUN[night - 1] : [];
  if (!run.length) for (let i = 0; i < shape.length; i++) run.push(i === 0 && rng.chance(0.5) ? 'n1' : pickRoute(run[i - 1] ?? null));
  const met = (Object.keys(SPECIES) as Species[]).filter((s) => SPECIES[s].night <= night);

  return shape.map((n, b) => {
    const route = ROUTES[run[b]];
    let who: Species[];
    if (night === 1) who = ([['person'], ['person', 'person'], ['moth'], ['person', 'moth', 'person']] as Species[][])[b];
    else {
      who = [];
      for (let i = 0; i < n; i++) {
        // From the fifth night on, other people's regulars change buses here.
        const stray = night >= 5 ? 0.28 : night >= 3 && route.id === 'n1' ? 0.35 : route.id === 'n1' && night === 2 ? 0.3 : 0;
        who.push(rng.chance(stray) ? rng.pick(met) : rng.weighted(route.mix));
      }
      // A route always carries at least one of the people it is known for.
      const main = (Object.entries(route.mix) as [Species, number][]).filter(([s]) => s !== 'person').map(([s]) => s);
      if (main.length && !who.some((w) => main.includes(w))) who[rng.int(who.length)] = rng.pick(main);
    }
    const pax = who.map((species, i): Passenger => {
      // The first night makes its point with the same three words said twice.
      const told = night === 1 ? OPENING[b]?.[i] : undefined;
      const need = told?.[0] ?? deck.need(species);
      return {
        species,
        need,
        line: told?.[1] ?? deck.line(need),
        seed: rng.int(100000),
        open: species !== 'person' && trust(species) >= 3 && rng.chance(0.65),
      };
    });
    return { route, pax, dwell: dwellFor(night, pax.length), gap: b === 0 ? (night === 1 ? 26 : 22) : Math.max(13, 20 - night * 0.6) };
  });
}
