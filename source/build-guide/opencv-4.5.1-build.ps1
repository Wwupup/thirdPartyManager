# Build and install OpenCV 4.5.1 for Windows x64 (VS2022).
# OpenCV honors BUILD_SHARED_LIBS only as ON or OFF per configure; this script runs shared and static installs.
# Run in "Developer PowerShell for VS 2022" (x64 host).
#
# Notes:
# - First configure may download third-party blobs (e.g. IPP, FFmpeg wrapper) if WITH_* options stay enabled.
# - Optional sibling contrib tree: source/opencv_contrib-4.5.1/modules (auto-detected when present).

$ErrorActionPreference = 'Stop'

$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'opencv-4.5.1'

$Src = Join-Path $Root "source\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')
$PrefixStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release-static") -replace '\\', '/')
$PrefixDebugStatic = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug-static") -replace '\\', '/')

$NasmCompiler = $null
if ($ThirdParty_NasmCompiler -and $ThirdParty_NasmCompiler.Trim()) {
    $NasmCompiler = ($ThirdParty_NasmCompiler.Trim() -replace '\\', '/')
}

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

$ContribModules = Join-Path $Root 'source\opencv_contrib-4.5.1\modules'
$ExtraModulesArg = $null
if (Test-Path -LiteralPath $ContribModules) {
    $ExtraModulesArg = (($ContribModules -replace '\\', '/'))
    Write-Host "Using extra modules path: $ExtraModulesArg"
}

function Invoke-OpenCvBuild {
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
        "-DCMAKE_INSTALL_PREFIX=$InstallPrefixRelease",
        # Typical desktop defaults: single world target on Windows, no tests/apps/docs/python/java
        '-DBUILD_opencv_world=ON',
        '-DBUILD_TESTS=OFF',
        '-DBUILD_PERF_TESTS=OFF',
        '-DBUILD_EXAMPLES=OFF',
        '-DBUILD_DOCS=OFF',
        '-DBUILD_opencv_apps=OFF',
        '-DBUILD_JAVA=OFF',
        '-DBUILD_opencv_python2=OFF',
        '-DBUILD_opencv_python3=OFF',
        # Match dynamic MSVC runtime (/MD) for easier linking with other VS2022 deps in this repo
        '-DBUILD_WITH_STATIC_CRT=OFF',
        '-DWITH_CUDA=OFF',
        # Avoid Intel IPP auto-download on locked-down networks; remove this line if you want IPP.
        '-DWITH_IPP=OFF',
        $Src
    )

    if ($ExtraModulesArg) {
        $configureArgs += "-DOPENCV_EXTRA_MODULES_PATH=$ExtraModulesArg"
    }

    if ($NasmCompiler) {
        $configureArgs += "-DCMAKE_ASM_NASM_COMPILER=$NasmCompiler"
    }

    if ($ThirdParty_FFmpegRoot -and $ThirdParty_FFmpegRoot.Trim()) {
        $ffmpeg = ($ThirdParty_FFmpegRoot.Trim() -replace '\\', '/')
        $configureArgs += "-DCMAKE_PREFIX_PATH=$ffmpeg"
    }

    & cmake @configureArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & cmake --build . --config Release --parallel
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & cmake --build . --config Debug --parallel
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & cmake --install . --config Release
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    & cmake --install . --config Debug --prefix $InstallPrefixDebug
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

Invoke-OpenCvBuild -SubDir 'shared' -BuildSharedLibs 'ON' `
    -InstallPrefixRelease $Prefix -InstallPrefixDebug $PrefixDebug

Invoke-OpenCvBuild -SubDir 'static' -BuildSharedLibs 'OFF' `
    -InstallPrefixRelease $PrefixStatic -InstallPrefixDebug $PrefixDebugStatic

Write-Host 'Done.'
Write-Host "Build (shared):  $(Join-Path $Root "build\$ProjName\shared")"
Write-Host "Build (static):  $(Join-Path $Root "build\$ProjName\static")"
Write-Host "Install shared Release/Debug: $Prefix / $PrefixDebug"
Write-Host "Install static Release/Debug: $PrefixStatic / $PrefixDebugStatic"
