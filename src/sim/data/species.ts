// Who gets off the bus, what they say, and what they mean by it.
// The lines are shared by everyone. Only the floor tells you who is talking.
import type { ProductId, Tag } from './products';

export type Species = 'person' | 'moth' | 'reservoir' | 'beetroot' | 'pigeons' | 'frost' | 'statue' | 'fossil' | 'signal';
export type Need = 'hungry' | 'thirsty' | 'freezing' | 'sore' | 'bored';
export type PrintKind = 'shoe' | 'dust' | 'wet' | 'soil' | 'birds' | 'frost' | 'plinth' | 'claw' | 'pads';

export const LINES: Record<Need, string[]> = {
  hungry: ['I could eat.', 'Haven\'t had a bite all day.', 'Something to eat, please.', 'My stomach\'s talking.', 'What\'s good to eat here?'],
  thirsty: ['Something to drink, please.', 'I\'m parched.', 'Dry throat. Long ride.', 'What have you got to drink?'],
  freezing: ['It\'s freezing out there.', 'Bit cold tonight.', 'Can\'t feel my feet.', 'Cold one, isn\'t it?'],
  sore: ['Everything aches.', 'I\'m sore all over.', 'Something hurts.', 'Rough day. It hurts here.'],
  bored: ['Long ride ahead.', 'Two hours on that bus.', 'Something for the journey?', 'I\'ll need something for the ride.'],
};

export const NEED_LABEL: Record<Need, string> = {
  hungry: 'Hungry',
  thirsty: 'Thirsty',
  freezing: 'Cold',
  sore: 'Sore',
  bored: 'Long ride',
};

export interface Want {
  item: ProductId;
  /** Said when offered the wrong thing. Points at the answer without naming it. */
  hint: string;
  thanks: string;
  /** Regulars only start asking for this once they feel at home. */
  from?: number;
}

export interface Keepsake {
  item: string;
  /** What they say when they hand it over. */
  line: string;
  perk: string;
}

export interface SpeciesDef {
  id: Species;
  /** What the notebook calls them once you know. */
  name: string;
  /** What the clerk calls the regular. */
  nick: string;
  night: number;
  wants: Partial<Record<Need, Want>>;
  /** Tags that go badly, unless the thing is what they asked for. */
  harm: Tag[];
  harmLine: string;
  /** Written in the notebook after it has gone badly once. */
  harmNote: string;
  /** Above the floor, if you know what to look for. */
  tell: string;
  print: PrintKind;
  /** Walking pace, tiles per second. */
  pace: number;
  /** What they do if they miss the bus and you look after them. */
  job: 'mop' | 'stock';
  jobLine: string;
  keepsake?: Keepsake;
  /** One line in the notebook per trust level. */
  notes: [string, string, string];
}

export const SPECIES: Record<Species, SpeciesDef> = {
  person: {
    id: 'person', name: 'Person', nick: 'Somebody', night: 1,
    wants: {
      hungry: { item: 'sandwich', hint: 'I meant food. Something with bread.', thanks: 'Lovely. Is that cheese?' },
      thirsty: { item: 'water', hint: 'Just water, if you have any.', thanks: 'Better. Thanks.' },
      freezing: { item: 'coffee', hint: 'Something hot, I meant.', thanks: 'Oh, that\'s hot. Good.' },
      sore: { item: 'painkillers', hint: 'For the pain, I meant.', thanks: 'You\'re a lifesaver.' },
      bored: { item: 'newspaper', hint: 'Something to read, I meant.', thanks: 'That\'ll last me to the ring road.' },
    },
    harm: [], harmLine: '', harmNote: '',
    tell: 'Nothing to notice. That is how you know.',
    print: 'shoe', pace: 1.9, job: 'mop', jobLine: 'I\'ll do the floor. I\'m awake anyway.',
    notes: ['Looks like a person. Is one, as far as I can tell.', 'Says what they mean, more or less.', 'Rarer than you would think, on this route.'],
  },
  moth: {
    id: 'moth', name: 'Moth', nick: 'Socks', night: 1,
    wants: {
      hungry: { item: 'socks', hint: 'Is it wool? It has to be wool.', thanks: 'Mm. Merino.' },
      freezing: { item: 'candles', hint: 'Something with a small flame on it.', thanks: 'I\'ll only look at one at a time.' },
      bored: { item: 'bulb', hint: 'Something bright. To look at.', thanks: 'Oh. Oh, that\'s beautiful.' },
      thirsty: { item: 'fizz', from: 10, hint: 'Something sweet. I\'ve brought a straw.', thanks: 'The straw\'s built in.' },
    },
    harm: ['bright'], harmLine: 'Is that... is that a LIGHT?', harmNote: 'Do not wave a light about unless they asked for one. They go for the ceiling.',
    tell: 'Fluffy collar. Keeps looking up at the lamps.',
    print: 'dust', pace: 2.1, job: 'stock', jobLine: 'I missed it. I was looking at the lamp. Can I tidy the shelves?',
    keepsake: { item: 'A wool scarf', line: 'I found this on the N12. I didn\'t eat it. I want you to know how hard that was.', perk: 'Bigger tips from everyone' },
    notes: ['Eats wool. Not the sheep, just the wool.', 'Reads by lamplight. Doesn\'t read. Just the lamplight.', 'Has stopped bothering with the coat.'],
  },
  reservoir: {
    id: 'reservoir', name: 'Reservoir', nick: 'Drip', night: 3,
    wants: {
      hungry: { item: 'fishflakes', hint: 'It isn\'t for me. It\'s for him.', thanks: 'He says thank you.' },
      thirsty: { item: 'water', hint: 'Just a top-up. Nothing in it.', thanks: 'Up two centimetres already.' },
      freezing: { item: 'salt', hint: 'I\'m starting to set. What do they put on the roads?', thanks: 'There. Still liquid.' },
    },
    harm: ['salty', 'fizzy'], harmLine: 'Not in the WATER. There\'s a FISH in here!', harmNote: 'Freshwater. No salt unless they are going solid, and nothing fizzy.',
    tell: 'Drips. The footprints are wet, not muddy.',
    print: 'wet', pace: 1.7, job: 'mop', jobLine: 'It left without me. I\'ll go over the floor. I\'m most of the way there.',
    keepsake: { item: 'An umbrella', line: 'Left on the N4. No use to me. I thought you might mind the rain more than I do.', perk: 'Less mud comes in with everyone' },
    notes: ['A body of water. The fish is a separate customer, legally.', 'The fish is called Alan.', 'Doesn\'t hide the fish any more. Alan waves.'],
  },
  beetroot: {
    id: 'beetroot', name: 'Beetroot', nick: 'Soil', night: 4,
    wants: {
      hungry: { item: 'plantfood', hint: 'Something for the roots, please.', thanks: 'Oh, that\'s going straight to my leaves.' },
      thirsty: { item: 'water', hint: 'Only water. Poured slowly.', thanks: 'Lovely. Right down to the ends.' },
      freezing: { item: 'socks', hint: 'It gets you in the roots. Both of them.', thanks: 'Warm toes. I call them toes.' },
      bored: { item: 'bulb', from: 12, hint: 'I\'d like something to lean towards.', thanks: 'Oh, I can feel myself turning.' },
    },
    harm: ['sour', 'salty'], harmLine: 'Is that VINEGAR? Is this a JAR? Am I going in a JAR?', harmNote: 'No vinegar. No salt. No jars. Don\'t even leave a jar on the counter.',
    tell: 'Soil in the footprints. Sometimes a leaf.',
    print: 'soil', pace: 1.8, job: 'stock', jobLine: 'I don\'t like the dark bus anyway. Can I put things on shelves? I know about rows.',
    keepsake: { item: 'A pair of boots', line: 'Somebody planted these at the back of the N7. Nothing came up. They look like your size.', perk: 'You walk faster and never slip' },
    notes: ['A beetroot. Nervous. Has seen what happens to beetroots.', 'Has a sister in a jar. We don\'t bring it up.', 'Sits by the window now, no coat, getting the strip light.'],
  },
  pigeons: {
    id: 'pigeons', name: 'Pigeons', nick: 'Nod', night: 5,
    wants: {
      hungry: { item: 'birdseed', hint: 'Is there seed? We like seed. I. I like seed.', thanks: 'We are very happy. I am. Happy.' },
      freezing: { item: 'newspaper', hint: 'Paper is warm. You put it in the coat.', thanks: 'Good. The bottom ones were cold.' },
      bored: { item: 'biscuits', hint: 'Something with a lot of crumbs.', thanks: 'Crumbs! For later! For now!' },
    },
    harm: ['fizzy'], harmLine: 'PSSHT! BANG! EVERYBODY OUT!', harmNote: 'Never open anything fizzy near them. Seven pigeons is a lot of pigeons.',
    tell: 'Head bobs when they walk. Loses feathers.',
    print: 'birds', pace: 2.0, job: 'stock', jobLine: 'We could not agree on the bus. We will do shelves. Some of us will do shelves.',
    keepsake: { item: 'A hat', line: 'This was on the back seat for a month. We took turns in it. It was always yours, we think.', perk: 'You can see who is on the next bus' },
    notes: ['Seven pigeons in one coat. Refers to itself as "I" with effort.', 'They vote on everything. The one on top does the talking.', 'Comes in as separate pigeons now. Still pays with one purse.'],
  },
  frost: {
    id: 'frost', name: 'Frost', nick: 'Shorts', night: 6,
    wants: {
      hungry: { item: 'lolly', hint: 'Something on a stick, that won\'t drip on me. Or will.', thanks: 'Refreshing. Finally.' },
      freezing: { item: 'ice', hint: 'I know! Isn\'t it lovely? Can I take some of it with me?', thanks: 'For the bus. They keep it so warm.' },
      sore: { item: 'peas', hint: 'It\'s the knee. Something small and frozen, to hold on it.', thanks: 'Ahh. Right on the knee.' },
      thirsty: { item: 'milk', from: 11, hint: 'Something I could turn into ice cream.', thanks: 'Give it a minute. There. Vanilla.' },
    },
    harm: ['hot'], harmLine: 'HOT hot hot hot. It\'s DRIPPING. I\'M dripping.', harmNote: 'Nothing hot. Nothing that was recently hot. They take it out on the floor.',
    tell: 'T-shirt in December. You can see the breath.',
    print: 'frost', pace: 1.5, job: 'mop', jobLine: 'I\'ll wait. I like it by the door. Shall I do the floor? It goes nice and hard.',
    keepsake: { item: 'Mittens', line: 'They were in the lost box at the cold store. I can\'t wear them. I\'ve been told about it.', perk: 'You can carry one more thing' },
    notes: ['Weather, wearing shorts.', 'Used to be a much bigger winter. Doesn\'t like to talk about it.', 'Stands by the freezer with the lid open. We\'ve agreed five minutes.'],
  },
  statue: {
    id: 'statue', name: 'Statue', nick: 'Plinth', night: 7,
    wants: {
      freezing: { item: 'socks', hint: 'It is my feet. They have been bare since 1781.', thanks: 'Two hundred years. Nobody thought of socks.' },
      sore: { item: 'glue', hint: 'It has come off again. The arm. I would like it back on.', thanks: 'Hold still, they said. I am very good at that.' },
      bored: { item: 'birdseed', hint: 'I miss having birds on me. It gets quiet.', thanks: 'They will come. They always came.' },
    },
    harm: ['sour'], harmLine: 'ACID. That is what they said about the RAIN.', harmNote: 'Keep vinegar away. Marble remembers acid rain.',
    tell: 'Heavy, slow. Rocks from side to side. The prints are square.',
    print: 'plinth', pace: 1.15, job: 'mop', jobLine: 'I did not hurry. I have never hurried. Give me the mop. I will be thorough.',
    keepsake: { item: 'A pocket watch', line: 'It stopped on the N15. I kept it because I understood it. It is ticking again. I think it wants you.', perk: 'Buses wait longer' },
    notes: ['Marble. On loan from the museum, in the sense that it left.', 'Poses when it thinks nobody is looking. Holds it for hours.', 'Has asked for a spotlight. I said I\'d see.'],
  },
  fossil: {
    id: 'fossil', name: 'Fossil', nick: 'Trenchcoat', night: 7,
    wants: {
      hungry: { item: 'hotdog', hint: 'Meat. Easy to hold, please. Look at these arms.', thanks: 'Sixty-six million years and they finally put it in bread.' },
      thirsty: { item: 'milk', hint: 'The white stuff. Good for bones.', thanks: 'Strong bones. It\'s all I\'ve got.' },
      sore: { item: 'milk', hint: 'It\'s my bones. It\'s all bones, really.', thanks: 'I can feel it working. I can feel everything.' },
      bored: { item: 'newspaper', hint: 'I\'d like to know what I\'ve missed. Since the start.', thanks: 'Anything about us? No? Fine.' },
    },
    harm: ['sticky'], harmLine: 'TAR! IT\'S TAR! EVERYONE GET OUT OF THE TAR!', harmNote: 'Nothing sticky. It has history with sticky.',
    tell: 'Wide hat, long coat, something under the back of it. Three toes.',
    print: 'claw', pace: 2.2, job: 'stock', jobLine: 'Couldn\'t reach the bell. I\'ll do your low shelves. Not the top ones. Obviously.',
    keepsake: { item: 'A trench coat', line: 'I\'ve been wearing this one. It was on the N15, on a hook, and I needed it. I don\'t think I do now. It was yours, wasn\'t it.', perk: 'People buy more on their way past' },
    notes: ['Small theropod. Under the impression the coat is working.', 'Keeps asking what happened. I said weather. It went quiet.', 'No coat. Turns out the arms are about what you\'d expect.'],
  },
  signal: {
    id: 'signal', name: 'Signal', nick: 'Crackle', night: 8,
    wants: {
      hungry: { item: 'batteries', hint: 'Running low. Four of anything round.', thanks: 'And we\'re back, after that short break.' },
      sore: { item: 'foil', hint: 'It\'s the interference. I need something round my head.', thanks: 'Oh, that\'s clear. I can hear myself.' },
      bored: { item: 'newspaper', hint: 'I\'ve run out of things to say. I need something to read out.', thanks: 'Here is the news. Thank you.' },
    },
    harm: ['wet'], harmLine: 'Not near the EQUI- the equi- kssshhhh', harmNote: 'Keep liquids away from it. Takes the whole street\'s power with it.',
    tell: 'Headphones. The lamps flicker as it goes under them.',
    print: 'pads', pace: 1.8, job: 'stock', jobLine: 'And that was the last bus. Coming up next: shelves.',
    keepsake: { item: 'A name badge', line: 'I read out lost property at four every morning. Nobody listens at four. There\'s one I\'ve been reading for years. I think it\'s you.', perk: 'Your name' },
    notes: ['Something broadcasting. Not sure it knows it\'s doing it.', 'Does the weather. Is usually right, which is worse.', 'Plays your song when you\'re mopping. You didn\'t know you had one.'],
  },
};

export const SPECIES_IDS = Object.keys(SPECIES) as Species[];
export const REGULARS = SPECIES_IDS.filter((s) => s !== 'person');

/** Things only the wrong customer would say no to. */
export const SHRUGS: Partial<Record<Species, Partial<Record<ProductId, string>>>> = {
  moth: { sandwich: 'What would I do with bread?', coffee: 'It\'s brown. It doesn\'t even glow.', newspaper: 'Is there a picture of a lamp in it?' },
  reservoir: { sandwich: 'It would go soggy. In me.', coffee: 'You\'d see it. I\'m see-through.', socks: 'They\'d just float.' },
  beetroot: { sandwich: 'Is there salad in that? Don\'t tell me.', coffee: 'Hot. Black. No.', newspaper: 'You wrap chips in that. And other things.' },
  pigeons: { sandwich: 'The crusts, maybe. Only the crusts.', socks: 'There are fourteen of us. Feet. Fourteen feet.', coffee: 'We tried it. We don\'t talk about it.' },
  frost: { socks: 'I\'m boiling as it is.', painkillers: 'It\'s not that sort of knee.', sandwich: 'It\'s room temperature. Awful.' },
  statue: { painkillers: 'I have no head for tablets. It is solid.', sandwich: 'I have never swallowed.', coffee: 'It would stain.' },
  fossil: { sandwich: 'Cheese. We didn\'t have cheese.', water: 'I\'ve been dry this long.', socks: 'Two toes too many.' },
  signal: { sandwich: 'I don\'t have a mouth. This is a speaker.', painkillers: 'That\'s for people. Loud people.', coffee: 'Near the electrics? Really?' },
};
