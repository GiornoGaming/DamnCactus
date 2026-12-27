# filma le animazioni da due punti e le affianca: render/film/picchio_animazioni.mp4
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
D="$G0W/07_progetti/blender/picchio"; mkdir -p render/film; rm -f render/film/[ab]_*.jpg
for v in a b; do timeout 280 "/d/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b picchio_anim_v001.blend -P film_picchio.py -- "$D/render/film" $v 2>&1 | grep "^FILM\|Error\|line" & done; wait
ffmpeg -y -loglevel error -framerate 30 -i render/film/a_%04d.jpg -framerate 30 -i render/film/b_%04d.jpg -filter_complex hstack -c:v libx264 -crf 18 -pix_fmt yuv420p render/film/picchio_animazioni.mp4
