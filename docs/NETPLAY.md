# Netplay plan (work in progress)

Goal: two (later more) players on different PCs and different networks, each
with their own full screen, playing the same SplitWolf game in sync. No
Hamachi / ZeroTier needed. Everything here also works for Weltuntergang,
because the port is plain SplitWolf plus `#ifdef WELT` blocks.

## Model: deterministic lockstep

Every machine runs the whole game. Each frame, every player's input (turn,
move, 20 buttons – about 6 bytes) is sent to the others; a frame is only
simulated when the inputs of all players for it have arrived. Same inputs +
deterministic game = same game everywhere. This is how Doom and ECWolf do it.
SplitWolf is a good base: it already simulates all players in one process with
per-player input and state (`_mp` variables).

## Steps

| # | Step | State |
|---|---|---|
| 1 | Determinism harness: fixed tics, recorded inputs, per-frame state hash (`lw_nettest.cpp`) | **done** |
| 2 | Fix what the harness finds | in progress (see below) |
| 3 | Network input format: one `Cmd` per player per frame; Weltuntergang keys 5/6 become real buttons (today they read the keyboard directly) | todo |
| 4 | Render every player's view at the same internal size on every machine, show only the local one full screen | todo |
| 5 | UDP transport (ENet, MIT licence, vendored), host/join by address, 2–3 frame input delay, per-second hash check, desync message | todo |
| 6 | Session control: same exe + data hash + options, host starts the level, shared spawn seed, game over returns to the lobby | todo |
| 7 | Internet without a VPN: STUN + UDP hole punching with a copy-paste join code; UPnP port mapping; optional relay server for CGNAT | todo |
| 8 | In-game menu (Host / Join / code), pacing at 35 Hz, release | todo |

## Connecting across networks without Hamachi

1. **Direct:** the host's router forwards one UDP port (manually, or
   automatically through UPnP with miniupnpc). The friend joins by IP.
2. **Hole punching (no server of our own):** each game asks a public STUN
   server for its public IP:port, shows it as a short join code, the players
   swap codes (any messenger) and both start sending packets to each other at
   once. This works behind most home routers.
3. **Relay (fallback):** behind carrier-grade NAT or symmetric NAT hole
   punching fails; a tiny relay server (a free VPS is enough) forwards the
   ~2 KB/s of input traffic.

## Step 1 results (harness)

Linux test build only (`-DNET_TEST`):

```bash
NETT_MODE=record NETT_FILE=in.bin NETT_HASH=a.txt NETT_FRAMES=8000 welt-test --tedlevel 0 ...
NETT_MODE=replay NETT_FILE=in.bin NETT_HASH=b.txt NETT_FRAMES=8000 welt-test --tedlevel 0 ...
cmp a.txt b.txt
```

Random inputs drive both players; each line of the hash file is an FNV-1a hash
of the game state after one frame (players, every actor, statics, doors, RNG
index). `NETT_DUMP=<frame> NETT_DUMPFILE=f` writes that frame's state as text
for diffing.

Found and fixed so far:

- **SplitWolf seeded its random tank/MG42 placement from the clock**
  (`std::srand(time(0))`). Now `lwSpawnSeed` (shared by the host) decides it.
  In Weltuntergang these SplitWolf extras are switched off entirely – they are
  not part of Kuki's mod (the red tank seen on E1F9 was one of them).
- **Loops that time themselves** (`Died()` death spin, etc.) used real time.
  In lockstep `CalcTics` returns a fixed step.

Result: same inputs + same settings → identical hashes on every test level
(E1F1, E1F9, E3F1, E4F4, E5F5, E6F10; up to 8000 frames, deaths and respawns
included).

Still open:

- **Game logic depends on the rendered view.** Hitscan (`GunAttack` uses
  `visflags`) and pickups (`GetBonus` runs from the renderer) depend on view
  size and layout, so replays at another resolution diverge. Step 4 removes
  this by rendering all views at one fixed size on every machine.
- Game over leaves the play loop into menus and title demos that run on the
  wall clock; in netplay it will end the session instead.
