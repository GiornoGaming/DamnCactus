# rifai.sh: leggero, texture, materiale, foto, foglio
set -e; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; F="$(pwd -W)/armadillo_leggero_v001.blend"
bash tutto.sh leggero; grep "torace" "$TEMP/leg.log"; "$B" -b "$F" -P vesti.py 2>&1 | grep "Error\|Saved"
bash foto.sh leggero "$F" 0 vicini & bash zoom.sh & wait
uv run --no-project --with pillow python vicini.py leggero; uv run --no-project --with pillow python foglio_finale.py; echo finito
