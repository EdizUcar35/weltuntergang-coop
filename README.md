# Project: Weltuntergang – SplitWolf co-op port

A port of **Project: Weltuntergang**, a 2002 Wolfenstein 3D total conversion by
**Kuki**, to **SplitWolf** (a Wolf4SDL fork with local split-screen
multiplayer). Two players can now play the whole mod together on one PC, one
on keyboard and one on a gamepad, side by side.

Kuki's mod only exists as a DOS executable. Its source code was never
released, so this port was rebuilt by reverse engineering that executable
(it still carries Borland debug information) and re-implementing every
gameplay change on top of SplitWolf. See
[docs/reverse-engineering.md](docs/reverse-engineering.md).

**This repository contains no game or mod data.** You need your own copy of
Wolfenstein 3D and the original Project: Weltuntergang release.

## Status

| Area | State |
|---|---|
| All 60 levels load and can be finished in co-op | done |
| Kuki's walls, sprites, status bar, faces, weapons, menus | done |
| New items: mines, acid puddles, armor, rifle shells, ladders and hatches (teleports), 3rd key | done |
| New weapons: sniper rifle (key 6), dual chainguns (key 5, after a second chaingun) | done |
| New enemies: tank (map code 106) and its commander, sandbag soldier, rocket soldier, professors, scenery "ghosts" | done |
| Kuki's enemy state tables, hit points, kill points, item drops, projectile damage | done |
| Kuki's new door type (map codes 102/103) and door textures | done |
| Ceiling/floor colours, music per level, B6K9 60-second time limit | done |
| Cheats: Kuki's MLI trap, debug keys (`--kuki`) | done |
| Motorcycle driving on B5K9 / B6K9 | **not yet** – the levels are playable on foot |

Co-op additions that Kuki's single-player mod did not need:
- keys are shared between the players,
- each player has their own armor, rifle shells and weapons,
- lives count down (3 each); a player who dies with no lives left ends the game,
- teleporting through a ladder fades only that player's view.

## Quick start

1. Build or download `splitwolf-welt.exe` (see [docs/INSTALL.md](docs/INSTALL.md)).
2. Put it in a folder together with Kuki's data files, SplitWolf's `lwmp`
   folder, `SDL2.dll`, `SDL2_mixer.dll` and `gamecontrollerdb.txt`.
3. Start it with:

   ```
   splitwolf-welt.exe --split 2 --splitlayout 2x1 --res 640 400
   ```

Full instructions: [docs/INSTALL.md](docs/INSTALL.md).
How the port works and how to change it: [docs/MODDING.md](docs/MODDING.md).

## Repository layout

| Path | What it is |
|---|---|
| `splitwolf/` | SplitWolf source with the port. All port code is under `#ifdef WELT` |
| `tools/` | Reverse-engineering and build tools (Python, bash) |
| `data/` | Analysis output: changed-function list, Kuki's state tables |
| `docs/` | Install guide, modding guide, reverse-engineering notes |

## Credits

- **Kuki** – Project: Weltuntergang (2002), all of its maps, art and design.
- **id Software** – Wolfenstein 3D and its released source code.
- **Ripper and contributors** – Wolf4SDL.
- **linuxwolf** – SplitWolf (https://bitbucket.org/linuxwolf6/splitwolf).
- Port: EdizUcar35 – project lead, testing and comparison with
  the original in DOSBox.

## How this port was made

This project was developed with AI assistance. The reverse engineering of
Kuki's executable, the analysis tools and the port code were written by
Claude (Anthropic), working step by step with the project lead, who tested
every build against the original mod and reported the differences. Commits
authored "Claude" are AI-written. Expect the code to need human review like any
other fan project.

## How this port was made

This is an AI-assisted project. The reverse engineering, the code changes and
the documentation were written with Anthropic's Claude, working from the
original executable and data. The project lead directed the work and tested
every build in co-op against the original DOS version, side by side. Expect
the kind of mistakes such a process can leave; bug reports with a level
(e.g. B6K10) and a screenshot from both versions are the most useful.

## How this was made

This port was developed with AI assistance. Ediz Uçar directed the project,
played and compared every build against the original mod in DOSBox and
reported the differences; the reverse engineering, code, tools and
documentation were written with Claude (Anthropic) as the coding assistant.
Every change was tested in game before it was kept, but expect rough edges and
please open an issue if you find one.

## Legal

The engine code is SplitWolf / Wolf4SDL and stays under the licences shipped
in `splitwolf/` (`license-id.txt`, `license-mame.txt`). Wolfenstein 3D is a
trademark of its owners. Project: Weltuntergang belongs to Kuki; this
repository holds no part of its data files, only code that reads them. It is a
non-commercial fan project.

Kuki released the mod as freeware ("You may distribute it freely") but has not
endorsed this port; he left the modding community in the mid-2000s. Get the
mod data from its original release. If Kuki or someone speaking for him asks
for this repository to be taken down, it will be.
