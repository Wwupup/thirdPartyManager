# Build and install FreeType 2.14.3 for Windows x64 (VS2022).
# FreeType builds either shared or static per CMake configure; this script runs both.
# Run in "Developer PowerShell for VS 2022" (x64 host).

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'freetype'

$Src = Join-Path $Root "source\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')
$PrefixStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release-static") -replace '\\', '/')
$PrefixDebugStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug-static") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

function Invoke-FreeTypeBuild {
    param(
        [Parameter(Mandatory)]
        [string] $SubDir,
        [Parameter(Mandatory)]
        [ValidateSet('ON', 'OFF')]
        [string] $BuildSharedLibs,
        [Parameter(Mandatory)]
        [string] $InstallPrefixRelease,
        [Parameter(Mandatory)]
        [string] $InstallPrefixDebug
    )

    $out = Join-Path $Root "build\$ProjName\$SubDir"
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    Set-Location $out

    $configureArgs = @(
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        "-DBUILD_SHARED_LIBS=$BuildSharedLibs",
        '-DFT_DISABLE_BZIP2=ON',
        '-DFT_DISABLE_PNG=ON',
        '-DFT_DISABLE_HARFBUZZ=ON',
        '-DFT_DISABLE_BROTLI=ON',
        '-DFT_DISABLE_HVF=ON',
        '-DFT_DISABLE_ZLIB=OFF',
        '-DFT_REQUIRE_ZLIB=OFF',
        '-DFT_ENABLE_ERROR_STRINGS=ON',
        "-DCMAKE_INSTALL_PREFIX=$InstallPrefixRelease",
        $Src
    )

    & cmake @configureArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & cmake --build . --config Release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & cmake --build . --config Debug
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & cmake --install . --config Release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & cmake --install . --config Debug --prefix $InstallPrefixDebug
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Invoke-FreeTypeBuild -SubDir 'shared' -BuildSharedLibs 'ON' `
    -InstallPrefixRelease $Prefix -InstallPrefixDebug $PrefixDebug

Invoke-FreeTypeBuild -SubDir 'static' -BuildSharedLibs 'OFF' `
    -InstallPrefixRelease $PrefixStatic -InstallPrefixDebug $PrefixDebugStatic

Write-Host "Done."
Write-Host "Build (shared):  $(Join-Path $Root "build\$ProjName\shared")"
Write-Host "Build (static):  $(Join-Path $Root "build\$ProjName\static")"
Write-Host "Install shared Release/Debug: $Prefix / $PrefixDebug"
Write-Host "Install static Release/Debug: $PrefixStatic / $PrefixDebugStatic"
