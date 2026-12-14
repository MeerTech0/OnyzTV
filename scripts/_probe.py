import subprocess, re, os, zipfile, tarfile, plistlib, struct

def sh(c, timeout=600):
    r = subprocess.run(c, shell=True, capture_output=True, timeout=timeout)
    return (r.stdout + (r.stderr if r.returncode else b'')).decode('utf-8','replace')

root = sh("ls -d /tmp/vs/vysetv-main* 2>/dev/null").strip().splitlines()
if not root:
    print(sh("cd /tmp && rm -rf vs && mkdir vs && cd vs && curl -sSL -m 300 -o src.tar.gz 'https://gitlab.com/ayman707-ux/vysetv/-/archive/main/vysetv-main.tar.gz' && tar xzf src.tar.gz"))
    root = sh("ls -d /tmp/vs/vysetv-main*").strip().splitlines()
root = root[0]
print("root:", root)
print("===== server_config in VyseTV source")
for p in ['lib/data/server_config.dart','lib/data/server_config.example.dart']:
    f = os.path.join(root,p)
    if os.path.exists(f):
        print("---", p); print(open(f, encoding='utf-8', errors='replace').read()[:3000])
print("===== assets/brand listing")
print(sh(f"cd {root} && ls -la assets/brand 2>/dev/null; for f in assets/brand/*.svg; do echo \"--- $f\"; head -c 500 \"$f\" | tr -d '\\000'; echo; done"))
print("===== packages dir")
print(sh(f"cd {root} && ls packages 2>/dev/null; ls branding 2>/dev/null; ls .github/workflows"))
print("===== URLs in lib referencing vyse")
print(sh(f"cd {root} && grep -rn 'vysetv\\.cc\\|updates\\.\\|sslip\\|onyztv\\.vercel' lib/release_key.dart lib/data/server_config.dart lib 2>/dev/null | grep -v 'server_config.dart' | head -30"))
print("===== IPA Runner binary VyseTV strings")
z = zipfile.ZipFile('/tmp/b/VyseTV-unsigned.ipa')
data = z.read('Payload/Runner.app/Runner')
print("size", len(data), "VyseTV:", data.count(b'VyseTV'), 'u16:', data.count('VyseTV'.encode('utf-16le')), "vyse_tv:", data.count(b'vyse_tv'), "vysetv:", data.count(b'vysetv'))
for m in re.finditer(rb'[\x20-\x7e]{4,}', data):
    s = m.group().decode('utf-8','ignore')
    if 'vyse' in s.lower(): print("   s:", s[:140])
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){4,}', data):
    s = m.group().decode('utf-16le','ignore')
    if 'vyse' in s.lower(): print("   u16:", s[:140])
print("===== IPA App.framework/App strings counts")
app = z.read('Payload/Runner.app/Frameworks/App.framework/App')
print("size", len(app), "VyseTV:", app.count(b'VyseTV'), 'u16:', app.count('VyseTV'.encode('utf-16le')), "vyse_tv:", app.count(b'vyse_tv'), "vysetv:", app.count(b'vysetv'), "VyseTV/1.0:", app.count(b'VyseTV/1.0'))
print("===== IPA other VyseTV-bearing entries")
for i in z.infolist():
    if i.file_size < 3_000_000 and 'Frameworks/' not in i.filename and i.filename.endswith(('.plist','.json','.txt','.xml')):
        d = z.read(i.filename)
        if b'Vyse' in d: print("   ", i.filename, d.count(b'Vyse'))
print(sh("cd /tmp/b && unzip -l VyseTV-unsigned.ipa | grep -iE 'LaunchScreen|\\.storyboardc|\\.nib' | head"))
print("===== webOS IPK binary details")
print(sh("cd /tmp/b && rm -rf ipkx && mkdir ipkx && cd ipkx && ar x ../VyseTV-LG-webOS26.ipk && tar xzf data.tar.gz && file usr/palm/applications/com.vyse.vysetv/vysetv 2>/dev/null || head -c 200 usr/palm/applications/com.vyse.vysetv/vysetv | strings; echo; cat usr/palm/applications/com.vyse.vysetv/flutter-conf.json; echo; strings -n 4 usr/palm/applications/com.vyse.vysetv/vysetv | grep -iE 'vyse|appinfo|\\.so|lib/' | sort -u | head -30; echo '--- libs:'; ls -la usr/palm/applications/com.vyse.vysetv/lib | head -30; echo '--- appdata:'; ls -la usr/palm/applications/com.vyse.vysetv/appdata"))
print("===== APK: which strings contain package id in dex?")
az = zipfile.ZipFile('/tmp/b/VyseTV-Android-arm64.apk')
print("  classes.dex entries:", [n for n in az.namelist() if n.endswith('.dex')])
dex = az.read('classes.dex')
print("  dex has com/vyse/vyse_tv:", dex.count(b'com/vyse/vyse_tv'), "vyse_tv:", dex.count(b'vyse_tv'))
print("===== APK flutter assets dirs in manifest/arsc names? label value")
print("  badging done earlier. res/xml refs:", sh("cd /tmp/b && unzip -l VyseTV-Android-arm64.apk | grep -E '\\.xml' | head -5"))
