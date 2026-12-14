#!/usr/bin/env bash
# Change the decoded upstream APK's install identity while retaining its dex
# classes (including the com.vyse player compatibility classes).
set -euo pipefail
if [[ $# -ne 3 ]]; then echo "usage: $0 <input.apk> <output.apk> <work-dir>" >&2; exit 2; fi
IN="$1"; OUT="$2"; WORK="$3"
OLD='com.vyse.vyse_tv'
NEW='com.onyzstudio.onyztv'
rm -rf "$WORK"; mkdir -p "$WORK"
apktool d -f --no-src "$IN" -o "$WORK/decoded"
python3 - "$WORK/decoded/AndroidManifest.xml" "$OLD" "$NEW" <<'PY'
import sys
import xml.etree.ElementTree as ET
p, old, new = sys.argv[1:]
tree = ET.parse(p)
root = tree.getroot()
if root.get('package') != old:
    raise SystemExit(f"expected manifest package {old!r}, got {root.get('package')!r}")
root.set('package', new)
android = '{http://schemas.android.com/apk/res/android}'
for node in root.iter():
    for key, value in list(node.attrib.items()):
        # Component class names remain tied to the preserved dex. Only update
        # package-derived permission names and FileProvider's resolved authority.
        if value == old + '.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION':
            node.set(key, new + '.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION')
        elif value == old + '.updates':
            node.set(key, new + '.updates')
tree.write(p, encoding='utf-8', xml_declaration=True)
PY
mkdir -p "$(dirname "$OUT")"
apktool b "$WORK/decoded" -o "$OUT"
# Ensure the APK has the new package identity before signing/rebranding.
"${AAPT:-aapt}" dump badging "$OUT" | grep -F "package: name='$NEW'" >/dev/null
printf 'rebuilt package identity: %s\n' "$NEW"
