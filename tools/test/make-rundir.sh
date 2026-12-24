#!/usr/bin/env bash
# Makes a folder the test build can run in: links to the game's data
# files under their own name and in lower case (the engine opens
# "vswap.wl6" on Linux), plus SplitWolf's lwmp folder.
#
#   tools/test/make-rundir.sh DATA_DIR LWMP_DIR OUT_DIR
#   tools/test/make-rundir.sh "/mnt/.../Wolfenstein 3D/base" ~/SplitWolf-win32/lwmp ~/run_w3d
#
# Game data is never committed (copyright): copy it from your own Steam /
# GOG install or the mod's archive. lwmp comes with SplitWolf's Windows
# release (see docs/teknik-notlar.md).
# In Git Bash on Windows it copies instead of linking, and only the data: no
# programs, settings or saves. The source folder is only read.
set -euo pipefail
. "$(dirname "$0")/../env.sh"
D=$(readlink -f "$1"); L=$(readlink -f "$2"); O=$3
mkdir -p "$O"
if [ -n "$ON_WINDOWS" ]; then
  for f in "$D"/*; do
    [ -f "$f" ] || continue
    case "$(basename "$f" | tr 'A-Z' 'a-z')" in
      savegam*|config*) ;;
      *.wl[136]|*.sod|*.sd[123m]) cp "$f" "$O/" ;;
    esac
  done
  rm -rf "$O/lwmp"
  cp -r "$L" "$O/lwmp"
  echo "made $O"
  exit 0
fi
for f in "$D"/*; do
  b=$(basename "$f")
  ln -sf "$f" "$O/$b"
  ln -sf "$f" "$O/$(echo "$b" | tr 'A-Z' 'a-z')"
done
ln -sfn "$L" "$O/lwmp"
echo "made $O"
