#!/usr/bin/env bash
# Linux probe for the release pipeline design.
set +e
BASE="https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads"
mkdir -p /tmp/b && cd /tmp/b
echo "== tools"
which convert java keytool unzip zip ar tar 2>&1
echo "== aapt2 vector test"
BT=$(ls -d $ANDROID_HOME/build-tools/* | tail -1); echo "BT=$BT"
rm -rf /tmp/vec && mkdir -p /tmp/vec/res/drawable
cp "$GITHUB_WORKSPACE/branding/ic_notification.xml" /tmp/vec/res/drawable/ic_notification.xml
printf '<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.onyz.test"><application android:label="T"/></manifest>' > /tmp/vec/AndroidManifest.xml
$BT/aapt2 compile --dir /tmp/vec/res -o /tmp/vec/compiled.zip
$BT/aapt2 link -o /tmp/vec/dummy.apk -I $ANDROID_HOME/platforms/android-37.2/android.jar --manifest /tmp/vec/AndroidManifest.xml /tmp/vec/compiled.zip
unzip -l /tmp/vec/dummy.apk | grep ic_notification
mkdir -p /tmp/vec/out && cd /tmp/vec/out && unzip -o -q ../dummy.apk
for f in $(find . -name "ic_notification.xml"); do echo "--- $f"; $BT/aapt2 dump xmltree --file "${f#./}" /tmp/vec/dummy.apk | head -6; done
cd /tmp/b
echo "== APK flags"
curl -sSL -m 400 -A "Mozilla/5.0" -o VyseTV-Android-arm64.apk "$BASE/VyseTV-Android-arm64.apk"
BT=$(ls -d $ANDROID_HOME/build-tools/* | tail -1)
$BT/apksigner verify --print-certs -v VyseTV-Android-arm64.apk 2>&1 | head -12
echo "== IPK structure"
curl -sSL -m 400 -A "Mozilla/5.0" -o VyseTV-LG-webOS26.ipk "$BASE/VyseTV-LG-webOS26.ipk"
rm -rf ipk && mkdir ipk && cd ipk
ar t ../VyseTV-LG-webOS26.ipk
ar x ../VyseTV-LG-webOS26.ipk
tar tzf data.tar.gz | head -5
tar tzf data.tar.gz | grep -iE "sig|pkg|appinfo|icon" | head -10
cd /tmp/b
echo "== AppImage extract"
sudo apt-get update -qq >/dev/null 2>&1
sudo apt-get install -y -qq squashfs-tools >/dev/null 2>&1
which unsquashfs mksquashfs
for f in VyseTV-x86_64.AppImage VyseTV-aarch64.AppImage; do
  curl -sSL -m 400 -A "Mozilla/5.0" -o "$f" "$BASE/$f"
  python3 - "$f" <<'PY'
import sys
f = sys.argv[1]
d = open(f, 'rb').read(2_000_000)
idx = []
start = 0
while True:
    i = d.find(b'hsqs', start)
    if i < 0: break
    idx.append(i); start = i + 1
print(f, 'hsqs candidates (first 2MB):', idx[:10])
PY
done
python3 - <<'PY'
import subprocess
f = 'VyseTV-x86_64.AppImage'
d = open(f, 'rb').read(2_000_000)
cands = []
start = 0
while True:
    i = d.find(b'hsqs', start)
    if i < 0: break
    cands.append(i); start = i + 1
off = max(cands)
print("using offset", off)
with open(f, 'rb') as src:
    src.seek(off)
    open('/tmp/b/test.sqfs', 'wb').write(src.read())
r = subprocess.run('unsquashfs -s /tmp/b/test.sqfs', shell=True, capture_output=True, text=True)
print(r.stdout[:1500])
PY
echo "== regen squashfs test"
rm -rf sq && unsquashfs -d sq /tmp/b/test.sqfs >/dev/null 2>&1 && ls sq | head -5
mksquashfs sq /tmp/b/re.sqfs -noappend -quiet 2>&1 | tail -2
ls -la /tmp/b/test.sqfs /tmp/b/re.sqfs
echo "== APK resign test"
$BT/zipalign -f -p 4 VyseTV-Android-arm64.apk aligned.apk 2>&1 | tail -1
keytool -genkeypair -keystore /tmp/test.jks -alias t -keyalg RSA -keysize 2048 -validity 100 -storepass pass1234 -keypass pass1234 -dname "CN=T" >/dev/null 2>&1
$BT/apksigner sign --ks /tmp/test.jks --ks-pass pass:pass1234 --key-pass pass:pass1234 --out signed.apk aligned.apk 2>&1
$BT/apksigner verify --print-certs signed.apk 2>&1 | head -4
ls -la aligned.apk signed.apk
