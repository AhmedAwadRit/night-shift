// Improvements that are not a thing on the shop floor.

export type UpgradeId = 'floor' | 'mop' | 'basket' | 'mat' | 'backbar' | 'deep' | 'flap' | 'brew' | 'trolley' | 'room';

export interface UpgradeStep {
  name: string;
  price: number;
  /** Earliest night it is offered for. */
  night: number;
  blurb: string;
}

export interface UpgradeDef {
  id: UpgradeId;
  group: 'floor' | 'kit' | 'building';
  /** What you have before buying anything. */
  base: string;
  steps: UpgradeStep[];
}

export const UPGRADES: Record<UpgradeId, UpgradeDef> = {
  floor: {
    id: 'floor', group: 'floor', base: 'Old lino',
    steps: [
      { name: 'Ceramic tile', price: 90, night: 2, blurb: 'Shines when it\'s clean. You will see faces in it.' },
      { name: 'Terrazzo', price: 240, night: 4, blurb: 'Polished stone. Shows up things you can only guess at now.' },
      { name: 'Marble', price: 520, night: 7, blurb: 'As good as a mirror. The statue will want to talk about it.' },
    ],
  },
  mop: {
    id: 'mop', group: 'kit', base: 'String mop',
    steps: [
      { name: 'Wide mop', price: 55, night: 2, blurb: 'Half as wide again. Covers the counter front in two passes.' },
      { name: 'Floor buffer', price: 190, night: 5, blurb: 'Electric. Leaves a shine that lasts twice as long.' },
    ],
  },
  basket: {
    id: 'basket', group: 'kit', base: 'Bare hands',
    steps: [
      { name: 'Shopping basket', price: 65, night: 2, blurb: 'Carry two things. Serve two people per trip.' },
      { name: 'Bigger basket', price: 210, night: 5, blurb: 'Carry three things.' },
    ],
  },
  mat: {
    id: 'mat', group: 'floor', base: 'No doormat',
    steps: [
      { name: 'Doormat', price: 40, night: 2, blurb: 'About half the mud stays by the door.' },
      { name: 'Long doormat', price: 140, night: 4, blurb: 'Most of the mud stays by the door.' },
    ],
  },
  backbar: {
    id: 'backbar', group: 'building', base: 'Bare wall behind the till',
    steps: [
      { name: 'Shelf behind the till', price: 70, night: 2, blurb: 'One product, an arm\'s length from the counter.' },
      { name: 'Second till shelf', price: 110, night: 3, blurb: 'One more product within reach.' },
      { name: 'Third till shelf', price: 160, night: 5, blurb: 'Goes where the posters are.' },
    ],
  },
  deep: {
    id: 'deep', group: 'kit', base: 'Shelves hold five',
    steps: [{ name: 'Deeper shelves', price: 80, night: 3, blurb: 'Every place holds eight. Fewer trips to the stockroom.' }],
  },
  flap: {
    id: 'flap', group: 'building', base: 'One way round the counter',
    steps: [{ name: 'Counter flap', price: 120, night: 3, blurb: 'A second way through, at the door end. Much shorter.' }],
  },
  brew: {
    id: 'brew', group: 'kit', base: 'One cup at a time',
    steps: [{ name: 'Twin brewer', price: 85, night: 3, blurb: 'Coffee machines make two cups, and make them faster.' }],
  },
  trolley: {
    id: 'trolley', group: 'kit', base: 'One crate, one shelf',
    steps: [{ name: 'Stock trolley', price: 75, night: 4, blurb: 'A trip to the stockroom fills two places.' }],
  },
  room: {
    id: 'room', group: 'building', base: '9 by 8 tiles',
    steps: [
      { name: 'Knock through', price: 320, night: 4, blurb: 'Two tiles wider. The dry cleaner\'s has given up.' },
      { name: 'Build out the back', price: 620, night: 7, blurb: 'Two tiles deeper, with a longer counter and a fourth place at it.' },
    ],
  },
};

export const UPGRADE_IDS = Object.keys(UPGRADES) as UpgradeId[];

/** Reflection when clean and dry, and how blurred it is, by flooring. */
export const FLOOR_GLOSS = [0.7, 0.81, 0.9, 0.97];
export const FLOOR_BLUR = [0.0052, 0.003, 0.0015, 0.0005];
export const MOP = [
  { r: 0.52, pace: 0.62, shine: 15 },
  { r: 0.76, pace: 0.66, shine: 16 },
  { r: 0.86, pace: 0.82, shine: 32 },
];
