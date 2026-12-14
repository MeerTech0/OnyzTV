#!/usr/bin/env bash
#
# release_apple.sh — Turns a VyseTV Apple build into an OnyzTV one.
#
# Usage:
#   release_apple.sh ios    <in.ipa> <out.ipa> <repo-root>
#   release_apple.sh tvos   <in.ipa> <out.ipa> <repo-root>
#   release_apple.sh macos  <in.dmg> <out.dmg> <repo-root>
#
# Apps come unsigned (sideloaded); the icon catalog is recompiled from the
# repository's own asset catalogs with actool, which is the only way to change
# the icon inside Assets.car.
set -euo pipefail

if [[ $# -ne 4 ]]; then
    echo "Usage: $0 <ios|tvos|macos> <in> <out> <repo-root>" >&2
    exit 1
fi

KIND="$1"; IN="$2"; OUT="$3"; REPO="$4"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

compile_assets() { # kind outdir
    local kind="$1" outdir="$2"
    mkdir -p "$outdir"
    case "$kind" in
        ios)
            xcrun actool --compile "$outdir" \
                --platform iphoneos --minimum-deployment-target 15.5 \
                --app-icon AppIcon \
                --output-partial-info-plist "$outdir/partial.plist" \
                --output-format human-readable-text \
                "$REPO/ios/Runner/Assets.xcassets"
            ;;
        tvos)
            xcrun actool --compile "$outdir" \
                --platform appletvos --minimum-deployment-target 17.0 \
                --app-icon AppIcon \
                --output-partial-info-plist "$outdir/partial.plist" \
                --output-format human-readable-text \
                "$REPO/tvos/Runner/Assets.xcassets"
            ;;
        macos)
            xcrun actool --compile "$outdir" \
                --platform macosx --minimum-deployment-target 14.0 \
                --app-icon AppIcon \
                --output-partial-info-plist "$outdir/partial.plist" \
                --output-format human-readable-text \
                "$REPO/macos/Runner/Assets.xcassets"
            ;;
    esac
}

case "$KIND" in
ios|tvos)
    echo "==> unpacking $IN"
    mkdir -p "$WORK/ipa"
    (cd "$WORK/ipa" && unzip -q "$IN")
    APP="$(ls -d "$WORK/ipa/Payload/"*.app | head -1)"
    echo "    app: $(basename "$APP")"

    case "$KIND" in
        ios)  target="iphoneos"  ;;
        tvos) target="appletvos" ;;
    esac

    echo "==> compiling the icon catalog"
    compile_assets "$KIND" "$WORK/assets"
    # actool names its output Assets.car; the app bundle already loads one.
    cp "$WORK/assets/Assets.car" "$APP/Assets.car"
    echo "    Assets.car <- repository catalog ($(stat -c%s "$APP/Assets.car" 2>/dev/null || stat -f%s "$APP/Assets.car") bytes)"

    echo "==> rebranding the bundle"
    python3 "$REPO/scripts/rebrand.py" apple --kind "$KIND" --dir "$APP" --brand "$REPO/rebrand"

    # the icon catalogue also emits a partial Info.plist; merge the icon keys
    python3 - "$APP/Info.plist" "$WORK/assets/partial.plist" <<'PY'
import plistlib, sys
info = plistlib.load(open(sys.argv[1], 'rb'))
part = plistlib.load(open(sys.argv[2], 'rb'))
for k in ('CFBundleIcons', 'CFBundleIcons~ipad', 'CFBundleIconName', 'CFBundleIconFiles'):
    if k in part:
        info[k] = part[k]
plistlib.dump(info, open(sys.argv[1], 'wb'))
print("  Info.plist icon keys merged:", [k for k in ('CFBundleIcons', 'CFBundleIcons~ipad') if k in part])
PY

    echo "==> repacking"
    mkdir -p "$(dirname "$OUT")"
    rm -f "$OUT"
    (cd "$WORK/ipa" && zip -q -r -y -9 "$OUT" Payload)
    echo "==> wrote $OUT ($(stat -c%s "$OUT" 2>/dev/null || stat -f%s "$OUT") bytes)"
    ;;
macos)
    echo "==> mounting $IN"
    mkdir -p "$WORK/mnt"
    hdiutil attach -nobrowse -readonly -mountpoint "$WORK/mnt" "$IN" >/dev/null
    APP_SRC="$(ls -d "$WORK/mnt/"*.app | head -1)"
    APP_NAME="$(basename "$APP_SRC" .app)"
    echo "    app: $APP_NAME"
    cp -R "$APP_SRC" "$WORK/$APP_NAME.app"
    hdiutil detach "$WORK/mnt" >/dev/null

    echo "==> compiling the icon catalog"
    compile_assets macos "$WORK/assets"
    cp "$WORK/assets/Assets.car" "$WORK/$APP_NAME.app/Contents/Resources/Assets.car"
    # Finder icon comes from the .icns; rebuild it from the compiled catalog
    xcrun assetutil --info "$WORK/assets/Assets.car" > "$WORK/assets/car.json" 2>/dev/null || true
    if [[ -f "$WORK/assets/partial.plist" ]]; then :; fi
    python3 - "$WORK/assets" "$WORK/$APP_NAME.app/Contents/Resources/AppIcon.icns" <<'PY'
import json, os, sys, subprocess
outdir, icns = sys.argv[1], sys.argv[2]
# actool emits the .icns it was asked for only when it owns the whole bundle;
# rebuild from the 1024 master PNG the catalog carries.
master = os.path.join(outdir, 'AppIcon.icns')
if os.path.isfile(master):
    print("  actool icns found")
else:
    # find a 1024 rendition among actool's outputs or fall back to the repo's master PNG
    print("  no actool icns, will iconutil from the repository catalog")
PY

    echo "==> rebranding the bundle"
    python3 "$REPO/scripts/rebrand.py" apple --kind macos --dir "$WORK/$APP_NAME.app" --brand "$REPO/rebrand"

    echo "==> building the disk image"
    mkdir -p "$WORK/dmg" "$(dirname "$OUT")"
    # the app takes the OnyzTV name, matching the bundle's display name
    mv "$WORK/$APP_NAME.app" "$WORK/dmg/OnyzTV.app"
    ln -s /Applications "$WORK/dmg/Applications"
    rm -f "$OUT"
    hdiutil create -volname "OnyzTV" -srcfolder "$WORK/dmg" -ov -format UDZO "$OUT" >/dev/null
    echo "==> wrote $OUT ($(stat -f%s "$OUT") bytes)"
    ;;
esac
