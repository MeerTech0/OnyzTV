import subprocess, re, os, zipfile, tarfile, plistlib, struct, json

def sh(c, timeout=900):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, timeout=timeout)
    return r.stdout + (r.stderr if r.returncode else '')

def png_dims(data):
    if data[:8] != b'\x89PNG\r\n\x1a\n': return None
    w, h = struct.unpack('>II', data[16:24])
    return f"{w}x{h}"

def strings_of_file(path, minlen=5):
    data = open(path,'rb').read()
    return [m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{%d,}' % minlen, data)]

B = '/tmp/b'
print("===== 1. APK libapp.so hosts")
z = zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
so = z.read('lib/arm64-v8a/libapp.so')
ss = [m.group().decode('utf-8','ignore') for m in re.finditer(rb'[\x20-\x7e]{5,}', so)]
hosts = sorted(set(s for s in ss if '://' in s and ('vyse' in s.lower() or 'onyz' in s.lower() or '.cc' in s)))
for h in hosts[:60]: print("  ", h[:150])
urls = sorted(set(m.group().decode() for m in re.finditer(rb'https?://[A-Za-z0-9@:_./~%?=&+\-]+', so)))
print("  ALL urls:", len(urls))
for u in urls:
    if not re.search(r'flutter|github|pub\.dev|w3\.org|schema|dart|angular|google|wikipedia|wikimedia|mozilla|json|tmdb|trakt|simkl|anilist|jellyfin|emby|plex|opensub|subdl|addic7ed|podnapisi|yifysub|assrt|subscene|kitsunekko|animetosho|nyaa|sukebei|rslsync|tg\.me|telegram|discord|samsung|lg\.com|webos|livekit|musicbrainz|jiosaavn|saavn|youtube|ytimg|soundcloud|archive|imdb|omdb|tvmaze|thetvdb|fanart|openweather|espn|febbox|febbox|prowlarr|jackett|nzb|usenet|newznab|torznab|realdebrid|alldebrid|premiumize|debrid|torbox|hoster|ice|stun|turn|t\.me', u):
        print("   ", u[:160])
print("===== 1b. brand paths in so")
for s in sorted(set(s for s in ss if 'brand' in s or 'mark.png' in s or '.svg' in s)):
    if '/assets/' in s or s.endswith(('.svg','.png')): print("  ", s[:120])

print("===== 2. Windows zip listing")
wz = zipfile.ZipFile(f'{B}/VyseTV-Windows.zip')
names = wz.namelist()
print("  count:", len(names))
print("  top:", sorted(set(n.split('/')[1] for n in names if n.count('/')>=1 and len(n.split('/'))>1))[:80])
print("  files at root of VyseTV/:", sorted(n for n in names if n.count('/')==1)[:80])
print("  flutter_windows.dll:", any('flutter_windows.dll' in n for n in names))
print("  brand:", [n for n in names if 'brand/' in n])
for n in names:
    if n.lower().endswith(('.exe','.dll')) and n.count('/')==1 or n.lower().endswith('.dll'):
        print("   f:", n, wz.getinfo(n).file_size)

print("===== 3. IPK details")
ipk = f'{B}/ipk'
print(sh(f"rm -rf {ipk} && mkdir -p {ipk} && cd {ipk} && ar x {B}/VyseTV-LG-webOS26.ipk && mkdir c d && tar xzf control.tar.gz -C c && tar xzf data.tar.gz -C d && ls -la c d/usr/palm/packages/* && echo '--- control:' && cat c/control && echo '--- packageinfo:' && cat d/usr/palm/packages/*/packageinfo.json && echo '--- appinfo:' && cat d/usr/palm/applications/*/appinfo.json && echo '--- files app:' && ls -la d/usr/palm/applications/*/ && echo '--- ctrl files:' && find c -type f"))
for ic in ['d/usr/palm/applications/com.vyse.vysetv/icon.png', 'd/usr/palm/applications/com.vyse.vysetv/largeIcon.png']:
    p = f'{ipk}/{ic}'
    if os.path.exists(p): print("  ", ic, png_dims(open(p,'rb').read()))
appl = f'{ipk}/d/usr/palm/applications/com.vyse.vysetv'
if os.path.isdir(appl):
    for f in sorted(os.listdir(appl)):
        print("   entry:", f, "dir" if os.path.isdir(os.path.join(appl,f)) else os.path.getsize(os.path.join(appl,f)))
    execp = os.path.join(appl,'vysetv')
    if os.path.exists(execp):
        es = strings_of_file(execp)
        print("   vyse_tv binary has VyseTV:", sum('VyseTV' in s for s in es), "vyse_tv:", sum('vyse_tv' in s for s in es), "vysetv:", sum('vysetv' in s for s in es))
print("===== 4. TPK manifest")
t = zipfile.ZipFile(f'{B}/VyseTV-Samsung-Tizen6.5.tpk')
print(t.read('tizen-manifest.xml').decode('utf-8','ignore'))
print("  tpk top entries:", sorted(set(n.split('/')[0] for n in t.namelist())))
print("  tpk icon dims:", png_dims(t.read('shared/res/ic_launcher.png')) if 'shared/res/ic_launcher.png' in t.namelist() else None)

print("===== 5. APK binary xml strings + icon dims")
az = zipfile.ZipFile(f'{B}/VyseTV-Android-arm64.apk')
for rn in ['res/vO1.xml','res/Zn.xml','res/9n.png','res/9w.png','res/yn.png','res/FS.png','res/RJ.png','res/o-.png']:
    try: data = az.read(rn)
    except KeyError as e: print("  missing", rn); continue
    if rn.endswith('.png'): print("  ", rn, png_dims(data), len(data))
    else:
        strs = re.findall(rb'[\x20-\x7e]{4,}', data)
        print("  ", rn, len(data), [s.decode('utf-8','ignore')[:120] for s in strs][:20])
# manifest string pool: extract ascii/utf16 strings
man = az.read('AndroidManifest.xml')
print("  manifest len", len(man))
mstr = re.findall(rb'[\x20-\x7e]{4,}', man)
print("  manifest ascii strings sample:", [s.decode() for s in mstr][:40])
m16 = re.findall(rb'(?:[\x20-\x7e]\x00){4,}', man)
print("  manifest utf16 strings count:", len(m16), [s.decode('utf-16le') for s in m16][:25])

print("===== 6. AppleTV IPA")
tz = zipfile.ZipFile(f'{B}/VyseTV-AppleTV-unsigned.ipa')
print("  top-level Payload app files:")
for n in tz.namelist():
    if n.count('/')==2 and 'Payload' in n: print("   ", n, tz.getinfo(n).file_size)
for n in tz.namelist():
    if n.endswith('Info.plist') and n.count('/')==2:
        p = plistlib.loads(tz.read(n))
        for k in ['CFBundleName','CFBundleDisplayName','CFBundleExecutable','CFBundleIdentifier','CFBundleShortVersionString','CFBundleVersion','MinimumOSVersion','CFBundleIcons','UIDeviceFamily','CFBundleIconName']:
            if k in p: print("   plist", k, "=", p[k])
print("  brand:", [n for n in tz.namelist() if 'brand/' in n])
print("  car/assets:", [n for n in tz.namelist() if 'Assets.car' in n or 'AppIcon' in n][:10])
