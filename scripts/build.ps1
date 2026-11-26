param([switch]$Offline, [switch]$SkipSync)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $projectRoot
$uvCommand = Get-Command uv -ErrorAction SilentlyContinue
$uvExe = if ($uvCommand) { $uvCommand.Source } else { Join-Path $env:USERPROFILE '.local\bin\uv.exe' }
if (-not $env:UV_CACHE_DIR) { $env:UV_CACHE_DIR = Join-Path $projectRoot '.uv-cache' }
if (-not $env:UV_PYTHON_INSTALL_DIR) { $env:UV_PYTHON_INSTALL_DIR = Join-Path (Split-Path $projectRoot -Parent) '.uv-python' }
$syncArguments = @('sync', '--extra', 'dev', '--frozen', '--python', '3.12')
if ($Offline) { $syncArguments += '--offline' }
if (-not $SkipSync) {
    if (-not (Test-Path -LiteralPath $uvExe)) { throw 'uv is required to build the locked environment' }
    & $uvExe @syncArguments
    if ($LASTEXITCODE -ne 0) { throw 'Dependency sync failed' }
}
$venvScripts = Join-Path $projectRoot '.venv\Scripts'
$python = Join-Path $venvScripts 'python.exe'
$version = (& $python -c 'from jabal import __version__; print(__version__)').Trim()
if ($LASTEXITCODE -ne 0) { throw 'Could not read the application version' }
$releaseBuild = Join-Path $projectRoot "build\$version"
$releaseAssets = Join-Path $releaseBuild 'assets'
$env:PYINSTALLER_CONFIG_DIR = Join-Path $releaseBuild 'cache'
& $python 'scripts/prepare_release.py' --output $releaseAssets
if ($LASTEXITCODE -ne 0) { throw 'Release asset preparation failed' }
$originalPath = $env:PATH
try {
    # Keep unrelated application DLL directories out of Qt's runtime collection.
    $env:PATH = "$venvScripts;$env:SystemRoot\System32;$env:SystemRoot"
    $icon = Join-Path $projectRoot 'src/jabal/assets/jabal.ico'
    & (Join-Path $venvScripts 'pyinstaller.exe') --noconfirm --clean --windowed --name JABAL-Studio --paths "$projectRoot/src" --icon $icon --version-file "$releaseAssets/version-info.txt" --distpath "$projectRoot/dist/$version" --workpath "$releaseBuild/pyinstaller" --specpath $releaseBuild --add-data "$icon;jabal/assets" --add-data "$projectRoot/src/jabal/assets/backgrounds;jabal/assets/backgrounds" --collect-all imageio_ffmpeg --hidden-import PySide6.QtMultimedia --exclude-module pytest --exclude-module PySide6.QtWebEngineCore --exclude-module PySide6.QtWebEngineWidgets --exclude-module PySide6.QtPdf --add-data "$projectRoot/LICENSE;." --add-data "$projectRoot/README.md;docs" --add-data "$projectRoot/CHANGELOG.md;docs" --add-data "$projectRoot/docs/THIRD_PARTY.md;docs" --add-data "$releaseAssets/licenses;licenses" --add-data "$releaseAssets/build-info.json;docs" --add-data "$releaseAssets/ffmpeg-version.txt;docs" --add-data "$projectRoot/assets/fonts;assets/fonts" "$projectRoot/run.py"
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
} finally {
    $env:PATH = $originalPath
}
$bundle = Join-Path $projectRoot "dist\$version\JABAL-Studio"
if (Test-Path -LiteralPath (Join-Path $bundle '_internal\icuuc.dll')) { throw 'Unsafe ICU DLL bundled; inspect PATH and rebuild' }
Write-Output "Built $bundle"
