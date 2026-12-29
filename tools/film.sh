#!/bin/bash
cd "$(dirname "$0")/.."; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P tools/film.py -- "$@" 2>&1 | grep --line-buffered -iE "error|Traceback|File \"|GALAT|probe|SELESAI"
