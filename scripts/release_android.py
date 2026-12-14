#!/usr/bin/env python3
"""Turns one VyseTV v1.1.4 APK into an OnyzTV APK (same length rebrand, new
icons, new notification glyph), then aligns and re-signs it.

    release_android.py --in VyseTV-Android-arm64.apk --out OnyzTV-Android-arm64.apk
        --brand rebrand --icons android/app/src/main/res/drawable-xhdpi/tv_banner.png
        --notif res/ic_notification.bin.xml
        --keystore release/onyztv-release.jks --ks-pass ... --ks-alias onyztv
        --aapt2 /path/to/aapt2 --zipalign ... --apksigner ...
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rebrand  # noqa: E402

DENSITY_SIZE = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}


def res_files(aapt2: str, apk: str) -> dict[str, list[tuple[str, str]]]:
    """{resource name: [(config, res file)]} from aapt2's resource table dump."""
    out = subprocess.run([aapt2, "dump", "resources", apk], capture_output=True, text=True).stdout
    table: dict[str, list[tuple[str, str]]] = {}
    current = None
    for line in out.splitlines():
        m = re.match(r"\s*resource 0x[0-9a-f]+ (\S+)", line)
        if m:
            current = m.group(1)
            table.setdefault(current, [])
            continue
        m = re.match(r"\s*\(([^)]*)\) \(file\) (res/\S+)", line)
        if m and current:
            table[current].append((m.group(1), m.group(2)))
    return table


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--brand", required=True)
    ap.add_argument("--notif", required=True, help="compiled binary vector XML to install as drawable/ic_notification")
    ap.add_argument("--aapt2", required=True)
    ap.add_argument("--zipalign", required=True)
    ap.add_argument("--apksigner", required=True)
    ap.add_argument("--keystore", required=True)
    ap.add_argument("--ks-pass", required=True)
    ap.add_argument("--ks-alias", default="onyztv")
    ap.add_argument("--key-pass", default=None)
    ap.add_argument("--banner", required=True, help="320x180 png for the TV banner")
    ap.add_argument("--icon", required=True, help="1024 png source for launcher icons")
    ap.add_argument("--align-out", required=True)
    a = ap.parse_args()

    work = os.path.dirname(os.path.abspath(a.align_out))
    os.makedirs(work, exist_ok=True)

    table = res_files(a.aapt2, a.inp)
    res_map: dict[str, str] = {}

    # launcher icons, one size per density
    for cfg, res in table.get("mipmap/ic_launcher", []):
        size = DENSITY_SIZE.get(cfg)
        if not size:
            continue
        png = os.path.join(work, f"ic_launcher_{cfg}.png")
        subprocess.run(
            ["python3", "-c", """
import sys
from PIL import Image
src = Image.open(sys.argv[1]).convert('RGB')
src.resize((int(sys.argv[3]), int(sys.argv[3])), Image.LANCZOS).save(sys.argv[2], optimize=True)
""", a.icon, png, str(size)],
            check=True,
        )
        res_map[res] = png
        print(f"  mipmap/ic_launcher [{cfg}] {res} <- {size}px")

    # TV banner
    for cfg, res in table.get("drawable/tv_banner", []):
        res_map[res] = a.banner
        print(f"  drawable/tv_banner [{cfg}] {res} <- {a.banner}")

    # status-bar glyph
    for cfg, res in table.get("drawable/ic_notification", []):
        res_map[res] = a.notif
        print(f"  drawable/ic_notification [{cfg}] {res} <- compiled vector")

    tmp = os.path.join(work, "rebranded-unaligned.apk")
    brand = rebrand.brand_files(a.brand)
    stats: dict[str, dict] = {}
    renames = {
        "libvysetv_llama.so": "libonyztv_llama.so",
        "libvyse_usenet.so": "libonyz_usenet.so",
    }

    def transform(info: zipfile.ZipInfo, data: bytes):
        name = info.filename
        base = os.path.basename(name)
        if base in renames and name.startswith("lib/"):
            rep: dict = {}
            data = rebrand.patch_bytes(data, report=rep)
            stats[name] = rep
            return name.rsplit("/", 1)[0] + "/" + renames[base], data
        if base == "libapp.so":
            rep = {}
            data = rebrand.patch_bytes(data, report=rep)
            stats[name] = rep
            return name, data
        if name == "AndroidManifest.xml":
            rep = {}
            for old, new in [("VyseTV", "OnyzTV"), ("vysetv", "onyztv")]:
                o, n = old.encode("utf-16le"), new.encode("utf-16le")
                c = data.count(o)
                if c:
                    data = data.replace(o, n)
                    rep[old] = c
            stats["AndroidManifest.xml"] = rep
            return name, data
        b = rebrand.is_brand_path(name)
        if b and b in brand:
            return name, brand[b]
        if name in res_map:
            return name, open(res_map[name], "rb").read()
        return name, data

    rebrand.rewrite_zip(a.inp, tmp, transform)
    for k, v in stats.items():
        print(f"  patched {k}: {v}")

    # align, then sign with OnyzTV's own key (v2 + v3, so any Android 7.1+ installs it)
    subprocess.run([a.zipalign, "-f", "-p", "4", tmp, a.align_out], check=True)
    cmd = [
        a.apksigner, "sign",
        "--ks", a.keystore,
        "--ks-key-alias", a.ks_alias,
        "--ks-pass", f"pass:{a.ks_pass}",
        "--key-pass", f"pass:{a.key_pass or a.ks_pass}",
        "--v1-signing-enabled", "false",
        "--v2-signing-enabled", "true",
        "--v3-signing-enabled", "true",
        "--out", a.out,
        a.align_out,
    ]
    subprocess.run(cmd, check=True)
    subprocess.run([a.apksigner, "verify", "--print-certs", a.out], check=True)
    print(f"  wrote {a.out} ({os.path.getsize(a.out)} bytes)")


if __name__ == "__main__":
    main()
