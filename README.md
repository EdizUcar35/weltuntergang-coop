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

Want plain Wolfenstein 3D / Spear of Destiny co-op without the mod? Use
[EdizUcar35/wolf3d-online-coop](https://github.com/EdizUcar35/wolf3d-online-coop):
the same engine with every Weltuntergang change removed.

| You want | Use |
|---|---|
| Weltuntergang, split-screen on one PC | this repository (works now) |
| Weltuntergang over the internet, two PCs | this repository (same exe; launcher or `--host` / `--join`) |
| Wolfenstein 3D / Spear of Destiny co-op, split-screen or internet | [wolf3d-online-coop](https://github.com/EdizUcar35/wolf3d-online-coop) |

## Status

Levels are named E*n*F*m* = episode *n*, floor *m* (E6F10 is the sixth
episode's secret tenth floor).

| Area | State |
|---|---|
| All 60 levels load and can be finished in co-op | done |
| Kuki's walls, sprites, status bar, faces, weapons, menus | done |
| New items: mines, acid puddles, armor, rifle shells, ladders and hatches (teleports), 3rd key | done |
| New weapons: sniper rifle (key 6), dual chainguns (key 5, after a second chaingun) | done |
| New enemies: tank (map code 106) and its commander, sandbag soldier, rocket soldier, professors, scenery "ghosts" | done |
| Kuki's enemy state tables, hit points, kill points, item drops, projectile damage | done |
| Kuki's new door type (map codes 102/103) and door textures | done |
| Ceiling/floor colours, music per level, E6F9 60-second time limit | done |
| Cheats: Kuki's MLI trap, debug keys (`--kuki`) | done |
| Motorcycle driving on E5F9 / E6F9 | **not yet** – the levels are playable on foot |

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
Online play over the internet, co-op balance rules and resync:
[docs/NETPLAY.md](docs/NETPLAY.md). The launcher (`tools/launcher/`, built
with `tools/build-launcher.sh`) lists every game folder under `games\`
that has a `game.ini`; Weltuntergang's is in `tools/play/weltuntergang/`.

## Repository layout

| Path | What it is |
|---|---|
| `splitwolf/` | SplitWolf source with the port. All port code is under `#ifdef WELT` |
| `tools/` | Reverse-engineering and build tools (Python, bash); `export-vanilla.sh` generates wolf3d-online-coop |
| `data/` | Analysis output: changed-function list, Kuki's state tables |
| `docs/` | Install guide, modding guide, reverse-engineering notes |

## Credits

- **Kuki** – Project: Weltuntergang (2002), all of its maps, art and design.
- **id Software** – Wolfenstein 3D and its released source code.
- **Ripper and contributors** – Wolf4SDL.
- **linuxwolf** – SplitWolf (https://bitbucket.org/linuxwolf6/splitwolf).
- **Ediz Uçar** – this port: project lead, testing and comparison with the
  original in DOSBox.

## How this was made

This port was developed with AI assistance. Ediz Uçar directed the project,
played and compared every build against the original mod in DOSBox and
reported the differences; the reverse engineering, code, tools and
documentation were written with Claude (Anthropic) as the coding assistant;
commits authored "Claude" are AI-written. Every build was smoke-tested on all
60 levels and played in co-op, but not every change has been checked in game
yet, so expect rough edges and please open an issue if you find one. The most useful bug reports name the
level (e.g. E6F10) and include a screenshot from both versions.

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
