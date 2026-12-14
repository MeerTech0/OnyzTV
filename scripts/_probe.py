import os, re, sys, zipfile, subprocess, json, plistlib, tarfile, io

B = '/tmp/b'
BT = subprocess.run('ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1', shell=True, capture_output=True, text=True).stdout.strip()
APK = f'{B}/a.apk'

print("== badging")
print(subprocess.run([f'{BT}/aapt2', 'dump', 'badging', APK], capture_output=True, text=True).stdout[:4000])

print("== manifest xmltree")
out = subprocess.run([f'{BT}/aapt2', 'dump', 'xmltree', APK, '--file', 'AndroidManifest.xml'], capture_output=True, text=True).stdout
print(out[:12000])

print("== dex contexts")
z = zipfile.ZipFile(APK)
for dn in [n for n in z.namelist() if n.startswith('classes') and n.endswith('.dex')]:
    d = z.read(dn)
    for pat in [b'com.vyse.vyse_tv', b'com/vyse/vyse_tv', b'vyse_tv', b'com.vyse', b'com/vyse']:
        idx = [m.start() for m in re.finditer(re.escape(pat), d)]
        print(f"{dn} {pat!r}: {len(idx)}")
        for i in idx[:8]:
            print("   ", d[max(0,i-40):i+60].replace(b'\x00', b'.'))

print("== arsc vyse strings")
out = subprocess.run([f'{BT}/aapt2', 'dump', 'resources', APK], capture_output=True, text=True).stdout
for line in out.splitlines():
    if any(k in line.lower() for k in ('vyse', 'com.vyse')):
        print("  ", line[:200])
