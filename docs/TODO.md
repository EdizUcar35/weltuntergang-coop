# Open issues and next steps

## Bugs seen in split-screen tests (24 Dec 2026)

1. **2 players:** the overlay map is too big and covers much of the view.
   Its size follows the view height only; with tall 2x1 views it gets huge.
   Size it from the view area/width and cap it (about a quarter of the
   view).
2. **4 players (2x2):** each player's status bar is drawn too small and cut
   off (labels missing, top cut).
3. **3 players (2x2):** the fourth quarter stays empty, shows a leftover
   sprite piece and a red bar, plus a full-size status bar. Fill it (e.g. a
   large shared map) or use another layout; the status bar problem of
   4 players is there too.
4. **Overlay map, 3-4 players:** the teammate list only fits HP (ammo is
   cut off); the list needs a more compact form.
5. **Overlay map:** player markers should use each player's own colour (the
   uniform / face background colour: P1 green, P2 red, ...), also in the
   teammate list, so players find each other faster.

## Not tested yet

- Launcher and the new exes on Windows in an online game (connection screen
  in the window, Ctrl+V code, co-op rules, resync, team exit, weapons stay).
- A real data-only mod in `mods\`.
- Saves made with older builds.

## Next steps (decided earlier, waiting for the internet test)

- Mid-session adaptive input delay.
- 3-4 players online.
- Relay server for networks where hole punching fails (CGNAT).
- Weltuntergang motorcycle levels (E5F9/E6F9).
- HD stage 1 (higher internal resolution).
- GitHub Release with ready zip files (no game data).
- Easier map making: guide to map editors and a mod template.
