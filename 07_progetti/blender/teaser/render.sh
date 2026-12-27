#!/usr/bin/env bash
# Teaser v002: 467 fotogrammi 1080p24. 1-294 nuovi, a schermo; 295-467 = finale della v001 (finale/f0368-f0540).
set -euo pipefail
cd "$(dirname "$0")"; rm -rf build; mkdir -p build; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$B" -b --factory-startup --python-exit-code 1 -P scene.py > build/scena.log 2>&1
"$B" --factory-startup teaser_v002.blend -P gira.py -- 1 294 > build/a.log 2>&1 &
until [ "$(ls build/*.png 2>/dev/null | wc -l)" -eq 294 ] && [ "$(ls finale/*.png | wc -l)" -eq 173 ]; do sleep 5; done; sleep 3
for f in $(seq 368 540); do cp "finale/f0$f.png" "build/f0$((f - 73)).png"; done
bash montaggio.sh
