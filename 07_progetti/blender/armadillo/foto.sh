# foto.sh <nome> <file> [giro]: quattro lati e argilla in render/confronto
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; D="$G0W/07_progetti/blender/armadillo"
timeout 110 "$B" -b --factory-startup -P foto_armadillo.py -- $1 "$2" "$D/render/confronto" giro=${3:-0} $4 2>&1 | grep "^FOTO\|Error"
