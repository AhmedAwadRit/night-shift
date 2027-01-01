#!/usr/bin/env bash
# Build the Mac version out of the last commit: OUT/NightShift-Mac.dmg. Runs on a Mac.
#
#     bash tools/native/mac.sh OUT INTEL
#
# It is made with Godot 4.6.3, not with 4.8 like the Windows version. What 4.7 and 4.8 send to
# the graphics card of a Mac is understood by Apple's own chips only, so games made with them
# fall over on Intel Macs (godotengine/godot#123421), and on Apple's chips they want macOS 13.
# 4.6.3 runs from macOS 10.15 on Intel and macOS 11 on Apple's chips. Nothing in the game may
# therefore need a newer Godot than that.
#
# INTEL is the file mac_engine.sh makes: Godot's half for Intel Macs, with three corrections. The half
# for Apple's chips is the one Godot hands out.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p "$1"
OUT=$(cd "$1" && pwd)
INTEL=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
V=4.6.3
WORK=$(mktemp -d)
FROM=https://github.com/godotengine/godot/releases/download/$V-stable

take() { # file, checksum
	curl -fsSL --retry 5 -o "$WORK/$1" "$FROM/$1"
	echo "$2  $WORK/$1" | shasum -a 512 -c -
}
take Godot_v$V-stable_macos.universal.zip 0155bbc8dcf179edab4ef08e3dbbd4480d7434ab1990cb3fb25517d453b1b65787c7fe6dfc8824b15ff25e1fdcec59e8584f765054106894fee00311868c3964
take Godot_v$V-stable_export_templates.tpz da606b61c10157844f8300172df374472665f95015495cb1a7cd132c40ede404faa96cc1016a4b9662db9909ddea69632c4948b2cd11163438dad4808881fb68
ditto -x -k "$WORK/Godot_v$V-stable_macos.universal.zip" "$WORK"
GODOT=$WORK/Godot.app/Contents/MacOS/Godot
TEMPLATES="$HOME/Library/Application Support/Godot/export_templates/$V.stable"
mkdir -p "$TEMPLATES"
unzip -o -j -q "$WORK/Godot_v$V-stable_export_templates.tpz" templates/macos.zip templates/version.txt -d "$TEMPLATES"
ditto -x -k "$TEMPLATES/macos.zip" "$WORK/template"
BOTH=$WORK/template/macos_template.app/Contents/MacOS/godot_macos_release.universal
lipo "$BOTH" -thin arm64 -output "$WORK/arm64"
chmod +x "$INTEL"
lipo -create "$WORK/arm64" "$INTEL" -output "$BOTH"
rm "$TEMPLATES/macos.zip"
(cd "$WORK/template" && zip -qry "$TEMPLATES/macos.zip" macos_template.app)

git archive HEAD native | tar -x -C "$WORK"
P=$WORK/native
python3 - "$P/project.godot" <<'PY'
import sys
p = sys.argv[1]
s = open(p, encoding='utf8').read()
for a, b in (('PackedStringArray("4.8"', 'PackedStringArray("4.6"'),
             # game/mac_start.gd writes down there which way of drawing this Mac can do.
             ('[application]\n', '[application]\n\nconfig/project_settings_override="user://drawing.cfg"\n'),
             # The first start takes long on an old Intel Mac (it prepares everything it draws), so say so meanwhile.
             ('boot_splash/show_image=false', 'boot_splash/image="res://dev/boot_mac.png"'),
             # Vulkan on every Mac: the other one, Metal, needs macOS 13 and is not for Intel.
             ('rendering_device/driver.windows="vulkan"', 'rendering_device/driver.windows="vulkan"\nrendering_device/driver.macos="vulkan"\ntextures/vram_compression/import_etc2_astc=true')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'w', encoding='utf8').write(s)
PY
"$GODOT" --headless --path "$P" --import 2>&1 | tee "$WORK/import.log" | grep -E "ERROR|WARNING" || true
"$GODOT" --headless --path "$P" --export-release Mac "$WORK/app.zip" 2>&1 | tee "$WORK/export.log" | grep -E "ERROR|WARNING" || true
if grep -q "ERROR" "$WORK/import.log" "$WORK/export.log"; then echo "something went wrong, see above"; exit 1; fi

mkdir "$WORK/dmg"
ditto -x -k "$WORK/app.zip" "$WORK/dmg"
APP="$WORK/dmg/Night Shift.app"
# Signed by nobody in particular. Without even that, a Mac says the program is damaged.
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict --verbose=2 "$APP"
lipo -archs "$APP/Contents/MacOS/"*
plutil -p "$APP/Contents/Info.plist" | grep -E "Version|Identifier|arm64|x86_64"

python3 -m venv "$WORK/py"
"$WORK/py/bin/pip" -q install dmgbuild==1.6.7
cat > "$WORK/look.py" <<PY
format = 'UDZO'
filesystem = 'HFS+'
files = ['$APP', ('$PWD/tools/native/mac_readme.txt', 'Read me first.txt')]
symlinks = {'Applications': '/Applications'}
icon = '$APP/Contents/Resources/icon.icns'
window_rect = ((240, 160), (620, 400))
icon_size = 112
text_size = 13
icon_locations = {'Night Shift.app': (160, 130), 'Applications': (460, 130), 'Read me first.txt': (310, 290)}
PY
rm -f "$OUT/NightShift-Mac.dmg"
"$WORK/py/bin/dmgbuild" -s "$WORK/look.py" "Night Shift" "$OUT/NightShift-Mac.dmg"
hdiutil verify -quiet "$OUT/NightShift-Mac.dmg"
ls -l "$OUT"
shasum -a 256 "$OUT/NightShift-Mac.dmg"
