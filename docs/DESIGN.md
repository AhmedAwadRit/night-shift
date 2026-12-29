# Night Shift: game design

You work nights at the mini market in Bay 4 of a bus terminus. The people who get
off the night buses look ordinary. Mop the floor and look down.

## The one idea

**The floor is a mirror, and the mirror tells the truth.** Under strip lights, a
clean shop floor reflects whoever is standing on it. Above the floor: a person in
a coat. Below it: a moth in a coat's place.

It only works here. A night shop is the one room lit brighter than the sky, and
mopping is already the night clerk's job. So the chore becomes the way you see.

Everything else hangs off that:

| Ordinary shop thing | What it does in this game |
| --- | --- |
| Mopping | Lets you see who you are serving |
| The bus timetable | Sets the pressure. Passengers have to be served before it leaves |
| What you stock | Decides who you are able to help |
| Where you put shelves | Decides your walking, and what blocks the view of the floor |
| Flooring upgrades | Better sight, not just better looks |
| Regulars | Stop bothering with the disguise once they trust you |

## Player promise

You are good at a strange job. You start out guessing and end up knowing every
passenger by their footprints.

Tone: retail deadpan. Nobody here is a monster to beat. They are customers, they
have had a long day, and they would like some socks.

## Core loop contract

Player **reads the floor and fetches the right thing** to **serve everyone before
the bus leaves**, while **dirt, distance and empty shelves** create risk. Success
gives **money and trust**. Failure **strands a passenger in the shop**, or sets
off whatever that passenger does when upset.

- **5-30 seconds:** hear a line, look down, decide what it really means, fetch, hand over.
- **1-2 minutes:** a bus. Before it: mop, restock, brew. During it: serve. After it: clean up.
- **A night (5-7 min):** a timetable of buses, then the receipt.
- **Between nights:** spend it. Rearrange, restock, refloor, repaint.
- **The campaign:** earn eight regulars, and find out about your own reflection.

What a better player does: mops where people will stand rather than everywhere,
keeps the counter's sightline open, puts fast sellers behind the till, carries for
two customers at once.

## Same words, different customer

Customers say ordinary things. What the words mean depends on who is in the floor.

> "It's freezing out there."
> A person wants coffee. A body of water means it literally, and wants salt.

| | Hungry | Thirsty | Freezing | Sore | Bored on the bus |
| --- | --- | --- | --- | --- | --- |
| **Person** | Sandwich | Water | Coffee | Painkillers | Newspaper |
| **Moth** | Wool socks | | Candles | | Light bulb |
| **Reservoir** (water, one carp) | Fish flakes | Water | Salt | | |
| **Beetroot** | Plant food | Water | Wool socks | | |
| **Pigeons** (seven, one coat) | Bird seed | | Newspaper | | Biscuits |
| **Frost** | Ice lolly | | Ice | Frozen peas | |
| **Statue** | | | Wool socks | Superglue | Newspaper |
| **Fossil** (small theropod) | Hot dog | Milk | | Milk | Newspaper |
| **Signal** (a radio mast) | Batteries | | | Tin foil | |

Rules for a fair puzzle:

1. Every answer can be reasoned out from what the thing is and what the product does.
2. A wrong item is refused with a hint. It costs time, not the customer.
3. A harmful item (vinegar near a beetroot, heat near frost) sets off that species' incident.
4. Whatever you learn is written in the notebook for good.

## Fail forward

Miss the bus and the passenger stays. Serve them anyway and they lend a hand until
dawn. Leave them sitting there and they get into trouble.

This is also the plot, so the player lives it before anyone says it.

## The story

Your own reflection is an apron with nobody in it.

The day shift, Odete, leaves you notes. You never meet. Each species, once it
trusts you, hands back something it found on a night bus: a scarf, an umbrella,
mittens, boots, a hat, a watch, a coat, and finally your name. Each one is a perk,
and each one turns up in your reflection. You are what was left on the bus and
never claimed. Odete found the box and needed someone for nights.

The last bus reads NOT IN SERVICE and has a seat on it. Get on, or stay on shift.

## Art direction

- **32-bit low-poly**, rendered small and scaled up hard, dithered to 15-bit colour.
  One deliberate anachronism: a real-time mirror floor.
- **Colour is truth.** Disguises are raincoat colours: navy, putty, grey. The floor
  world is saturated. As regulars drop the disguise, the shop itself fills with colour.
- **Bottle green and strip-light mint** run the picture. Orange is for things that need you.
- The shop is the only lit thing for miles. South and east of it there is nothing.
- **Interface comes from the shop:** shelf-edge labels, price-gun stickers, the till
  receipt, the dot-matrix board on the front of a bus.

## Nights

| Night | New | Teaches |
| --- | --- | --- |
| 1 | People, then one Moth | Serve, mop, look down |
| 2 | N12 Lamp Works: Moths | Same words, different meaning |
| 3 | N4 Reservoir | Tells above the floor: wet footprints |
| 4 | N7 Allotments: Beetroot | Harmful items |
| 5 | Pigeons, who live at the depot | Reading a mixed bus |
| 6 | N9 Cold Storage: Frost | Freezer goods, spoiled by heat |
| 7 | N15 Museum: Statue, Fossil | Full buses |
| 8 | N20 Radio Mast: Signal | Everything at once |
| 9+ | Every route | Trust, until the last bus |

## How it is built

TypeScript, Three.js, Vite, static files on GitHub Pages. No downloads for the
player beyond the page: every model, texture and sound is generated in code.

`src/sim` is the game with no graphics in it, so a bot can play a hundred nights in
a few seconds and tell us whether the money works. `src/view` draws it. `src/ui` is
the interface.
