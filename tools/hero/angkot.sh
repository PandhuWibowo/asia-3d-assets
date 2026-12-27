#!/bin/bash
# The hero angkot from nothing: angkot.sh work out [largest size, 8192]. BLENDER, THREADS, and SHARP can be set from outside.
set -euo pipefail; HERE=$(cd "$(dirname "$0")/angkot" && pwd); mkdir -p "$1" "$2"; W=$(cd "$1" && pwd); O=$(cd "$2" && pwd); K=${3:-8192}; export SHARP=${SHARP:-8} PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore; cd "$HERE"
B="${BLENDER:-blender} -b --factory-startup --python-exit-code 1"; S=$K,$((K / 2)),$((K / 4)),$((K / 8)); H=$((K / 2)),$((K / 4)),$((K / 8)),$((K / 16)); step() { "$@" | grep --line-buffered HERO; }
step $B -P maps.py -- "$W"; step $B -P layout.py -- "$W"
for s in outer:$S inner:$H wheel:$H glass:$H; do step $B "$W/hero.blend" -P textures.py -- "$W" ${s/:/ }; done
step $B "$W/hero.blend" -P assemble.py -- "$W" "$O" "$S"
