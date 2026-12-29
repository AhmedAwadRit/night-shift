import type { ProductId } from './data/products';
import type { Need, Species } from './data/species';
import type { Pt } from './nav';
import type { SlotRef } from './shop';

export type GuestState =
  | 'riding' // still on the bus
  | 'entering'
  | 'browsing' // no place at the counter yet
  | 'waiting' // at the counter, has said what they want
  | 'thanking'
  | 'leaving'
  | 'stranded' // the bus went without them
  | 'helping'
  | 'acting' // in the middle of a scene
  | 'gone';

export type Tone = 'ask' | 'hint' | 'thanks' | 'upset' | 'note';

export interface Guest {
  id: number;
  species: Species;
  need: Need;
  /** Their opening line. Everyone uses the same ones. */
  line: string;
  seed: number;
  /** No disguise. */
  open: boolean;
  state: GuestState;
  /** Seconds in this state. */
  t: number;
  x: number;
  z: number;
  heading: number;
  face: number;
  speed: number;
  dist: number;
  path: Pt[];
  /** Counter place, or -1. */
  spot: number;
  says: { text: string; tone: Tone; t: number } | null;
  tries: number;
  harmed: boolean;
  mud: number;
  stepAt: number;
  foot: boolean;
  /** What they are holding. */
  got: ProductId | null;
  mood: 'neutral' | 'happy' | 'upset' | 'worried';
  bus: number;
  delay: number;
  /** Before a stranded guest makes trouble. */
  patience: number;
  look: number;
  seat: boolean;
  act: { t: number; dur: number; x: number; z: number; tube: number; then: 'back' | 'leave'; fired: boolean } | null;
  chore: { step: 'idle' | 'go' | 'fetch' | 'do'; t: number; ref: SlotRef | null } | null;
  /** Decided once per visit: has already bought something on impulse. */
  bought: number;
  flinched: boolean;
}

export type Target =
  | { kind: 'guest'; guest: Guest }
  | { kind: 'slot'; ref: SlotRef }
  | { kind: 'stock' }
  | { kind: 'tube'; i: number }
  | { kind: 'ice'; zone: Zone }
  | { kind: 'board'; x: number }
  | { kind: 'stay' };

export interface Zone {
  kind: 'ice' | 'puddle';
  x: number;
  z: number;
  r: number;
  t: number;
}

export interface Input {
  /** Wanted direction on the floor, length 0..1. */
  mx: number;
  mz: number;
  mop: boolean;
  act: boolean;
  /** Turn through what is in your hands. */
  cycle: number;
  skip: boolean;
}

export type Ev =
  | { e: 'bus-coming'; i: number }
  | { e: 'bus-stop' }
  | { e: 'bus-honk' }
  | { e: 'bus-shut' }
  | { e: 'bus-gone' }
  | { e: 'alight'; g: Guest }
  | { e: 'ask'; g: Guest }
  | { e: 'take'; id: ProductId; ref: SlotRef }
  | { e: 'putback'; id: ProductId; ref: SlotRef | null }
  | { e: 'empty'; ref: SlotRef }
  | { e: 'full' }
  | { e: 'broke' }
  | { e: 'crate'; on: boolean }
  | { e: 'restock'; ref: SlotRef; cost: number }
  | { e: 'ready'; ref: SlotRef }
  | { e: 'refuse'; g: Guest; id: ProductId }
  | { e: 'serve'; g: Guest; id: ProductId; price: number; tip: number; streak: number; perfect: boolean }
  | { e: 'impulse'; g: Guest; id: ProductId; ref: SlotRef; price: number }
  | { e: 'coin'; g: Guest; x: number; z: number; amount: number }
  | { e: 'harm'; g: Guest; id: ProductId | null }
  | { e: 'incident'; g: Guest; species: Species; x: number; z: number }
  | { e: 'tube'; i: number; on: boolean }
  | { e: 'knock'; id: ProductId; ref: SlotRef }
  | { e: 'power'; on: boolean }
  | { e: 'strand'; g: Guest }
  | { e: 'help'; g: Guest }
  | { e: 'walkout'; g: Guest }
  | { e: 'streak-lost'; was: number }
  | { e: 'met'; species: Species }
  | { e: 'learned'; species: Species; need: Need }
  | { e: 'trust'; species: Species; level: number; g: Guest }
  | { e: 'keepsake'; species: Species; g: Guest }
  | { e: 'talk'; g: Guest }
  | { e: 'board' }
  | { e: 'stay' }
  | { e: 'salted' }
  | { e: 'dawn' }
  | { e: 'last-bus' }
  | { e: 'over' };

export interface Tally {
  sales: number;
  tips: number;
  impulse: number;
  coins: number;
  /** Restocking paid for during the night. */
  stock: number;
  served: number;
  total: number;
  perfect: number;
  refused: number;
  harmed: number;
  stranded: number;
  helped: number;
  walkouts: number;
  best: number;
  mopped: number;
}

export interface Goal {
  id: 'nobody-left' | 'first-time' | 'clean-floor';
  name: string;
  /** What happened instead, for the receipt. */
  missed: string;
  done: boolean;
  pay: number;
}

export interface Result {
  night: number;
  tally: Tally;
  goals: Goal[];
  clean: number;
  /** Everything taken, before stock. */
  takings: number;
  bonus: number;
}
