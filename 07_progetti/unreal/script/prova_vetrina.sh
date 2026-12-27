# prova_vetrina.sh [tappa|tutte|tempi]: gioca L_Vetrina con la camera che fa il giro; film e foglio in 08_test/screenshot/vetrina/, o i tempi in 08_test/report/vetrina_tempi.txt
# F=5 davanti al comando: giro di controllo veloce, 5 immagini al secondo
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
Q=${1:-tutte}; G=$G0; S=$G/08_test/screenshot/vetrina; mkdir -p $S/film; touch $S/.inizio; R=$G/08_test/report/vetrina_giro.txt; X="'-ProvaGiro'"; [ $Q = tempi ] && { X="'-ProvaGiro','-Tempi'"; R=$G/08_test/report/vetrina_tempi.txt; } || { [ $Q != tutte ] && X="'-ProvaGiro=$Q'"; X="$X,'-UseFixedTimeStep','-FPS=${F:-30}'"; }
cd $G0/..; RIS=1280x720; [ $Q = tempi ] && RIS=1920x1080; powershell -NoProfile -ExecutionPolicy Bypass -Command "& $G0W/../_tools/prova-gioco.ps1 -Gioco DamnCactus -Mappa /Game/DamnCactus/Maps/L_Vetrina -Risoluzione $RIS -Extra $X,'-NoSound'" 2>&1 | tee $S/.lancio | head -3; grep -q 'Error' $S/.lancio && exit 1
for i in $(seq 1 ${2:-500}); do [ $R -nt $S/.inizio ] && break; sleep 1; done; sleep 4; cat $R; [ $Q = tempi ] && exit
c=$(find $S/film -name 'f*.png' -newer $S/.inizio | wc -l); echo "fotogrammi $c"; N=vetrina_giro; [ $Q != tutte ] && N=vetrina_tappa_$Q; ffmpeg -y -loglevel error -framerate ${F:-30} -i $S/film/f%04d.png -frames:v $c -c:v libx264 -crf 18 -pix_fmt yuv420p $S/$N.mp4
uv run --no-project --with pillow python - "D:${S#/d}" $c $N "D:${R#/d}" <<'P'
import sys,re; from PIL import Image
S,c,N=sys.argv[1],int(sys.argv[2]),sys.argv[3]; fine=[int(x) for x in re.findall(r": (\d+) fotogrammi",open(sys.argv[4],encoding="utf-8").read())]; da=[0]+fine[:-1]; L=[(a+(b-a)*k) for a,b in zip(da,fine) for k in ((.2,.8) if len(fine)>1 else [i/12+.04 for i in range(12)])]
for p in range(0,len(L),12):
    o=Image.new("RGB",(3*800,4*450))
    for i,f in enumerate(L[p:p+12]): o.paste(Image.open(f"{S}/film/f{min(c-1,int(f)):04d}.png").convert("RGB").resize((800,450)),(i%3*800,i//3*450))
    o.save(f"{S}/{N}_{p//12}.jpg",quality=88)
P
