#!/usr/bin/env bash
# Screenshot of a netplay session: two test builds on this machine, one of them
# saves its screen after MS milliseconds. For a sync test use net-pair.sh.
#
#   tools/test/shot2.sh BIN RUNDIR h|j MS OUT.png [EXTRA ARGS]
#   HKEYS="6000:27" tools/test/shot2.sh build/w3d-test.exe build/run_wolf3d h 8000 build/host.png
#
# h = the host's screen, j = the joining player's. BIN and RUNDIR as in
# net-pair.sh. EXTRA ARGS (one string) go to both sides. Environment:
#   HKEYS, JKEYS  timed keys for host / join, "ms:SDL keycode,..." (WELT_KEYS)
#   LEVEL         --tedlevel of the host (2)
#   PORT          host's UDP port, join uses the next one (41500)
# OUT may also end in .bmp.
set -euo pipefail
[ $# -ge 5 ] || { sed -n '2,16p' "$0"; exit 2; }
. "$(dirname "$0")/../env.sh"
B=$(readlink -f "$1"); R=$(readlink -f "$2"); WHO=$3; MS=$4; OUT=$5; EXTRA=${6:-}
case "$WHO" in h|j) ;; *) echo "h or j expected, not '$WHO'" >&2; exit 2 ;; esac
PORT=${PORT:-41500}
T=${TMPDIR:-/tmp}/shot2-$PORT
rm -rf "$T"; mkdir -p "$T/nh" "$T/nj"
for d in "$T/nh" "$T/nj"; do
  if [ -n "$ON_WINDOWS" ]; then cp -r "$R"/. "$d/"; else ln -s "$R"/* "$d/"; fi
done
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy NETT_MONKEY=1 NETT_FRAMES=3000
SHOT=(WELT_SHOT="$T/s.bmp" WELT_SHOT_MS="$MS"); HS=(); JS=()
if [ "$WHO" = h ]; then HS=("${SHOT[@]}"); else JS=("${SHOT[@]}"); fi
# the side that saved its screen quits, the other one may end with an error
(cd "$T/nh" && env HOME="$T/nh" ${HS[@]+"${HS[@]}"} WELT_KEYS="${HKEYS:-}" timeout 60 "$B" --netport $PORT \
  --host --peer 127.0.0.1:$((PORT + 1)) --tedlevel "${LEVEL:-2}" --nowait --nosound $EXTRA > "$T/h.out" 2>&1) &
sleep 1
(cd "$T/nj" && env HOME="$T/nj" ${JS[@]+"${JS[@]}"} WELT_KEYS="${JKEYS-10000:27,12500:27}" timeout 60 "$B" \
  --netport $((PORT + 1)) --join 127.0.0.1:$PORT --nowait --nosound $EXTRA > "$T/j.out" 2>&1) &
wait || true
[ -s "$T/s.bmp" ] || { echo "no picture; see $T/h.out, $T/j.out" >&2; exit 1; }
case "$OUT" in
  *.bmp) cp "$T/s.bmp" "$OUT" ;;
  *) "$PY" "$(dirname "$0")/topng.py" "$T/s.bmp" "$OUT" ;;
esac
echo "saved $OUT"
