import os, re, sys, zipfile, subprocess, json, plistlib, tarfile, io, struct

B = '/tmp/b'
BASE = 'https://gitlab.com/ayman707-ux/vysetvdownloads/-/releases/v1.1.4/downloads'

def dl(name, out):
    p = f'{B}/{out}'
    if not os.path.exists(p) or os.path.getsize(p) < 1000000:
        subprocess.run(['curl', '-sSL', '-m', '500', '-A', 'Mozilla/5.0', '-o', p, f'{BASE}/{name}'], check=False)
    print(f"  {name}: {os.path.getsize(p)} bytes, magic {open(p,'rb').read(8)!r}")
    return p

print("== appimage root (x86_64)")
p = dl('VyseTV-x86_64.AppImage', 'l.AppImage')
rt = f'{B}/runtime'
print("  runtime exists", os.path.exists(rt) and os.path.getsize(rt))
roff = os.path.getsize(rt)
lst = subprocess.run(['unsquashfs', '-o', str(roff), '-ll', p], capture_output=True, text=True).stdout
print("root entries:")
for l in lst.splitlines():
    m = re.search(r' squashfs-root/([^/]+)$', l)
    if m: print("  ", l[:200])
    m2 = re.search(r' squashfs-root/(lib/[^/]+)$', l)
    if m2: print("  LIB", l[:200])
    m3 = re.search(r' squashfs-root/(usr/share/[^/]+/[^/]+/[^/]+/[^/]+)$', l)
    if m3: print("  SHARE", l[:200])
print("total entries:", len(lst.splitlines()))
# extract small text files only
subprocess.run(['unsquashfs', '-o', str(roff), '-d', f'{B}/sx', p, 'vysetv.sh', 'com.vyse.vyse_tv.desktop', 'vysetv.png'] if False else ['unsquashfs', '-o', str(roff), '-d', f'{B}/sx', p], capture_output=True)
for nm in sorted(os.listdir(f'{B}/sx')) if os.path.isdir(f'{B}/sx') else []:
    print("  sx/", nm)
for nm in ['vysetv.sh', 'com.vyse.vyse_tv.desktop', 'AppRun']:
    fp = f'{B}/sx/{os.path.basename(nm)}'
    if os.path.exists(fp):
        print(f"--- {nm} ---")
        print(open(fp, 'rb').read()[:2500].decode('utf-8', 'replace'))

print("== ipk webOS26")
p = dl('VyseTV-LG-webOS26.ipk', 'w.ipk')
members = subprocess.run(['ar', 't', p], capture_output=True, text=True)
print("ar t:", members.stdout, members.stderr[:200])
os.makedirs(f'{B}/ipk', exist_ok=True)
subprocess.run(['ar', 'x', os.path.abspath(p)], cwd=f'{B}/ipk', capture_output=True)
print("files:", os.listdir(f'{B}/ipk'))
for fn in ['control.tar.gz', 'data.tar.gz']:
    fp = f'{B}/ipk/{fn}'
    if os.path.exists(fp):
        out = subprocess.run(['tar', 'tzf', fp], capture_output=True, text=True).stdout
        lines = out.splitlines()
        print(f"--- {fn}: {len(lines)} entries")
        for l in lines:
            if '/flutter_assets/' in l:
                if '/brand/' in l or l.endswith('AssetManifest.bin'):
                    print("   FA", l)
            else:
                print("  ", l)
        if fn == 'control.tar.gz':
            print(subprocess.run(['tar', 'xzf', fp, '-O'], capture_output=True, text=True).stdout[:1500])
for appf in ['appinfo.json']:
    for root, dirs, files in os.walk(f'{B}/ipk'):
        for f in files:
            if f in ('appinfo.json', 'packageinfo.json'):
                print(" ", os.path.join(root, f))
print("read via tar:")
for path in [n for n in subprocess.run(['tar', 'tzf', f'{B}/ipk/data.tar.gz'], capture_output=True, text=True).stdout.splitlines() if n.endswith(('appinfo.json', 'packageinfo.json'))]:
    print("---", path); print(subprocess.run(['tar', 'xzf', f'{B}/ipk/data.tar.gz', '-O', path], capture_output=True, text=True).stdout[:800])
for n in subprocess.run(['tar', 'tzf', f'{B}/ipk/data.tar.gz'], capture_output=True, text=True).stdout.splitlines():
    if re.search(r'(vysetv|vyse[_-]|libapp|\.so$|icon)', n) and '/flutter_assets/' not in n:
        print("  interesting:", n)

print("== ios ipa strings")
p = dl('VyseTV-unsigned.ipa', 'i.ipa')
z = zipfile.ZipFile(p)
print("ipa entries:", len(z.namelist()))
for name in ['Payload/Runner.app/Frameworks/App.framework/App', 'Payload/Runner.app/Runner']:
    if name in z.namelist():
        d = z.read(name)
        print(f"--- {name} {len(d)}")
        # load commands
        if d[:4] in (b'\xcf\xfa\xed\xfe', b'\xfe\xed\xfa\xcf'):
            ncmds = struct.unpack('<I', d[16:20])[0]
            off = 32
            libs = []
            for _ in range(ncmds):
                cmd, cmdsize = struct.unpack('<II', d[off:off+8])
                if cmd in (0xc, 0x80000018, 0x8000001c, 0x8000001f, 0x20, 0x19, 0x1d, 0x1e, 0x1b):
                    # LC_LOAD_DYLIB 0xc, LC_LOAD_WEAK_DYLIB 0x80000018, LC_REEXPORT 0x8000001f
                    if cmd in (0xc, 0x80000018, 0x8000001f, 0x8000001c):
                        noff = struct.unpack('<I', d[off+8:off+12])[0]
                        s = d[off+noff:off+cmdsize].split(b'\x00')[0]
                        libs.append(s.decode('utf-8','replace'))
                off += cmdsize
            print("  dylibs:", libs)
        # vyse contexts (unique printable strings)
        found = set()
        for m in re.finditer(rb'(?i)vyse', d):
            i = m.start()
            s = d[max(0, i-60):i+80]
            # extract surrounding printable
            chunk = re.sub(rb'[^\x20-\x7e]', b'.', s).decode()
            key = chunk
            l = chunk.rfind('.')
            hit = False
            for part in re.findall(r'[A-Za-z0-9_./:@?=&%-]{4,}', chunk):
                if 'vyse' in part.lower():
                    found.add(part)
        for s in sorted(found)[:80]:
            print("   ", s[:160])

print("== android arsc package name field")
p = dl('VyseTV-Android-arm64.apk', 'a.apk')
z = zipfile.ZipFile(p)
arsc = z.read('resources.arsc')
needle = 'com.vyse.vyse_tv'.encode('utf-16le')
for m in re.finditer(re.escape(needle), arsc):
    i = m.start()
    print("  at", i, "before:", arsc[i-16:i].hex(), "after:", arsc[i+len(needle):i+len(needle)+32].hex())
print("  count u16:", arsc.count(needle), "u8:", arsc.count(b'com.vyse.vyse_tv'))
