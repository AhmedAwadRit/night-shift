import { Night } from '../src/sim/night';
import { newSave, type Save } from '../src/sim/shop';
import type { ProductId } from '../src/sim/data/products';
import type { Need, Species } from '../src/sim/data/species';
import type { Ev, Guest, Input } from '../src/sim/types';

export const STILL: Input = { mx: 0, mz: 0, mop: false, act: false, cycle: 0, skip: false };

/** Let time pass until something is true. Fails loudly instead of hanging. */
export function until(n: Night, ok: () => boolean, secs = 120, each: () => Partial<Input> = () => ({})): Ev[] {
  const log: Ev[] = [];
  for (let t = 0; t < secs; t += 1 / 30) {
    if (ok()) return log;
    n.update(1 / 30, { ...STILL, ...each() });
    log.push(...n.events.splice(0));
  }
  if (ok()) return log;
  throw new Error(`still waiting after ${secs}s (night ${n.save.night}, ${n.phase}, bus ${n.bus.i} ${n.bus.phase})`);
}

/** A night with exactly one customer on the first bus, asking for one thing. */
export function visit(species: Species, need: Need, change: (s: Save) => void = () => {}): { n: Night; g: Guest; s: Save } {
  const s = newSave(3);
  s.night = 9;
  change(s);
  const n = new Night(s, 11);
  n.plan.length = 1;
  n.plan[0].pax = [{ species, need, line: 'Something for the journey?', seed: 1, open: false }];
  n.plan[0].dwell = 60;
  n.tally.total = 1;
  n.bus.wait = 0.1;
  until(n, () => n.guests.some((g) => g.state === 'waiting'));
  return { n, s, g: n.guests[0] };
}

/** Stand behind the counter, opposite them, and hold something out. */
export function hand(n: Night, g: Guest, id: ProductId): Ev[] {
  Object.assign(n.clerk, { x: 0.6, z: g.z, heading: Math.PI / 2, vx: 0, vz: 0, hands: [id], path: [], then: null });
  n.update(1 / 30, STILL);
  n.events.length = 0;
  n.update(1 / 30, { ...STILL, act: true });
  return n.events.splice(0);
}
