#!/bin/bash
# bangun PPT + naskah + PDF + pratinjau
cd "$(dirname "$0")/.."; SK="C:/Users/mosto/.claude/skills/synced/ab52b9ce-0dc2-425f-b781-f888b93250fa_dde82f0c-92d6-4e25-8f6f-7c805b14e3d5/pptx/scripts"
NODE_PATH="$(cygpath -w "$PWD/node_modules")" node tools/deck.cjs "$SK/apply_theme.js" && python tools/naskah.py && python "$SK/office/validate.py" presentasi/ZENTRA-Presentasi.pptx | tail -4
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/pptx2png.ps1 presentasi/ZENTRA-Presentasi.pptx qa/ppt; python tools/sheet.py qa/ppt.png 560 4 qa/ppt/s*.png
