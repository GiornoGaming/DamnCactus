# film.sh: rifa' animazioni, misure e filmato da due punti affiancati (render/film/armadillo_animazioni.mp4)
set -e; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; mkdir -p render/film; rm -f render/film/[ab]_*.jpg
"$B" -b armadillo_rig_v001.blend -P anima_armadillo.py 2>&1 | grep "CLIP\|Error\|line"
"$B" -b armadillo_anim_v001.blend -P verifica_anim.py 2>&1 | grep "ANIM\|Error\|line" &
for v in a b; do "$B" -b armadillo_anim_v001.blend -P film_armadillo.py -- $v 2>&1 | grep "^FILM\|Error\|line" & done; wait
ffmpeg -y -loglevel error -framerate 30 -i render/film/a_%04d.jpg -framerate 30 -i render/film/b_%04d.jpg -filter_complex hstack -c:v libx264 -crf 18 -pix_fmt yuv420p render/film/armadillo_animazioni.mp4
uv run --no-project --with pillow python strisce.py; echo finito
