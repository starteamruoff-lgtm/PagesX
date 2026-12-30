# PowerShell · build_windows.ps1 · Windows x64 / Python 3.12
param([string]$Thumbprint)
$ErrorActionPreference='Stop'
Push-Location "$PSScriptRoot/../.."
try {
    $name='PagesX-1.2.0-Windows-x64'
    python -m PyInstaller --name $name --windowed --onefile --clean --icon src/assets/icon.ico --version-file packaging/windows/version.txt --add-data "src/pages/data/default.pages:pages/data" --add-data "src/assets/Iceland.pages:assets" --add-data "src/assets/en/Iceland.pages:assets/en" --add-data "src/assets/icon.png:assets" --add-data "src/assets/fonts:assets/fonts" --add-data "src/assets/aurora.png:assets" --add-data "licenses:licenses" --add-data "docs:docs" --add-data "README.md:." --add-data "README.ru.md:." --add-data "LICENSE:." --exclude-module PIL --exclude-module pymupdf --exclude-module tkinter src/pagesx.py
    if ($LASTEXITCODE) {throw 'PyInstaller failed'}
    if ($Thumbprint) {
        $cert=Get-Item -LiteralPath "Cert:\CurrentUser\My\$Thumbprint"
        $file=(Resolve-Path "dist/$name.exe").Path
        $result=Set-AuthenticodeSignature -FilePath $file -Certificate $cert -HashAlgorithm SHA256 -IncludeChain Signer
        if($result.SignerCertificate.Thumbprint -ne $Thumbprint -or $result.Status -eq 'HashMismatch'){throw "Signing failed $($result.Status)"}
        $result | Select-Object Status,StatusMessage
    }
} finally {Pop-Location}
