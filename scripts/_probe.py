import subprocess, re, os, zipfile, tarfile, tempfile

def sh(c, timeout=900):
    try:
        r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.stdout + (r.stderr if r.returncode else '')
    except Exception as e:
        return f"ERR {e}"

def strings_of(path, minlen=5):
    try:
        data = open(path,'rb').read()
    except Exception as e:
        return []
    return [m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, data)]

def survey(label, path, patterns):
    print(f"----- {label}: {path}")
    if not os.path.exists(path):
        print("  MISSING"); return
    ss = strings_of(path)
    print("  total strings:", len(ss), "size", os.path.getsize(path))
    for pat in patterns:
        hits = sorted(set(s for s in ss if pat.lower() in s.lower()))
        print(f"  [{pat}] unique={len(hits)}")
        for h in hits[:60]:
            print("    ", h[:160])
    # raw byte counts
    data = open(path,'rb').read()
    for pat in patterns:
        for enc in (pat.encode(), pat.encode('utf-16le')):
            c = data.count(enc)
            if c: print(f"   rawcount {pat!r} {'u16' if len(enc)>len(pat) else 'u8'} = {c}")

print("===== ANDROID")
work = '/tmp/w'
sh(f"rm -rf {work} && mkdir -p {work}/apk && cd {work} && unzip -q /tmp/b/VyseTV-Android-arm64.apk 'lib/*' 'assets/flutter_assets/assets/brand/*' 'AndroidManifest.xml' 'resources.arsc' -d apk")
survey("APK libapp.so", f"{work}/apk/lib/arm64-v8a/libapp.so", ["VyseTV","vyse_tv","com.vyse","vysetv","vyse","VYSE","updates.","accounts.","vsystv"])
survey("Manifest", f"{work}/apk/AndroidManifest.xml", ["VyseTV","vyse","onyz"])
survey("arsc", f"{work}/apk/resources.arsc", ["VyseTV","vyse"])
print("  brand files:", os.listdir(f"{work}/apk/assets/flutter_assets/assets/brand") if os.path.exists(f"{work}/apk/assets/flutter_assets/assets/brand") else None)
print("  apk libs:", sorted(os.listdir(f"{work}/apk/lib/arm64-v8a"))[:80])

print("===== APPIMAGE")
sh("cd /tmp/b && rm -rf squashfs-root && chmod +x app.AppImage && ./app.AppImage --appimage-extract >/dev/null 2>&1")
ai = '/tmp/b/squashfs-root'
print(sh(f"ls -la {ai} && find {ai} -maxdepth 4 -name '*.so' | grep -iE 'app|flutter' | head && find {ai}/usr/share/icons -type f | head -20"))
print(sh(f"cat {ai}/vyse_tv 2>/dev/null | head -c 0; for f in {ai}/vyse_tv {ai}/lib/libapp.so {ai}/data/flutter_assets/assets/brand/vysetv_mark.png; do ls -la $f 2>/dev/null; done"))
survey("AppImage libapp.so", f"{ai}/lib/libapp.so", ["VyseTV","vyse_tv","com.vyse","vysetv","VYSE","updates."])
survey("AppImage vyse_tv", f"{ai}/vyse_tv", ["VyseTV","vyse_tv","com.vyse","vyse"])
print("  desktop:", sh(f"cat {ai}/*.desktop").strip())
print("  vysetv.sh head:", sh(f"head -20 {ai}/vysetv.sh").strip())
print("  brand:", os.listdir(f"{ai}/data/flutter_assets/assets/brand") if os.path.exists(f"{ai}/data/flutter_assets/assets/brand") else None)

print("===== IPA")
sh("cd /tmp/b && rm -rf ipa && mkdir ipa && cd ipa && unzip -q ../VyseTV-unsigned.ipa 'Payload/*.app/Info.plist' 'Payload/*.app/AppIcon*' 'Payload/*.app/Frameworks/App.framework/*' 2>/dev/null; ls -la Payload/Runner.app/ 2>/dev/null; find Payload -name 'App' -o -name '*.png' | head -20")
survey("IPA App framework", "/tmp/b/ipa/Payload/Runner.app/Frameworks/App.framework/App", ["VyseTV","vyse_tv","com.vyse","vysetv","VYSE","updates.","vyse"])
print("IPA flutter_assets path:", sh("cd /tmp/b && unzip -l VyseTV-unsigned.ipa | grep -E 'brand/|flutter_assets' | head -12").strip())

print("===== IPK")
ipk = "/tmp/b/ipk"; sh(f"rm -rf {ipk} && mkdir -p {ipk} && cd {ipk} && ar x /tmp/b/VyseTV-LG-webOS26.ipk && mkdir c d && tar xzf control.tar.gz -C c 2>/dev/null; tar xzf data.tar.gz -C d 2>/dev/null; ls -la c; cat c/control 2>/dev/null | head; cat c/packageinfo.json 2>/dev/null | head -c 800; echo; cat d/usr/palm/applications/*/appinfo.json 2>/dev/null | head -40; find d -iname '*signature*' -o -iname '*.sig' | head; ls d/usr/palm/packages/*/ 2>/dev/null")
print("===== TPK sig")
print(sh("unzip -l /tmp/b/VyseTV-Samsung-Tizen6.5.tpk | grep -iE 'sign|manifest|icon|png' | head -20"))
