# Build and install libtiff 4.7.1 for Windows x64 (VS2022).
# libtiff chooses STATIC vs SHARED for the main "tiff" target per BUILD_SHARED_LIBS; MSVC import lib and static lib
# would both be named tiff.lib, so this script uses two configure trees (shared/static) and separate install prefixes.
# Requires zlib and libjpeg-turbo installed from this repo (see companion *-windows.md).
# Run in "Developer PowerShell for VS 2022" (x64 host).

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'libtiff-4.7.1'

$ZlibProjName = 'zlib-1.3.2'
$JpegProjName = 'libjpeg-turbo-3.1.4.1'
$ZlibPrefix = ((Join-Path $Root "lib\$ZlibProjName\vs2022-x64-release") -replace '\\', '/')
$ZlibPrefixDebug = ((Join-Path $Root "lib\$ZlibProjName\vs2022-x64-debug") -replace '\\', '/')
$JpegPrefix = ((Join-Path $Root "lib\$JpegProjName\vs2022-x64-release") -replace '\\', '/')
$JpegPrefixDebug = ((Join-Path $Root "lib\$JpegProjName\vs2022-x64-debug") -replace '\\', '/')

$Src = Join-Path $Root "source\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')
$PrefixStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release-static") -replace '\\', '/')
$PrefixDebugStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug-static") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

$zlibReleaseDir = Join-Path $Root "lib\$ZlibProjName\vs2022-x64-release"
if (-not (Test-Path -LiteralPath $zlibReleaseDir)) {
    Write-Warning "Zlib Release install not found: $zlibReleaseDir — build zlib first (zlib-1.3.2-build.ps1)."
}
$jpegReleaseDir = Join-Path $Root "lib\$JpegProjName\vs2022-x64-release"
if (-not (Test-Path -LiteralPath $jpegReleaseDir)) {
    Write-Warning "libjpeg-turbo Release install not found: $jpegReleaseDir — build libjpeg-turbo first (libjpeg-turbo-3.1.4.1-build.ps1)."
}

# CMAKE_PREFIX_PATH: Release+Debug for both deps so FindZLIB/FindJPEG resolve per-config on VS generators.
$cmakePrefixPath = "$ZlibPrefix;$ZlibPrefixDebug;$JpegPrefix;$JpegPrefixDebug"

function Invoke-LibtiffBuild {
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
        "-DCMAKE_PREFIX_PATH=$cmakePrefixPath",
        '-Dzlib=ON',
        '-Djpeg=ON',
        '-Dtiff-docs=OFF',
        '-Dtiff-deprecated=OFF',
        '-Dlibdeflate=OFF',
        '-Dlerc=OFF',
        '-Djbig=OFF',
        '-Dlzma=OFF',
        '-Dzstd=OFF',
        '-Dwebp=OFF',
        '-Dold-jpeg=OFF',
        '-Dtiff-opengl=OFF',
        '-Dfatal-warnings=OFF',
        '-Dextra-warnings=OFF',
        '-Dtiff-tools=ON',
        '-Dtiff-tests=OFF',
        '-Dtiff-contrib=OFF',
        '-Dtiff-cxx=ON',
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

Invoke-LibtiffBuild -SubDir 'shared' -BuildSharedLibs 'ON' `
    -InstallPrefixRelease $Prefix -InstallPrefixDebug $PrefixDebug

Invoke-LibtiffBuild -SubDir 'static' -BuildSharedLibs 'OFF' `
    -InstallPrefixRelease $PrefixStatic -InstallPrefixDebug $PrefixDebugStatic

Write-Host "Done."
Write-Host "Build (shared):  $(Join-Path $Root "build\$ProjName\shared")"
Write-Host "Build (static):  $(Join-Path $Root "build\$ProjName\static")"
Write-Host "Install shared Release/Debug: $Prefix / $PrefixDebug"
Write-Host "Install static Release/Debug: $PrefixStatic / $PrefixDebugStatic"
