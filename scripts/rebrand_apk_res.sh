#!/usr/bin/env bash
# Compiles the OnyzTV notification icon to a binary Android XML resource and
# prints the res/ entry names inside the freshly built dummy APK.
# Usage: rebrand_apk_res.sh <workdir> <ic_notification.xml> <out-dir>
set -euo pipefail
WORK="$1"; XML="$2"; OUT="$3"
BT="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)"
rm -rf "$WORK"; mkdir -p "$WORK/res/drawable" "$OUT"
WORK="$(cd "$WORK" && pwd)"
XML="$(realpath "$XML")"
OUT="$(cd "$OUT" && pwd)"
cp "$XML" "$WORK/res/drawable/ic_notification.xml"
cat > "$WORK/AndroidManifest.xml" <<'XML'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.onyzstudio.onyztv.res">
    <application android:label="OnyzTV" />
</manifest>
XML
"$BT/aapt2" compile --dir "$WORK/res" -o "$WORK/compiled.zip"
JAR="$(ls -d "$ANDROID_HOME"/platforms/android-*/android.jar | sort -V | tail -1)"
"$BT/aapt2" link -o "$WORK/dummy.apk" -I "$JAR" --manifest "$WORK/AndroidManifest.xml" "$WORK/compiled.zip"
mkdir -p "$OUT"
cd "$WORK"
unzip -o -q dummy.apk 'res/*'
# pick the richest vector (the v21+ one with the path data)
BEST="$(ls -S res/drawable*/ic_notification.xml 2>/dev/null | head -1)"
cp "$BEST" "$OUT/ic_notification.bin.xml"
echo "compiled: $BEST ($(stat -c%s "$OUT/ic_notification.bin.xml") bytes)"
