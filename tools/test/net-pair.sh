#!/usr/bin/env bash
# Two test builds (Linux, or Windows in Git Bash) play one netplay session on this machine (host on
# UDP $PORT = 41500, join on the next one) with random inputs (NETT_MONKEY) and write a
# state hash per frame; prints MATCH (n) when both sides stayed identical.
#
#   tools/test/net-pair.sh BIN RUNDIR "HOST ARGS" FRAMES ["HOST ENV"] ["JOIN ENV"]
#   tools/test/net-pair.sh build/w3d-test ~/run_w3d "--tedlevel 0" 1500
#   tools/test/net-pair.sh build/w3d-test ~/run_w3d "--tedlevel 0" 4200 "NETT_LAG=60 NETT_JITTER=20" "NETT_LAG=60"
#
# BIN must be a build from tools/build-linux-test.sh or build-win.sh --test
# (-DNET_TEST; on Windows build/w3d-test.exe). RUNDIR is a
# data folder made by tools/test/make-rundir.sh. Logs: $T/h.out, $T/j.out,
# net-log.txt in $T/nh and $T/nj (T = ${TMPDIR:-/tmp}/netpair-$PORT).
# Tests with different PORTs (41500, 41510...) can run at the same time.
set -u
B=$(readlink -f "$1"); R=$(readlink -f "$2"); HA=$3; F=$4; HE=${5:-}; JE=${6:-}
PORT=${PORT:-41500}
T=${TMPDIR:-/tmp}/netpair-$PORT
rm -rf "$T"; mkdir -p "$T/nh" "$T/nj"
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) for d in "$T/nh" "$T/nj"; do cp -r "$R"/. "$d/"; done ;;
  *) for d in "$T/nh" "$T/nj"; do for f in "$R"/*; do ln -sf "$f" "$d/" 2>/dev/null; done; done ;;
esac
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy NETT_MONKEY=1 NETT_FRAMES=$F
(cd "$T/nh" && env HOME="$T/nh" NETT_HASH="$T/hh.txt" $HE timeout 300 "$B" --netport $PORT --host --peer 127.0.0.1:$((PORT + 1)) $HA --nowait --nosound > "$T/h.out" 2>&1) &
sleep 1
(cd "$T/nj" && env HOME="$T/nj" NETT_HASH="$T/hj.txt" $JE timeout 300 "$B" --netport $((PORT + 1)) --join 127.0.0.1:$PORT --nowait --nosound > "$T/j.out" 2>&1)
wait
a=$(wc -l < "$T/hh.txt" 2>/dev/null || echo 0); b=$(wc -l < "$T/hj.txt" 2>/dev/null || echo 0)
n=$(( a < b ? a : b ))
echo "lines $a $b"
if [ "$n" -gt 0 ] && cmp -s <(head -"$n" "$T/hh.txt") <(head -"$n" "$T/hj.txt"); then echo "MATCH ($n)"; else echo DIFF; fi
