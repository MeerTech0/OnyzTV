import subprocess, re, os, zipfile, plistlib, struct, shutil

def sh(c, timeout=900):
    r = subprocess.run(c, shell=True, capture_output=True, timeout=timeout)
    return (r.stdout + (r.stderr if r.returncode else b'')).decode('utf-8','replace')

B='/tmp/b'
# extract so files
az=zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
open(f'{B}/apk_so','wb').write(az.read('lib/arm64-v8a/libapp.so'))
wz=zipfile.ZipFile(f'{B}/VyseTV-Windows.zip')
open(f'{B}/win_so','wb').write(wz.read('VyseTV/data/app.so'))
iz=zipfile.ZipFile(f'{B}/VyseTV-unsigned.ipa')
open(f'{B}/ipa_app','wb').write(iz.read('Payload/Runner.app/Frameworks/App.framework/App'))
sh(f"cd {B} && rm -rf linx && mkdir linx && cd linx && chmod +x ../VyseTV-x86_64.AppImage && ../VyseTV-x86_64.AppImage --appimage-extract >/dev/null 2>&1")
for src,dst in [(f'{B}/linx/squashfs-root/lib/libapp.so', f'{B}/lin_so'), (f'{B}/linx/squashfs-root/vyse_tv', f'{B}/lin_exe')]:
    try: open(dst,'wb').write(open(src,'rb').read())
    except Exception as e: print("missing", src, e)

print("===== server config strings in binaries")
for label, path in [('APK so', f'{B}/apk_so'), ('WIN so', f'{B}/win_so'), ('LIN so', f'{B}/lin_so'), ('IPA App', f'{B}/ipa_app')]:
    d = open(path,'rb').read()
    ss = set(m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{6,}', d))
    print(f"--- {label} ({len(d)})")
    for pat in [r'sslip', r'latest\.json', r'api/vyse', r'vysetv\.cc', r'accounts\.', r'libvyse[a-z_]*\.so', r'libvysetv[a-z_]*', r'vysetv_llama', r'vyse-usenet', r'vyse_helm', r'vyse_mark', r'vysetv_mark', r'vysetv-phone', r'server_config', r'updateList', r'update_signature']:
        hits = sorted(x for x in ss if re.search(pat, x))
        if hits:
            print("  ", pat, ":", [h[:120] for h in hits[:8]])
print("===== linux executable strings vyse")
lex = open(f'{B}/lin_exe','rb').read()
for m in re.finditer(rb'[\x20-\x7e]{4,}', lex):
    s=m.group().decode('utf-8','ignore')
    if re.search(r'vyse|onyz', s, re.I): print("   ", s[:120])
print("===== appimage offset check")
for name in ['VyseTV-x86_64.AppImage','VyseTV-aarch64.AppImage']:
    p=f'{B}/{name}'
    if not os.path.exists(p): print("missing", name); continue
    d=open(p,'rb').read(600000)
    idx=d.find(b'hsqs')
    print(" ", name, "size", os.path.getsize(p), "first hsqs at", idx, "head", d[:16])
print("===== runtime download + magic")
print(sh(f"cd {B} && for a in x86_64 aarch64; do curl -fsSL -o rt_$a https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-$a; done; ls -l rt_*; sha256sum rt_*; xxd -l 24 rt_x86_64; xxd -l 24 rt_aarch64"))
print("===== apt squashfs")
print(sh("(sudo apt-get update -qq && sudo apt-get install -y -qq squashfs-tools) 2>&1 | tail -2; which mksquashfs unsquashfs; mksquashfs -version 2>&1 | head -2"))
print("===== APK resources dump app_name")
print(sh(f"BT=$(ls -d $ANDROID_HOME/build-tools/* | tail -1); $BT/aapt2 dump resources {B}/VyseTV-Android-arm64.apk 2>/dev/null | grep -B2 -A4 -E 'app_name|ic_launcher|tv_banner' | head -60"))
print("===== IPA Info.plist icons keys")
info = plistlib.loads(iz.read('Payload/Runner.app/Info.plist'))
print("CFBundleIcons:", info.get('CFBundleIcons'))
print("CFBundleIcons~ipad:", info.get('CFBundleIcons~ipad'))
print("CFBundleURLTypes:", info.get('CFBundleURLTypes'))
print("CFBundleName:", info.get('CFBundleName'), "DisplayName:", info.get('CFBundleDisplayName'), "Id:", info.get('CFBundleIdentifier'))
print("===== IPA launch screen nib strings")
sh(f"cd {B} && rm -rf ipa2 && mkdir ipa2 && cd ipa2 && unzip -q ../VyseTV-unsigned.ipa 'Payload/Runner.app/Base.lproj/*'")
print(sh(f"strings -n 4 {B}/ipa2/Payload/Runner.app/Base.lproj/LaunchScreen.storyboardc/* | head -20"))
print("===== app.so: 'vysetv' distinct tokens (len check)")
for label,path in [('apk',f'{B}/apk_so'),('win',f'{B}/win_so'),('lin',f'{B}/lin_so')]:
    d=open(path,'rb').read()
    toks=set(m.group().decode() for m in re.finditer(rb'[A-Za-z0-9_./:-]*vyse[A-Za-z0-9_./:-]*', d))
    print(f"--- {label}: {len(toks)} distinct tokens")
    for t in sorted(toks)[:80]: print("    ", t[:120])
