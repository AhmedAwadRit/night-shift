// Everything on sale. Ordinary things: what they mean depends on who is buying.

export type ProductId =
  | 'sandwich' | 'water' | 'newspaper' | 'painkillers' | 'socks' | 'bulb' | 'candles'
  | 'fishflakes' | 'salt' | 'plantfood' | 'pickles' | 'birdseed' | 'biscuits'
  | 'ice' | 'peas' | 'lolly' | 'glue' | 'milk' | 'batteries' | 'foil'
  | 'crisps' | 'fizz' | 'chocolate' | 'coffee' | 'hotdog';

/** Where a product can be kept. */
export type Keep = 'shelf' | 'fridge' | 'freezer' | 'coffee' | 'grill';
export type Tag = 'hot' | 'cold' | 'sour' | 'wet' | 'fizzy' | 'bright' | 'electric' | 'salty' | 'sticky';

export interface Product {
  id: ProductId;
  name: string;
  keep: Keep;
  /** What the shop pays per unit. */
  cost: number;
  /** What the customer pays. */
  price: number;
  /** Night this turns up in the supplier's book. */
  night: number;
  tags: Tag[];
  /** Printed in the supplier's book. */
  blurb: string;
}

const P = (id: ProductId, name: string, keep: Keep, cost: number, price: number, night: number, tags: Tag[], blurb: string): Product => ({
  id, name, keep, cost, price, night, tags, blurb,
});

export const PRODUCTS: Record<ProductId, Product> = {
  sandwich: P('sandwich', 'Cheese sandwich', 'fridge', 1.5, 4, 1, [], 'Made this morning. Some morning.'),
  water: P('water', 'Bottled water', 'fridge', 0.5, 2, 1, ['wet'], 'Still. Very still.'),
  newspaper: P('newspaper', 'Newspaper', 'shelf', 0.5, 2, 1, [], 'Tomorrow\'s, on the late buses.'),
  painkillers: P('painkillers', 'Painkillers', 'shelf', 1, 3.5, 1, [], 'For heads, backs and night work.'),
  socks: P('socks', 'Wool socks', 'shelf', 2, 6, 1, [], 'Pure wool. Warm. Said to be delicious.'),
  bulb: P('bulb', 'Light bulb', 'shelf', 1, 3.5, 1, ['bright'], 'Also fits the shop\'s own lamps.'),
  coffee: P('coffee', 'Coffee', 'coffee', 0.5, 3, 1, ['hot'], 'Hot. Takes a moment.'),
  crisps: P('crisps', 'Crisps', 'shelf', 0.5, 2, 2, [], 'Nobody needs these. Everybody buys them.'),
  candles: P('candles', 'Candles', 'shelf', 1.5, 4.5, 2, ['bright', 'hot'], 'Slow burning. A little company.'),
  fizz: P('fizz', 'Fizzy drink', 'fridge', 0.5, 2.5, 3, ['wet', 'fizzy'], 'Sells itself near the door. Loud when opened.'),
  fishflakes: P('fishflakes', 'Fish flakes', 'shelf', 1.5, 5, 3, [], 'One pinch, twice a day.'),
  salt: P('salt', 'Table salt', 'shelf', 0.5, 2.5, 3, ['salty'], 'Keeps water from freezing. Ask any road.'),
  plantfood: P('plantfood', 'Plant food', 'shelf', 2, 5.5, 4, [], 'Feed little and often.'),
  pickles: P('pickles', 'Pickled onions', 'shelf', 1, 4, 4, ['sour'], 'Strong vinegar. Mind who sees them.'),
  birdseed: P('birdseed', 'Bird seed', 'shelf', 1, 4, 5, [], 'Mixed. No fighting.'),
  biscuits: P('biscuits', 'Biscuits', 'shelf', 1, 3, 5, [], 'Good ones. Shed a lot of crumbs.'),
  ice: P('ice', 'Bag of ice', 'freezer', 0.5, 3, 6, ['cold'], 'Two kilos of cold.'),
  peas: P('peas', 'Frozen peas', 'freezer', 1, 3.5, 6, ['cold'], 'Mostly bought for knees.'),
  lolly: P('lolly', 'Ice lolly', 'freezer', 0.5, 2.5, 9, ['cold'], 'In this weather. Honestly.'),
  chocolate: P('chocolate', 'Chocolate', 'shelf', 1, 3.5, 6, [], 'Put it where people have to wait.'),
  glue: P('glue', 'Superglue', 'shelf', 1.5, 5, 7, ['sticky'], 'Mends stone, china and most mornings.'),
  milk: P('milk', 'Milk', 'fridge', 1, 3, 8, [], 'For bones.'),
  hotdog: P('hotdog', 'Hot dog', 'grill', 1, 4.5, 7, ['hot'], 'Turns all night. Meat, mainly.'),
  batteries: P('batteries', 'Batteries', 'shelf', 2, 6, 8, ['electric'], 'Pack of four. Filling.'),
  foil: P('foil', 'Tin foil', 'shelf', 1, 4, 8, [], 'Keeps things in. Keeps things out.'),
};

/** Nobody comes in for these. They take one on the way past. */
export const IMPULSE: readonly ProductId[] = ['crisps', 'fizz', 'chocolate', 'pickles'];

export const PRODUCT_IDS = Object.keys(PRODUCTS) as ProductId[];
