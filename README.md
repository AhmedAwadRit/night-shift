# Night Shift

You work nights in the shop at Bay 4 of a bus terminus. The people who get off the night buses look ordinary. Mop the floor and look down.

**[Play it in your browser](https://ahmedawadrit.github.io/night-shift/)**, on a computer or a phone. There is nothing to install.

![The shop during a shift. Customers in raincoats wait at the counter. In the polished floor at their feet are a moth, a dinosaur skeleton, a block of ice and a marble statue.](docs/night.jpg)

## How it plays

A clean floor is a mirror, and the mirror shows what your customers really are. That matters, because they all say the same ordinary things and mean different ones. "I could eat" from a person is a cheese sandwich. From a moth it is wool socks.

So you mop, look down, work out who you are serving, and fetch the right thing before their bus leaves. Mud hides the reflection. A wrong item gets you a hint. The wrong item for that particular customer gets you an incident.

If somebody misses their bus they stay in the shop. Serve them anyway and they lend a hand until dawn. Ignore them and they get into trouble.

Every night a different set of buses comes in, and by night 8 there are eight kinds of regular. Win one over and they stop bothering with the disguise and give you something they found on a bus. There is a story in that, and it has two endings.

## By day

![The same shop before opening, seen from above, with a panel for choosing what goes on each shelf.](docs/day.jpg)

Spend what you made. Choose what goes on every shelf, drag the fittings around, lay a better floor, and change the tiles, the counter, your apron and the name over the door. Where things stand changes how far you walk and how much of the floor you can see.

## Controls

| | Keyboard | Mouse or touch | Gamepad |
| --- | --- | --- | --- |
| Walk | WASD or arrows | Click a spot, or hold and lead | Stick or d-pad |
| Pick up, serve, use | E or Enter | Click it | A |
| Mop | Hold Space or Shift | Hold the right button, or the Mop button | Hold X |
| Switch what you are holding | Q | Click it | Y |
| Call the next bus early | R | The button by the board | LB |
| Who wants what | Tab | The button | Select |
| Pause | Esc | The button | Start |

By day: drag a fitting to move it, R to turn it, Q for the next tab.

The game saves by itself, in the browser you play it in. Settings has separate volumes, bigger lettering, drivers who wait half as long again, and switches for camera shake, flickering lamps and the picture next to each request.

## Running it yourself

You need [Node](https://nodejs.org) 24, or 22.12 and up.

```
npm install
npm run dev
```

| Command | What it does |
| --- | --- |
| `npm run build` | Checks the types and builds the site into `dist` |
| `npm test` | Tests the shop, the nights, the writing and the music, and has bots play two weeks of shifts |
| `npx tsx tests/balance.ts 16 all` | Bots of three abilities play 480 nights and report how the money goes |
| `npm run deploy` | Builds the game and puts it on the `gh-pages` branch, which is what the link above serves |

While the dev server is running, `?night=8` starts on that night, `?day=8` on the day before it, and `?night=8&bot=expert` lets a bot work the shift.

## How it is put together

TypeScript, [three.js](https://threejs.org) and Vite. Every model, texture, tune and sound is made by code when the page loads, so there are no asset files.

- `src/sim` is the whole game with no graphics in it. That is what the bots and tests play.
- `src/view` draws it. The floor is in [`floor.ts`](src/view/floor.ts): each frame is drawn twice, once from under the floor, where the disguises are missing.
- `src/ui` is the interface, `src/audio` the music and sound, and `src/game.ts` ties it together.
- [`docs/DESIGN.md`](docs/DESIGN.md) says what the game is trying to be and why the rules are the way they are.

## Credits

Lettering in [Jersey 10 and Jersey 20](https://github.com/scfried/soft-type-jersey) by Sarah Cadigan-Fried and [Departure Mono](https://departuremono.com) by Helena Zhang, both under the SIL Open Font License. three.js is under the MIT licence. The full texts are in [`public/licences.txt`](public/licences.txt).
