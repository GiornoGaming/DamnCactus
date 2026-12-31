#!/bin/bash
# tutto_tripo.sh nome ris [solo_colore] : preparazione, colore, foto di un oggetto
cd "$(dirname "$0")"; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"
[ -z "$3" ] && "$B" -b --factory-startup -P da_tripo.py -- $1 ris=$2
uv run --no-project --with numpy --with scipy --with pillow python dipingi_tripo.py $1 && "$B" -b ../$1/${1}_v001.blend -P foto_tripo.py -- $1 32 mobili
