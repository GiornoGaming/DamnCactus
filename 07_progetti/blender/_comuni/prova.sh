# prova.sh <cartella> <Nome> <piedi> <cm per unita'>: rifa' le clip e ne stampa le misure. Fogli: prova.sh ... poi "clip:da:a:quanti[:opzioni]" ...
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
C=$1; N=$2; P=$3; K=$4; shift 4; cd $G0/07_progetti/blender/$C; B="/d/Program Files/Blender Foundation/Blender 5.3/blender.exe"; S="$(cygpath -m "${TMPDIR:-/tmp}")"
R=$("$B" -b --factory-startup ${C}_rig_v001.blend -P anima_$C.py 2>&1 | grep -E "Error|error|line [0-9]|PUNTA" | cut -c1-300); echo "$R"; [[ "$R" == *Error* ]] && exit 1
("$B" -b --factory-startup ${C}_anim_v001.blend -P ../_comuni/misura_clip.py -- $N $P $K 2>&1 | grep -A8 "^CLIP" | grep -v "^$\|Blender") &
for q in "$@"; do IFS=: read n a b k o <<< "$q"; "$B" -b --factory-startup ${C}_anim_v001.blend -P ../_comuni/foglio_clip.py -- $C $N $n $a $b $k $S/${C}_$n.jpg colonne=6 lato=330 ${o:-az=-90,-35} 2>&1 | grep Error & done; wait
