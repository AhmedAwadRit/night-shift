#!/bin/sh
# Build one size and look at it in the game.   sh art/shop/make.sh 9x8 OUT_DIR   (from the repository root)
cd "$(dirname "$0")/../.." && S="$2" && rm -f "$S/make.log"
{ python tools/native/bl.py art/shop/shell.py $1 ship && python tools/native/bl.py art/shop/road.py $1 ship
python tools/native/gd.py shot res://dev/world.tscn --night 6 --at bus2+6.5 --view night --out "$S/w.png"
python tools/native/gd.py shot res://main.tscn --title --quiet-window --size 1920x1080 --shot "$S/t.png" --after 4; } > "$S/make.log" 2>&1
echo "exit $?" >> "$S/make.log"
