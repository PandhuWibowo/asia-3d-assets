#!/bin/bash
# Renders the turning models of the table in the README and packs them into docs/turn/. Needs Blender and the WebP tools.
#   tools/site/turn.sh                      every category
#   tools/site/turn.sh vehicles,street      only the ones listed
#   FRAMES=/some/folder tools/site/turn.sh  keep the frames there; add PACK=1 to pack them again without rendering
cd "$(dirname "$0")/../.." || exit 1
BLENDER=${BLENDER:-blender}; export FRAMES=${FRAMES:-$(mktemp -d)} QUALITY=${QUALITY:-38}; mkdir -p docs/turn "$FRAMES"
[ -n "$PACK" ] || "$BLENDER" -b --factory-startup -P tools/site/turn.py -- "$FRAMES" $1 > "$FRAMES/log.txt" 2>&1; grep -q TURNED "$FRAMES/log.txt" || { echo "FAILED: $FRAMES/log.txt"; exit 1; }
pack() {
  img2webp -loop 0 -kmin 0 -kmax 0 -lossy -q $QUALITY -m 4 -d 100 "$FRAMES/$1"/*.png -o "docs/turn/$1.webp" > /dev/null || exit 1
  cwebp -quiet -q 80 "$FRAMES/$1/000.png" -o "docs/turn/$1-still.webp"; echo "$1 $(($(wc -c < "docs/turn/$1.webp") / 1024)) KB"
}
export -f pack; grep -o "^TURNED .*" "$FRAMES/log.txt" | cut -d" " -f2 | xargs -P 6 -I{} bash -c 'pack {}'
