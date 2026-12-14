import zipfile, subprocess, re, os

B='/tmp/b'
so = open(f'{B}/libapp.so','rb').read()
print("so size", len(so))
for s in [b'FIND YOUR NEXT OBSESSION', b'assets/brand/vyse_helm.svg', b'assets/brand/vyse_mark.svg', b'VyseTV, its version']:
    idx = so.find(s)
    print(f"{s!r} at {idx}")
    if idx > 0:
        a = idx - 48
        chunk = so[a:idx+len(s)+16]
        print("   hex:", chunk.hex())
        print("   ascii:", ''.join(chr(c) if 32<=c<127 else '.' for c in chunk))

# find standalone single-char strings 'V','y','s','e','T'
# Candidate: pattern where byte before char = length smi? try offsets where so[i]==0x02 (len 1 Smi?) and so[i+?]
for ch in b'VyseT':
    occ = [m.start() for m in re.finditer(re.escape(bytes([ch])), so)]
    print(f"char {chr(ch)!r}: total occurrences {len(occ)}")
# find sequences V,y,s,e,T,V within short span
pat = re.compile(rb'V.{0,64}?y.{0,64}?s.{0,64}?e.{0,64}?T.{0,64}?V', re.S)
hits = [m.start() for m in pat.finditer(so)]
print("V..y..s..e..T..V clusters:", len(hits), hits[:10])
for h in hits[:5]:
    seg = so[max(0,h-16):h+120]
    print("  cluster@", h, seg.hex()[:200])
print("count 'FIND YOUR NEXT OBSESSION':", so.count(b'FIND YOUR NEXT OBSESSION'))
print("count 'Who\'s watching?':", so.count(b"Who's watching?"))
# check for other intro strings
for s in [b'VyseTV', b'Vyse', b'V', b'FIND YOUR NEXT OBSESSION']:
    print(s, so.count(s))
