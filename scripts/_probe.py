import subprocess, re, os, zipfile, plistlib, struct

def sh(c, timeout=600):
    r = subprocess.run(c, shell=True, capture_output=True, timeout=timeout)
    return (r.stdout + (r.stderr if r.returncode else b'')).decode('utf-8','replace')

def png_dims(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n': return None
    return "%dx%d" % struct.unpack('>II', data[16:24])

print("===== AppImage vysetv.sh + desktop")
print(sh("cd /tmp/b && cat squashfs-root/vysetv.sh; echo; echo ---; cat squashfs-root/com.vyse.vyse_tv.desktop; echo ---; ls -la squashfs-root/lib | grep -iE 'llama|usenet|torr'; find squashfs-root -maxdepth 3 -name '*.so*' | head -5"))
print("===== APK resources.arsc label bytes (find VyseTV utf16)")
az = zipfile.ZipFile('/tmp/b/VyseTV-Android-arm64.apk')
arsc = az.read('resources.arsc')
for pat in [b'VyseTV', b'V\x00y\x00s\x00e\x00T\x00V\x00']:
    print("  count", pat[:12], arsc.count(pat))
# locate strings in arsc: UTF16
idx = [m.start() for m in re.finditer(b'V\x00y\x00s\x00e\x00T\x00V\x00', arsc)]
print("  offsets:", idx[:10])
man = az.read('AndroidManifest.xml')
for pat in [b'VyseTV', b'V\x00y\x00s\x00e\x00T\x00V\x00', b'K\x00y\x00s\x00e\x00']:
    print("  manifest count", pat[:12], man.count(pat))
# what label is in manifest? it points to resource id; find all utf16 strings with Vyse in manifest
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){3,}', man):
    s = m.group().decode('utf-16le','ignore')
    if 'yse' in s or 'onyz' in s.lower(): print("   man u16:", repr(s[:100]), m.start())
print("===== IPA Runner VyseTV occurrences (safe replacements?)")
z = zipfile.ZipFile('/tmp/b/VyseTV-unsigned.ipa')
runner = z.read('Payload/Runner.app/Runner')
for m in re.finditer(b'VyseTV', runner):
    a = max(0, m.start()-40); b = min(len(runner), m.end()+40)
    ctx = runner[a:b]
    # check UTF8 string boundaries: preceding bytes
    print("   @", m.start(), repr(ctx.decode('utf-8','replace'))[:130])
print("===== IPA swift/flutter assets"
print(sh("cd /tmp/b && unzip -l VyseTV-unsigned.ipa | grep -E 'Runner.app/[^/]+$|Runner.app/Frameworks/[^/]+/$|Launch' | head -30"))
print("===== IPA Info.plist full plist keys of interest")
info = plistlib.loads(z.read('Payload/Runner.app/Info.plist'))
print({k: info[k] for k in ['CFBundleDisplayName','CFBundleName','CFBundleIdentifier','CFBundleExecutable','CFBundleShortVersionString','CFBundleVersion','MinimumOSVersion','UILaunchStoryboardName'] if k in info})
print("===== IPA Assets.car: look for AppIcon names")
car = z.read('Payload/Runner.app/Assets.car')
for pat in [b'AppIcon', b'App Icon', b'LaunchImage', b'Brand Assets', b'Top Shelf']:
    print("  car", pat, car.count(pat))
print("===== APK icon color check by downloading? skip")
print("===== Windows zip: vyse_tv.exe brand strings + resources:")
wz = zipfile.ZipFile('/tmp/b/VyseTV-Windows.zip')
exe = wz.read('VyseTV/vyse_tv.exe')
for m in re.finditer(rb'[\x20-\x7e]{4,}', exe):
    s = m.group().decode('utf-8','ignore')
    if re.search(r'vyse|onyz|Vyse|Onyz', s): print("   exe ascii:", s[:140])
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){4,}', exe):
    s = m.group().decode('utf-16le','ignore')
    if re.search(r'vyse|onyz', s, re.I): print("   exe u16:", s[:140])
print("===== Windows zip: platform/windows runner data layout (data/flutter_assets/assets/brand)")
print([n for n in wz.namelist() if 'brand' in n or 'assets/' in n and n.count('/')<=4][:20])
print("===== Windows zip: root files sample + data/*.dat")
print([n for n in wz.namelist() if n.startswith('VyseTV/data/') and n.count('/')==2][:20])
print("===== IPK: signature/control files in ipk?")
print(sh("cd /tmp/b && ar t VyseTV-LG-webOS26.ipk && rm -rf ipk2 && mkdir ipk2 && cd ipk2 && ar x ../VyseTV-LG-webOS26.ipk && for d in *.tar.gz; do echo \"== $d\"; tar tzf $d | grep -iE 'sig|info|meta|icon' | head; done; tar tzf data.tar.gz | head -12"))
print("===== TPK: Runner.dll strings vyse")
t = zipfile.ZipFile('/tmp/b/VyseTV-Samsung-Tizen6.5.tpk')
print(sh("cd /tmp/b && rm -rf tpkx && mkdir tpkx && cd tpkx && unzip -q ../VyseTV-Samsung-Tizen6.5.tpk && strings -n 4 bin/Runner.dll | grep -iE 'vyse|onyz|tizen-manifest|res/' | head -20; echo '--- files:'; ls -la; ls bin lib | head -40; echo '--- res:'; ls res | head -30"))
