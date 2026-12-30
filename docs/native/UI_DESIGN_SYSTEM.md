# The interface

Part one is the design, on one page. Part two is for whoever wires the game to it.

# Part one: the design

## The idea

**The bottom edge of the screen is your side of the counter.** You stand where the clerk
stands. The till is at your right hand and what you are carrying is at your left. Out
there is the shop. The one thing not on your side is the bus board, which hangs where the
passengers can read it too.

Everything on your side is made of three materials, and each one means one thing.

| Material | It means | So these are made of it |
| --- | --- | --- |
| **Lamps** behind dark glass | what is true right now | the bus board, the till's display |
| **Till roll**, thin white paper, torn at the end | what was said, and what has happened | speech, news, the receipt, who wants what, the credits |
| **Price tickets in a shelf rail** | what you can do | every button, tab, slider, choice, price and key prompt; what is in your hands |

Whole screens (the day, settings) are one bay of shop shelving: a petrol back panel
between two slotted uprights, with rails across it. Things to choose stand on the shelf
with their ticket in the rail below, the way they do in the shop.

One thing is made of nothing else in the game: **Odete's pink notes.** They are the only
handwriting, because she is the only one who writes to you. The hints for new players are
hers too, stuck to the till.

## Four things only this game would do

- **The floor line.** Wherever a customer is drawn, they are drawn as the floor shows
  them: the coat standing up, a line, and what they are upside down beneath it. Until you
  have seen it, the lower half is a dirty floor.
- **The blank name.** Receipts say who served you. Yours leaves the space empty, and so
  does your time card, until the badge turns up. Nobody mentions it.
- **Outside, you read the board like everybody else.** The title menu is the bus board:
  Continue is the N5, because it is night 5. Once you clock on, you get the clerk's side.
- **At the ending there is no interface.** The rail, the till and the board are gone. Only
  the words are left.

## Three voices, three kinds of lettering

Machines print in pixels: prices, labels, buttons, receipts. People speak in real type,
large and easy to read, because it is late and everybody is tired. Odete writes by hand.
The lamps are lamps, not a font.

## Rules

1. **Never cover** a customer's reflection, a speaker, the counter top, or the door. Speech
   finds its own place on the wall or the glass, with a thread back to whoever said it.
2. **Orange means your turn**: the ticket under your hand, the key to press, the last ten
   seconds. Nothing else is orange.
3. Colour never says anything alone. The last ten seconds also turn the board inside out;
   a thing you can't do is struck through as well as dim, and says why.
4. Movement is mechanical and short: a ticket is pushed in (3 steps), paper comes out a
   line at a time, lamps change column by column. All of it lands on whole pixels, and all
   of it can be interrupted. With reduced motion things are simply there.
5. A name of a customer's kind is only ever shown once the game says it is known.

## Every piece

| Piece | What it is | Where | Comes and goes | Sound |
| --- | --- | --- | --- | --- |
| Next bus | Lamp board: route, place, big minutes, time left as a row of lamps | Top left, over the dark corner | Lamps change column by column | `tick` in the last ten seconds |
| Money | The till's display; the last sale shows above the total, then rolls into it | Bottom right | Digits roll | `coin`, `till` |
| News | Till roll coming up out of the till | On the till | Feeds up, torn off after 4 s | `print`, `tear` |
| Right first time | A ticket punched once for each | In the rail, left of the till | Pushed in at two; torn when it ends | `streak`, `streak-lost` |
| Speech | A passenger's bus ticket: what they need on the stub, what they say beside it | Beside the speaker, over wall or glass | Printed in two steps, dropped | the voices, not mine |
| In your hands | Their price tickets, taken from the shelf with them. The front one is offered next | In the rail, left | Pushed in, pulled out | `take`, `putback` |
| What the button does | A price ticket with the key on it | At the thing itself, never on a reflection | Pushed in | none |
| Keys | Tickets lying in the rail | In the rail, middle | Go once you know them | none |
| Hints | Small pink note | Stuck to the till's left side | Slapped on, peeled off | `stick`, `peel` |
| Odete's note | Large pink note | Middle, over a dark shop | The same | the same |
| Receipt | The till prints the whole night | Up from the till, the full height | A line at a time; any key hurries it | `print`, `coin`, `tear` |
| Who wants what | One strip of till roll for each customer, hung on a rail: photo, then five lines | Whole screen | Rail slides down | `open`, `learned` |
| A keepsake | A lost-property tag on a string, then a hook | Middle | Swings in | `keepsake` |
| The day | One bay of shelving | Right, the shop stays visible on the left | Rolls in | `open`, `tab`, `buy`, `sell`, `place` |
| Settings, pause | A bay. A slider is a ticket pushed along its rail, a switch is a ticket that flips | Left | Rolls in | `move`, `tick` |
| Saves, records | Time cards in the rack by the door. One stamped row a night | Middle | Card lifts, is stamped | `stamp` |
| Between day and night | The shop's own shutter. `Open up` raises it, `Lock up` brings it down | Everything | Slat by slat | `shutter` |
| Credits | Till roll | Middle | Prints | `print` |

## Tested against the owner's words, and against other games

- *Departure boards, shop signage, printed receipts, old registers, employee documents,
  pixel lettering, retro retail equipment*: all here, and each is the thing that would
  really say it. No prop appears for its own sake; a vending machine, a cassette or a
  polaroid was left out for that reason.
- *No generic dashboard, rounded cards, gradients, oversized buttons*: there are no cards.
  There is a shelf.
- *Could it belong to another game?* A till and tickets could sit in any shop game. A till
  that has no name to print, a menu that is a night bus, and customers filed upside down
  could not.
