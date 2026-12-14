
import re, os, zipfile, subprocess, sys

B = '/tmp/b'
print("=== exact string counts in apk libapp.so")
so = open(f'{B}/apk/lib/arm64-v8a/libapp.so', 'rb').read()
checks = {
 b'VyseTV': b'OnyzTV', b'vyse_tv': b'onyz_tv', b'vysetv://': b'onyztv://', b'vyse-book://': b'onyz-book://',
 b'https://updates.vysetv.cc/latest.json': b'https://updates.onyztv.tv/latest.json',
 b'https://vysetv.cc/assets/icon-512.png': b'https://onyztv.tv/assets/icon-512.png',
 b'https://vysetv.cc': b'https://onyztv.tv',
 b'libvyse_usenet.so': b'libonyz_usenet.so',
}
for a, b in checks.items():
    print(f"  {a[:52]!r}: count={so.count(a)} len {len(a)} -> {len(b)} equal={len(a)==len(b)}")
print("  raw 'vysetv' total:", so.count(b'vysetv'),
      " with _llama/_whisper/_vad prefix:", len(re.findall(rb'vysetv_(?:llama|whisper|vad)', so)),
      " libvysetv_llama:", so.count(b'libvysetv_llama'), " vysetv_llama_:", so.count(b'vysetv_llama_'))
print("  update key hex present:", so.count(b'040e137dd4731029da56b8963caab9dcf29ff2f40b4a96702f20c1c8fa4656515359f133bca28dcc3887df9f8258240857dd543499f999c5548ad4653bd12cfd88'))
print("  'updateListAddresses'-ish urls:", sorted(set(m.group().decode() for m in re.finditer(rb'https://[A-Za-z0-9./_-]*(?:vyse|sslip)[A-Za-z0-9./_-]*', so))))
am = open(f'{B}/apk/assets/flutter_assets/AssetManifest.bin', 'rb').read()
for a, b in [(b'assets/brand/vyse_helm.svg', b'assets/brand/onyz_helm.svg'),
             (b'assets/brand/vyse_mark.svg', b'assets/brand/onyz_mark.svg'),
             (b'assets/brand/vysetv_mark.png', b'assets/brand/onyztv_mark.png')]:
    print(f"  AssetManifest {a!r}: {am.count(a)} equal={len(a)==len(b)}")
man = open(f'{B}/apk/AndroidManifest.xml', 'rb').read()
for a in [b'VyseTV', 'VyseTV'.encode('utf-16le'), b'vysetv', 'vysetv'.encode('utf-16le'), b'com.vyse.vyse_tv', 'com.vyse.vyse_tv'.encode('utf-16le')]:
    print("  manifest", a[:24], man.count(a))
arsc = open(f'{B}/apk/resources.arsc', 'rb').read()
for a in [b'VyseTV', 'VyseTV'.encode('utf-16le'), b'vyse', 'vyse'.encode('utf-16le')]:
    print("  arsc", a[:24], arsc.count(a))
