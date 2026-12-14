import subprocess, re, os, zipfile, tarfile

def sh(c, timeout=600):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.stdout + (r.stderr if r.returncode else '')

print("===== Download source archive")
print(sh("cd /tmp && rm -rf vs && mkdir vs && cd vs && curl -sSL -m 300 -o src.tar.gz 'https://gitlab.com/ayman707-ux/vysetv/-/archive/main/vysetv-main.tar.gz' && tar xzf src.tar.gz && ls && du -sh *"))
root = sh("ls -d /tmp/vs/vysetv-main*").strip().splitlines()[0]
print("root:", root)
print("===== brand asset refs in lib/")
print(sh(f"cd {root} && grep -rn 'vyse_helm\\|vyse_mark\\|vysetv_mark\\|assets/brand' lib pubspec.yaml | head -40"))
print("===== assets/brand files")
print(sh(f"cd {root} && ls -la assets/brand 2>/dev/null; for f in assets/brand/*; do echo \"--- $f\"; head -c 400 \"$f\"; echo; done"))
print("===== server config / URLs in lib")
print(sh(f"cd {root} && ls lib/data | head -40; grep -rn 'vysetv\\.cc\\|updates\\.\\|accounts\\.\\|onyztv\\.vercel\\|latest\\.json\\|sslip' lib scripts .github 2>/dev/null | head -40"))
print("===== branding dir / icons in source")
print(sh(f"cd {root} && ls -la; ls -la branding 2>/dev/null; find . -maxdepth 3 -iname '*icon*' -not -path './.dart_tool/*' | head -30"))
print("===== vyse_tv exe strings (windows zip)")
wz = zipfile.ZipFile('/tmp/b/VyseTV-Windows.zip')
data = wz.read('VyseTV/vyse_tv.exe')
print("  ascii VyseTV:", data.count(b'VyseTV'), "utf16:", data.count('VyseTV'.encode('utf-16le')))
print("  ascii vyse_tv:", data.count(b'vyse_tv'), "utf16:", data.count('vyse_tv'.encode('utf-16le')))
for m in re.finditer(rb'[\x20-\x7e]{4,}', data):
    s = m.group().decode('utf-8','ignore')
    if 'vyse' in s.lower() or 'Vyse' in s: print("   s:", s[:140])
for m in re.finditer(rb'(?:[\x20-\x7e]\x00){4,}', data):
    s = m.group().decode('utf-16le','ignore')
    if 'vyse' in s.lower(): print("   u16:", s[:140])
print("===== app.so (windows data/app.so) brand + urls")
so = wz.read('VyseTV/data/app.so')
print("  size", len(so), "VyseTV", so.count(b'VyseTV'), "vyse_tv", so.count(b'vyse_tv'))
print("  brand refs:", sorted(set(m.group().decode() for m in re.finditer(rb'[A-Za-z0-9_/.-]*assets/brand/[A-Za-z0-9_.-]+', so))))
print("===== flask/list of interesting brand-ish strings from app.so")
ss = set(m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{5,}', so))
for pat in [r'^V[yv]se', r'vyse.*\.(cc|io|to|com|app|tv)$', r'^https://[^ ]*(vyse|onyz)[^ ]*$', r'vysetv://', r'^VyseTV$']:
    print(" pattern", pat)
    for s in sorted(x for x in ss if re.search(pat, x))[:25]: print("    ", s[:140])
print("===== icon files inside IPA Payload & macos dmg plan")
print(sh("cd /tmp/b && unzip -l VyseTV-unsigned.ipa | grep -E 'AppIcon|\\.icns|LaunchImage|Assets.car' | head -20"))
print("===== Check brand png inside vyse android apk vs mark")
az = zipfile.ZipFile('/tmp/b/VyseTV-Android-arm64.apk')
for n in az.namelist():
    if 'brand/' in n:
        d = az.read(n); print("  ", n, len(d), d[:4])
print("===== webos binary strings vyse")
print(sh("cd /tmp/b && grep -ao 'com\\.vyse[A-Za-z0-9_.]*\\|vyse_tv\\|VyseTV\\|vysetv\\.cc\\|[a-z0-9./-]*vyse[a-z0-9./-]*' /tmp/b/ipk/d/usr/palm/applications/com.vyse.vysetv/vysetv | sort -u | head -30"))
print(sh("cd /tmp/b && strings -n 5 /tmp/b/ipk/d/usr/palm/applications/com.vyse.vysetv/lib/libvyse_webos_plugin.so 2>/dev/null | grep -iE 'vyse|vysetv|appinfo|com\\.vyse' | sort -u | head -20"))
