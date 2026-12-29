#!/bin/bash
# Latih, ubah ke 8 bit, dan cocokkan ketiga mesin: bash mini/semua.sh <epoch> <folder sementara berisi zig/> [data]
cd "$(dirname "$0")/.."; S=$2; set -e
[ "$3" = data ] && python mini/data.py
python mini/latih.py $1; python mini/ekspor.py
"$S/zig/ziglang/zig.exe" c++ -O2 -w -o "$S/uji_c.exe" mini/uji_c.cpp
node mini/uji_sama.mjs "$S/uji_c.exe" "$S/pcm"
