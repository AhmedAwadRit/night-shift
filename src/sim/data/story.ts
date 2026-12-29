// Odete works days. You have never met. She leaves notes on the till.
import type { Species } from './species';

export interface Note {
  text: string;
  /** Extra line in smaller writing. */
  ps?: string;
}

export const NOTES: Record<number, Note> = {
  1: { text: 'You must be nights. Mop\'s in the corner. Keep the floor clean. Not for me, for you. You\'ll see.', ps: 'They pay in coins mostly. Don\'t ask where they keep them.' },
  2: { text: 'So you looked down. Good. The N12 starts tonight. They like wool, and anything with a small flame on it.', ps: 'I don\'t ask. I just order more socks.' },
  3: { text: 'N4 tonight, out past the reservoir. If somebody leaves wet footprints, don\'t offer them a towel. I did once. It took it personally.' },
  4: { text: 'The N7 comes from the allotments. I\'ve ordered pickled onions because people buy them, but keep them well away from the counter.', ps: 'You\'ll know why when it starts crying.' },
  5: { text: 'There\'s a coat that has stood at the stop all week and never got on anything. Tonight it might come in. Count the feet.' },
  6: { text: 'N9 comes from the cold stores. Get a freezer in. And turn the coffee machine to face the wall, if you can. It upsets them.' },
  7: { text: 'The museum shuts late on a full moon, so there\'s an N15. One of them hardly moves. The other one will apologise for its arms.' },
  8: { text: 'The radio in the back room said my name this morning, and then the weather. I think that\'s the N20.', ps: 'It said yours too, but it broke up.' },
  9: { text: 'That\'s all the routes. You\'re better at this than I was. When you mop behind the till, do you ever look at yourself?' },
  10: { text: 'The regulars are asking for other things now. Don\'t be hurt. It means they\'ve stopped being polite.' },
  11: { text: 'I started on nights. Did I say? I did them for eleven years. Then someone gave me back a pair of glasses and I remembered where I lived.' },
  13: { text: 'You\'ve moved things around. It\'s better. I walked into the counter, but it\'s better.' },
};

/** The note after a regular hands something back. */
export const FOUND_NOTES: Partial<Record<Species, string>> = {
  moth: 'I saw the scarf on the hook. I put that in the box myself. Eleven winters ago, off the N12.',
  reservoir: 'The umbrella was in the box too. Blue handle. You\'d drawn a face on it. Somebody had.',
  beetroot: 'Those boots. I used to wonder about the feet that went with them.',
  pigeons: 'The hat\'s back, then. I tried to throw it away twice.',
  frost: 'Mittens. On a string, through the sleeves. Somebody was looked after once.',
  statue: 'I wound that watch every Sunday. It never went. I heard it from the pavement this morning.',
  fossil: 'I never knew what happened to the coat. It was the biggest thing in the box. It was nearly the whole of it.',
};

/** Shown once, when seven of the eight are back. */
export const REVEAL =
  'I should just say it. There\'s a box under the counter. Lost property, off the night buses. Scarf, umbrella, mittens, boots, hat, watch, coat. Nobody ever came for it, and I needed someone for nights. So I hung the apron on it. And you started mopping.';

/** {name} is whatever was on the badge. */
export const LAST_NOTE =
  '{name}. It suits you. After the last bus tonight there\'s one more that isn\'t on the board. It says NOT IN SERVICE and it has one seat left. I\'ll understand. If you stay, I\'ll understand that too. Milk\'s in the fridge.';

/** The morning after, either way. */
export const AFTER_LEFT: Note = {
  text: 'You\'ll be the new nights. The last one went home. There was another box under the counter, so I hung the apron on it. Everything on the hooks is for you, they said you\'d want it.',
  ps: 'Keep the floor clean. You\'ll see.',
};
export const AFTER_STAYED: Note = {
  text: 'You stayed. I came in at six and the floor was shining and there you were in it, waving. I waved back. I\'ve put your name on the rota.',
};

/** Left with a twenty when there is nothing in the till. */
export const FLOAT_NOTE: Note = { text: 'Till was empty, so I\'ve left you a float. Everybody has a night like that. Mine was a Tuesday.' };

export const ENDING_GO = [
  'You hang up the apron.',
  'The seat is warm, as if somebody has been keeping it.',
  'Behind you the shop gets smaller, and stays lit.',
  'On Monday someone comes to the lost property office and asks for a scarf, an umbrella, some mittens, and a coat.',
  'They sign for them with your name.',
];

export const ENDING_STAY = [
  'The bus waits longer than it has to.',
  'Then the doors close, and it goes, with one seat empty.',
  'You put the mop in the bucket. You look down.',
  'Somebody in an apron looks back up. They have your face. It suits you.',
  'The N12 is due in four minutes. They\'ll be wanting socks.',
];
