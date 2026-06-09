# Build and install Assimp 6.0.4 for Windows x64 (VS2022).
# Assimp allows only one library type per CMake configure; this script runs shared and static builds.
# Run in "Developer PowerShell for VS 2022" (x64 host).

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'assimp-6.0.4'

$Src = Join-Path $Root "source\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')
$PrefixStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release-static") -replace '\\', '/')
$PrefixDebugStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug-static") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

function Invoke-AssimpBuild {
    param(
        [Parameter(Mandatory)]
        [string] $SubDir,
        [Parameter(Mandatory)]
        [ValidateSet('ON', 'OFF')]
        [string] $BuildSharedLibs,
        [Parameter(Mandatory)]
        [string] $InstallPrefixRelease,
        [Parameter(Mandatory)]
        [string] $InstallPrefixDebug,
        [string] $MsvcRuntimeLibrary = ''
    )

    $out = Join-Path $Root "build\$ProjName\$SubDir"
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    Set-Location $out

    $configureArgs = @(
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        "-DBUILD_SHARED_LIBS=$BuildSharedLibs",
        '-DASSIMP_BUILD_TESTS=OFF',
        '-DASSIMP_WARNINGS_AS_ERRORS=OFF',
        '-DASSIMP_BUILD_ASSIMP_TOOLS=OFF',
        '-DASSIMP_BUILD_SAMPLES=OFF',
        "-DCMAKE_INSTALL_PREFIX=$InstallPrefixRelease",
        $Src
    )
    if ($MsvcRuntimeLibrary -ne '') {
        $configureArgs += '-DCMAKE_POLICY_DEFAULT_CMP0091=NEW'
        $configureArgs += "-DCMAKE_MSVC_RUNTIME_LIBRARY=$MsvcRuntimeLibrary"
    }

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

Invoke-AssimpBuild -SubDir 'shared' -BuildSharedLibs 'ON' `
    -InstallPrefixRelease $Prefix -InstallPrefixDebug $PrefixDebug

Invoke-AssimpBuild -SubDir 'static' -BuildSharedLibs 'OFF' `
    -InstallPrefixRelease $PrefixStatic -InstallPrefixDebug $PrefixDebugStatic `
    -MsvcRuntimeLibrary 'MultiThreaded$<$<CONFIG:Debug>:Debug>'

Write-Host "Done."
Write-Host "Build (shared):  $(Join-Path $Root "build\$ProjName\shared")"
Write-Host "Build (static):  $(Join-Path $Root "build\$ProjName\static")"
Write-Host "Install shared Release/Debug: $Prefix / $PrefixDebug"
Write-Host "Install static Release/Debug: $PrefixStatic / $PrefixDebugStatic"
