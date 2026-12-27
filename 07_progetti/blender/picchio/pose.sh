# rende le pose di prova e le impagina in render/pose/_pose.jpg
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
D="$G0W/07_progetti/blender/picchio"; mkdir -p render/pose
timeout 110 "/d/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b picchio_rig_v001.blend -P foto_pose.py -- "$D/render/pose" 2>&1 | grep "^POSA\|Error\|line"
uv run --no-project --with pillow python tavola_pose.py
