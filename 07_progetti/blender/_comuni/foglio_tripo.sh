#!/bin/bash
# foglio_tripo.sh uscita.jpg nome... : disegno e quattro foto di ogni oggetto
cd "$(dirname "$0")/.."; u=$1; shift; r=()
declare -A T=([scarpe_clown]="Scarpe da clown|scarpe_clown_nere_it01" [secchio]="Secchio|secchio_it01" [tanica]="Tanica|tanica_it01" [cisterna]="Cisterna|cisterna_it01")
for n in "$@"; do IFS='|' read -r t c <<< "${T[$n]}"; r+=("$t: disegno, modello, dietro, da vicino|../../01_concept/props/$c.png,$n/render/disegno.png,$n/render/dietro.png,$n/render/vicino.png"); done
uv run --no-project --with pillow python ../tripo/foglio.py "$u" "${r[@]}"
