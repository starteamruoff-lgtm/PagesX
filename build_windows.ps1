# PowerShell · build_windows.ps1 · Python 3.12 / Windows x64
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
python -m PyInstaller --name PagesX-0.4.0-Windows-x64 --windowed --onefile --noconfirm --clean --icon icon.ico --add-data "pages/data/default.pages:pages/data" --add-data "Iceland.pages:." --add-data "icon.png:." --add-data "fonts:fonts" --add-data "aurora.png:." --add-data "screenshots:screenshots" --add-data "licenses:licenses" --add-data "README.md:." --exclude-module PIL --exclude-module pymupdf --exclude-module tkinter pagesx.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
