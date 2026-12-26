#!/bin/sh
# Makes the pictures of rendered faces: run.sh out_dir [face ...]. FACEKIT is a folder with blender/, venv/ and fonts/.
here=$(cd "$(dirname "$0")" && pwd); out=$1; shift
[ $# -gt 0 ] || set -- lit_glass island_city watch_movement draped_silk copper_crystal river_delta iron_filings shadow_sculpture xray_luggage relief_lines one_bit cutaway_house
win() { cygpath -m "$1" 2>/dev/null || echo "$1"; }
export FACEKIT_FONTS="$(win "$FACEKIT/fonts")"
flat() { "$FACEKIT/venv/Scripts/python.exe" "$(win "$here/faces2d.py")" "$1" "$(win "$out/${2:-$1}")" $NAMES; }
deep() { "$FACEKIT/blender/blender.exe" -b --python "$(win "$here/faces3d.py")" -- "$1" "$(win "$out/${2:-$1}")" $NAMES 2>&1 | grep -E '^FACE|Traceback|Error:'; }
for f in "$@"; do
    case $f in
        copper_crystal|river_delta|iron_filings|relief_lines) flat $f ;;
        draped_silk) flat silk; deep draped_silk ;;
        one_bit) deep one_bit one_bit_grey; flat one_bit ;;
        *) deep $f ;;
    esac
done
