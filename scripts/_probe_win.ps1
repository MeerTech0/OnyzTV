$out = @()
$out += "date $(Get-Date)"
$iscc86 = Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"
$iscc64 = Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe"
$out += "ISCC6 x86: $(Test-Path $iscc86)"
$out += "ISCC6 x64: $(Test-Path $iscc64)"
$out += "choco: $((Get-Command choco -ErrorAction SilentlyContinue).Source)"
$out += "python: $((Get-Command python -ErrorAction SilentlyContinue).Source)"
$out += "7z: $(Test-Path (Join-Path $env:ProgramFiles '7-Zip\7z.exe'))"
$out += "curl: $((Get-Command curl.exe -ErrorAction SilentlyContinue).Source)"
$out += "magick: $((Get-Command magick -ErrorAction SilentlyContinue).Source)"
$out | Out-File -Encoding utf8 win_tools.txt
Get-Content win_tools.txt
