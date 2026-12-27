# rifa' versione leggera (se "leggero"), texture; si ferma al primo errore
set -e; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"
if [ "$1" = leggero ]; then "$B" -b --factory-startup -P leggero.py > "$TEMP/leg.log" 2>&1; grep "^LEG\|Error\|Traceback" "$TEMP/leg.log" | tail -4 | cut -c1-400; grep -q "LEG.*FATTO" "$TEMP/leg.log"; fi
uv run --no-project --with numpy --with scipy --with pillow python dipingi_armadillo.py 2>&1 | tail -8 | cut -c1-260
