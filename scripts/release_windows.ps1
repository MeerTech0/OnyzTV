# release_windows.ps1 — Rebrands the VyseTV Windows portable zip into OnyzTV,
# then builds OnyzTV-Setup.exe from the repository's own Inno Setup script.
#
# Usage (windows-latest runner, or any Windows PC with Inno Setup 6):
#   pwsh scripts/release_windows.ps1 -In zip -OutDir dist -Repo . -Rcedit rcedit.exe -Iscc ISCC.exe
param(
    [Parameter(Mandatory=$true)][string]$In,
    [Parameter(Mandatory=$true)][string]$OutDir,
    [string]$Repo = ".",
    [string]$Rcedit = "",
    [string]$Iscc = "",
    [string]$Version = "1.1.4"
)
$ErrorActionPreference = "Stop"
$Repo = (Resolve-Path $Repo).Path
$OutDir = [System.IO.Path]::GetFullPath($OutDir)
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

if (-not $Rcedit) { $Rcedit = Join-Path $env:RUNNER_TEMP "rcedit-x64.exe" }
if (-not (Test-Path $Rcedit)) {
    Invoke-WebRequest -Uri "https://github.com/electron/rcedit/releases/download/v2.0.0/rcedit-x64.exe" -OutFile $Rcedit
}
if (-not $Iscc) {
    $cand = @(
        "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
        "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
    ) | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (-not $cand) {
        choco install innosetup -y --no-progress | Out-Null
        $cand = @(
            "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
            "$env:ProgramFiles\Inno Setup 6\ISCC.exe"
        ) | Where-Object { Test-Path $_ } | Select-Object -First 1
    }
    if (-not $cand) { throw "Inno Setup 6 (ISCC.exe) not found" }
    $Iscc = $cand
}
Write-Host "ISCC: $Iscc"

$work = Join-Path $env:RUNNER_TEMP ("onyz-win-" + [guid]::NewGuid().ToString("N"))
$extract = Join-Path $work "extract"
$stage = Join-Path $work "stage"
New-Item -ItemType Directory -Force -Path $extract, $stage | Out-Null

Write-Host "==> extracting $In"
Expand-Archive -LiteralPath $In -DestinationPath $extract -Force

$src = Join-Path $extract "VyseTV"
if (-not (Test-Path $src)) { throw "no VyseTV folder in zip" }
$dst = Join-Path $stage "OnyzTV"
Copy-Item -Recurse -Force $src $dst

# --- renames the compiled Dart code expects (strings were patched to match) ---
$renames = @{
    "vyse_tv.exe"       = "onyz_tv.exe"
    "vyse-usenet.exe"   = "onyz-usenet.exe"
    "vysetv_llama.dll"  = "onyztv_llama.dll"
}
foreach ($old in $renames.Keys) {
    $p = Join-Path $dst $old
    if (Test-Path $p) {
        Move-Item -Force $p (Join-Path $dst $renames[$old])
        Write-Host "  renamed $old -> $($renames[$old])"
    }
}

# --- brand artwork + strings (python, same logic as the other platforms) ---
$py = @"
import sys, os, shutil
sys.path.insert(0, r'''$Repo\scripts''')
import rebrand
root = r'''$dst'''
brand = rebrand.brand_files(r'''$Repo\rebrand''')
bd = os.path.join(root, 'data', 'flutter_assets', 'assets', 'brand')
for name, data in brand.items():
    open(os.path.join(bd, name), 'wb').write(data)
    print('  brand:', name)
for rel in ['onyz_tv.exe', 'data/app.so', 'onyz-usenet.exe', 'onyztv_llama.dll']:
    p = os.path.join(root, rel)
    if os.path.isfile(p):
        rep = {}
        rebrand.patch_strings_in_file(p, rep)
        print('  patched', rel, rep)
"@
$py | Out-File -Encoding utf8 (Join-Path $work "patch_win.py")
python (Join-Path $work "patch_win.py")

# --- Windows resources on the runner exe: icon + version info ---
$exe = Join-Path $dst "onyz_tv.exe"
$ico = Join-Path $Repo "windows\runner\resources\app_icon.ico"
$args = @(
    $exe,
    "--set-icon", $ico,
    "--set-version-string", "ProductName", "OnyzTV",
    "--set-version-string", "FileDescription", "OnyzTV",
    "--set-version-string", "CompanyName", "Onyz Studio",
    "--set-version-string", "LegalCopyright", "Copyright (C) 2026 Onyz Studio. All rights reserved.",
    "--set-version-string", "OriginalFilename", "onyz_tv.exe",
    "--set-version-string", "InternalName", "onyz_tv",
    "--set-file-version", $Version,
    "--set-product-version", $Version
)
& $Rcedit @args
if ($LASTEXITCODE -ne 0) { throw "rcedit failed" }
Write-Host "==> exe icon + version resources updated"

# --- portable zip (top folder OnyzTV/) ---
$zipOut = Join-Path $OutDir "OnyzTV-Windows.zip"
if (Test-Path $zipOut) { Remove-Item -Force $zipOut }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($stage, $zipOut, [System.IO.Compression.CompressionLevel]::Optimal, $true)
Write-Host "==> wrote $zipOut ($((Get-Item $zipOut).Length) bytes)"

# --- installer from the repository's Inno Setup script ---
Push-Location (Join-Path $Repo "windows\installer")
try {
    & $Iscc /Qp "/DAppVersion=$Version" "/DSource=$dst" "/O$OutDir" "onyztv.iss"
    if ($LASTEXITCODE -ne 0) { throw "ISCC failed ($LASTEXITCODE)" }
} finally { Pop-Location }
$setup = Join-Path $OutDir "OnyzTV-Setup.exe"
if (-not (Test-Path $setup)) { throw "ISCC did not produce OnyzTV-Setup.exe" }
Write-Host "==> wrote $setup ($((Get-Item $setup).Length) bytes)"
