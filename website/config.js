window.ONYZ_CONFIG = {
  appName: "OnyzTV",
  studioName: "Onyz Studio",
  founderName: "Sameer",
  version: "1.1.4",
  license: "GPL-3.0",
  // Update this single value once you push the OnyzTV repo to your GitHub account:
  githubRepo: "MeerTech0/OnyzTV",
  get releasesBase() {
    return `https://github.com/${this.githubRepo}/releases/latest/download`;
  },
  get releasesPage() {
    return `https://github.com/${this.githubRepo}/releases`;
  },
  get repoUrl() {
    return `https://github.com/${this.githubRepo}`;
  },
  platforms: [
    {
      id: "windows",
      name: "Windows",
      category: "desktop",
      minOs: "Windows 10 & 11 (x64)",
      badge: "Most Popular",
      summary: "Native DirectComposition 4K HDR mpv player with TrueHD/Atmos audio passthrough and silent auto-updates.",
      primaryFile: "OnyzTV-Setup.exe",
      primaryLabel: "Installer (.exe)",
      downloads: [
        { label: "User Installer", arch: "x64 · Recommended", file: "OnyzTV-Setup.exe", primary: true },
        { label: "Portable Archive", arch: "x64 · No install", file: "OnyzTV-Windows.zip", primary: false }
      ],
      guide: [
        "Download OnyzTV-Setup.exe for a standard user-level installation (no administrator prompt required).",
        "If Windows SmartScreen appears on first launch, click More info → Run anyway.",
        "For the portable ZIP, extract anywhere and launch onyz_tv.exe directly."
      ]
    },
    {
      id: "android",
      name: "Android",
      category: "mobile",
      minOs: "Android 7.1+ (API 25)",
      badge: "Phones & Tablets",
      summary: "Hardware-accelerated 10-bit HEVC playback, offline downloads, lock-screen media controls, and smooth touch gestures.",
      primaryFile: "OnyzTV-Android-arm64.apk",
      primaryLabel: "APK (arm64)",
      downloads: [
        { label: "ARM64 APK", arch: "arm64-v8a · Modern devices", file: "OnyzTV-Android-arm64.apk", primary: true },
        { label: "ARMv7 APK", arch: "armeabi-v7a · Older 32-bit", file: "OnyzTV-Android-armv7.apk", primary: false },
        { label: "x86-64 APK", arch: "x86_64 · Emulators & tablets", file: "OnyzTV-Android-x86_64.apk", primary: false }
      ],
      guide: [
        "Download the ARM64 APK (works on almost all modern Android phones and tablets).",
        "Open the downloaded APK and allow 'Install unknown apps' for your browser or file manager once.",
        "Tap Install and launch OnyzTV from your home screen."
      ]
    },
    {
      id: "android-tv",
      name: "Android TV & Google TV",
      category: "tv",
      minOs: "Android TV / Google TV 7.1+",
      badge: "Remote Ready",
      summary: "Full Leanback TV interface with D-pad focus ring, refresh-rate switching, Media3 + FFmpeg decoding, and USB downloads.",
      primaryFile: "OnyzTV-Android-arm64.apk",
      primaryLabel: "TV APK (arm64)",
      downloads: [
        { label: "TV ARM64 APK", arch: "Shield, Chromecast, Modern TVs", file: "OnyzTV-Android-arm64.apk", primary: true },
        { label: "TV 32-bit APK", arch: "Fire TV Stick & older boxes", file: "OnyzTV-Android-armv7.apk", primary: false }
      ],
      guide: [
        "Transfer the APK using Downloader, Send Files to TV, or a USB drive.",
        "Enable 'Install unknown apps' in Android TV Settings → Apps → Security & restrictions.",
        "OnyzTV automatically detects TV devices and launches in full D-pad remote mode."
      ]
    },
    {
      id: "macos",
      name: "macOS",
      category: "desktop",
      minOs: "macOS 14 Sonoma or later",
      badge: "Universal",
      summary: "Single universal disk image built natively for both Apple Silicon (M1–M4) and Intel Macs with MPVKit.",
      primaryFile: "OnyzTV-macos.dmg",
      primaryLabel: "Universal (.dmg)",
      downloads: [
        { label: "Universal Disk Image", arch: "Apple Silicon & Intel", file: "OnyzTV-macos.dmg", primary: true }
      ],
      guide: [
        "Open OnyzTV-macos.dmg and drag OnyzTV into your Applications folder.",
        "On first launch, right-click OnyzTV in Applications → click Open → confirm Open.",
        "Enjoy full-screen HDR playback, hardware decoding, and native media keys."
      ]
    },
    {
      id: "linux",
      name: "Linux",
      category: "desktop",
      minOs: "Modern 64-bit Distros",
      badge: "Wayland & X11",
      summary: "Portable AppImages with bundled libmpv and torrent engine. Native Wayland video plane with automatic X11 texture fallback.",
      primaryFile: "OnyzTV-x86_64.AppImage",
      primaryLabel: "AppImage (x86_64)",
      downloads: [
        { label: "x86-64 AppImage", arch: "Standard 64-bit PCs", file: "OnyzTV-x86_64.AppImage", primary: true },
        { label: "ARM64 AppImage", arch: "aarch64 · ARM laptops & SBCs", file: "OnyzTV-aarch64.AppImage", primary: false }
      ],
      command: "chmod +x OnyzTV-x86_64.AppImage && ./OnyzTV-x86_64.AppImage",
      guide: [
        "Download the AppImage matching your CPU architecture (x86_64 for most PCs).",
        "Make it executable and launch via terminal or your desktop file manager.",
        "If FUSE (libfuse2) isn't installed, run with --appimage-extract-and-run."
      ]
    },
    {
      id: "ios",
      name: "iOS & iPadOS",
      category: "mobile",
      minOs: "iOS 15.5 or later",
      badge: "Sideload IPA",
      summary: "Unsigned IPA engineered for iPhone and iPad with MPVKit, Picture-in-Picture, background audio, and Whisper AI subtitle sync.",
      primaryFile: "OnyzTV-unsigned.ipa",
      primaryLabel: "Unsigned (.ipa)",
      downloads: [
        { label: "Unsigned IPA", arch: "iPhone & iPad (arm64)", file: "OnyzTV-unsigned.ipa", primary: true }
      ],
      guide: [
        "Download OnyzTV-unsigned.ipa on your device or computer.",
        "Sideload using AltStore, SideStore, TrollStore, or Sideloadly.",
        "Trust your developer profile in Settings → General → VPN & Device Management."
      ]
    }
  ]
};
