# Install and build guide

## 1. What you need

| Item | Where it comes from |
|---|---|
| Project: Weltuntergang (final release, 2002) | the original mod archive by Kuki |
| Wolfenstein 3D | not needed to run the mod (Kuki's archive has full `.WL6` data), but you should own it |
| SplitWolf's `lwmp` folder and `gamecontrollerdb.txt` | SplitWolf release / `splitwolf/` in this repo |
| `SDL2.dll`, `SDL2_mixer.dll` (32-bit) | SDL 2.30 and SDL_mixer 2.8 mingw packages (the build script fetches them) |
| `splitwolf-welt.exe` | build it (section 3) |

## 2. Folder layout for playing

```
Weltuntergang-Coop\
  splitwolf-welt.exe
  SDL2.dll
  SDL2_mixer.dll
  gamecontrollerdb.txt
  lwmp\                      (from SplitWolf)
  AUDIOHED.WL6   AUDIOT.WL6  (from Kuki's archive)
  GAMEMAPS.WL6   MAPHEAD.WL6
  VGADICT.WL6    VGAGRAPH.WL6  VGAHEAD.WL6
  VSWAP.WL6
  Weltuntergang-Coop.bat
```

`Weltuntergang-Coop.bat`:

```
splitwolf-welt.exe --split 2 --splitlayout 2x1 --res 640 400
```

Useful options:

| Option | Effect |
|---|---|
| `--split 2` | two players |
| `--splitlayout 2x1` | side by side (`1x2` = top and bottom) |
| `--res 640 400` | window size; any multiple of 320x200 works |
| `--kuki` | enables debug keys like Kuki's `-kuki` (in game: Backspace+LShift+Alt, then Tab+G god mode, Tab+I items, Tab+W warp…) |
| `--windowed` | window instead of full screen |

Controls: player 1 uses the keyboard (arrows, Ctrl fire, Space use, 1-6 weapons),
player 2 a gamepad (any controller in `gamecontrollerdb.txt`, PS4/PS5 tested).
Next/previous weapon on the pad cycles through all six weapon slots.

## 3. Building `splitwolf-welt.exe`

The Windows build is a cross-compile with zig, so it works from Linux, macOS
or WSL. No Visual Studio needed.

```bash
pip install ziglang
git clone https://github.com/EdizUcar35/weltuntergang-coop
cd weltuntergang-coop
tools/build-win.sh VERSION_WELT splitwolf-welt
# -> build/splitwolf-welt.exe, build/SDL2.dll, build/SDL2_mixer.dll
```

The script downloads the SDL2 / SDL2_mixer mingw development packages into
`~/.cache/splitwolf-sdk` on first run. Other variants of the same source:

| Variant | Output |
|---|---|
| `VERSION_WELT` | this port |
| `VERSION_WOLF3D` | plain SplitWolf for Wolfenstein 3D |
| `VERSION_SPEAR` | Spear of Destiny |
| `VERSION_SPEAR_MP` | Spear of Destiny mission packs 2 and 3 (`--mission 2/3`) |

### Linux test build

`tools/build-linux-test.sh VERSION_WELT welt-test` builds a native binary with
`-DWELT_TEST`. It needs `g++`, `pip install pysdl2-dll` and SDL2 headers in
`$SDLINC`. The test build can run headless:

```bash
cd <folder with the .WL6 files>
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
WELT_SHOT=/tmp/shot.bmp WELT_SHOT_MS=5000 \
  /path/to/build/welt-test --tedlevel 59 --nowait --split 2 \
  --splitlayout 2x1 --res 640 400 --nosound --windowed
```

| Variable | Effect |
|---|---|
| `WELT_SHOT=file.bmp` | save one frame and quit |
| `WELT_SHOT_MS` / `WELT_FRAMES` | when to save it |
| `WELT_KEYS="ms:keycode,..."` | press keys (SDL keycodes) at given times |
| `WELT_POS="x,y,angle"` | put player 1 on a map tile |
| `WELT_GIVE=slot` | give all Kuki items and select weapon slot 0-5 |

`--tedlevel N` is the level index: (episode − 1) × 10 + floor − 1 (E6F10 = 59).
