# PowerShell · sign.ps1 · Windows / PagesX release assets
param([Parameter(Mandatory)][string]$Thumbprint,[Parameter(Mandatory)][string]$Directory)
$ErrorActionPreference="Stop"
$cert=Get-Item -LiteralPath "Cert:\CurrentUser\My\$Thumbprint"
if(!$cert.HasPrivateKey -or $cert.NotAfter -lt (Get-Date)){throw 'Invalid signing certificate'}
$expected=(Get-FileHash "$PSScriptRoot/../docs/signing/PagesX.cer").Hash
if($cert.GetCertHashString("SHA256") -ne $expected){throw 'Wrong release certificate'}
$rsa=[System.Security.Cryptography.X509Certificates.RSACertificateExtensions]::GetRSAPrivateKey($cert)
try {
    $assets=@('Windows-x64.exe','Linux-x86_64.AppImage','Source.zip','SHA256SUMS.txt')
    foreach($suffix in $assets) {
        $path=Join-Path $Directory "PagesX-1.2.0-$suffix"
        $data=[System.IO.File]::OpenRead((Resolve-Path $path).Path)
        try {
            $signature=$rsa.SignData($data,[System.Security.Cryptography.HashAlgorithmName]::SHA256,[System.Security.Cryptography.RSASignaturePadding]::Pkcs1)
        } finally { $data.Dispose() }
        $out=[System.IO.File]::Open("$($data.Name).sig",[IO.FileMode]::CreateNew)
        try { $out.Write($signature,0,$signature.Length) } finally { $out.Dispose() }
        Write-Output "Signed $path"
    }
} finally { $rsa.Dispose() }
