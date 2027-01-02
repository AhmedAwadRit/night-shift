# Night Shift

You work nights in the shop at Bay 4 of a bus terminus. The people who get off the night buses look ordinary. Mop the floor and look down.

**[Download for Windows](https://github.com/AhmedAwadRit/night-shift/releases/download/demo-13/NightShift-Windows.zip)** (169 MB) or **[for Mac](https://github.com/AhmedAwadRit/night-shift/releases/download/demo-13/NightShift-Mac.dmg)** (195 MB), or look at [the game's page](https://ahmedawadrit.github.io/night-shift/) first. This is demo 13, an early version. There is blood in it.

![The shop with a clean floor. Ordinary people in coats stand at the counter. The floor below them shows a beetroot, a moth, a dinosaur skeleton and a creature made of water.](site/pictures/floor-clean.webp)

**On Windows**, unzip the file and double-click `NightShift.exe`. There is nothing to install. The game isn't signed, so Windows doesn't know who made it and may say it protected your PC. Choose **More info**, then **Run anyway**. It needs 64-bit Windows 10 or 11 and a graphics card with Vulkan.

**On a Mac**, open the file and drag Night Shift onto Applications. The game isn't signed with Apple, so the first time your Mac won't open it with a double-click. Hold Control, click the game, choose **Open**, then **Open** again. From macOS 15 on, double-click it once, then go to System Settings, Privacy & Security and choose **Open Anyway**. It needs macOS 11 or later, on an Intel Mac or one with an Apple chip.

The first start on a Mac can take a minute or two. Until the window opens, only its icon in the Dock moves. Older Intel Macs draw the game in a simpler way that looks nearly the same.

This demo has only been played by a computer so far: on one Windows 10 PC, and on GitHub's Macs with macOS 15 and 26.

## How it plays

Before the first night you choose who is on: a man or a woman, hair and skin.

![Before the first night. The clerk, a woman with ginger hair in a bob, stands by the counter in an orange apron. Beside her a panel asks who's on tonight.](site/pictures/start.webp)

A clean floor is a mirror, and the mirror shows what your customers really are. That matters, because they all say the same ordinary things and mean different ones. "I could eat" from a person is a cheese sandwich. From a moth it is wool socks.

So you mop, look down, work out who you are serving, and fetch the right thing before their bus leaves. Mud hides the reflection, and where nobody mops for long, something moves in.

Odete leaves you notes about everybody: how to tell them, what hurts them, and what they like, though never outright. Reading them costs time, and guessing costs something else. Get it right first time and the bus waits a little longer.

![Odete's notes, open over the darkened shop, with clues about somebody she calls Drip. Below them the departure board counts down.](site/pictures/notes.webp)

Three lamps hang over the counter. A wrong item dims one, except the first time with each kind of customer. Something that hurts the customer puts one out, and so does a missed bus. Three right in a row light one again. Whoever puts out the last one gets you, each of them in their own way, and the night starts again. Those scenes are bloody.

Coffee, hot dogs, sandwiches, noodles, slush and waffles you make yourself, the way they were asked for. People pay in notes and coins, and you count out the change. By day there is a calculator to buy that does the sums.

![The sandwich counter from close by, with an empty board. The order says brown bread, cheese, pickle.](site/pictures/sandwich.webp)

Every night a different set of buses comes in, and now and then a new kind of customer with them. Each has a habit to learn: one has to be asked in and throws no reflection at all, one wants two of everything, one is asleep. Some nights have a rule, on a card by the clock, and on one of them half the town is in costume.

Win a regular over and they stop bothering with the disguise and give you something they found on a bus. There is a story in that, and it has two endings.

## By day

![The shop between two nights, from above, with a panel of shelves, crates and fridges to put out.](site/pictures/shop.webp)

Spend what you made. Choose what goes on every shelf, drag the fittings around, lay a better floor, and change the tiles, the posters, your clothes and the name over the door. Where things stand changes how far you walk and how much of the floor you can see.

## Keys

| | Keyboard | Mouse |
| --- | --- | --- |
| Walk | WASD or arrows | Click a spot |
| Pick up, serve, use | E or Enter | Click it |
| Mop | Hold Space or Shift | Hold the right button |
| Put it back, or say you haven't got it | F | Click the words |
| Look closer at something | C | Click the words |
| Switch what you are holding | Q | Click it |
| Odete's notes | Tab | The button |
| Pause | Esc | The button |

Controllers should work, but nobody has played with one in their hands yet. Saved games are kept in `%APPDATA%\Night Shift` on Windows and in `~/Library/Application Support/Night Shift` on a Mac.

## What is in here

| | |
| --- | --- |
| `native` | The game for Windows and Mac, made with [Godot](https://godotengine.org). `native/sim` is the whole game with no graphics in it, which is what the bots and tests play. `view` draws it, `ui` is the interface, `audio` the music and sound |
| `art`, `audio` | What the models and the sounds are made from: Blender files and the scripts that build them |
| `site` | [The page](https://ahmedawadrit.github.io/night-shift/) the game is downloaded from. `npm run deploy` puts it up |
| `docs/native` | Notes on how the game came about, and [what changed in each demo](docs/native/CHANGELOG.md) |
| `src`, `public`, `tests` | The first version, which ran in the browser |

To run the game from here, open `native/project.godot` in Godot 4.8 and press F5. The first time takes a while, because Godot brings in every model and sound.

The Mac version is made with Godot 4.6.3, because newer ones crash on Macs with an Intel processor. `tools/native/mac.sh` makes it on a Mac, with three small corrections to Godot for Intel Macs (`mac_engine.patch`), and [a GitHub workflow](.github/workflows/mac.yml) does that and then plays it on four of them.

## The browser version

Night Shift began as a browser game. It is finished, nothing new will be added to it, and you can [still play it](https://ahmedawadrit.github.io/night-shift/browser/), on a phone too.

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

While the dev server is running, `?night=8` starts on that night, `?day=8` on the day before it, and `?night=8&bot=expert` lets a bot work the shift.

TypeScript, [three.js](https://threejs.org) and Vite. Every model, texture, tune and sound is made by code when the page loads, so there are no asset files.

- `src/sim` is the whole game with no graphics in it. That is what the bots and tests play.
- `src/view` draws it. The floor is in [`floor.ts`](src/view/floor.ts): each frame is drawn twice, once from under the floor, where the disguises are missing.
- `src/ui` is the interface, `src/audio` the music and sound, and `src/game.ts` ties it together.
- [`docs/DESIGN.md`](docs/DESIGN.md) says what the game is trying to be and why the rules are the way they are.

## Credits

The game is made with Godot, under the MIT licence. Its lettering is [Galmuri](https://github.com/quiple/galmuri) by Lee Minseo, [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next), [Kalam](https://fonts.google.com/specimen/Kalam) and [Playwrite PT](https://github.com/TypeTogether/Playwrite), all under the SIL Open Font License. Many of its sounds began as recordings that people of freesound.org gave away under CC0. Everything from outside, with its makers and terms, is in [`docs/native/ASSET_LICENSES.md`](docs/native/ASSET_LICENSES.md), and the game shows the licences under Credits.

The browser version uses [Jersey 10 and Jersey 20](https://github.com/scfried/soft-type-jersey) by Sarah Cadigan-Fried and [Departure Mono](https://departuremono.com) by Helena Zhang, both under the SIL Open Font License. three.js is under the MIT licence. The full texts are in [`public/licences.txt`](public/licences.txt).
