set +e
BASE="https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads"
mkdir -p /tmp/b && cd /tmp/b
UA="Mozilla/5.0"

echo "== android"
curl -sSL -m 400 -A "$UA" -o a.apk "$BASE/VyseTV-Android-arm64.apk"
python3 "$GITHUB_WORKSPACE/scripts/_probe.py"

echo "== windows zip"
curl -sSL -m 400 -A "$UA" -o w.zip "$BASE/VyseTV-Windows.zip"
python3 - <<'PY'
import zipfile
z = zipfile.ZipFile('/tmp/b/w.zip')
for n in z.namelist():
    if '/flutter_assets/' in n or n.endswith('/'):
        continue
    print("  ", n, z.getinfo(n).file_size)
print("  flutter_assets top dirs:")
import collections
c = collections.Counter()
for n in z.namelist():
    if '/flutter_assets/' in n:
        rel = n.split('/flutter_assets/', 1)[1]
        c[rel.split('/')[0] if '/' in rel else '(root) ' + rel] += 1
for k, v in sorted(c.items()):
    print("    ", k, v)
PY

echo "== appimage x86_64"
curl -sSL -m 400 -A "$UA" -o l.AppImage "$BASE/VyseTV-x86_64.AppImage"
OFF=$(stat -c%s "$GITHUB_WORKSPACE/linux/packaging/onyztv.png" >/dev/null 2>&1; python3 - <<'PY'
print(0)
PY
)
# find runtime: use type2 runtime size by checking hsqs magic near start: use known offsets from probe13
python3 - <<'PY'
data = open('/tmp/b/l.AppImage','rb').read(3*1024*1024) if False else None
PY
curl -sSL -m 120 -o /tmp/b/runtime "https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-x86_64"
ROFF=$(stat -c%s /tmp/b/runtime)
echo "  runtime size $ROFF"
unsquashfs -o "$ROFF" -ll /tmp/b/l.AppImage 2>&1 | head -80
echo "  lib listing:"
unsquashfs -o "$ROFF" -ll /tmp/b/l.AppImage 2>&1 | grep -E "squashfs-root/(lib|bin|usr|share|data/flutter_assets/assets/brand)" | head -40

echo "== ipk webOS 26"
curl -sSL -m 400 -A "$UA" -o w.ipk "$BASE/VyseTV-LG-webOS-26.ipk"
mkdir -p ipk && (cd ipk && ar x ../w.ipk && echo "members:" && ls -la && echo "data tar head:" && tar tzf data.tar.gz | grep -vE "flutter_assets/(packages|shaders|fonts)" | head -80 && echo "brand:" && tar tzf data.tar.gz | grep -E "brand|\.so$|/vysetv$|icon" )

echo "== ios ipa"
curl -sSL -m 400 -A "$UA" -o i.ipa "$BASE/VyseTV-unsigned.ipa"
python3 - <<'PY'
import zipfile, plistlib
z = zipfile.ZipFile('/tmp/b/i.ipa')
names = z.namelist()
print("  top:", sorted(set(n.split('/')[0] for n in names)))
app = sorted(set('/'.join(n.split('/')[:3]) for n in names if n.startswith('Payload/') and n.count('/') >= 2))
print("  app root entries:", len(app))
for n in names:
    if n.startswith('Payload/') and n.count('/') == 2:
        print("   ", n, z.getinfo(n).file_size)
print("  Frameworks:")
for n in names:
    if '/Frameworks/' in n and n.count('/') == 4:
        print("   ", n, z.getinfo(n).file_size)
print("  brand:")
for n in names:
    if '/assets/brand/' in n:
        print("   ", n, z.getinfo(n).file_size)
pi = [n for n in names if n.endswith('.app/Info.plist')][0]
info = plistlib.loads(z.read(pi))
for k in ('CFBundleName','CFBundleDisplayName','CFBundleIdentifier','CFBundleExecutable','CFBundleVersion','CFBundleShortVersionString','MinimumOSVersion','UIDeviceFamily','CFBundleURLTypes','CFBundleIconName','CFBundleIcons'):
    print("  ", k, "=", info.get(k))
PY
