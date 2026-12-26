#!/bin/bash
# Renders the moving street of the README and packs it into docs/. Needs Blender, ffmpeg, and the WebP tools; takes about an hour.
#   tools/site/live.sh                        day and night
#   tools/site/live.sh day                    only one of them
#   FRAMES=/some/folder tools/site/live.sh    keep the frames there, and skip a side that is already rendered
cd "$(dirname "$0")/../.." || exit 1
BLENDER=${BLENDER:-blender}; FRAMES=${FRAMES:-$(mktemp -d)}; COUNT=360; mkdir -p "$FRAMES"
for side in ${@:-day night}; do
  [ "$(ls "$FRAMES/$side" 2>/dev/null | wc -l)" -ge $COUNT ] || "$BLENDER" -b --factory-startup -P tools/site/live.py -- $side 44.8 "$FRAMES/$side" > "$FRAMES/$side.log" 2>&1 || exit 1
  # The sun is added here and not in Blender, because the view transform would dull the exact yellow of the project.
  alpha=0; [ $side = day ] && alpha="255*lte(hypot(X-1720\,Y-421)\,170)"
  ffmpeg -v error -y -f lavfi -i "color=black@0:s=7168x2508,format=rgba,geq=r=255:g=198:b=26:a='$alpha'" -frames:v 1 -vf "scale=1792:627:flags=area" "$FRAMES/sun_$side.png"
  mkdir -p "$FRAMES/${side}_done"; ffmpeg -v error -y -loop 1 -framerate 12 -i "$FRAMES/sun_$side.png" -framerate 12 -i "$FRAMES/$side/%04d.png" -filter_complex "[0]format=gbrap[a];[1]format=gbrap[b];[a][b]overlay=format=gbrp:shortest=1,scale=${WIDTH:-1440}:-2:flags=lanczos,format=rgba" -frames:v $COUNT "$FRAMES/${side}_done/%04d.png" || exit 1
  # What stands still differs a little from frame to frame because of render noise, and that would make the file ten times larger. So pixels close to the median of the whole loop take the median.
  mkdir -p "$FRAMES/${side}_still"; ffmpeg -v error -y -framerate 12 -i "$FRAMES/${side}_done/%04d.png" -vf "select='not(mod(n,12))',format=gbrap,tmedian=radius=14" -frames:v 1 "$FRAMES/median_$side.png" || exit 1
  ffmpeg -v error -y -loop 1 -framerate 12 -i "$FRAMES/median_$side.png" -framerate 12 -i "$FRAMES/${side}_done/%04d.png" -filter_complex "[0]format=gbrap[a];[1]format=gbrap[b];[a][b]maskedthreshold=threshold=4:planes=15:mode=abs,format=rgba" -frames:v $COUNT "$FRAMES/${side}_still/%04d.png" || exit 1
  img2webp -loop 0 -kmin 90 -kmax 180 -lossy -q ${QUALITY:-55} -m 4 -d 83 "$FRAMES/${side}_still"/*.png -o docs/live-$side.webp > /dev/null || exit 1
  [ "$(webpmux -info docs/live-$side.webp | grep -c "^ *[0-9]*:")" -eq $COUNT ] || { echo "docs/live-$side.webp does not have $COUNT pictures"; exit 1; }
  cwebp -quiet -q 82 -alpha_q 90 "$FRAMES/${side}_done/0151.png" -o docs/still-$side.webp; ls -l docs/live-$side.webp docs/still-$side.webp
done
