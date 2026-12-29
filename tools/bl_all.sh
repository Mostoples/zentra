#!/bin/bash
# render semua jam: glb + set utama (jawa) + 13 varian
cd "$(dirname "$0")/.."
ETNO=jawa Q=1 bash tools/bl.sh glb turn; ETNO=jawa Q=1 bash tools/bl.sh hero side back exploded front
for i in bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani; do ETNO=$i Q=.45 bash tools/bl.sh hero; done
echo SELESAI
