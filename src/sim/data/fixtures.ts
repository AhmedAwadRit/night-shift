import type { Keep } from './products';

export type FixtureKind =
  | 'rack' | 'stand' | 'fridge' | 'freezer' | 'coffee' | 'grill'
  | 'plant' | 'bench' | 'lamp' | 'aquarium' | 'gumball' | 'claw' | 'jukebox' | 'cat' | 'umbrellas' | 'cactus' | 'heater' | 'photobooth';

export interface FixtureDef {
  kind: FixtureKind;
  name: string;
  /** Footprint in tiles before turning. */
  w: number;
  d: number;
  /** Product places, one per tile of frontage. */
  slots: number;
  keep: Keep[];
  /** Units per place. */
  cap: number;
  price: number;
  night: number;
  /** Raises tips across the shop. */
  charm: number;
  /** Tall things hide more of the floor behind them. */
  height: number;
  group: 'fittings' | 'decor';
  blurb: string;
}

const F = (d: Partial<FixtureDef> & Pick<FixtureDef, 'kind' | 'name' | 'price' | 'blurb'>): FixtureDef => ({
  w: 1, d: 1, slots: 0, keep: [], cap: 0, night: 1, charm: 0, height: 1, group: 'fittings', ...d,
});

export const FIXTURES: Record<FixtureKind, FixtureDef> = {
  rack: F({ kind: 'rack', name: 'Wire rack', w: 2, slots: 2, keep: ['shelf'], cap: 8, price: 60, height: 1.05, blurb: 'Two products. Low enough to see over.' }),
  stand: F({ kind: 'stand', name: 'Crate stand', slots: 1, keep: ['shelf'], cap: 6, price: 28, height: 0.75, blurb: 'One product. Fits in a corner.' }),
  fridge: F({ kind: 'fridge', name: 'Glass fridge', slots: 1, keep: ['fridge'], cap: 8, price: 85, height: 1.75, blurb: 'One cold product. Tall, so mind the view.' }),
  freezer: F({ kind: 'freezer', name: 'Chest freezer', w: 2, slots: 2, keep: ['freezer'], cap: 8, price: 130, night: 6, height: 0.85, blurb: 'Two frozen products. Nice and low.' }),
  coffee: F({ kind: 'coffee', name: 'Coffee machine', slots: 1, keep: ['coffee'], cap: 1, price: 140, height: 1.5, blurb: 'One cup at a time.' }),
  grill: F({ kind: 'grill', name: 'Hot dog grill', slots: 1, keep: ['grill'], cap: 3, price: 160, night: 7, height: 1.4, blurb: 'Three at a time. Keeps them warm for a while.' }),
  plant: F({ kind: 'plant', name: 'Rubber plant', price: 35, charm: 2, group: 'decor', height: 1.3, blurb: 'Thrives on strip light and neglect.' }),
  cactus: F({ kind: 'cactus', name: 'Cactus', price: 30, charm: 2, group: 'decor', height: 1.0, night: 2, blurb: 'Nobody has ever knocked it over twice.' }),
  bench: F({ kind: 'bench', name: 'Waiting bench', w: 2, price: 50, charm: 2, group: 'decor', height: 0.6, night: 2, blurb: 'For anyone who misses the bus.' }),
  lamp: F({ kind: 'lamp', name: 'Standing lamp', price: 70, charm: 3, group: 'decor', height: 1.6, night: 2, blurb: 'Brightens the floor around it. Moths approve.' }),
  umbrellas: F({ kind: 'umbrellas', name: 'Umbrella stand', price: 60, charm: 1, group: 'decor', height: 0.8, night: 3, blurb: 'Put it near the door. Fewer muddy prints.' }),
  gumball: F({ kind: 'gumball', name: 'Gumball machine', price: 90, charm: 3, group: 'decor', height: 1.2, night: 3, blurb: 'Takes one coin from most people going past.' }),
  heater: F({ kind: 'heater', name: 'Drying fan', price: 110, charm: 0, group: 'decor', height: 0.7, night: 4, blurb: 'Footprints near it fade by themselves.' }),
  aquarium: F({ kind: 'aquarium', name: 'Fish tank', w: 2, price: 180, charm: 6, group: 'decor', height: 1.3, night: 4, blurb: 'Not for sale. Please do not greet it.' }),
  cat: F({ kind: 'cat', name: 'Shop cat', price: 150, charm: 7, group: 'decor', height: 0.5, night: 5, blurb: 'Comes with a cushion. Reflection matches. We checked.' }),
  jukebox: F({ kind: 'jukebox', name: 'Jukebox', price: 260, charm: 8, group: 'decor', height: 1.5, night: 6, blurb: 'Three records. All of them slow.' }),
  claw: F({ kind: 'claw', name: 'Claw machine', price: 320, charm: 9, group: 'decor', height: 1.9, night: 7, blurb: 'Keeps people busy, and their coins.' }),
  photobooth: F({ kind: 'photobooth', name: 'Photo booth', w: 2, price: 480, charm: 12, group: 'decor', height: 2.0, night: 9, blurb: 'Prints what it sees.' }),
};
