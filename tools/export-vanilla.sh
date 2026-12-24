#!/usr/bin/env bash
# Generate the plain SplitWolf co-op tree (repository wolf3d-online-coop)
# from this repository: every Weltuntergang block is removed with unifdef,
# Weltuntergang-only files, reverse-engineering tools and data are left out.
#
# Usage: tools/export-vanilla.sh /path/to/wolf3d-online-coop
#        tools/export-vanilla.sh --check /path/to/wolf3d-online-coop
# Uses unifdef (https://dotat.at/prog/unifdef/), or tools/unifdef.py when it is
# not installed (Windows).
#
# WARNING: the destination keeps its .git folder; everything else in it is
# DELETED and replaced. --check writes nothing there: it lists what would change.
set -euo pipefail
SRC=$(cd "$(dirname "$0")/.." && pwd)
. "$SRC/tools/env.sh"
CHECK=
if [ "${1:-}" = --check ]; then CHECK=1; shift; fi
DEST=${1:?usage: export-vanilla.sh [--check] DEST}
if command -v unifdef >/dev/null; then UNIFDEF=(unifdef); else UNIFDEF=("$PY" "$SRC/tools/unifdef.py"); fi
FINAL="$DEST"
DEST=$(mktemp -d)
trap 'rm -rf "$DEST"' EXIT

# engine source without Weltuntergang-only files
cp -a "$SRC/splitwolf" "$DEST/splitwolf"
rm -f "$DEST/splitwolf/welt_art.h" "$DEST/splitwolf/welt_states.inc"

# strip #ifdef WELT blocks (unifdef exit: 0 unchanged, 1 changed, 2 error)
mapfile -d '' -t files < <(find "$DEST/splitwolf" -type f \( -name '*.cpp' -o -name '*.h' -o -name '*.inc' -o -name '*.c' \) -print0)
set +e; "${UNIFDEF[@]}" -UWELT -UVERSION_WELT -m "${files[@]}"; rc=$?; set -e
[ $rc -le 1 ] || { echo "unifdef failed"; exit 1; }

# test hooks get a neutral name in the vanilla tree
grep -rlZ 'WELT' "$DEST/splitwolf" | xargs -0 -r sed -i \
  -e 's/WELT_\([A-Z_]*\)/SW_\1/g' \
  -e 's/ || defined(WELT)//'
if grep -rn 'WELT\|welt' "$DEST/splitwolf" --include='*.cpp' --include='*.h' --include='*.inc'; then
  echo "Weltuntergang references left (see above)"; exit 1
fi

# build scripts: default variant Wolf3D, neutral test define
mkdir -p "$DEST/tools" "$DEST/docs"
for s in build-win.sh build-linux-test.sh; do
  sed -e 's/VARIANT=${1:-VERSION_WELT}/VARIANT=${1:-VERSION_WOLF3D}/' \
      -e 's/OUT=${2:-splitwolf-welt}/OUT=${2:-splitwolf-wolf3d}/' \
      -e 's/OUT=${2:-welt-test}/OUT=${2:-w3d-test}/' \
      -e 's/-DWELT_TEST/-DSW_TEST/' \
      -e 's#tools/build-win.sh VERSION_WELT splitwolf-welt#tools/build-win.sh VERSION_WOLF3D splitwolf-wolf3d#' \
      "$SRC/tools/$s" > "$DEST/tools/$s"
  chmod +x "$DEST/tools/$s"
done

# launcher (no Weltuntergang entry: that game.ini lives in tools/play/)
cp -a "$SRC/tools/launcher" "$DEST/tools/launcher"
cp "$SRC/tools/build-launcher.sh" "$DEST/tools/build-launcher.sh"
cp "$SRC/tools/env.sh" "$DEST/tools/env.sh"
# mod and map tools
cp -a "$SRC/tools/wolfmod" "$DEST/tools/wolfmod"
cp "$SRC/tools/build-wolfmod.sh" "$DEST/tools/build-wolfmod.sh"
if git -C "$SRC" ls-files tools/editor | grep -q .; then
  cp -a "$SRC/tools/editor" "$DEST/tools/editor"
  [ -f "$SRC/tools/build-editor.sh" ] && cp "$SRC/tools/build-editor.sh" "$DEST/tools/build-editor.sh"
fi
if grep -rniI 'welt' "$DEST"/tools/*.sh "$DEST/tools/launcher" "$DEST/tools/build-launcher.sh" "$DEST/tools/env.sh" "$DEST/tools/wolfmod" \
    "$DEST/tools/build-wolfmod.sh" $( [ -d "$DEST/tools/editor" ] && echo "$DEST/tools/editor" ); then
  echo "Weltuntergang references in the launcher or tools (see above)"; exit 1
fi

# docs and repo files
cp "$SRC/docs/NETPLAY.md" "$DEST/docs/NETPLAY.md"
cp "$SRC/tools/vanilla/README.md" "$DEST/README.md"
cp "$SRC/tools/vanilla/INSTALL.md" "$DEST/docs/INSTALL.md"
mkdir -p "$DEST/play" && cp "$SRC/tools/vanilla/play/"*.bat "$DEST/play/"
cp "$SRC/.gitignore" "$DEST/.gitignore"
cp "$SRC/.gitattributes" "$DEST/.gitattributes"
if [ -n "$CHECK" ]; then
  diff -rq --strip-trailing-cr --exclude=.git "$FINAL" "$DEST" && echo "no changes"
  exit 0
fi
# everything passed: replace the destination's files (keeps its .git)
mkdir -p "$FINAL"
find "$FINAL" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
cp -a "$DEST"/. "$FINAL"/
echo "exported to $FINAL ($(git -C "$SRC" rev-parse --short HEAD))"
