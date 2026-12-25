#!/bin/bash
# Rebuilds the assets one at a time to keep memory use low.
#   tools/build.sh                                   everything
#   tools/build.sh underbone_motorcycle farmer       only the ones listed
#   FAST=1 tools/build.sh luxury_mpv                 small photos, no LODs
# Characters need the raw Rocketbox and BVH files: SOURCES=/path/to/sources (see CREDITS.md).
cd "$(dirname "$0")/.." || exit 1
BLENDER=${BLENDER:-blender}; ASSETS=${ASSETS:-$PWD/assets}; LOGS=$(mktemp -d)
OBJECTS="maxi_scooter_sport maxi_scooter_elegant underbone_motorcycle luxury_mpv ojol_helmet delivery_bag"; CHARACTERS="ojol_rider farmer shopkeeper"
JACKETS="ojol_jacket_bomber ojol_jacket_panel ojol_jacket_chevron ojol_jacket_windbreaker ojol_jacket_night"
failed=0
for n in ${@:-$OBJECTS $CHARACTERS $JACKETS}; do
  if [[ " $CHARACTERS " == *" $n "* ]]; then
    [ -d "$SOURCES/rb" ] || { echo "SKIP  $n: SOURCES is not set"; continue; }
    "$BLENDER" -b --factory-startup -P tools/characters/character.py -- "$n" "$SOURCES" "$ASSETS" > "$LOGS/$n.log" 2>&1
  elif [[ " $JACKETS " == *" $n "* ]]; then
    "$BLENDER" -b --factory-startup -P tools/clothing/ojol_jacket.py -- "$n" "$ASSETS" > "$LOGS/$n.log" 2>&1
  else
    f=$(ls tools/*/"$n".py 2>/dev/null | head -1); [ -n "$f" ] || { echo "NOT FOUND $n"; failed=1; continue; }
    "$BLENDER" -b --factory-startup -P "$f" -- "$ASSETS" > "$LOGS/$n.log" 2>&1
  fi
  if grep -qE "^(ASSETS|DONE)" "$LOGS/$n.log"; then echo "BUILT $n"; else echo "FAILED $n: $LOGS/$n.log"; failed=1; fi
done
python3 tools/catalog.py; exit $failed
