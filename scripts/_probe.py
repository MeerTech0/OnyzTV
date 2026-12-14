import sys, zipfile, re, subprocess, os

def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=600).stdout
    except Exception as e:
        return f"ERR {e}"

print("=== IPA Info.plist")
print(subprocess.run("unzip -p /tmp/b/VyseTV-unsigned.ipa 'Payload/*.app/Info.plist' > /tmp/b/ipa_info.plist", shell=True).returncode)
import plistlib
p = plistlib.load(open('/tmp/b/ipa_info.plist','rb'))
for k,v in p.items():
    if k in ('CFBundleIcons','CFBundleIcons~ipad','CFBundleIconFiles','UILaunchStoryboardName','UISupportedInterfaceOrientations','UIBackgroundModes'):
        print(k, '=', v)
print("keys:", list(p.keys()))

print("=== IPA Assets.car magic")
z = zipfile.ZipFile('/tmp/b/VyseTV-unsigned.ipa')
for n in z.namelist():
    if n.endswith('Assets.car') or n.endswith('AppIcon60x60@2x.png') or n.endswith('~ipad.png'):
        data = z.read(n)
        print(n, len(data), data[:4])

print("=== APK icon lines from aapt2")
BT = sh("ls -d $ANDROID_HOME/build-tools/* | tail -1").strip()
out = sh(f"{BT}/aapt2 dump badging /tmp/b/VyseTV-Android-arm64.apk")
for line in out.splitlines():
    if 'icon' in line or 'label' in line or line.startswith('application:') or 'package:' in line or line.startswith('native-code') or 'sdkVersion' in line:
        print(line)

print("=== APK resource files")
out = sh(f"unzip -l /tmp/b/VyseTV-Android-arm64.apk | grep -E ' res/' | head -40")
print(out)

print("=== APK app.so strings: hosts & vyse")
out = sh("cd /tmp/b && unzip -o -q VyseTV-Android-arm64.apk lib/arm64-v8a/libapp.so -d apkex && strings -n 6 apkex/lib/arm64-v8a/libapp.so | grep -E 'https?://|\\.cc\\b|vysetv|vyse_tv|VyseTV' | sort -u | head -120")
print(out)

print("=== AppImage check")
out = sh("cd /tmp/b && curl -sSL -m 300 -A Mozilla/5.0 -o app.AppImage 'https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads/VyseTV-x86_64.AppImage' && chmod +x app.AppImage && ./app.AppImage --appimage-extract > /dev/null 2>&1 && find squashfs-root -maxdepth 3 | head -50 && echo --- && cat squashfs-root/*.desktop 2>/dev/null | head -20 && echo --- && ls squashfs-root")
print(out)
