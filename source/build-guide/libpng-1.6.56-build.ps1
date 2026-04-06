# Build and install libpng 1.6.56 for Windows x64 (VS2022).
# Requires zlib: install both Release and Debug prefixes first (see zlib-1.3.2-build.ps1).
# Run in "Developer PowerShell for VS 2022" (x64 host).

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'libpng-1.6.56'

# Zlib install layout must match this repo (same as zlib-1.3.2-build.ps1). Override paths if zlib is elsewhere.
$ZlibProjName = 'zlib-1.3.2'
$ZlibPrefix = ((Join-Path $Root "lib\$ZlibProjName\vs2022-x64-release") -replace '\\', '/')
$ZlibPrefixDebug = ((Join-Path $Root "lib\$ZlibProjName\vs2022-x64-debug") -replace '\\', '/')

$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

$zlibReleaseDir = Join-Path $Root "lib\$ZlibProjName\vs2022-x64-release"
if (-not (Test-Path -LiteralPath $zlibReleaseDir)) {
    Write-Warning "Zlib Release install not found: $zlibReleaseDir — build zlib first (zlib-1.3.2-build.ps1)."
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

# CMAKE_PREFIX_PATH with both zlib prefixes helps FindZLIB pick Release/Debug libs for VS multi-config.
$cmakePrefixPath = "$ZlibPrefix;$ZlibPrefixDebug"

$configureArgs = @(
    '-G', 'Visual Studio 17 2022',
    '-A', 'x64',
    '-DPNG_SHARED=ON',
    '-DPNG_STATIC=ON',
    '-DPNG_TESTS=OFF',
    "-DCMAKE_PREFIX_PATH=$cmakePrefixPath"
)
$configureArgs += "-DCMAKE_INSTALL_PREFIX=$Prefix"
$configureArgs += $Src

& cmake @configureArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& cmake --build . --config Release
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& cmake --build . --config Debug
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

& cmake --install . --config Release
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& cmake --install . --config Debug --prefix $PrefixDebug
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Done. Build: $Out"
Write-Host "Install Release: $Prefix"
Write-Host "Install Debug:   $PrefixDebug"
