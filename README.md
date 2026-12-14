<p align="center"><img src="assets/brand/onyztv_mark.png" width="112" alt="OnyzTV"></p>

<h1 align="center">OnyzTV</h1>

<p align="center">
  <strong>Created by Onyz Studio · Founder: Sameer</strong><br>
  Everything you watch, read and listen to, in one unified cinema-grade app.<br>
  Movies, TV shows, anime, live TV, music, manga, novels and audiobooks — with Watch Parties built in.
</p>

<p align="center">
  <a href="https://onyztv.vercel.app">Official Website</a> ·
  <a href="https://github.com/MeerTech0/onyztv/releases/latest">Downloads</a>
</p>

<p align="center"><img src="branding/screenshots/showcase.webp" alt="OnyzTV multi-device showcase" width="100%"></p>

---

## Features

- **Native 4K HDR Player (`mpv`):** Real 4K HDR output, lossless 7.1 surround / TrueHD / DTS-HD / Atmos audio passthrough, hardware decoding, refresh-rate matching, and built-in **Anime4K / ArtCNN / NVScaler** upscaling shaders.
- **Smart Subtitles & AI Sync:** Full ASS rendering via `libass`, legacy codepages, subtitle addons, and automatic on-device speech-to-subtitle alignment powered by **Silero VAD** and **whisper.cpp**.
- **All-in-One Entertainment:** Movies & Shows (TMDB), Anime (AniList), Live TV (IPTV / M3U + ESPN live match scoreboard), Music (YouTube Music + synced lyrics), Manga, Novels & local EPUBs, Audiobooks, and Internet Radio.
- **Flexible Sources:** Built-in sources, Stremio addons, sandboxed JS plugins, built-in P2P torrent streaming (TorrServer), Debrid (Real-Debrid, AllDebrid, Premiumize, Debrid-Link, TorBox), Usenet, and personal media servers (**Plex, Jellyfin & Emby**).
- **Watch Parties & Social:** Synchronized video, music, and live TV rooms with real-time voice chat (LiveKit) when connected to a PocketBase server.
- **Remote & Controller First:** Complete D-pad, TV remote, keyboard, and gamepad navigation across phones, tablets, desktops, and TVs.
- **Offline Downloads & Trackers:** Download direct files, HLS streams, or torrents for offline playback. Sync progress with **AniList, Simkl, and Trakt**.

---

## Supported Platforms

| Platform | Minimum Requirement | Package |
| --- | --- | --- |
| **Windows** | Windows 10 / 11 (x64) | `OnyzTV-Setup.exe`, `OnyzTV-Windows.zip` |
| **Android & Android TV** | Android 7.1+ (API 25) | `OnyzTV-Android-arm64.apk`, `armv7`, `x86_64` |
| **macOS** | macOS 14+ (Apple Silicon & Intel) | `OnyzTV-macos.dmg` |
| **Linux** | Modern 64-bit distro (Wayland / X11) | `OnyzTV-x86_64.AppImage`, `OnyzTV-aarch64.AppImage` |
| **iOS** | iOS 15.5+ (Sideloading) | `OnyzTV-unsigned.ipa` |

---

## Building from Source

### Prerequisites
- **Flutter `3.47.1`** (pinned for the Windows DirectComposition engine)
- **Git** and **Python 3**
- Platform SDKs: Visual Studio 2022 (Windows), Android SDK + Java 21 (Android), clang/CMake/GTK3/libmpv deps (Linux), Xcode 26 (macOS/iOS).

### Quick Start
```bash
git clone https://github.com/MeerTech0/onyztv.git
cd onyztv
cp lib/data/server_config.example.dart lib/data/server_config.dart
flutter pub get
```

- **Windows:**
  ```powershell
  flutter precache --windows
  ./windows/tool/install-patched-engine.ps1
  flutter build windows --release
  ```
- **Android:**
  ```bash
  flutter build apk --release --split-per-abi
  ```
- **Linux:**
  ```bash
  python3 scripts/fetch_linux_libmpv.py --dest libmpv-prefix
  flutter build linux --release
  ```
- **macOS / iOS:**
  ```bash
  flutter build macos --config-only --release && flutter build macos --release
  flutter build ios --config-only --release --no-codesign && flutter build ios --release --no-codesign
  ```

GitHub Actions workflows in `.github/workflows/build.yml` can build all platforms automatically via **Actions → Build → Run workflow** or by including `[all]` in a commit message.

---

## Credits & Founder

- **Created by:** Onyz Studio
- **Founder:** Sameer

### Open-Source Acknowledgements
OnyzTV is built with and stands on open-source technologies including Flutter, mpv, FFmpeg, libass, TorrServer, nextlib, whisper.cpp, Silero VAD, Anime4K, ArtCNN, NVIDIA Image Scaling, TMDB, AniList, PocketBase, and LiveKit.

---

## Disclaimer & Licence

OnyzTV is a media player and browser. It does not host, store, or distribute any media streams. Released under the **GNU General Public License v3.0 (GPL-3.0)** — see [LICENSE](LICENSE).
