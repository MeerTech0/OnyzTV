import subprocess, re, os, zipfile, plistlib, struct

def sh(c, timeout=900):
    r = subprocess.run(c, shell=True, capture_output=True, timeout=timeout)
    return (r.stdout + (r.stderr if r.returncode else b'')).decode('utf-8','replace')

def png_dims(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n': return None
    return "%dx%d" % struct.unpack('>II', data[16:24])

print("===== AppImage vysetv.sh + desktop")
print(sh("cd /tmp/b && cat squashfs-root/vysetv.sh; echo; echo ---; cat squashfs-root/com.vyse.vyse_tv.desktop; echo ---; ls -la squashfs-root/lib | grep -iE 'llama|usenet|torr'"))
print("===== APK resources.arsc label encoding")
az = zipfile.ZipFile('/tmp/b/VyseTV-Android-arm64.apk')
arsc = az.read('resources.arsc')
print("  u8 count", arsc.count(b'VyseTV'), "u16 count", arsc.count('VyseTV'.encode('utf-16le')))
man = az.read('AndroidManifest.xml')
print("  manifest u8", man.count(b'VyseTV'), "u16", man.count('VyseTV'.encode('utf-16le')))
for m in re.finditer(b'VyseTV', arsc):
    print("   arsc ctx:", repr(arsc[max(0,m.start()-12):m.end()+12]))
print("===== APK zip metadata compression for key entries")
for info in az.infolist():
    if info.filename in ('resources.arsc','AndroidManifest.xml','lib/arm64-v8a/libapp.so','lib/arm64-v8a/libvysetv_llama.so','res/9w.png'):
        print("  ", info.filename, "method", info.compress_type, "size", info.file_size, "csize", info.compress_size)
print("===== APK all entries matching vyse/onyz names")
print([n for n in az.namelist() if 'vyse' in n.lower() or 'onyz' in n.lower()])
print("===== APK app.so replacement-string counts")
so = az.read('lib/arm64-v8a/libapp.so')
for old,new in [('VyseTV','OnyzTV'),('vyse_tv','onyz_tv'),('vysetv.cc','onyztv.cc'),('vysetv://','onyztv://'),('vyse-book://','onyz-book://'),('libvysetv_llama','libonyztv_llama'),('vysetv_llama','onyztv_llama'),('vyse-usenet','onyz-usenet'),('vyse_helm','onyz_helm'),('vyse_mark','onyz_mark'),('vysetv_mark','onyztv_mark'),('assets/brand/','assets/brand/')]:
    print(f"  {old!r}->{new!r} len {len(old)}=={len(new)}: count={so.count(old.encode())}")
print("===== APK strings usenet/engine/exe references")
ss = set(m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{5,}', so))
for s in sorted(x for x in ss if re.search(r'(usenet|llama|torrserver|\.exe|_engine)', x, re.I))[:40]:
    print("   ", s[:140])
print("===== Windows zip name refs in app.so")
wz = zipfile.ZipFile('/tmp/b/VyseTV-Windows.zip')
wso = wz.read('VyseTV/data/app.so')
for old in ['vyse-usenet','vysetv_llama','libvysetv_llama','vyse_tv','vyse_tv.exe','VyseTV','vysetv.cc','vysetv://','vyse-book://']:
    print(f"  {old!r}: {wso.count(old.encode())}")
ssw = set(m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{5,}', wso))
for s in sorted(x for x in ssw if re.search(r'(usenet|llama|\.exe)', x, re.I) and ('vyse' in x.lower() or 'exe' in x.lower()))[:40]:
    print("   w:", s[:140])
print("===== Windows zip: exe resource strings")
exe = wz.read('VyseTV/vyse_tv.exe')
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){3,}', exe):
    s = m.group().decode('utf-16le','ignore')
    if re.search(r'vyse|onyz|Vyse|Onyz', s): print("   exe u16:", repr(s[:120]), "@", m.start())
print("===== IPA Info.plist URL types & misc")
z = zipfile.ZipFile('/tmp/b/VyseTV-unsigned.ipa')
info = plistlib.loads(z.read('Payload/Runner.app/Info.plist'))
print("  CFBundleURLTypes:", info.get('CFBundleURLTypes'))
print("  all keys:", sorted(info.keys()))
app = z.read('Payload/Runner.app/Frameworks/App.framework/App')
for old,new in [('VyseTV','OnyzTV'),('vyse_tv','onyz_tv'),('vysetv.cc','onyztv.cc'),('vysetv://','onyztv://'),('vyse-book://','onyz-book://'),('vysetv','onyztv')]:
    print(f"  App.framework {old!r}->{new!r} equal={len(old)==len(new)}: {app.count(old.encode())}")
runner = z.read('Payload/Runner.app/Runner')
for old in ['VyseTV','vyse_tv','vysetv']:
    print(f"  Runner {old!r}: {runner.count(old.encode())}")
print("===== IPA zip listing for icons & assets")
print([n for n in z.namelist() if 'AppIcon' in n or 'Assets.car' in n or 'brand/' in n or n.endswith('.icns')][:20])
print("===== IPK: app dir binary name & service")
ipk = '/tmp/b/ipkx'
print(sh(f"cd /tmp/b && rm -rf ipkx && mkdir ipkx && cd ipkx && ar x ../VyseTV-LG-webOS26.ipk && tar xzf data.tar.gz && tar xzf control.tar.gz && find . -maxdepth 4 | head -20 && echo --- && grep -rn 'vyse\\|Vyse' usr/palm/applications/com.vyse.vysetv/appinfo.json usr/palm/applications/com.vyse.vysetv/flutter-conf.json usr/palm/packages/*/packageinfo.json control 2>/dev/null | head"))
print("===== TPK listing top + runner deps")
t = zipfile.ZipFile('/tmp/b/VyseTV-Samsung-Tizen6.5.tpk')
print("  names sample:", sorted(n for n in t.namelist() if n.count('/')<=1)[:40])
print("===== dmg via 7z listing")
print(sh("cd /tmp/b && [ -f VyseTV-macos.dmg ] || curl -sSL -m 300 -A 'Mozilla/5.0' -o VyseTV-macos.dmg 'https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads/VyseTV-macos.dmg'; 7z l VyseTV-macos.dmg 2>&1 | tail -25"))
print("===== source: intro_screen & common & pubspec assets")
print(sh("cd /tmp/vs/vysetv-main 2>/dev/null || (cd /tmp && rm -rf vs && mkdir vs && cd vs && curl -sSL -m 300 -o src.tar.gz 'https://gitlab.com/ayman707-ux/vysetv/-/archive/main/vysetv-main.tar.gz' && tar xzf src.tar.gz); cd /tmp/vs/vysetv-main && sed -n '1,140p' lib/screens/shell/intro_screen.dart"))
