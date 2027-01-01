# Saved games

Five places to keep a game. Each is one file that anybody can read, in
`%APPDATA%\Night Shift\saves\`: `slot_1.json` to `slot_5.json`. Paste that folder name into the
address bar of File Explorer to get there. To back a game up, copy its file. To move it to
another computer, copy it into the same folder there.

`native/sim/save_io.gd` does everything described here, and `native/tests/sim/test_saves.gd`
checks it.

## Bringing a game over from the browser version

The browser version keeps one game, inside the browser you played it in.

1. Open the browser version where you played it: same browser, same address.
2. Press F12 and choose the tab called Console.
3. Type this and press Enter:

       copy(localStorage['night-shift.save'])

   Nothing seems to happen, but your game is now on the clipboard. If the browser wants you to
   type `allow pasting` first, do that, or type the line by hand.
4. Paste it into an empty file in Notepad and save that, under any name.
5. Start Night Shift and, with its title on the screen, drag the file onto the window and let go.
   It goes into the first empty place of the five. If there is none, the game says so and
   changes nothing.

If step 3 does not work, look under the tab called Application (Storage in Firefox), then Local
Storage. Copy the whole value beside `night-shift.save` and paste that into the file.

It does not matter if the text comes with quotation marks round it, with line breaks, or as
part of everything the page has stored. Nothing is lost on the way: the shop and what is on
every shelf, the money, the night, who trusts you, what you have learned, what has been given
back, the name on the badge, the notes you have had, how it ended, and the record of every night.
The browser's copy is only read, so it is still there afterwards.

Tried with two real games from the finished browser version, played in Edge. Both came over
whole, and the next two nights went exactly as they did in the browser version.

Settings, such as loudness, are not part of a saved game and do not come over.

The text is checked before it is used. If something in it makes no sense, the game says what,
and nothing already saved is touched.

## What is in a file

    {
        "game": "Night Shift",
        "version": 1,
        "saved": "2026-12-30T11:42:05",
        "minutes": 83.5,
        "save": { "v": 1, "night": 5, "money": 154.5, "fixtures": [ … ], … }
    }

| | |
| --- | --- |
| `game` | Always `Night Shift`. |
| `version` | The shape of this file. It goes up only if the shape changes. |
| `saved` | When, by the computer's own clock. |
| `minutes` | Time played, or -1 if nobody was counting. The browser version never did. |
| `save` | The game itself, with the names the browser version uses and its order of shelves. This version adds three things of its own once there is something to put in them: `folk`, what people with a story remember, and `stock` and `ordered`, below. |

`stock` is how many pieces of each product are behind the curtain, and `ordered` is how many are
paid for and come before the next opening, both by product: `"stock": { "water": 5 }`. A box on the
floor or in the clerk's arms counts as behind the curtain. A game without the two, so every game
from the browser or from before goods were counted, is taken up as it is: its shelves keep what is
on them, and the stockroom begins with one box of each product they hold.

The load screen reads the rest out of `save`: the night about to be worked, the money, how many
of the eight regulars have been served and how many have given something back, the name on the
badge, and how it ended.

## When something goes wrong

**The computer goes off while saving.** The new file is written beside the old one, read back,
and only then put in its place. Whatever moment the power goes, there is a whole game to come
back to: the new one if it was finished, otherwise the one from before.

**A file is damaged.** The one from before it is kept as `slot_1.backup.json`, and is used
instead. The game says so.

**Both are damaged.** The place shows as damaged and cannot be opened. It can still be saved
over, because of the next rule.

**A damaged file is never written over.** The next time you save there, it is moved aside as
`slot_1.damaged-20261230-114205.json` and left alone for good. These are the only files the
game never cleans up. Delete them whenever you like.

**The file is from a newer version of the game.** It is left exactly as it is. It cannot be
opened or saved over until the game is updated.

**The disk is full or the folder is locked.** The game says so, and the last save is still there.

**The game itself makes a mistake.** Before anything is written it is checked in the same way as
a game from the browser. One that makes no sense is not written down, and the last good one
stays.

## For whoever builds the load screen

| | |
| --- | --- |
| `SaveIo.list()` | Five `SaveIo.Card`s: `slot`, `state`, `night`, `money`, `met`, `found`, `name`, `ended`, `saved`, `minutes`, `problem`. |
| `SaveIo.latest()` | The place played most recently, for Continue. 0 if there is none. |
| `SaveIo.read(slot)` | A `Save`, or null. |
| `SaveIo.write(slot, save, minutes)` | True if it is safely on the disk. |
| `SaveIo.erase(slot)` | Also erases the backup. Ask first. |
| `SaveIo.from_browser(text)` | A `Save`, or null. Nothing is kept until it is written to a place. |
| `SaveIo.problem` | Why the last of these did not work, in a sentence for the player. |

`state` is `empty`, `good`, `damaged`, `newer`, or `backup`, which means that the one from
before will be opened. Both `good` and `backup` can be opened.
