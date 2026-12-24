#!/usr/bin/env bash
# Makes a folder the Linux test build can run in: links to the game's data
# files under their own name and in lower case (the engine opens
# "vswap.wl6" on Linux), plus SplitWolf's lwmp folder.
#
#   tools/test/make-rundir.sh DATA_DIR LWMP_DIR OUT_DIR
#   tools/test/make-rundir.sh "/mnt/.../Wolfenstein 3D/base" ~/SplitWolf-win32/lwmp ~/run_w3d
#
# Game data is never committed (copyright): copy it from your own Steam /
# GOG install or the mod's archive. lwmp comes with SplitWolf's Windows
# release (see docs/teknik-notlar.md).
set -euo pipefail
D=$(readlink -f "$1"); L=$(readlink -f "$2"); O=$3
mkdir -p "$O"
for f in "$D"/*; do
  b=$(basename "$f")
  ln -sf "$f" "$O/$b"
  ln -sf "$f" "$O/$(echo "$b" | tr 'A-Z' 'a-z')"
done
ln -sfn "$L" "$O/lwmp"
echo "made $O"
