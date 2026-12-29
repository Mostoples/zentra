#!/bin/bash
# tools/bl.sh <argumen watch.py>   (env: ETNO, Q)
cd "$(dirname "$0")/.."; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P tools/watch.py -- "$@" 2>&1 | grep -iE "error|Traceback|File \"|Saved"
