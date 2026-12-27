# foto.sh <file.blend> <nome>: quattro lati, argilla e primi piani, poi la tavola render/confronto/_<nome>.jpg
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
D="$G0W/07_progetti/blender/picchio"
timeout 100 "/d/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P foto_picchio.py -- $2 "$D/$1" "$D/render/confronto" vicini 2>&1 | grep "^FOTO\|Error"
uv run --no-project --with pillow python tavola.py $2
