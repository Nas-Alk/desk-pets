# Desk Pets

Small pixel pets that live on your Windows desktop. They walk along the bottom of the screen and on the top edges
of windows, fly about, wash, sleep, and ask for food.

![All 25 pets](docs/all-pets.png)

![The baby dragon walking, running and flying](docs/dragon-moves.gif)

![The jerboa walking, running and flying](docs/jerboa-moves.gif)

## What it does

- 25 pets, 1 to 3 at a time. Every pet has 2 to 5 colours.
- Size from 1 (smallest) to 8 (biggest), for each pet or the same for all.
- Click a pet for hearts, or hold the mouse button and carry it.
- Rest the mouse on a pet and click the round button above it to feed it. A hungry pet asks for food. Nothing bad
  happens when you do not feed it.
- Ctrl + mouse wheel over a pet makes it bigger or smaller.
- Right-click a pet for the menu: change pets, size, come here, fly, sleep, hide, quit.
- Two or three pets greet each other, walk behind each other and sleep side by side.
- The pets hide while any part of a Remote Desktop window or a full-screen program is visible, and come back
  5 seconds after it is gone.
- "Start with Windows" is off until you tick it.
- The program has no network code; the build stops if any is found.

Pets by group:

| Group | Pets |
|---|---|
| Home | bunny, cat, hamster, puppy |
| Forest | fox, hedgehog, koala, monkey, panda, raccoon |
| Birds | falcon, owl, parrot |
| Farm and desert | baby camel, duckling, jerboa, lamb |
| Water | axolotl, frog, penguin, turtle |
| Fantasy | baby dragon, dinosaur, little ghost, unicorn |

## Build

You need Windows with .NET Framework 4.8. The build uses the C# compiler (`csc.exe`) that comes with it, so there is
nothing to install or download. In the folder of this repository:

```
powershell -NoProfile -ExecutionPolicy Bypass -File src\build.ps1
```

The result is `build\DeskPets.exe`, one file with all pets inside. A pet file that is not right is left out, and the
build says so.

To run the self-test as part of the build:

```
powershell -NoProfile -ExecutionPolicy Bypass -File src\build.ps1 -Test
```

It opens no window and writes its report and pictures to `build\engine\selftest`.

## Run

Double-click `build\DeskPets.exe`, choose your pets and click Start. The program is not signed, so Windows may warn
about it, mostly when the file came from another computer.

If nothing appears, a Remote Desktop window or a full-screen program is visible. Close or minimise it and wait
5 seconds. Until then only the bunny icon near the clock is there.

To close it, right-click a pet or the icon near the clock and choose Quit.

Settings and a small log are kept in `%APPDATA%\DeskPets`. To remove the program, untick "Start with Windows" if you
ticked it, quit, then delete the exe and that folder.

## Add a pet

A pet is one JSON file with text pictures. There are two ways to use a new one:

- Put it in `animals\` and build again.
- Put it in `%APPDATA%\DeskPets\pets` and start the program again. No build is needed.

[CONTRIBUTING.md](CONTRIBUTING.md) shows how to draw one with the Python tools, and
[docs/PET-FORMAT.md](docs/PET-FORMAT.md) describes the file. This is what a finished pet looks like:
[the sheet of the fox](docs/fox-sheet.png).

## What is tested and what is not

Tested, by the self-test and without any window:

- the rules for hiding, window edges, settings, menu, food and the chooser
- every pet for 9 simulated runs of 10 minutes on a pretend desktop, with one or two screens
- reading the list of windows on one real desktop

Not tested, as far as this repository can show:

- the pets on a real screen: how the windows look and move, and clicking, dragging and feeding with a real mouse
- real computers with several screens or different scaling
- other versions of Windows, and "Start with Windows" after a restart

If you try one of these, a report of what you saw is welcome.

## Folders

| Folder | What is in it |
|---|---|
| `src` | the program (C#) and `build.ps1` |
| `animals` | one JSON file for each pet, and `_fx.json` with the small pictures (hearts, stars, notes) |
| `tools` | the Python scripts that draw and check the pets |
| `docs` | the description of the pet format, and pictures |

## Licence

MIT, see [LICENSE](LICENSE).

## Roadmap

- Done in 1.1: a small floating control menu. Pick one pet or all, then feed, play, fly, sleep, wake, hide or call them. See [docs/MENU.md](docs/MENU.md).
- More pets and a built release.

