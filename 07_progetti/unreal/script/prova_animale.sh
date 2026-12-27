# prova_animale.sh <Nome> [durata massima in secondi]: gioca L_ProvaAnimali seguendo quell'animale, misura i piedi, monta il film e un foglio di fotogrammi in 08_test/screenshot/<nome>/
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
N=$1; n=$(echo $N | tr A-Z a-z); G=$G0; S=$G/08_test/screenshot/$n; R=$G/08_test/report/${n}_in_gioco.txt; mkdir -p $S/film; touch $S/film/.inizio
cd $G0/..; powershell -NoProfile -ExecutionPolicy Bypass -Command "& $G0W/../_tools/prova-gioco.ps1 -Gioco DamnCactus -Mappa /Game/DamnCactus/Maps/${M:-L_ProvaAnimali} -Risoluzione 1280x720 -Extra '-ProvaAnimale=$N','-UseFixedTimeStep','-FPS=30','-NoSound'${X:+,'$X'}" 2>&1 | tee $S/film/.lancio | head -3; grep -q 'Error' $S/film/.lancio && exit 1
for i in $(seq 1 ${2:-200}); do [ $R -nt $S/film/.inizio ] && break; sleep 1; done; sleep 3; cat $R; c=$(find $S/film -name 'f*.png' -newer $S/film/.inizio | wc -l); echo "fotogrammi $c"
ffmpeg -y -loglevel error -framerate 30 -i $S/film/f%04d.png -frames:v $c -c:v libx264 -crf 18 -pix_fmt yuv420p $S/${n}_in_gioco.mp4
uv run --no-project --with pillow python - "$S" $c <<'P'
import sys; from PIL import Image
S,c=sys.argv[1],int(sys.argv[2]); S="D:"+S[2:] if S.startswith("/d") else S; o=Image.new("RGB",(6*400,5*225))
for i in range(30): f=min(c-1,round((i+.5)*c/30)); o.paste(Image.open(f"{S}/film/f{f:04d}.png").convert("RGB").resize((400,225)),(i%6*400,i//6*225))
o.save(S+"/foglio.jpg",quality=90)
P
