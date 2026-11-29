$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..\..')

python -m pip install --upgrade pip
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision
python -m pip install -r packaging\requirements-win-x64.txt

if (Test-Path dist) { Remove-Item dist -Recurse -Force }
if (Test-Path build) { Remove-Item build -Recurse -Force }
python -m PyInstaller --noconfirm --clean packaging\FootballPassAnalyzer.spec

# Portable package: complete onedir folder, usable offline after extraction.
Compress-Archive -Path dist\FootballPassAnalyzerPro -DestinationPath dist\FootballPassAnalyzerPro_Portable_x64_v26.9.zip -Force

$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if (-not $iscc) { throw 'Inno Setup 6 (ISCC.exe) is not installed on this build machine.' }
& $iscc.Source packaging\FootballPassAnalyzerSetup.iss
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup compilation failed.' }
Write-Host 'Build completed: dist portable ZIP and installer EXE.'
