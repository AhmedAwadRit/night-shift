#!/bin/bash
# Makes the Intel half of Godot 4.6.3 for macOS again, with three corrections. Runs on a Mac, takes most of an hour:
#
#   bash tools/native/mac_engine.sh OUT
#
# What is corrected (mac_engine.patch): Godot's plain way of drawing waited for shaders while it held a lock that its
# helpers needed to finish them, so on a Mac with few processor cores the game stood still for ever. Godot took those
# locks out itself, for the good way in 4.6 and for the plain one in 4.8, which Intel Macs cannot use. Which Macs get
# the plain way: native/game/mac_start.gd. The second one: when it was closed while helpers were still busy, it could wait
# for ever for one that had gone back to sleep uncounted. The third one: it asks the graphics card
# whether it can do the good way before preparing it, which takes a minute without a window. Everything else is as Godot's own builds have it, except that there is no
# AccessKit and no ANGLE, neither of which the game uses.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=$(mkdir -p "$1" && cd "$1" && pwd)
V=4.6.3
WORK=$(mktemp -d)
cd "$WORK"
take() {
    curl -fsSL --retry 4 -o "$2" "$1"
    echo "$3  $2" | shasum -a 512 -c -
}
take "https://github.com/godotengine/godot/releases/download/$V-stable/godot-$V-stable.tar.xz" godot.tar.xz b3e4c63eae7b7e0c47da07ae64d49dca5bf033912ea0a0da5440fcee48b4eb16c75e446374e7916c4ca2c6ff39ed7f3833e4cc2761df73765a660f715770f803
# The same MoltenVK as in Godot's own 4.6.3.
take https://github.com/KhronosGroup/MoltenVK/releases/download/v1.2.9/MoltenVK-macos.tar moltenvk.tar a5307dfeb081551797b4d00bef36c7479ce83c05fb3a34107100655304ba7d9ee197f3441cc051dd58fd021397b9c6942da50444d6d93935d366174e9ec663c0
tar xf godot.tar.xz
tar xf moltenvk.tar
MVK=$(dirname "$(dirname "$(find "$WORK/MoltenVK" -path '*static*macos*' -name libMoltenVK.a | head -1)")")
python3 -m venv py
py/bin/pip -q install scons==4.10.1
cd "godot-$V-stable"
patch -p1 < "$HERE/mac_engine.patch"
"$WORK/py/bin/scons" platform=macos arch=x86_64 target=template_release production=yes use_volk=no vulkan_sdk_path="$MVK" \
    accesskit=no progress=no warnings=no -j"$(sysctl -n hw.ncpu)" > "$WORK/build.log" 2>&1 || { tail -60 "$WORK/build.log"; exit 1; }
tail -5 "$WORK/build.log"
ls -l bin
cp bin/godot.macos.template_release.x86_64 "$OUT/godot_intel"
file "$OUT/godot_intel"
otool -l "$OUT/godot_intel" | grep -A4 -E "LC_VERSION_MIN|LC_BUILD_VERSION"
otool -L "$OUT/godot_intel" | tail -n +2
