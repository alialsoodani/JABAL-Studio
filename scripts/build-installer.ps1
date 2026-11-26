param([switch]$SkipBuild, [switch]$Offline, [switch]$Prerelease)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
if (-not $SkipBuild) { & (Join-Path $PSScriptRoot 'build.ps1') -Offline:$Offline }
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$version = (& $python -c 'from jabal import __version__; print(__version__)').Trim()
if ($LASTEXITCODE -ne 0) { throw 'Could not read the application version' }
$bundle = Join-Path $projectRoot "dist\$version\JABAL-Studio"
if (-not (Test-Path -LiteralPath (Join-Path $bundle 'JABAL-Studio.exe'))) { throw 'Build the application before compiling the installer' }
$compiler = Get-Command ISCC.exe -ErrorAction SilentlyContinue
$iscc = if ($compiler) { $compiler.Source } else { Join-Path $projectRoot '.tools\Inno Setup\ISCC.exe' }
if (-not (Test-Path -LiteralPath $iscc)) { $iscc = 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe' }
if (-not (Test-Path -LiteralPath $iscc)) { throw 'Inno Setup is required to build the installer' }
$compilerArguments = @("/DMyAppVersion=$version", "/DBundleDir=$bundle")
if ($Prerelease) { $compilerArguments += '/DPrerelease=1' }
& $iscc @compilerArguments 'installer\jabal.iss'
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed' }
$installer = Join-Path $projectRoot "dist\installer\JABAL-Studio-Setup-$version-x64.exe"
$hash = (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant()
[System.IO.File]::WriteAllText("$installer.sha256", "$hash  $([System.IO.Path]::GetFileName($installer))`r`n")
Write-Output "Installer ready at $installer"
