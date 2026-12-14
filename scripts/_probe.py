import re, os, zipfile, subprocess

B='/tmp/b'
def ctx(data, needle):
    out = []
    i = 0
    while True:
        i = data.find(needle, i)
        if i < 0: break
        a = max(0, i-45); b = min(len(data), i+len(needle)+45)
        seg = data[a:b]
        # clean printable
        s = ''.join(chr(c) if 32 <= c < 127 else '.' for c in seg)
        out.append((i, s))
        i += 1
    return out

az = zipfile.ZipFile(f'{B}/VyseTV-x86_64.AppImage')
# use extracted squashfs if present else extract
if not os.path.exists(f'{B}/linx/squashfs-root/lib/libapp.so'):
    subprocess.run(f"cd {B} && rm -rf linx && mkdir linx && cd linx && unzip -q ../VyseTV-x86_64.AppImage 'lib/libapp.so' 2>/dev/null || (chmod +x ../VyseTV-x86_64.AppImage && ../VyseTV-x86_64.AppImage --appimage-extract >/dev/null 2>&1 && cp squashfs-root/lib/libapp.so ../lin_so)", shell=True)
so = open(f'{B}/lin_so','rb').read() if os.path.exists(f'{B}/lin_so') else az.read('lib/libapp.so')
print("so len", len(so))

print("===== contexts: 'vysetv' (lowercase, excluding package:vyse_tv noise)")
seen=set()
for i, s in ctx(so, b'vysetv'):
    key = s[30:60]
    if key in seen: continue
    seen.add(key)
    if 'package:vyse_tv' in s or 'vysetv-phone' in s: continue
    print(f"  @{i}: {s}")
print("total vysetv contexts:", len(ctx(so, b'vysetv')))

print("===== contexts: 'vyse_tv' (excluding package:vyse_tv/)")
seen=set()
for i, s in ctx(so, b'vyse_tv'):
    if 'package:vyse_tv/' in s: continue
    key = s[30:60]
    if key in seen: continue
    seen.add(key)
    print(f"  @{i}: {s}")
print("===== contexts: 'VyseTV' sample unique (first 60)")
seen=set(); n=0
for i, s in ctx(so, b'VyseTV'):
    key = s[30:60]
    if key in seen: continue
    seen.add(key); n+=1
    if n<=60: print(f"  @{i}: {s}")
print("total unique VyseTV ctx:", n)
print("===== contexts: lowercase 'vyse' NOT vyse_tv/vysetv")
seen=set(); n=0
for m in re.finditer(rb'vyse(?!_tv|tv)', so):
    i=m.start()
    a=max(0,i-40); b=min(len(so), i+60)
    s=''.join(chr(c) if 32<=c<127 else '.' for c in so[a:b])
    key=s[20:70]
    if key in seen: continue
    seen.add(key); n+=1
    if n<=90: print(f"  @{i}: {s}")
print("total unique lower vyse ctx:", n)
