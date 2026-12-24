# Open issues and next steps

## Fixed after the split-screen tests (24 Dec 2026)

- Overlay map sized from the view (small: about 30 % of the width, large:
  55 %); Tab and gamepad Back cycle small -> large -> off per player.
- 2x2 layout: full status bars with labels.
- 3 players: the free quarter shows a team map with the player list.
- Player markers and the list use each player's colour; the list shows HP
  and ammo and shrinks to fit.
- Weapons stay: a player who died can take the weapon again.

## Fixed later the same day

- 3-4 players on big levels overflowed the actor list (enemy copies):
  MAXACTORS 1000.
- Players 2-4 could start behind a wall (SoD Tunnels 2/3): they now start
  in the start's room.

## Known limits

- Saves are tied to the screen layout and resolution (SplitWolf stores the
  view sizes in the save): a split-screen save loads with the same number
  of players, an online save only online. The launcher keeps the two kinds
  apart (`savegam?` and `netgame?`).

## Not tested yet

- Launcher and the new exes on Windows in an online game (connection screen
  in the window, Ctrl+V code, co-op rules, resync, team exit, weapons stay).
- A real data-only mod in `mods\`, wolfmod.exe and the new launcher on
  Windows (Add a mod / Add a map, Continue).
- Saves made with older builds.

## Next steps (decided earlier, waiting for the internet test)

- 3-4 players online.
- Relay server for networks where hole punching fails (CGNAT).
- Weltuntergang motorcycle levels (E5F9/E6F9).
- HD stage 1 (higher internal resolution).
- GitHub Release with ready zip files (no game data).
- Mod compatibility tier 2: graphics/sound layout read from the data at
  run time, tables from a mod's EXE into mod.ini, sprite order by shape.
- Map editor: multiple selection/copy of areas, map border fixer, a test
  on Windows by the user.
