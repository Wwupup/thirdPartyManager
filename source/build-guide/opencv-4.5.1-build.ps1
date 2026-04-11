# Build and install OpenCV 4.5.1 for Windows x64 (VS2022).
# OpenCV honors BUILD_SHARED_LIBS only as ON or OFF per configure; this script runs shared and static installs.
# Run in "Developer PowerShell for VS 2022" (x64 host).
#
# Notes:
# - First configure may download third-party blobs (e.g. IPP, FFmpeg wrapper) if WITH_* options stay enabled.
# - Optional contrib: auto-detect source/opencv_contrib-<ver>/modules (same tag as main OpenCV preferred), or set
#   environment variable OPENCV_EXTRA_MODULES_PATH to the contrib `modules` directory (absolute path).
# - CMake feature toggles below use literal -DVAR=ON|OFF so `tools/build-wizard` Save can sync from
#   source/build-guide/wizard/opencv-4.5.1.yaml (see source/build-guide/WIZARD-CMAKE-SYNC.md).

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

function Get-OpenCvContribModulesPath {
    param(
        [Parameter(Mandatory)][string] $RepoRoot,
        [Parameter(Mandatory)][string] $MainOpenCvFolderName
    )
    $envPath = $env:OPENCV_EXTRA_MODULES_PATH
    if ($envPath -and $envPath.Trim()) {
        $p = $envPath.Trim()
        if (-not (Test-Path -LiteralPath $p)) {
            Write-Error "OPENCV_EXTRA_MODULES_PATH is set but path not found: $p"
        }
        return @{ Path = $p; Source = 'env:OPENCV_EXTRA_MODULES_PATH' }
    }

    $openCvVersion = $null
    if ($MainOpenCvFolderName -match '(?i)^opencv-(.+)$') {
        $openCvVersion = $Matches[1]
    }

    $sourceRoot = Join-Path $RepoRoot 'source'
    $exact = if ($openCvVersion) {
        Join-Path $sourceRoot "opencv_contrib-$openCvVersion\modules"
    } else { $null }

    if ($exact -and (Test-Path -LiteralPath $exact)) {
        return @{ Path = $exact; Source = 'matched OpenCV tag' }
    }

    $contribRoots = @(
        Get-ChildItem -LiteralPath $sourceRoot -Directory -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like 'opencv_contrib-*' }
    )
    $candidates = @(
        foreach ($d in $contribRoots) {
            $m = Join-Path $d.FullName 'modules'
            if (Test-Path -LiteralPath $m) { [PSCustomObject]@{ FullName = $m; Folder = $d.Name } }
        }
    )

    if ($candidates.Count -eq 0) {
        return $null
    }
    if ($candidates.Count -gt 1) {
        $names = ($candidates.Folder -join ', ')
        Write-Error "Multiple opencv_contrib trees under source/: $names. Keep only one, or set OPENCV_EXTRA_MODULES_PATH to the desired .../modules directory."
    }

    $only = $candidates[0].FullName
    $folder = $candidates[0].Folder
    if ($openCvVersion -and $folder -ne "opencv_contrib-$openCvVersion") {
        Write-Warning "Contrib folder '$folder' does not match main OpenCV folder '$MainOpenCvFolderName'. Use the same release tag for opencv and opencv_contrib (recommended: opencv_contrib-$openCvVersion); mixed versions often fail CMake or the build."
    }
    return @{ Path = $only; Source = "auto: $folder" }
}

$contribInfo = Get-OpenCvContribModulesPath -RepoRoot $Root -MainOpenCvFolderName $ProjName
$ExtraModulesArg = $null
if ($contribInfo) {
    $ExtraModulesArg = ($contribInfo.Path -replace '\\', '/')
    Write-Host "Using extra modules path ($($contribInfo.Source)): $ExtraModulesArg"
}

Write-Host 'OpenCV: maintain -D toggles via build-wizard Save (wizard YAML + this script stay aligned).'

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
        '-DBUILD_opencv_world=OFF',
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
        '-DWITH_FFMPEG=ON',
        '-DBUILD_opencv_gapi=OFF',
        $Src
    )

    if ($ExtraModulesArg) {
        $configureArgs += "-DOPENCV_EXTRA_MODULES_PATH=$ExtraModulesArg"
        # Literal ON/OFF for build-wizard sync (see WIZARD-CMAKE-SYNC.md); must match wizard YAML defaults.
        $configureArgs += '-DBUILD_opencv_face=OFF'
        $configureArgs += '-DBUILD_opencv_xfeatures2d=OFF'
        $configureArgs += '-DBUILD_opencv_wechat_qrcode=OFF'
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
