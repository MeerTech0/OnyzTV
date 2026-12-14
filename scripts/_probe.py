import subprocess, re, os, zipfile

def sh(c, timeout=600):
    try:
        return subprocess.run(c, shell=True, capture_output=True, text=True, timeout=timeout).stdout
    except Exception as e:
        return f"ERR {e}"

print("=== APK resources: icon + label entries")
out = sh("BT=$(ls -d $ANDROID_HOME/build-tools/* | tail -1); $BT/aapt2 dump resources /tmp/b/VyseTV-Android-arm64.apk 2>/dev/null | grep -A6 -E 'mipmap/ic_launcher|drawable/tv_banner|string/app_name|drawable/ic_notification' | head -80")
print(out)

print("=== APK resources.arsc has VyseTV?")
sh("cd /tmp/b && rm -rf apkx && mkdir apkx && cd apkx && unzip -q ../VyseTV-Android-arm64.apk resources.arsc AndroidManifest.xml assets/flutter_assets/assets/brand/* 2>/dev/null")
data = open('/tmp/b/apkx/resources.arsc','rb').read()
for term in [b'VyseTV', 'VyseTV'.encode('utf-16le'), b'vyse_tv', b'com.vyse.vyse_tv']:
    idxs = [m.start() for m in re.finditer(re.escape(term), data)][:5]
    print(term[:20], "count", data.count(term), "first", idxs)
man = open('/tmp/b/apkx/AndroidManifest.xml','rb').read()
for term in [b'VyseTV', b'vyse_tv', b'VyseTV'.encode('utf-16le')]:
    print("manifest", term[:20], man.count(term))

print("=== APK brand assets present")
print(sh("unzip -l /tmp/b/VyseTV-Android-arm64.apk | grep -E 'assets/brand|ic_notification|launch_background|res/.*\\.png' | head -40"))

print("=== app.so hosts/strings relevant")
out = sh("strings -n 5 /tmp/b/apkex/lib/arm64-v8a/libapp.so | grep -iE 'vyse|onyz|updates\\.|accounts\\.|vsystv|party\\.|https://[a-z0-9.-]+\\.(cc|com|app|tv|org|net)' | grep -vE 'flutter|github|docs\\.|pub\\.dev|w3\\.org|example|schema|wikimedia|json-schema' | sort -u | head -100")
print(out)

print("=== app.so count of case strings")
out = sh("strings -n 5 /tmp/b/apkex/lib/arm64-v8a/libapp.so | awk '{c[$0]++} END{}' ; for s in VyseTV vyse_tv vysetv VYSE_; do printf '%-10s %s\\n' \"$s\" \"$(grep -ao \"$s\" /tmp/b/apkex/lib/arm64-v8a/libapp.so | wc -l)\"; done")
print(out)

print("=== AppImage: desktop/icon paths + brand assets + libapp")
out = sh("""cd /tmp/b && ls -la squashfs-root/ && find squashfs-root/usr/share -maxdepth 5 | head -20 && echo --- && readlink squashfs-root/AppRun || true && head -30 squashfs-root/vysetv.sh && echo --- && find squashfs-root -name 'libapp.so' -o -name 'app.so' -o -name '*.desktop' | head && echo --- && find squashfs-root/data/flutter_assets/assets/brand -type f | head""")
print(out)
