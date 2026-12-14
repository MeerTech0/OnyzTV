#!/usr/bin/env python3
"""Rebrands one VyseTV v1.1.4 build into an OnyzTV build.

VyseTV is the upstream product OnyzTV is based on. Its release binaries carry the
old name, helm logo and VyseTV colours in their compiled Dart snapshot and in a
few native resources. This script makes same-length byte substitutions (so every
string offset, length prefix and table index in the AOT snapshot stays valid),
swaps the brand artwork and icons, and renames the platform files that carry the
old name.

It never touches class/symbol names (the app still loads its own code), only
user-visible names and file names that the app itself opens by name.

Subcommands (all take paths, nothing is downloaded):

  apk      --in a.apk --out b.apk --brand BRAND_DIR --assets ASSETS_DIR
           [--res-map OLD_NEW ...] [--notif XML]
  winzip   --in in.zip --out out.zip --brand BRAND_DIR
  win-exe  --exe vyse_tv.exe --brand BRAND_DIR          (rcedit runs in CI)
  appimage --dir squashfs-root --brand BRAND_DIR --linux-dir linux/packaging
  apple    --kind macos|ios|tvos --dir APP_DIR --brand BRAND_DIR
           [--icns AppIcon.icns] [--plist-info]
  ipk      --in in.ipk --out out.ipk --brand BRAND_DIR --webos-dir webos/meta
           [--assets JSON describing icons]
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import plistlib
import re
import shutil
import sys
import tarfile
import time
import zipfile

# ---------------------------------------------------------------------------
# Brand replacements for compiled Dart snapshots / native binaries.
# Every pair MUST have the same byte length: Dart AOT snapshots store strings
# with length prefixes, so same-length edits cannot shift anything.
# ---------------------------------------------------------------------------
PAIRS = [
    # visible product name
    ("VyseTV", "OnyzTV"),
    # Dart package / exe / data folder name
    ("vyse_tv", "onyz_tv"),
    # deep-link scheme & backup prefixes
    ("vyse-book", "onyz-book"),
    # helper executables / libraries that the app opens by file name
    ("libvyse_usenet", "libonyz_usenet"),
    ("libvysetv_llama.so", "libonyztv_llama.so"),
    ("libvysetv_llama", "libonyztv_llama"),
    ("vysetv_llama.dll", "onyztv_llama.dll"),
    ("vyse-usenet", "onyz-usenet"),
    ("libvyse_voice", "libonyz_voice"),
    # public URLs printed/opened by the app (updates lookups move to a
    # non-existent host, so a VyseTV manifest can never be installed here)
    ("vysetv.cc", "onyztv.cc"),
]

# additional generic string replacement done after PAIRS: vysetv -> onyztv for
# everything that is not a native symbol (vysetv_llama_open etc.)
_GENERIC = re.compile(rb"vysetv(?!_(?:llama|whisper|vad))")
_GENERIC_U16 = re.compile(
    rb"v\x00y\x00s\x00e\x00t\x00v\x00(?!_\x00(?:l\x00l\x00a\x00m\x00a\x00|w\x00h\x00i\x00s\x00p\x00e\x00r\x00|v\x00a\x00d\x00))"
)

UTF8_PAIRS: list[tuple[bytes, bytes]] = []
for _a, _b in PAIRS:
    assert len(_a) == len(_b), f"replacement length changed: {_a!r} -> {_b!r}"
    UTF8_PAIRS.append((_a.encode(), _b.encode()))

UTF16_PAIRS: list[tuple[bytes, bytes]] = [
    (_a.encode("utf-16le"), _b.encode("utf-16le")) for _a, _b in PAIRS
]


def patch_bytes(data: bytes, *, utf16: bool = True, report: dict | None = None) -> bytes:
    """Same-length brand substitutions on UTF-8 text in a binary blob."""
    for old, new in UTF8_PAIRS:
        n = data.count(old)
        if n:
            data = data.replace(old, new)
            if report is not None:
                report[old.decode("utf-8", "replace")] = report.get(old.decode("utf-8", "replace"), 0) + n
    data = _GENERIC.sub(b"onyztv", data)
    if utf16:
        for old, new in UTF16_PAIRS:
            n = data.count(old)
            if n:
                data = data.replace(old, new)
                if report is not None:
                    report[old.decode("utf-16le", "replace") + "(u16)"] = report.get(
                        old.decode("utf-16le", "replace") + "(u16)", 0
                    ) + n
        data = _GENERIC_U16.sub("onyztv".encode("utf-16le"), data)
    return data


def patch_strings_in_file(path: str, report: dict | None = None, *, utf16: bool = True) -> None:
    with open(path, "rb") as f:
        data = f.read()
    out = patch_bytes(data, utf16=utf16, report=report)
    if out != data:
        with open(path, "wb") as f:
            f.write(out)


# ---------------------------------------------------------------------------
# Brand artwork (file names stay what the compiled app expects)
# ---------------------------------------------------------------------------
def brand_files(brand_dir: str) -> dict[str, bytes]:
    """Contents to drop into the app's assets/brand folder, keyed by its names."""
    def read(name: str) -> bytes:
        p = os.path.join(brand_dir, name)
        if not os.path.isfile(p):
            sys.exit(f"missing brand file: {p}")
        return open(p, "rb").read()

    return {
        # The Flutter app asks for these three names (compiled into its snapshot);
        # only the pictures change.
        "vyse_helm.svg": read("helm.svg"),
        "vyse_mark.svg": read("mark.svg"),
        "vysetv_mark.png": read("onyztv_mark.png"),
    }


def is_brand_path(name: str) -> str | None:
    """Basename of a file inside an app's assets/brand folder, or None."""
    if "/assets/brand/" not in name and name.startswith("assets/brand/"):
        return os.path.basename(name)
    if "/assets/brand/" in name:
        return os.path.basename(name)
    return None


# ---------------------------------------------------------------------------
# ZIP rewriting that keeps entry order and per-entry compression
# ---------------------------------------------------------------------------
def rewrite_zip(src: str, dst: str, transform) -> None:
    """transform(info, data) -> (new_name, new_data) or None to drop entry."""
    t0 = time.time()
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", allowZip64=True) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            res = transform(info, data)
            if res is None:
                continue
            new_name, new_data = res
            zi = zipfile.ZipInfo(new_name, date_time=info.date_time)
            zi.compress_type = info.compress_type
            zi.external_attr = info.external_attr
            zi.internal_attr = info.internal_attr
            zi.create_system = info.create_system
            zi.flag_bits = info.flag_bits & ~0x08
            zout.writestr(zi, new_data, compress_type=info.compress_type, compresslevel=9 if info.compress_type == zipfile.ZIP_DEFLATED else None)
    print(f"  zip {os.path.basename(dst)}: {os.path.getsize(src)} -> {os.path.getsize(dst)} bytes in {time.time()-t0:.1f}s")


# ---------------------------------------------------------------------------
# Android APK
# ---------------------------------------------------------------------------
APK_RENAMES = {
    "libvysetv_llama.so": "libonyztv_llama.so",
    "libvyse_usenet.so": "libonyz_usenet.so",
}


def cmd_apk(a) -> None:
    brand = brand_files(a.brand)
    res_map: dict[str, str] = {}
    for item in a.res_map or []:
        old, new = item.split("=", 1)
        res_map[old] = new

    stats: dict[str, dict] = {}

    def transform(info: zipfile.ZipInfo, data: bytes):
        name = info.filename
        base = os.path.basename(name)

        # native libraries used by the Dart code, renamed to match the patched strings
        if "/lib/" in name and base in APK_RENAMES:
            rep: dict = {}
            data = patch_bytes(data, report=rep)
            stats[name] = rep
            parent = name.rsplit("/", 1)[0]
            return f"{parent}/{APK_RENAMES[base]}", data

        if base == "libapp.so":
            rep = {}
            data = patch_bytes(data, report=rep)
            stats[name] = rep
            return name, data

        if name == "AndroidManifest.xml":
            # UTF-16 label + deep-link scheme only; class names are left alone.
            rep = {}
            for old, new in [("VyseTV", "OnyzTV"), ("vysetv", "onyztv")]:
                o = old.encode("utf-16le")
                n = new.encode("utf-16le")
                c = data.count(o)
                if c:
                    data = data.replace(o, n)
                    rep[old] = c
            stats["AndroidManifest.xml"] = rep
            return name, data

        b = is_brand_path(name)
        if b and b in brand:
            return name, brand[b]

        if name in res_map:
            return name, open(res_map[name], "rb").read()

        if a.notif and name == a.notif_res:
            return name, open(a.notif, "rb").read()

        return name, data

    rewrite_zip(a.inp, a.out, transform)
    for k, v in stats.items():
        print(f"  {k}: {v}")


# ---------------------------------------------------------------------------
# Windows portable zip
# ---------------------------------------------------------------------------
def cmd_winzip(a) -> None:
    brand = brand_files(a.brand)
    stats: dict[str, dict] = {}

    def transform(info: zipfile.ZipInfo, data: bytes):
        name = info.filename
        base = os.path.basename(name)
        # top folder VyseTV/ -> OnyzTV/
        if name.startswith("VyseTV/"):
            name = "OnyzTV/" + name[len("VyseTV/"):]
        if base == "vyse_tv.exe":
            rep = {}
            data = patch_bytes(data, report=rep)
            stats[base] = rep
            name = name.rsplit("/", 1)[0] + "/onyz_tv.exe" if "/" in name else "onyz_tv.exe"
            return name, data
        if base == "vyse-usenet.exe":
            return name.replace("vyse-usenet.exe", "onyz-usenet.exe"), data
        if base == "vysetv_llama.dll":
            return name.replace("vysetv_llama.dll", "onyztv_llama.dll"), data
        if base == "app.so":
            rep = {}
            data = patch_bytes(data, report=rep)
            stats["data/app.so"] = rep
            return name, data
        b = is_brand_path(name)
        if b and b in brand:
            return name, brand[b]
        return name, data

    rewrite_zip(a.inp, a.out, transform)
    for k, v in stats.items():
        print(f"  {k}: {v}")


def cmd_win_exe(a) -> None:
    """Patch the renamed runner exe in place (rcedit replaces icon/version separately)."""
    rep: dict = {}
    patch_strings_in_file(a.exe, report=rep)
    print(f"  {os.path.basename(a.exe)}: {rep}")


# ---------------------------------------------------------------------------
# Linux AppImage (operates on the extracted squashfs-root)
# ---------------------------------------------------------------------------
def cmd_appimage(a) -> None:
    root = a.dir
    brand = brand_files(a.brand)
    for folder, _, names in os.walk(root):
        for n in names:
            p = os.path.join(folder, n)
            b = os.path.basename(folder) == "brand" and n
            if b and n in brand:
                open(p, "wb").write(brand[n])
                print("  brand:", os.path.relpath(p, root))

    # compiled Dart snapshot + engine
    for rel in ["lib/libapp.so", "vyse_tv"]:
        p = os.path.join(root, rel)
        if os.path.isfile(p):
            rep: dict = {}
            patch_strings_in_file(p, report=rep)
            print(f"  patched {rel}: {rep}")

    # rename file names
    for old, new in [
        ("vyse_tv", "onyz_tv"),
        ("vysetv.sh", "onyztv.sh"),
        ("vysetv.png", "onyztv.png"),
        ("com.vyse.vyse_tv.desktop", "com.onyzstudio.onyztv.desktop"),
        ("lib/libvysetv_llama.so", "lib/libonyztv_llama.so"),
        ("lib/vyse-usenet", "lib/onyz-usenet"),
    ]:
        op, np_ = os.path.join(root, old), os.path.join(root, new)
        if os.path.lexists(op):
            if os.path.islink(op):
                target = os.readlink(op).replace("vysetv", "onyztv")
                os.unlink(op)
                os.symlink(target, np_)
            else:
                os.rename(op, np_)
            print(f"  renamed {old} -> {new}")

    # unpacked-assets folder keeps the same brand file names as the app expects
    # launcher script: paths and the binary it starts
    sh = os.path.join(root, "onyztv.sh")
    if os.path.isfile(sh):
        s = open(sh, encoding="utf-8", errors="replace").read()
        s = s.replace("vyse_tv", "onyz_tv").replace("vysetv", "onyztv").replace("VyseTV", "OnyzTV")
        open(sh, "w", encoding="utf-8").write(s)
        os.chmod(sh, 0o755)
        apprun = os.path.join(root, "AppRun")
        if os.path.lexists(apprun):
            os.unlink(apprun)
        os.symlink("onyztv.sh", apprun)

    # desktop entry + icon
    for n in os.listdir(root):
        if n.endswith(".desktop"):
            src = os.path.join(a.linux_dir, "com.onyzstudio.onyztv.desktop")
            if os.path.isfile(src):
                shutil.copyfile(src, os.path.join(root, "com.onyzstudio.onyztv.desktop"))
            else:
                p = os.path.join(root, n)
                s = open(p, encoding="utf-8", errors="replace").read()
                open(p, "w", encoding="utf-8").write(
                    s.replace("vyse_tv", "onyz_tv").replace("VyseTV", "OnyzTV").replace("vysetv", "onyztv")
                )

    icon_src = os.path.join(a.linux_dir, "onyztv.png")
    icon_dir = os.path.join(root, "usr/share/icons/hicolor/256x256/apps")
    os.makedirs(icon_dir, exist_ok=True)
    old_icon = os.path.join(icon_dir, "vysetv.png")
    if os.path.exists(old_icon):
        os.unlink(old_icon)
    shutil.copyfile(icon_src, os.path.join(icon_dir, "onyztv.png"))
    for link in ["onyztv.png", ".DirIcon"]:
        lp = os.path.join(root, link)
        if os.path.lexists(lp):
            os.unlink(lp)
        os.symlink("usr/share/icons/hicolor/256x256/apps/onyztv.png", lp)
    print("  desktop + icon updated")


# ---------------------------------------------------------------------------
# Apple .app (macOS dmg payload, iOS .ipa, tvOS .ipa)
# ---------------------------------------------------------------------------
def cmd_apple(a) -> None:
    root = a.dir  # e.g. .../OnyzTV.app or .../Payload/Runner.app
    brand = brand_files(a.brand)

    # brand artwork
    for folder, _, names in os.walk(root):
        for n in names:
            if os.path.basename(folder) == "brand" and n in brand:
                open(os.path.join(folder, n), "wb").write(brand[n])
                print("  brand:", os.path.relpath(os.path.join(folder, n), root))

    # compiled Dart snapshot + native runner
    candidates = []
    for folder, _, names in os.walk(root):
        for n in names:
            p = os.path.join(folder, n)
            rel = os.path.relpath(p, root)
            if n in ("App", "Runner") and ("App.framework" in rel or rel.startswith("Contents/MacOS/") or rel == "Runner"):
                candidates.append(p)
            elif a.kind == "macos" and rel.startswith("Contents/Frameworks/") and n.endswith(".dylib"):
                pass
    for p in candidates:
        res = os.popen(f'file -b "{p}"').read()
        if "Mach-O" in res:
            rep: dict = {}
            patch_strings_in_file(p, report=rep)
            print(f"  patched {os.path.relpath(p, root)}: {rep}")

    # framework dylibs the app opens by name
    for old, new in [("libvysetv_llama.dylib", "libonyztv_llama.dylib"), ("libvyse_usenet.dylib", "libonyz_usenet.dylib")]:
        for folder, _, names in os.walk(root):
            if old in names:
                op, np_ = os.path.join(folder, old), os.path.join(folder, new)
                os.rename(op, np_)
                rep = {}
                patch_strings_in_file(np_, report=rep)
                print(f"  renamed {old} -> {new}: {rep}")

    # Info.plist
    info_path = os.path.join(root, "Contents/Info.plist")
    if os.path.isfile(info_path):
        with open(info_path, "rb") as f:
            info = plistlib.load(f)
        info["CFBundleDisplayName"] = "OnyzTV"
        info["CFBundleName"] = "onyz_tv" if a.kind != "tvos" else "OnyzTV"
        info["CFBundleIdentifier"] = "com.onyzstudio.onyztv"
        if a.kind == "macos":
            info["CFBundleExecutable"] = "onyz_tv"
        names = ["VyseTV", "vyse_tv", "vysetv"]
        if isinstance(info.get("CFBundleURLTypes"), list):
            for t in info["CFBundleURLTypes"]:
                t["CFBundleURLName"] = "com.onyzstudio.onyztv"
                if isinstance(t.get("CFBundleURLSchemes"), list):
                    t["CFBundleURLSchemes"] = ["onyztv" for _ in t["CFBundleURLSchemes"]]
        with open(info_path, "wb") as f:
            plistlib.dump(info, f)
        print("  Info.plist updated")

    if a.kind == "macos":
        # executable file name follows CFBundleExecutable
        macos = os.path.join(root, "Contents/MacOS")
        if os.path.isdir(macos) and os.path.isfile(os.path.join(macos, "vyse_tv")):
            os.rename(os.path.join(macos, "vyse_tv"), os.path.join(macos, "onyz_tv"))
            print("  renamed MacOS/vyse_tv -> onyz_tv")
        if a.icns and os.path.isfile(a.icns):
            res_dir = os.path.join(root, "Contents/Resources")
            shutil.copyfile(a.icns, os.path.join(res_dir, "AppIcon.icns"))
            print("  AppIcon.icns replaced")


# ---------------------------------------------------------------------------
# LG webOS .ipk  (ar archive: debian-binary + control.tar.gz + data.tar.gz)
# ---------------------------------------------------------------------------
def read_ar(path: str) -> list[tuple[str, bytes]]:
    data = open(path, "rb").read()
    if not data.startswith(b"!<arch>\n"):
        sys.exit(f"not an ar archive: {path}")
    pos = 8
    members = []
    while pos + 60 <= len(data):
        hdr = data[pos:pos + 60]
        name = hdr[0:16].decode("ascii", "replace").strip().rstrip("/")
        size = int(hdr[48:58].decode("ascii").strip())
        body = data[pos + 60:pos + 60 + size]
        members.append((name, body))
        pos += 60 + size + (size & 1)
    return members


def write_ar(path: str, members: list[tuple[str, bytes]]) -> None:
    out = io.BytesIO()
    out.write(b"!<arch>\n")
    for name, body in members:
        hdr = (
            f"{name:<16}{int(time.time()):<12}{'0':<6}{'0':<6}{'100644':<8}{len(body):<10}`\n".encode("ascii")
        )
        assert len(hdr) == 60
        out.write(hdr)
        out.write(body)
        if len(body) & 1:
            out.write(b"\n")
    open(path, "wb").write(out.getvalue())


def cmd_ipk(a) -> None:
    brand = brand_files(a.brand)
    webos = a.webos_dir
    members = read_ar(a.inp)
    print("  ar members:", [m[0] for m in members])

    OLD_ID = "com.vyse.vysetv"
    NEW_ID = "com.onyzstudio.onyztv"
    old_app = f"usr/palm/applications/{OLD_ID}"
    new_app = f"usr/palm/applications/{NEW_ID}"
    old_pkg = f"usr/palm/packages/{OLD_ID}"
    new_pkg = f"usr/palm/packages/{NEW_ID}"

    new_members = []
    for name, body in members:
        if name == "debian-binary":
            new_members.append((name, body))
            continue
        if name.startswith("control.tar"):
            with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz") as t:
                files = [(m, t.extractfile(m).read()) for m in t.getmembers() if m.isfile()]
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode="w:gz") as t:
                for m, data in files:
                    if m.name.lstrip("./") == "control":
                        txt = data.decode("utf-8", "replace")
                        txt = txt.replace(f"Package: {OLD_ID}", f"Package: {NEW_ID}")
                        data = txt.encode("utf-8")
                    ti = tarfile.TarInfo(m.name)
                    ti.size = len(data)
                    ti.mode = m.mode
                    ti.mtime = int(time.time())
                    t.addfile(ti, io.BytesIO(data))
            new_members.append((name, buf.getvalue()))
            continue
        if name.startswith("data.tar"):
            is_gz = name.endswith(".gz")
            with tarfile.open(fileobj=io.BytesIO(body), mode="r:gz" if is_gz else "r:*") as t:
                entries = []
                for m in t.getmembers():
                    b = t.extractfile(m).read() if m.isfile() else b""
                    entries.append((m, b))
            buf = io.BytesIO()
            with tarfile.open(fileobj=buf, mode="w:gz" if is_gz else "w") as t:
                total = 0
                for m, data in entries:
                    nm = m.name
                    if nm.rstrip("/") == old_app or nm.startswith(old_app + "/"):
                        nm = new_app + nm[len(old_app):]
                    elif nm.rstrip("/") == old_pkg or nm.startswith(old_pkg + "/"):
                        nm = new_pkg + nm[len(old_pkg):]
                    base = os.path.basename(nm)
                    rel = nm[len(new_app) + 1:] if nm.startswith(new_app + "/") else ""
                    if nm.startswith(new_app + "/"):
                        if rel == "vysetv":
                            nm = f"{new_app}/onyztv"
                            data = patch_bytes(data)
                        elif rel in ("lib/libapp.so",):
                            data = patch_bytes(data)
                        elif rel in ("lib/libvyse_usenet.so", "lib/libvyse_voice.so"):
                            nm = nm.replace("libvyse_", "libonyz_")
                            data = patch_bytes(data)
                        elif rel == "lib/libvysetv_llama.so":
                            nm = nm.replace("libvysetv_llama.so", "libonyztv_llama.so")
                            data = patch_bytes(data)
                        elif rel == "icon.png":
                            data = open(os.path.join(webos, "icon.png"), "rb").read()
                        elif rel == "largeIcon.png":
                            data = open(os.path.join(webos, "largeIcon.png"), "rb").read()
                        elif rel == "appinfo.json":
                            app = json.loads(data.decode("utf-8"))
                            app["id"] = NEW_ID
                            app["vendor"] = "OnyzTV"
                            app["title"] = "OnyzTV"
                            app["main"] = "onyztv"
                            app["iconColor"] = "#0c0c14"
                            if a.version:
                                app["version"] = a.version
                            data = json.dumps(app, separators=(",", ":")).encode("utf-8")
                        elif "/assets/brand/" in rel and os.path.basename(rel) in brand:
                            data = brand[os.path.basename(rel)]
                    elif nm.startswith(new_pkg + "/") and base == "packageinfo.json":
                        pkg = json.loads(data.decode("utf-8"))
                        pkg["id"] = NEW_ID
                        pkg["app"] = NEW_ID
                        data = json.dumps(pkg).encode("utf-8")
                    ti = tarfile.TarInfo(nm)
                    ti.type = m.type
                    ti.mode = m.mode
                    ti.mtime = int(time.time())
                    if m.isfile():
                        ti.size = len(data)
                        total += len(data)
                        t.addfile(ti, io.BytesIO(data))
                    elif m.issym():
                        ti.linkname = m.linkname.replace("vysetv", "onyztv")
                        t.addfile(ti)
                    elif m.isdir():
                        t.addfile(ti)
                    else:
                        t.addfile(ti)
            new_members.append((name, buf.getvalue()))
            continue
        new_members.append((name, body))
    write_ar(a.out, new_members)
    print(f"  wrote {a.out} ({os.path.getsize(a.out)} bytes)")


# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("apk")
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--res-map", action="append", default=[], metavar="OLD=NEW")
    p.add_argument("--notif")
    p.add_argument("--notif-res", default="res/vO1.xml")
    p.set_defaults(fn=cmd_apk)

    p = sub.add_parser("winzip")
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--brand", required=True)
    p.set_defaults(fn=cmd_winzip)

    p = sub.add_parser("win-exe")
    p.add_argument("--exe", required=True)
    p.add_argument("--brand")
    p.set_defaults(fn=cmd_win_exe)

    p = sub.add_parser("appimage")
    p.add_argument("--dir", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--linux-dir", required=True)
    p.set_defaults(fn=cmd_appimage)

    p = sub.add_parser("apple")
    p.add_argument("--kind", choices=["macos", "ios", "tvos"], required=True)
    p.add_argument("--dir", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--icns")
    p.set_defaults(fn=cmd_apple)

    p = sub.add_parser("ipk")
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--brand", required=True)
    p.add_argument("--webos-dir", required=True)
    p.add_argument("--version", default="1.1.4")
    p.set_defaults(fn=cmd_ipk)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
