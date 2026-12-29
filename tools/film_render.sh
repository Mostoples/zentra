#!/bin/bash
# Render penuh film, menyambung sendiri bila Blender berhenti. Lintasan warna (Cycles), lalu kabut (EEVEE, tiap 2 frame).
cd "$(dirname "$0")/.."; F=assets-src/film; export LB=1600 KE=final SPP=${SPP:-40}
for i in 1 2 3 4 5 6; do bash tools/film.sh >> qa/film_a.log 2>&1; [ $(ls $F/final | wc -l) -ge 960 ] && break; echo "sambung $i" >> qa/film_a.log; done
for i in 1 2 3 4 5 6; do bash tools/film.sh kabut 0 960 2 >> qa/film_k.log 2>&1; [ $(ls $F/finalk | wc -l) -ge 480 ] && break; echo "sambung $i" >> qa/film_k.log; done
echo "warna $(ls $F/final | wc -l)/960 kabut $(ls $F/finalk | wc -l)/480"
