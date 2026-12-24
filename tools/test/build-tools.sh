#!/usr/bin/env bash
# Builds the small test programs in this folder (t v mk cnt s dump chk v3) into
# build/test-tools/. What each one does: the comment at the top of its .cpp.
#   tools/test/build-tools.sh          Windows console exes with zig
#   tools/test/build-tools.sh linux    native build with g++
# They only read game data; OUT arguments belong under build/, never in the
# game folder or the repository.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
. "$ROOT/tools/env.sh"
S=$ROOT/tools/test
E=$ROOT/tools/editor
W=$ROOT/tools/wolfmod
OUT=$ROOT/build/test-tools
mkdir -p "$OUT"
if [ "${1:-}" = linux ]; then
  CXX=(g++); X=; LIBS=()
else
  CXX=("$PY" -m ziglang c++ -target x86-windows-gnu); X=.exe; LIBS=(-static -lshell32)
fi
build() {
  local name=$1; shift
  "${CXX[@]}" -std=c++17 -O1 -Wall -I"$E" -I"$W" "$S/$name.cpp" "$@" "$W/wolfdata.cpp" \
    ${LIBS[@]+"${LIBS[@]}"} -o "$OUT/$name$X"
  echo "built $OUT/$name$X"
}
for p in t v mk cnt s; do build $p; done
build dump "$E/wolfgfx.cpp"
build chk "$E/mapcheck.cpp" "$E/mapinfo.cpp"
build v3 "$E/view3d.cpp" "$E/mapcheck.cpp" "$E/mapinfo.cpp" "$E/wolfgfx.cpp"
