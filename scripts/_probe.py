import subprocess, re, os, zipfile, plistlib, struct

def sh(c, timeout=900):
    r = subprocess.run(c, shell=True, capture_output=True, timeout=timeout)
    return (r.stdout + (r.stderr if r.returncode else b'')).decode('utf-8','replace')

B='/tmp/b'
az=zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
so=az.read('lib/arm64-v8a/libapp.so')
print("===== tokens containing vyse_tv exactly-ish")
toks=sorted(set(m.group().decode() for m in re.finditer(rb'[A-Za-z0-9_./:-]+', so)))
for pat in [r'vyse_tv', r'^vysetv', r'vysetv$', r'vyse-book', r'com\.vyse', r'vyse\.', r'lama', r'usenet\.so', r'libvyse']:
    hits=[t for t in toks if re.search(pat,t)]
    print(f"--- {pat}: {len(hits)}")
    for h in hits[:60]: print("   ", h[:110])
print("===== AssetManifest.bin strings")
am=az.read('assets/flutter_assets/AssetManifest.bin')
print("size", len(am))
print(" ascii strings sample:", [s.decode('utf-8','ignore') for s in re.findall(rb'[\x20-\x7e]{4,}', am)][:40])
print(" has brand:", [m.group().decode() for m in re.finditer(rb'[A-Za-z0-9_/.-]*brand[A-Za-z0-9_/.-]*', am)])
print("===== assets in APK brand dir")
print([n for n in az.namelist() if 'brand/' in n])
print("===== manifest xmltree (label, scheme, package, authorities)")
BT=sh("ls -d $ANDROID_HOME/build-tools/* | tail -1").strip()
out=sh(f"{BT}/aapt2 dump xmltree --file AndroidManifest.xml {B}/VyseTV-Android-arm64.apk")
print(" lines:", len(out.splitlines()))
for line in out.splitlines():
    if re.search(r'label|scheme|package=|authorit|provider|android:name|icon|banner|versionName|versionCode|LEANBACK|category', line):
        print("  ", line.strip()[:160])
print("===== launch_background + ic_notification xmltree")
print(sh(f"{BT}/aapt2 dump xmltree --file res/Zn.xml {B}/VyseTV-Android-arm64.apk | head -40"))
print(sh(f"{BT}/aapt2 dump xmltree --file res/vO1.xml {B}/VyseTV-Android-arm64.apk | head -40"))
print("===== string app_name resource")
print(sh(f"{BT}/aapt2 dump resources {B}/VyseTV-Android-arm64.apk 2>/dev/null | grep -A4 'string/app_name' | head -20"))
print("===== android platforms")
print(sh("ls $ANDROID_HOME/platforms | tail -4; ls $ANDROID_HOME/platforms/*/android.jar 2>/dev/null | tail -3"))
print("===== webOS libapp.so tokens usenet/llama/voice/brand")
sh(f"cd {B} && rm -rf wpk && mkdir wpk && cd wpk && ar x ../VyseTV-LG-webOS26.ipk && tar xzf data.tar.gz")
wso=open(f'{B}/wpk/usr/palm/applications/com.vyse.vysetv/lib/libapp.so','rb').read()
print("size",len(wso),"VyseTV",wso.count(b'VyseTV'),"vyse_tv",wso.count(b'vyse_tv'),"vysetv",wso.count(b'vysetv'))
for pat in [rb'vyse-usenet', rb'libvyse[a-z_]*\.so', rb'libvysetv[a-z_.]*', rb'assets/brand/[a-z_.]*', rb'https://[a-z0-9./-]*vyse[a-z0-9./-]*']:
    print(" ", pat, sorted(set(m.group().decode() for m in re.finditer(pat, wso)))[:10])
print("===== appimage aarch64 squashfs offset scan")
print(sh(f"cd {B} && python3 -c \"\nimport struct\nd=open('VyseTV-aarch64.AppImage','rb').read()\nidx=[]\nstart=0\nwhile True:\n    i=d.find(b'hsqs', start)\n    if i<0: break\n    idx.append(i); start=i+1\nprint('aarch64 hsqs:', idx[:5], 'size', len(d))\nd2=open('VyseTV-x86_64.AppImage','rb').read()\nidx2=[]; start=0\nwhile True:\n    i=d2.find(b'hsqs', start)\n    if i<0: break\n    idx2.append(i); start=i+1\nprint('x86 hsqs:', idx2[:5])\n\" ; chmod +x VyseTV-x86_64.AppImage && ./VyseTV-x86_64.AppImage --appimage-offset 2>&1; echo; ./VyseTV-x86_64.AppImage --appimage-extract >/dev/null 2>&1 && echo extract-ok; unsquashfs -s VyseTV-x86_64.AppImage 2>&1 | head -3"))
print("===== windows zip data/flutter_assets assets layout + version.json")
wz=zipfile.ZipFile(f'{B}/VyseTV-Windows.zip')
print([n for n in wz.namelist() if 'assets/' in n][:12])
v=wz.read('VyseTV/data/flutter_assets/version.json') if 'VyseTV/data/flutter_assets/version.json' in wz.namelist() else b''
print("version.json:", v[:200])
amw=wz.read('VyseTV/data/flutter_assets/AssetManifest.bin')
print("win AssetManifest brand:", [m.group().decode() for m in re.finditer(rb'[A-Za-z0-9_/.-]*brand[A-Za-z0-9_/.-]*', amw)])
print("===== Windows exe has ASCII VyseTV?", wz.read('VyseTV/vyse_tv.exe').count(b'VyseTV'), wz.read('VyseTV/vyse_tv.exe').count(b'vyse_tv'))
print("===== Setup.exe strings? (inno setup)")
