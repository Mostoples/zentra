#!/bin/bash
# tunggu tiap data mentah lalu ekstrak
cd "$(dirname "$0")/.."
for k in jawa bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani; do until [ -f etno/raw/$k.json ]; do sleep 5; done; sleep 2; python -u tools/etno_extract.py $k; done; echo SELESAI
