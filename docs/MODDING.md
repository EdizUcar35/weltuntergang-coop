# Modding guide

How the port is put together, and where to look when you want to change it or
port another Wolf3D mod the same way.

## 1. One source tree, one switch

Everything specific to Weltuntergang is inside `#ifdef WELT` blocks in
`splitwolf/`. `VERSION_WELT` in `version.h` turns on `WELT` (plus the usual
`GOODTIMES` and `CARMACIZED`). Building any other variant gives unchanged
SplitWolf, so a diff of `#ifdef WELT` blocks is a complete list of the port.

```
grep -n "ifdef WELT" splitwolf/*.cpp splitwolf/*.h
```

## 2. Where things live

| File | What the WELT code does |
|---|---|
| `version.h` | `VERSION_WELT` |
| `wl_def.h` | Kuki's item types, `wp_weltrifle`, per-player `armor`, `superammo`, `gotdcg`, `dcgout`, `hasrifle`, door type `dr_welt6`, prototypes |
| `id_lwmp.h` | `armor_mp` etc. – per-player accessors (`LWMP_VAR`) |
| `wl_act1.cpp` | `statinfo[]` table generated from Kuki's exe; `SpawnStatic` bonus list |
| `wl_act2.cpp` | tank (`SpawnMecha`, `T_MechaFire`), commander (`SpawnHitler`), scenery ghosts, flame damage, `welt_states.inc` |
| `welt_states.inc` | **generated** patch of enemy states and hit points (see 4.) |
| `welt_art.h` | **generated** bitmap of sprites / pictures Kuki redrew |
| `wl_agent.cpp` | pickups (`GetBonus`), armor, rifle, dual chainguns, ladders, HUD, weapon switching, shared keys, E6F9 timer |
| `wl_state.cpp` | `DamageActor` / `KillActor` rules, points and drops |
| `wl_draw.cpp` | rifle and dual-chaingun drawing, door textures, ceiling/floor colours, teleport fade |
| `wl_game.cpp` | map codes 106 and 102/103, co-op game over / restart |
| `wl_play.cpp` | Kuki's music table, MLI trap |
| `wl_menu.cpp` | Kuki's episode and difficulty names |
| `id_lwmp.cpp` | keeps SplitWolf's BMP art from covering Kuki's art |

## 3. Kuki's art vs. SplitWolf's `lwmp` art

SplitWolf loads replacement BMPs from `lwmp/` (weapons, faces, status bar, and
8-direction versions of some enemies). For a mod with its own art this is
wrong: it would show id's original look. `welt_art.h` lists every sprite and
VGAGRAPH picture that differs between Kuki's data and Wolf3D 1.4;
`LWMP_GetSprite` / `LWMP_GetChunkPic` refuse replacements for those. Sprites
SplitWolf adds itself (the partner's BJ, gibs, flags) are untouched.

To regenerate it for other data, decode both VSWAP/VGAGRAPH sets with
`tools/vswap.py` (`VSwap.sprite(n)`) and `tools/vgagraph.py` (`VGA.expand(n)`),
list the indices that differ and rewrite the two bit tables.

## 4. Enemy states from the executable

Kuki's exe keeps symbol names, so every `statetype s_*` can be read directly:

```bash
python3 tools/kuki_states.py WOLF3D.EXE data/kuki-states.json   # Kuki
python3 tools/sw_states.py splitwolf /tmp/sw.json                 # SplitWolf
```

Diffing the two gives the fields to change (rotate flag, sprite, tics, think,
action, next). `welt_states.inc` is the result: `WeltPatchStates()` runs once
in `InitGame()` and also loads Kuki's `starthitpoints` table. If you change a
state by hand, do it there.

## 5. New sprites

Kuki's VSWAP has 16 sprites after the original 436. They are appended to the
sprite enum as `SPR_WELT_*` (after SplitWolf's own sprites) and
`PM_GetSprite` in `id_pm.h` maps them back to VSWAP pages 436-451.

## 6. Adding a pickup

1. Add a type to the `WELT` part of `wl_stat_t` in `wl_def.h`.
2. Map a map code to it in the `WELT` `statinfo[]` table (`wl_act1.cpp`).
3. Add it to the bonus list in `SpawnStatic` so it can be touched.
4. Handle it in `GetBonus` (`wl_agent.cpp`). Use the `_mp` variables so each
   player keeps their own state; call `sb(DrawHealth())` etc. to update only
   that player's status bar.

## 7. Per-player state

SplitWolf keeps one copy of most game state per player. A field declared as
`LWMP_DECL(name)` in `gametype` plus `#define name_mp LWMP_VAR(name)` in
`id_lwmp.h` is read as `gamestate.name_mp` for the active player. To touch
every player use:

```c
int c;
for (LWMP_REPEAT(c))
{
    gamestate.keys_mp |= 1;
    sb(DrawKeys ());
}
```

## 8. Testing

Use the Linux test build and its environment variables (see INSTALL.md) to
put a player anywhere, give items and save frames. A full smoke test is a loop
over `--tedlevel 0..59` with `WELT_FRAMES=500`; every run must save a frame.

## 9. Open work

- **Motorcycle levels (E5F9, E6F9).** Kuki rewrote `ControlMovement`,
  `ClipMove`, `TryMove` and `VictoryTile` for them (`addspeed` at gamestate
  offset 0x4a34). Weapons and ammo are hidden there, `superammo` doubles as the
  steering indicator (sprites 193/194 lean left/right, sprite 1 straight).
  Mines on these levels add `US_RndT()*5` damage; flames do ×10 on E5F9.
- Kuki's intermission/victory text changes (`LevelCompleted`, `Victory`).

## Keeping wolf3d-online-coop in sync

The plain Wolfenstein 3D repository
([wolf3d-online-coop](https://github.com/EdizUcar35/wolf3d-online-coop)) is
generated from this one, so engine and netplay work is done here once:

```bash
tools/export-vanilla.sh ../wolf3d-online-coop   # deletes everything but .git there; --check only lists
```

The script copies `splitwolf/`, removes every `#ifdef WELT` block with
unifdef, drops `welt_art.h` / `welt_states.inc`, renames the test hooks
(`WELT_TEST` → `SW_TEST`, `WELT_SHOT` → `SW_SHOT` …), copies the build
scripts with Wolfenstein 3D as default variant and takes README, INSTALL and
the start scripts from `tools/vanilla/`. It stops if any Weltuntergang
reference is left. Rule for new code: anything only the mod needs goes under
`#ifdef WELT`.
