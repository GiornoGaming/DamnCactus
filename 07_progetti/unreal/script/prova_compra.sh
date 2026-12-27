# prova_compra.sh: chi gioca cammina fino a chi vende e preme E (da lontano, da vicino, a meta' vendita); esito e tre immagini
G0=$(cd "$(dirname "$0")" && pwd); G0=${G0%%/07_progetti*}; G0W=$(cygpath -m "$G0")
G=$G0; R=$G/08_test/report/vetrina_compra.txt; S=$G/08_test/screenshot/vetrina; touch $S/.compra; cd $G0/..
powershell -NoProfile -ExecutionPolicy Bypass -Command "& $G0W/../_tools/prova-gioco.ps1 -Gioco DamnCactus -Mappa /Game/DamnCactus/Maps/L_Vetrina -Risoluzione 1280x720 -Extra '-ProvaCompra','-NoSound'" 2>&1 | head -3
for i in $(seq 1 120); do [ $R -nt $S/.compra ] && break; sleep 1; done; sleep 3; [ $R -nt $S/.compra ] && cat $R || echo "nessun esito"
