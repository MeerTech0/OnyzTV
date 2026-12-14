#!/usr/bin/env bash
#
# release_linux.sh — Turns a VyseTV Linux AppImage into an OnyzTV one.
#
# Usage: release_linux.sh <x86_64|aarch64> <in.AppImage> <out.AppImage> <repo-root>
#
# The AppImage is `runtime + squashfs`. The runtime is the pinned type2
# runtime (same one the repository's own linux builds embed, see
# linux/packaging/fetch-appimage-tools.sh), so its byte length is the squashfs
# offset. We unpack the filesystem, rebrand it, repack it (zstd, 128K blocks,
# like the original) and glue the runtime back in front.
set -euo pipefail

if [[ $# -ne 4 ]]; then
    echo "Usage: $0 <x86_64|aarch64> <in.AppImage> <out.AppImage> <repo-root>" >&2
    exit 1
fi

ARCH="$1"
IN="$2"
OUT="$3"
REPO="$4"

RUNTIME_VERSION=20251108
case "$ARCH" in
    x86_64)  RUNTIME_SHA256=2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d ;;
    aarch64) RUNTIME_SHA256=00cbdfcf917cc6c0ff6d3347d59e0ca1f7f45a6df1a428a0d6d8a78664d87444 ;;
    *) echo "unknown arch $ARCH" >&2; exit 1 ;;
esac

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

RUNTIME="$WORK/runtime"
curl -fsSL --retry 3 -o "$RUNTIME" \
    "https://github.com/AppImage/type2-runtime/releases/download/$RUNTIME_VERSION/runtime-$ARCH"
echo "$RUNTIME_SHA256  $RUNTIME" | sha256sum --check --strict
chmod +x "$RUNTIME"

OFFSET="$(stat -c%s "$RUNTIME")"
echo "==> runtime $ARCH: $OFFSET bytes"

if [[ "$(stat -c%s "$IN")" -le "$OFFSET" ]]; then
    echo "input smaller than runtime" >&2
    exit 1
fi

echo "==> unpacking squashfs at offset $OFFSET"
unsquashfs -o "$OFFSET" -d "$WORK/AppDir" "$IN" >/dev/null

echo "==> rebranding"
python3 "$REPO/scripts/rebrand.py" appimage \
    --dir "$WORK/AppDir" \
    --brand "$REPO/rebrand" \
    --linux-dir "$REPO/linux/packaging"

echo "==> repacking squashfs (zstd, 128K)"
mksquashfs "$WORK/AppDir" "$WORK/fs.sqfs" \
    -noappend -comp zstd -b 131072 -no-progress -quiet >/dev/null

mkdir -p "$(dirname "$OUT")"
cat "$RUNTIME" "$WORK/fs.sqfs" > "$OUT"
chmod 0755 "$OUT"
echo "==> wrote $OUT ($(stat -c%s "$OUT") bytes)"
