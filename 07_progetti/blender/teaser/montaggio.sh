#!/usr/bin/env bash
# Colore e audio sopra i fotogrammi gia' fatti: si rilancia da solo in pochi secondi.
set -euo pipefail
cd "$(dirname "$0")"; python audio.py
ffmpeg -v error -y -framerate 24 -i build/f%04d.png -i build/audio.wav -vf "$(cat colore.txt),fade=t=out:st=18.85:d=0.6" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../../../09_delivery/trailer/teaser_prova_v002.mp4
