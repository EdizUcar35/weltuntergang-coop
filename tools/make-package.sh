#!/usr/bin/env bash
# Builds the package for a friend; everything is explained in make-package.py.
#   tools/make-package.sh GAME_DIR [--out ZIP] [--list paket-icerigi.txt] [--compare OLD.zip]
set -euo pipefail
. "$(dirname "$0")/env.sh"
exec "$PY" "$(dirname "$0")/make-package.py" "$@"
