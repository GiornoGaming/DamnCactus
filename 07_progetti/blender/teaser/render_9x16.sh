#!/usr/bin/env bash
# Teaser v002 in verticale (1080x1920): stessa scena con TAGLIO=9x16, tutti i 467 fotogrammi, due processi (il primo a schermo). Non tocca build/.
set -euo pipefail
cd "$(dirname "$0")"; F=build_9x16; mkdir -p $F; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; [ -f build/audio.wav ] || { mkdir -p build; python audio.py; }
TAGLIO=9x16 "$B" -b --factory-startup --python-exit-code 1 -P scene.py > $F/scena.log 2>&1
"$B" --factory-startup teaser_v002_9x16.blend -P gira.py -- 1 234 > $F/a.log 2>&1 &
"$B" -b --factory-startup teaser_v002_9x16.blend -P gira.py -- 235 467 > $F/b.log 2>&1 &
until [ "$(ls $F/*.png 2>/dev/null | wc -l)" -eq 467 ]; do sleep 5; done; sleep 3
ffmpeg -v error -y -framerate 24 -i $F/f%04d.png -i build/audio.wav -vf "$(cat colore.txt),fade=t=out:st=18.85:d=0.6" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../../../09_delivery/trailer/teaser_prova_v002_9x16.mp4
