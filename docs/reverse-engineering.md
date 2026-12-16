# Reverse-engineering notes

Source: Project: Weltuntergang final release, `WOLF3D.EXE` (491,157 bytes,
27 Feb 2002). Reference: id Software's released Wolfenstein 3D source.

## 1. The executable has debug information

The exe is not compressed and ends with 182 KB of Borland Turbo Debugger
information (TDINFO v3.10, magic `0x52FB`):

- names, addresses and sizes of 545 functions,
- 11,776 line-number records (code address → source line),
- names and DOS timestamps of 31 source files,
- type information: enum members, struct fields, local variable names,
- global symbols, including every `statetype s_*` and data table.

`tools/tdinfo.py` parses it; `tools/disasm.py` disassembles one function with
symbol names (capstone, 16-bit). Kuki's data segment is at paragraph 14766.

## 2. What changed

16 of 31 source files have timestamps between 1999 and 2002. Comparing each
function's line span with id's source (`tools/compare_src.py`) found **53
changed functions (~690 lines) and 2 new ones** (`SpawnMecha`,
`T_MechaFire`). Full list: `data/function-comparison.txt`. Functions changed
without a line-count change were found by reading the disassembly.

## 3. Game state

Kuki's `gametype` (offsets in DGROUP): difficulty `0x49ee`, mapon `0x49f0`,
health `0x4a00`, ammo `0x4a02`, keys `0x4a04`, bestweapon `0x4a06`, weapon
`0x4a08`, chosenweapon `0x4a0a`, episode `0x4a14`, victoryflag `0x4a2e`,
**armor `0x4a30`, superammo `0x4a32`, addspeed `0x4a34`, gotdcg `0x4a36`,
dcgout `0x4a38`**.

Kuki's item enum: dressing, block, bo_lamp, bo_gibs, bo_plama, bo_alpo,
bo_firstaid, bo_key1-4, bo_cross, bo_chalice, bo_bible, bo_crown, bo_clip,
bo_clip2, bo_machinegun, bo_chaingun, bo_food, bo_fullheal, bo_25clip,
bo_armor, bo_spear, bo_question, bo_drabina, bo_gun.

## 4. Map codes

| Code | Kuki | Meaning |
|---|---|---|
| 55 | `bo_crown` slot | rifle shells: +4, max 50 |
| 56 | `bo_fullheal` slot | mine: `US_RndT()/4` damage, plus `US_RndT()*5` on B5K9/B6K9 |
| 57 | `bo_plama` | acid puddle: 1 damage per touch, stays |
| 60 | `bo_gun` | sniper rifle (weapon 4, key 6) |
| 63 | `bo_armor` | armor = 50 |
| 41 / 67 | `bo_question` / `bo_drabina` | hatch / ladder: noclip + 9 × `Thrust(1 or 180, max)` ≈ 6.2 tiles east / west |
| 85 | `bo_key3` | third key (HUD top-left box) |
| 72-86 | new statics | sprites 436-451 |
| 102 / 103 | doors, lock 6 | new door type, no key, door page +4 |
| 106 | `SpawnMecha` | tank: mecha states, 450 HP, speed 0x200 |
| 160 | fake Hitler slot | rocket soldier, one shot per attack |
| 178 | `SpawnHitler` | tank commander on foot (`s_hitlerchase1`, speed 0x384) |
| 216-219 | `SpawnStand(en_mutant)` | sandbag soldier: never leaves cover |
| 220-223 | `SpawnPatrol(en_mutant)` | professors |
| 224-227 | `SpawnGhosts` | scenery: electric arc, flame, computer, bloodied man (speed 0, unkillable) |

## 5. Rules found in the code

- **TakeDamage:** armor absorbs `min(US_RndT()/6, armor, points)`; no baby-mode
  reduction; death clears `gotdcg`.
- **HUD:** armor drawn with `LatchNumber(40,20,2,…)`, which wraps on the 80-byte
  latch line to x=0, y=21 (bottom-left box). Ammo has 3 digits (max 150).
- **Weapons:** keys 1-4 as usual, 5 = dual chainguns (`dcgout`, needs a second
  chaingun pickup → `gotdcg`), 6 = rifle (needs shells). Dual chainguns spend
  2 bullets and do double damage, drawn at 1/3 and 2/3 of the view width. Rifle
  damage: `RndT*3/4+5` (<2 tiles), `RndT*4/6+8` (<4), `RndT*4/6+10`, never misses.
- **DamageActor:** only walking mutant-slot enemies get `FirstSighting` from a
  hit; the sandbag soldier (states with tics 21/12) gets no pain state.
- **KillActor:** bosses 10,000 points; Hans/Gretel/Fat drop key 1 + chaingun,
  Gift drops key 2; SS always drops an MP40; sandbag soldier 1,000 points, goes
  to `s_mutshoot4 → s_mutgiveup` (sandbags only) and drops a 25-round box.
- **T_Projectile:** flames do `RndT/8+30`, ×10 on B5K9.
- **UpdateFace:** on B6K9, after 60 s (`TimeCount/70`) the player dies.
- **HitHorizDoor / HitVertDoor:** pages per lock: normal 0, locks 1-4 +6,
  elevator +5, lock 6 +4 (vertical side +1 except elevator).
- **VGAClearScreen:** own ceiling table; floor 0x6e / 0x00 / 0xd2 on a few
  levels, otherwise 0x19.
- **CheckKeys:** M+L+I sets health, ammo and shells to 1, clears keys, armor
  and score, adds 42000 tics, prints "And now stop cheating!!!".
- **DebugKeys (Tab+I):** also sets armor to 50, ammo cap 150.
- **Music:** own `songs[]` table.

## 6. Data files

- `VSWAP`: 28 new wall pages (106 → 134) and 16 new sprites (436 → 452).
- `VGAGRAPH`: 87 of 132 pictures redrawn; the stored length of chunk 0
  (picture table) is wrong (367), decode 132 × 4 bytes instead.
- `GAMEMAPS`: 60 levels, Carmack + RLEW. B5K9 "Motorcycle 1", B6K9
  "Motorcycle 2", B6K10 "Gallery" (Kuki's test level with every enemy,
  door and wall).
