#!/usr/bin/env bash
# Mac probe for the release pipeline design.
set +e
BASE="https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads"
mkdir -p /tmp/b && cd /tmp/b
echo "macos: $(sw_vers -productVersion) arch $(uname -m)"
which hdiutil iconutil sips codesign plutil assetutil
xcrun --find actool
curl -sSL -m 500 -A "Mozilla/5.0" -o VyseTV-macos.dmg "$BASE/VyseTV-macos.dmg"
ls -la VyseTV-macos.dmg
rm -rf /tmp/mnt /tmp/AppCopy.app
mkdir -p /tmp/mnt
hdiutil attach -nobrowse -readonly -mountpoint /tmp/mnt VyseTV-macos.dmg
echo "--- dmg contents:"; ls -la /tmp/mnt
APP=$(ls -d /tmp/mnt/*.app | head -1); echo "app=$APP"
cp -R "$APP" /tmp/AppCopy.app
hdiutil detach /tmp/mnt
echo "--- tree depth 2:"; find /tmp/AppCopy.app -maxdepth 2 | head -40
echo "--- Info.plist:"; plutil -p /tmp/AppCopy.app/Contents/Info.plist | head -60
echo "--- MacOS:"; ls -la /tmp/AppCopy.app/Contents/MacOS
echo "--- Resources:"; ls -la /tmp/AppCopy.app/Contents/Resources | head -30
echo "--- Frameworks:"; ls /tmp/AppCopy.app/Contents/Frameworks | head -40
BIN=$(ls /tmp/AppCopy.app/Contents/MacOS/* | head -1)
echo "--- binary $BIN:"; file "$BIN"; echo "VyseTV=$(strings -a "$BIN" | grep -c VyseTV) vyse_tv=$(strings -a "$BIN" | grep -c vyse_tv) com.vyse=$(strings -a "$BIN" | grep -c 'com\.vyse') onyz=$(strings -a "$BIN" | grep -c onyz)"
echo "--- App.framework:"; find /tmp/AppCopy.app -maxdepth 5 -name "App" -path "*App.framework*"
F=$(find /tmp/AppCopy.app -maxdepth 5 -name "App" -path "*App.framework*" | head -1)
if [ -n "$F" ]; then echo "blob $F"; file "$F"; echo "VyseTV=$(strings -a "$F" | grep -c VyseTV) vyse_tv=$(strings -a "$F" | grep -c vyse_tv) vysetv=$(strings -a "$F" | grep -c vysetv)"; fi
echo "--- brand files:"; find /tmp/AppCopy.app -path "*assets/brand*" -type f
echo "--- Assets.car:"; find /tmp/AppCopy.app -name "Assets.car" -exec ls -la {} \;
echo "--- icns:"; find /tmp/AppCopy.app -name "*.icns" -exec ls -la {} \;
echo "--- codesign:"; codesign -dv /tmp/AppCopy.app 2>&1 | head -8
echo "--- dylibs with vyse:"; find /tmp/AppCopy.app -name "*vyse*" -o -name "*vysetv*"
echo "=== actool ios:"
rm -rf /tmp/act && mkdir -p /tmp/act/ios
xcrun actool --compile /tmp/act/ios --platform iphoneos --minimum-deployment-target 15.5 --app-icon AppIcon --output-partial-info-plist /tmp/act/ios/partial.plist --output-format human-readable-text "$GITHUB_WORKSPACE/ios/Runner/Assets.xcassets" 2>&1 | tail -8
ls -la /tmp/act/ios; cat /tmp/act/ios/partial.plist 2>/dev/null
echo "=== actool tvos:"
mkdir -p /tmp/act/tvos
xcrun actool --compile /tmp/act/tvos --platform appletvos --minimum-deployment-target 17.0 --app-icon AppIcon --output-partial-info-plist /tmp/act/tvos/partial.plist --output-format human-readable-text "$GITHUB_WORKSPACE/tvos/Runner/Assets.xcassets" 2>&1 | tail -8
ls -la /tmp/act/tvos; cat /tmp/act/tvos/partial.plist 2>/dev/null
echo "=== ipa layout:"
curl -sSL -m 500 -A "Mozilla/5.0" -o ios.ipa "$BASE/VyseTV-unsigned.ipa"
curl -sSL -m 500 -A "Mozilla/5.0" -o tv.ipa "$BASE/VyseTV-AppleTV-unsigned.ipa"
unzip -l ios.ipa | grep -E '\.app/[^/]+$' | head -20
unzip -l tv.ipa | grep -E '\.app/[^/]+$' | head -20
