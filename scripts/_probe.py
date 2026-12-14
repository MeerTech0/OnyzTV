import zipfile, re, os, struct

B='/tmp/b'
so = open(f'{B}/libapp.so','rb').read()
print("== intro letter cluster search")
for target in [bytes([0x82])+b'V'+bytes([0x82])+b'y'+bytes([0x82])+b's'+bytes([0x82])+b'e'+bytes([0x82])+b'T'+bytes([0x82])+b'V', bytes([0x82])+b'y'+bytes([0x82])+b's'+bytes([0x82])+b'e']:
    print(repr(target), so.count(target), [m.start() for m in re.finditer(re.escape(target), so)][:5])
print("== asset strings")
for s in [b'assets/brand/vyse_helm.svg', b'assets/brand/vyse_mark.svg']:
    print(s, so.count(s))
print("== update URLs")
for s in [b'https://updates.vysetv.cc/latest.json', b'https://62-83-94-66.sslip.io/updates/latest.json', b'https://62-83-94-66.sslip.io/plugins/index.json', b'https://62-83-94-66.sslip.io/api/vyse/hello', b'https://vysetv.cc/assets/icon-512.png', b'https://vysetv.cc']:
    idxs = [m.start() for m in re.finditer(re.escape(s), so)]
    print(f"  {s!r}: {len(idxs)} @ {idxs[:3]}")
    for i in idxs[:2]:
        print("     hex pre:", so[max(0,i-4):i].hex(), "post:", so[i+len(s):i+len(s)+4].hex())
print("== vysetv scheme")
print("  vysetv:// count:", so.count(b'vysetv://'), " vysetv-phone:", so.count(b'vysetv-phone'), " vyse-book://:", so.count(b'vyse-book://'))
man = open(f'{B}/apk/AndroidManifest.xml','rb').read()
print("  label utf16:", man.count('VyseTV'.encode('utf-16le')), "scheme utf16:", man.count('vysetv'.encode('utf-16le')), "scheme ascii:", man.count(b'vysetv'))
az = zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
print("  brand entries:", [(n, az.getinfo(n).compress_type, az.getinfo(n).file_size) for n in az.namelist() if 'brand/' in n])
def dims(d): return struct.unpack('>II', d[16:24])
for n in ['res/9w.png','res/yn.png','res/FS.png','res/RJ.png','res/o-.png','res/9n.png']:
    print("  ", n, dims(az.read(n)), az.getinfo(n).compress_type)
wz = zipfile.ZipFile(f'{B}/VyseTV-Windows.zip')
exe = wz.read('VyseTV/vyse_tv.exe')
for pat in ['VyseTV','vyse_tv','vyse_tv.exe','com.vyse','Software\\VyseTV']:
    print("  exe u16", repr(pat), exe.count(pat.encode('utf-16le')), "ascii", exe.count(pat.encode()))
wso = wz.read('VyseTV/data/app.so')
print("  win so intro cluster:", wso.count(bytes([0x82])+b'V'+bytes([0x82])+b'y'+bytes([0x82])+b's'+bytes([0x82])+b'e'+bytes([0x82])+b'T'+bytes([0x82])+b'V'))
print("  win so VyseTV:", wso.count(b'VyseTV'), "vyse_tv:", wso.count(b'vyse_tv'))
wam = wz.read('VyseTV/data/flutter_assets/AssetManifest.bin')
print("  win AssetManifest brand strings:", re.findall(rb'assets/brand/[a-z_.]+', wam))
print("  win zip brand paths:", [n for n in wz.namelist() if 'brand/' in n])
