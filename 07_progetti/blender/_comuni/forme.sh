# forme.sh <cartella>: tutta la catena di un prop di forme dure in sottofondo (modello da gioco, UV, texture, parti, FBX). Vedi _tools/forme_dure/passi.py
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; T=$G0W/../_tools/forme_dure; C=$G0W/07_progetti/blender/$1; L=$(uv run --no-project python -c "import json;print(json.load(open('$C/asset.json',encoding='utf-8'))['lavoro'])")
fai() { "$B" -b --factory-startup $2 --python-expr "import sys; sys.path.insert(0,'$T'); import passi; print('PASSO', '$1', passi.esegui('$1','$C'))" 2>&1 | grep "^PASSO\|Error\|error\|line [0-9]" | cut -c1-${3:-900}; }
P=${2:-gioco,uv,dipingi,materiale,parti,pubblica}
for p in ${P//,/ }; do case $p in
 dipingi) uv run --no-project --with numpy --with scipy --with pillow python $T/dipingi.py $C 2>&1 | tail -3 | cut -c1-500;;
 gioco) fai gioco "";; uv) fai uv "$C/${L}_gioco.blend";; *) fai $p "$C/${L}_uv.blend";; esac; done
