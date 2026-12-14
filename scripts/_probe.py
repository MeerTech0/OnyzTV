import zipfile, re, os

B='/tmp/b'
so = open(f'{B}/libapp.so','rb').read()
print("== intro letter cluster search")
for target in [b'\x82V\x82y\x82s\x82e\x82T\x82V', b'\x82y\x82s\x82e', b'\x82V\x82y\x82s\x82e\x82T']:
    print(repr(target), so.count(target), [m.start() for m in re.finditer(re.escape(target), so)][:5])
print("== single char strings around: print context for each occurrence of 82V82y")
for m in re.finditer(rb'\x82V\x82y', so):
    i=m.start(); print(i, so[max(0,i-24):i+44])
print("== asset strings")
for s in [b'assets/brand/vyse_helm.svg', b'assets/brand/vyse_mark.svg']:
    print(s, so.count(s))
print("== update URLs")
for s in [b'https://updates.vysetv.cc/latest.json', b'https://62-83-94-66.sslip.io/updates/latest.json', b'https://62-83-94-66.sslip.io/plugins/index.json', b'https://62-83-94-66.sslip.io/api/vyse/hello', b'https://vysetv.cc/assets/icon-512.png', b'https://vysetv.cc']:
    idxs = [m.start() for m in re.finditer(re.escape(s), so)]
    print(f"  {s!r}: {len(idxs)} @ {idxs[:3]}")
    for i in idxs[:2]:
        print("     hex pre:", so[max(0,i-4):i].hex(), "post:", so[i+len(s):i+len(s)+4].hex())
print("== vysetv scheme occurrences")
print("  vysetv:// count:", so.count(b'vysetv://'), " vysetv-phone:", so.count(b'vysetv-phone'), " vyse-book://:", so.count(b'vyse-book://'))
print("== AndroidManifest utf16 VyseTV & vysetv")
man = open(f'{B}/apk/AndroidManifest.xml','rb').read()
print("  label utf16:", man.count('VyseTV'.encode('utf-16le')), "scheme utf16:", man.count('vysetv'.encode('utf-16le')), "scheme ascii:", man.count(b'vysetv'))
print("== AssetManifest + brand entries")
az = zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
print("  brand entries:", [n for n in az.namelist() if 'brand/' in n])
for info in az.infolist():
    if info.filename.startswith('assets/flutter_assets/assets/brand/'):
        print("   ", info.filename, info.compress_type, info.file_size)
print("== res icon entries dims check")
import struct
def dims(d): return struct.unpack('>II', d[16:24])
for n in ['res/9w.png','res/yn.png','res/FS.png','res/RJ.png','res/o-.png','res/9n.png']:
    print("  ", n, dims(az.read(n)), az.getinfo(n).compress_type)
