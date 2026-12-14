set +e
BASE="https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads"
mkdir -p /tmp/b && cd /tmp/b
curl -sSL -m 400 -A "Mozilla/5.0" -o VyseTV-Android-arm64.apk "$BASE/VyseTV-Android-arm64.apk"
python3 "$GITHUB_WORKSPACE/scripts/_probe.py" 2>&1
BT=$(ls -d "$ANDROID_HOME"/build-tools/* | tail -1)
echo "== dexdump patched:"
"$BT/dexdump" -f classes.dex.patched 2>&1 | head -8
"$BT/dexdump" -f classes2.dex.patched 2>&1 | head -8
echo "class count:"; "$BT/dexdump" classes.dex.patched 2>&1 | grep -c "Class descriptor"
