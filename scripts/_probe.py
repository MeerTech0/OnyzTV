import sys, zipfile, tarfile, io, re
print("=== IPK data.tar.gz contents (names only)")
try:
    import subprocess, tempfile, os
    d = tempfile.mkdtemp()
    subprocess.run(["ar","x","/tmp/b/VyseTV-LG-webOS26.ipk"], cwd=d, check=False)
    print("ar files:", os.listdir(d))
    for n in os.listdir(d):
        if n.startswith("data.tar"):
            with tarfile.open(os.path.join(d,n)) as t:
                names = t.getnames()
                print("data files:", len(names))
                for m in names[:40]:
                    print("  ", m)
                icons = [x for x in names if re.search(r'\.(png|svg|jpg|webp)$', x, re.I)]
                print("image entries:", icons[:30])
except Exception as e:
    print("IPK err", repr(e))
print("=== IPA image entries outside Frameworks")
z = zipfile.ZipFile('/tmp/b/VyseTV-unsigned.ipa')
for i in z.infolist():
    if 'Frameworks/' not in i.filename and re.search(r'\.(png|jpg)$', i.filename, re.I):
        print("  ", i.file_size, i.filename)
