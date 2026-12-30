// Everything a night knows, as one long row of numbers. native/tests/sim/state.gd lists the same
// things in the same order, so the two rows can be compared without agreeing on anything else.
import { createHash } from 'node:crypto';
import { PRODUCT_IDS } from '../../../src/sim/data/products';
import { SPECIES_IDS } from '../../../src/sim/data/species';
import type { Bot } from '../../../src/sim/bot';
import type { Night } from '../../../src/sim/night';
import type { Guest, Target } from '../../../src/sim/types';

const STATES = ['riding', 'entering', 'browsing', 'waiting', 'thanking', 'leaving', 'stranded', 'helping', 'acting', 'gone'];
const MOODS = ['neutral', 'happy', 'upset', 'worried'];
const TONES = ['ask', 'hint', 'thanks', 'upset', 'note'];
const CHORES = ['idle', 'go', 'fetch', 'do'];
const PHASES = ['shift', 'dawn', 'last', 'over'];
const BUSES = ['away', 'coming', 'open', 'shut', 'leaving', 'done'];
const KINDS = ['guest', 'slot', 'stock', 'tube', 'ice', 'board', 'stay'];
export const TALLY = ['sales', 'tips', 'impulse', 'coins', 'stock', 'served', 'total', 'perfect', 'refused', 'harmed', 'stranded', 'helped', 'walkouts', 'best', 'mopped'] as const;

const said = new Map<string, number>();
/** A sentence as a number: the first 48 bits of its MD5. */
function voice(text: string): number {
  let k = said.get(text);
  if (k === undefined) said.set(text, (k = parseInt(createHash('md5').update(text).digest('hex').slice(0, 12), 16)));
  return k;
}

/** A name comes in pieces, which nobody puts together unless they want to read it. */
export type Put = (name: string, v: number | boolean, of?: number, part?: string, i?: number) => void;

export function state(n: Night, b: Bot | null, put: Put): void {
  // The rules keep some of this to themselves. A test is allowed to look.
  const p = n as unknown as Record<string, any>;
  const at = (g: Guest | null) => g?.id ?? 0;
  const thing = (name: string, t: Target | null) => {
    put(name, t ? KINDS.indexOf(t.kind) : -1, undefined, '.kind');
    put(name, !t ? 0 : t.kind === 'guest' ? t.guest.id : t.kind === 'slot' ? n.slots.indexOf(t.ref) : t.kind === 'tube' ? t.i : t.kind === 'ice' ? n.zones.indexOf(t.zone) : t.kind === 'board' ? t.x : 0, undefined, '.which');
  };
  const way = (name: string, path: number[][], of?: number) => {
    put(name, path.length, of, '.path.length');
    for (let i = 0; i < path.length; i++) {
      put(name, path[i][0], of, '.path.x', i);
      put(name, path[i][1], of, '.path.z', i);
    }
  };
  put('t', n.t);
  put('clock', n.clock);
  put('power', n.power);
  put('dark', p.dark);
  put('dawn', n.dawn);
  put('phase', PHASES.indexOf(n.phase));
  put('streak', n.streak);
  put('seq', p.seq);
  put('rng', p.rng.s >>> 0);
  put('money', n.save.money);
  const u = n.bus;
  put('bus.i', u.i);
  put('bus.phase', BUSES.indexOf(u.phase));
  put('bus.t', u.t);
  put('bus.left', u.left);
  put('bus.dwell', u.dwell);
  put('bus.honked', u.honked);
  put('bus.wait', u.wait);
  const c = n.clerk;
  put('clerk.x', c.x);
  put('clerk.z', c.z);
  put('clerk.vx', c.vx);
  put('clerk.vz', c.vz);
  put('clerk.heading', c.heading);
  put('clerk.speed', c.speed);
  put('clerk.dist', c.dist);
  put('clerk.mopping', c.mopping);
  put('clerk.crate', c.crate);
  put('clerk.shoes', c.shoes);
  put('clerk.stepAt', c.stepAt);
  put('clerk.foot', c.foot);
  put('clerk.slide', c.slide);
  put('clerk.outside', c.outside);
  put('clerk.stall', c.stall);
  put('clerk.hands', c.hands.length);
  for (const [i, id] of c.hands.entries()) put('clerk.hands', PRODUCT_IDS.indexOf(id), i);
  way('clerk', c.path);
  thing('clerk.then', c.then);
  thing('clerk.target', c.target);
  for (const k of TALLY) put('tally.', n.tally[k], undefined, k);
  for (const [i, v] of n.tubes.entries()) put('tube', v, i);
  for (const [i, g] of n.spots.entries()) put('spot', at(g), i);
  for (const [i, s] of p.seats.entries()) put('seat', at(s.by), i);
  put('zones', n.zones.length);
  for (const [i, o] of n.zones.entries()) {
    put('zone', o.kind === 'ice', i, '.ice');
    put('zone', o.x, i, '.x');
    put('zone', o.z, i, '.z');
    put('zone', o.r, i, '.r');
    put('zone', o.t, i, '.t');
  }
  for (const [i, s] of n.slots.entries()) {
    put('slot', s.state.product ? PRODUCT_IDS.indexOf(s.state.product) : -1, i, '.product');
    put('slot', s.state.qty, i, '.qty');
    put('slot', p.brew.get(s) ?? 0, i, '.brew');
  }
  put('guests', n.guests.length);
  for (const g of n.guests) {
    put('guest', g.id, g.id, '.id');
    put('guest', SPECIES_IDS.indexOf(g.species), g.id, '.species');
    put('guest', STATES.indexOf(g.state), g.id, '.state');
    put('guest', g.t, g.id, '.t');
    put('guest', g.x, g.id, '.x');
    put('guest', g.z, g.id, '.z');
    put('guest', g.heading, g.id, '.heading');
    put('guest', g.face, g.id, '.face');
    put('guest', g.speed, g.id, '.speed');
    put('guest', g.dist, g.id, '.dist');
    put('guest', g.spot, g.id, '.spot');
    put('guest', g.says ? TONES.indexOf(g.says.tone) : -1, g.id, '.says');
    put('guest', g.says?.t ?? 0, g.id, '.says.t');
    put('guest', g.says ? voice(g.says.text) : 0, g.id, '.says.text');
    put('guest', g.tries, g.id, '.tries');
    put('guest', g.harmed, g.id, '.harmed');
    put('guest', g.mud, g.id, '.mud');
    put('guest', g.stepAt, g.id, '.stepAt');
    put('guest', g.foot, g.id, '.foot');
    put('guest', g.got ? PRODUCT_IDS.indexOf(g.got) : -1, g.id, '.got');
    put('guest', MOODS.indexOf(g.mood), g.id, '.mood');
    put('guest', g.bus, g.id, '.bus');
    put('guest', g.delay, g.id, '.delay');
    put('guest', g.patience, g.id, '.patience');
    put('guest', g.look, g.id, '.look');
    put('guest', g.seat, g.id, '.seat');
    put('guest', g.open, g.id, '.open');
    put('guest', g.bought, g.id, '.bought');
    put('guest', g.flinched, g.id, '.flinched');
    put('guest', p.rolled.get(g.id)?.size ?? 0, g.id, '.tempted');
    way('guest', g.path, g.id);
    put('guest', !!g.act, g.id, '.act');
    if (g.act) {
      put('guest', g.act.t, g.id, '.act.t');
      put('guest', g.act.dur, g.id, '.act.dur');
      put('guest', g.act.x, g.id, '.act.x');
      put('guest', g.act.z, g.id, '.act.z');
      put('guest', g.act.tube, g.id, '.act.tube');
      put('guest', g.act.then === 'leave', g.id, '.act.leave');
      put('guest', g.act.fired, g.id, '.act.fired');
    }
    put('guest', g.chore ? CHORES.indexOf(g.chore.step) : -1, g.id, '.chore');
    if (g.chore) {
      put('guest', g.chore.t, g.id, '.chore.t');
      put('guest', g.chore.ref ? n.slots.indexOf(g.chore.ref) : -1, g.id, '.chore.ref');
    }
  }
  if (!b) return;
  const q = b as unknown as Record<string, any>;
  put('bot.rng', q.rng.s >>> 0);
  put('bot.think', q.think);
  put('bot.stuck', q.stuck);
  put('bot.sees', q.sees.size);
  put('bot.picks', q.picks.size);
  way('bot', q.route);
}
