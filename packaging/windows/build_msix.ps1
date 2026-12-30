# PowerShell · build_msix.ps1 · Windows x64 / Windows SDK
[CmdletBinding(DefaultParameterSetName='Store')]
param(
    [Parameter(Mandatory,ParameterSetName='Store')][string]$IdentityName,
    [Parameter(Mandatory,ParameterSetName='Store')][string]$Publisher,
    [Parameter(Mandatory,ParameterSetName='Store')][string]$PublisherDisplayName,
    [Parameter(Mandatory,ParameterSetName='Preview')][string]$PreviewThumbprint,
    [string]$DisplayName='PagesX',
    [string]$Version='1.2.0.0'
)
$ErrorActionPreference='Stop'
$dist=(Resolve-Path "$PSScriptRoot/../../dist").Path
$exe=Get-Item "$dist/PagesX-1.2.0-Windows-x64.exe"
$sdk=(Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\makeappx.exe" | Sort-Object {[version]$_.Directory.Parent.Name} -Descending | Select-Object -First 1).DirectoryName
if(!$sdk){throw "Install the Windows SDK with MakeAppx and SignTool."}
$kind='Store'
if($PSCmdlet.ParameterSetName -eq 'Preview'){
    $cert=Get-Item "Cert:\CurrentUser\My\$PreviewThumbprint"
    $Publisher=$cert.Subject
    $PublisherDisplayName='PagesX Project'
    $IdentityName='PagesX.LocalPreview'
    $kind='LocalPreview'
    $DisplayName+=' Preview'
}
if($Version -notmatch '^[1-9]\d*\.\d+\.\d+\.0$'){throw 'Use a four-part version ending in .0'}
$output=Join-Path $dist "PagesX-$Version-$kind-x64.msix"
if(Test-Path -LiteralPath $output){throw "Already exists: $output"}
$stage=New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ("pagesx-"+[guid]::NewGuid()))
try {
    Copy-Item -LiteralPath $exe.FullName -Destination "$stage/PagesX.exe"
    Copy-Item -LiteralPath "$PSScriptRoot/art" -Destination "$stage/Assets" -Recurse
    $id=[Security.SecurityElement]::Escape($IdentityName)
    $pub=[Security.SecurityElement]::Escape($Publisher)
    $owner=[Security.SecurityElement]::Escape($PublisherDisplayName)
    $label=[Security.SecurityElement]::Escape($DisplayName)
    $xml=@"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
 xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
 xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
 IgnorableNamespaces="uap rescap">
 <Identity Name="$id" Publisher="$pub" Version="$Version" ProcessorArchitecture="x64"/>
 <Properties>
  <DisplayName>$label</DisplayName>
  <PublisherDisplayName>$owner</PublisherDisplayName>
  <Logo>Assets\Logo50.png</Logo>
 </Properties>
 <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0"/></Dependencies>
 <Resources><Resource Language="en-US"/><Resource Language="ru-RU"/></Resources>
 <Applications>
  <Application Id="PagesX" Executable="PagesX.exe" EntryPoint="Windows.FullTrustApplication">
   <uap:VisualElements DisplayName="$label" Description="PagesX" BackgroundColor="transparent"
    Square150x150Logo="Assets\Logo150.png" Square44x44Logo="Assets\Logo44.png">
    <uap:DefaultTile Square310x310Logo="Assets\Logo310.png" Wide310x150Logo="Assets\Wide.png"/>
   </uap:VisualElements>
  </Application>
 </Applications>
 <Capabilities><rescap:Capability Name="runFullTrust"/></Capabilities>
</Package>
"@
    [IO.File]::WriteAllText("$stage/AppxManifest.xml",$xml,[Text.UTF8Encoding]::new($false))
    & "$sdk/makeappx.exe" pack /d $stage.FullName /p $output
    if($LASTEXITCODE){throw 'MakeAppx failed'}
    if($kind -eq 'LocalPreview'){
        & "$sdk/signtool.exe" sign /fd SHA256 /sha1 $PreviewThumbprint $output
        if($LASTEXITCODE){throw 'SignTool failed'}
    }
    Write-Output $output
} finally {
    $actual=(Resolve-Path -LiteralPath $stage.FullName).Path
    if($actual -eq $stage.FullName -and (Split-Path $actual -Parent) -eq [IO.Path]::GetTempPath().TrimEnd('\') -and $stage.Name -match '^pagesx-[0-9a-f-]{36}$'){
        Remove-Item -LiteralPath $actual -Recurse -Force
    }
}
