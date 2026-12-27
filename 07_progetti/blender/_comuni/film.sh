# film.sh <cartella> <Nome> "attesa,camminata:4" [altre opzioni di film_animale.py]: misure e filmato da due punti, piu' un foglio di fotogrammi. I fotogrammi vecchi restano: si usano solo i primi "quanti".
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; Q=$G0/07_progetti/blender; C=$1; N=$2; S=$3; shift 3; mkdir -p $Q/$C/render/film
for v in misure a b; do "$B" -b $Q/$C/${C}_anim_v001.blend -P $Q/_comuni/film_animale.py -- $C $N $v "$S" "$@" 2>&1 | grep "^FILM\|^ANIM\|Error\|line" & done; wait; cd $Q/$C/render/film; n=$(cat quanti.txt)
ffmpeg -y -loglevel error -framerate 30 -i a_%04d.jpg -framerate 30 -i b_%04d.jpg -filter_complex hstack -frames:v $n -c:v libx264 -crf 18 -pix_fmt yuv420p ${C}_animazioni.mp4
uv run --no-project --with pillow python - $n <<'P'
from PIL import Image; import sys
n=int(sys.argv[1]); o=Image.new("RGB",(8*260,6*260))
for i in range(24):
    f=min(n-1,round((i+.5)*n/24))
    for k,v in enumerate("ab"): o.paste(Image.open(f"{v}_{f:04d}.jpg").resize((260,260)),((i%8)*260,(i//8*2+k)*260))
o.save("_strisce.jpg",quality=88)
P
