import zipfile, re, struct, hashlib, zlib

B='/tmp/b'
def load_apk_so():
    z=zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
    return z.read('lib/arm64-v8a/libapp.so')

so = load_apk_so()
print("so size", len(so))

# 1) single-char string encoding check
for pat in [b'\x82V', b'\x82y', b'\x82s', b'\x82e', b'\x82T']:
    idx=[m.start() for m in re.finditer(re.escape(pat), so)]
    print(f"{pat!r}: {len(idx)} occurrences; first ctx:", [so[max(0,i-12):i+14] for i in idx[:3]])

seq = b'\x82V\x82y\x82s\x82e\x82T\x82V'
print("contiguous intro letters seq:", so.count(seq), [m.start() for m in re.finditer(re.escape(seq), so)][:3])
# maybe stored with separators? look for \x82V near \x82y
for m in re.finditer(rb'\x82V', so):
    i=m.start(); seg=so[i:i+40]
    if b'y' in seg[:12] and b's' in seg[:20]:
        print("  cluster at", i, seg)

# where is VyseTV string? are letters near?
i = so.find(b'VyseTV')
print("first VyseTV at", i, so[max(0,i-20):i+30])

# 2) update public key string
key=b'040e137dd4731029da56b8963caab9dcf29ff2f40b4a96702f20c1c8fa4656515359f133bca28dcc3887df9f8258240857dd543499f999c5548ad4653bd12cfd88'
print("updatePublicKey hex count:", so.count(key), "@", [m.start() for m in re.finditer(re.escape(key), so)][:3])
print("update key len", len(key))

# 3) manifest utf16
z=zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
man=z.read('AndroidManifest.xml')
print("manifest utf16 VyseTV:", man.count('VyseTV'.encode('utf-16le')), "utf16 vysetv:", man.count('vysetv'.encode('utf-16le')), "ascii vysetv:", man.count(b'vysetv'))

# 4) dex check
for dn in ['classes.dex','classes2.dex']:
    dex=z.read(dn)
    print(dn, "size", len(dex), "magic", dex[:8])
    print("  com/vyse:", dex.count(b'com/vyse'), "com.vyse:", dex.count(b'com.vyse'), "vyse_tv:", dex.count(b'vyse_tv'), "VyseTV:", dex.count(b'VyseTV'))
    # check header checksum validity
    stored_sig = dex[12:32]; stored_sum = struct.unpack('<I', dex[8:12])[0]
    calc_sig = hashlib.sha1(dex[32:]).digest()
    calc_sum = zlib.adler32(dex[12:]) & 0xffffffff
    print("  sha1 ok:", stored_sig == calc_sig, "adler ok:", stored_sum == calc_sum)
    # patch test in memory
    d2 = dex.replace(b'com/vyse', b'com/onyz').replace(b'com.vyse', b'com.onyz')
    d2 = d2.replace(b'vyse_tv', b'onyz_tv')
    # recompute signature+checksum
    ba = bytearray(d2)
    ba[12:32] = hashlib.sha1(bytes(ba[32:])).digest()
    ba[8:12] = struct.pack('<I', zlib.adler32(bytes(ba[12:])) & 0xffffffff)
    print("  patched counts: com/vyse:", ba.count(b'com/vyse'), "com/onyz:", ba.count(b'com/onyz'))
    # validate structure via dexdump at caller (write to file)
    open(f'{B}/{dn}.patched','wb').write(bytes(ba))

# 5) resources.arsc vyse contexts
arsc=z.read('resources.arsc')
for m in re.finditer(rb'vyse', arsc):
    i=m.start(); print("  arsc ctx:", arsc[max(0,i-30):i+40])
for m in re.finditer('vyse'.encode('utf-16le'), arsc):
    i=m.start(); print("  arsc u16 ctx:", arsc[max(0,i-30):i+50])
