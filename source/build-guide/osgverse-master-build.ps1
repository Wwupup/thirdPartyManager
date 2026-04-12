# Build and install osgVerse (osgverse-master) for Windows x64 (VS2022).
# Uses in-repo zlib/libpng/libjpeg-turbo/freetype prefixes (VERSE_BUILD_3RDPARTIES=OFF),
# OpenSceneGraph dual-prefix installs, and Draco from lib/draco-1.5.7 (shared) with osgVerse naming.
# Run in "Developer PowerShell for VS 2022" (x64 host).

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'osgverse-master'

$Src = Join-Path $Root "source\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

# In-repo dependency prefixes (same layout as OpenSceneGraph-3.6.5-build.ps1)
$freetypeRelease = Join-Path $Root 'lib\freetype\vs2022-x64-release'
$freetypeDebug = Join-Path $Root 'lib\freetype\vs2022-x64-debug'
$libpngRelease = Join-Path $Root 'lib\libpng-1.6.56\vs2022-x64-release'
$libpngDebug = Join-Path $Root 'lib\libpng-1.6.56\vs2022-x64-debug'
$zlibRelease = Join-Path $Root 'lib\zlib-1.3.2\vs2022-x64-release'
$zlibDebug = Join-Path $Root 'lib\zlib-1.3.2\vs2022-x64-debug'
$jpegRelease = Join-Path $Root 'lib\libjpeg-turbo-3.1.4.1\vs2022-x64-release'
$jpegDebug = Join-Path $Root 'lib\libjpeg-turbo-3.1.4.1\vs2022-x64-debug'

$osgRelease = Join-Path $Root 'lib\OpenSceneGraph-3.6.5\vs2022-x64-release'
$osgDebug = Join-Path $Root 'lib\OpenSceneGraph-3.6.5\vs2022-x64-debug'

$dracoRelease = Join-Path $Root 'lib\draco-1.5.7\vs2022-x64-release'
$dracoDebug = Join-Path $Root 'lib\draco-1.5.7\vs2022-x64-debug'

# Parent folder whose child is "x64/..." for osgVerse FIND_* under THIRDPARTY_ROOT (VERSE_3RDPARTY_PATH/x64)
$VerseThirdPartyStub = Join-Path $Root "lib\$ProjName-osgverse-deps"

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

$required = @(
    $freetypeRelease, $freetypeDebug,
    $libpngRelease, $libpngDebug,
    $zlibRelease, $zlibDebug,
    $jpegRelease, $jpegDebug,
    $osgRelease, $osgDebug,
    $dracoRelease, $dracoDebug
)
foreach ($p in $required) {
    if (-not (Test-Path -LiteralPath $p)) {
        Write-Error "Required path missing: $p"
    }
}

$dracoRelLib = Join-Path $dracoRelease 'lib\draco.lib'
$dracoDbgLib = Join-Path $dracoDebug 'lib\draco.lib'
if (-not (Test-Path -LiteralPath $dracoRelLib)) {
    Write-Error "Draco Release import library not found (build draco shared first): $dracoRelLib"
}
if (-not (Test-Path -LiteralPath $dracoDbgLib)) {
    Write-Error "Draco Debug import library not found: $dracoDbgLib"
}

function New-OsgVerseThirdPartyStub {
    param(
        [Parameter(Mandatory)][string] $StubRoot,
        [Parameter(Mandatory)][string] $DracoRelPrefix,
        [Parameter(Mandatory)][string] $DracoDbgPrefix
    )

    $x64 = Join-Path $StubRoot 'x64'
    $inc = Join-Path $x64 'include'
    $lib = Join-Path $x64 'lib'
    New-Item -ItemType Directory -Force -Path $inc, $lib | Out-Null

    $dracoInc = Join-Path $DracoRelPrefix 'include\draco'
    if (-not (Test-Path -LiteralPath $dracoInc)) {
        Write-Error "Draco headers not found: $dracoInc"
    }
    $dstDracoInc = Join-Path $inc 'draco'
    if (Test-Path -LiteralPath $dstDracoInc) {
        Remove-Item -LiteralPath $dstDracoInc -Recurse -Force
    }
    Copy-Item -LiteralPath $dracoInc -Destination $dstDracoInc -Recurse -Force

    $relLib = Join-Path $DracoRelPrefix 'lib\draco.lib'
    $dbgLib = Join-Path $DracoDbgPrefix 'lib\draco.lib'
    Copy-Item -LiteralPath $relLib -Destination (Join-Path $lib 'draco.lib') -Force
    Copy-Item -LiteralPath $dbgLib -Destination (Join-Path $lib 'draco_Debug.lib') -Force

    # Optional: help osgVerse FIND_DEPENDENCE(SDL2) discover SDL2 under THIRDPARTY_ROOT
    if ($ThirdParty_SDL2Root -and $ThirdParty_SDL2Root.Trim()) {
        $sdlRoot = $ThirdParty_SDL2Root.Trim().TrimEnd([char]47, [char]92)
        $sdlInc = Join-Path $sdlRoot 'include\SDL2'
        $sdlLibDir = Join-Path $sdlRoot 'lib\x64'
        if ((Test-Path -LiteralPath $sdlInc) -and (Test-Path -LiteralPath $sdlLibDir)) {
            $dstSdl = Join-Path $inc 'SDL2'
            if (Test-Path -LiteralPath $dstSdl) {
                Remove-Item -LiteralPath $dstSdl -Recurse -Force
            }
            Copy-Item -LiteralPath $sdlInc -Destination $dstSdl -Recurse -Force
            Copy-Item -Path (Join-Path $sdlLibDir '*.lib') -Destination $lib -Force -ErrorAction SilentlyContinue
        }
    }
}

function Invoke-OsgVerseConfigureBuildInstall {
    param(
        [Parameter(Mandatory)][string] $OutDir,
        [Parameter(Mandatory)][ValidateSet('Release', 'Debug')][string] $BuildKind,
        [Parameter(Mandatory)][string] $OsgPrefix,
        [Parameter(Mandatory)][string] $FreetypePrefix,
        [Parameter(Mandatory)][string] $LibpngPrefix,
        [Parameter(Mandatory)][string] $ZlibPrefix,
        [Parameter(Mandatory)][string] $JpegPrefix,
        [Parameter(Mandatory)][string] $InstallPrefix,
        [Parameter(Mandatory)][string] $Verse3rdPartyPath
    )

    $cmakePrefixPath = @(
        ($FreetypePrefix -replace '\\', '/'),
        ($LibpngPrefix -replace '\\', '/'),
        ($ZlibPrefix -replace '\\', '/'),
        ($JpegPrefix -replace '\\', '/')
    ) -join ';'

    if (-not (Test-Path -LiteralPath $OutDir)) {
        New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
    }
    Set-Location $OutDir

    $cacheFile = Join-Path $OutDir 'CMakeCache.txt'
    if (Test-Path -LiteralPath $cacheFile) {
        Remove-Item -LiteralPath $cacheFile -Force
    }
    $cmakeFiles = Join-Path $OutDir 'CMakeFiles'
    if (Test-Path -LiteralPath $cmakeFiles) {
        Remove-Item -LiteralPath $cmakeFiles -Recurse -Force
    }

    $osgRootFwd = ($OsgPrefix -replace '\\', '/')
    $stubFwd = ($Verse3rdPartyPath -replace '\\', '/')
    $instFwd = ($InstallPrefix -replace '\\', '/')

    $configTypes = if ($BuildKind -eq 'Release') { 'Release' } else { 'Debug' }

    $configureArgs = @(
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        "-DCMAKE_CONFIGURATION_TYPES=$configTypes",
        "-DCMAKE_INSTALL_PREFIX=$instFwd",
        "-DOSG_ROOT=$osgRootFwd",
        "-DVERSE_3RDPARTY_PATH=$stubFwd",
        '-DVERSE_BUILD_3RDPARTIES=OFF',
        '-DVERSE_BUILD_EXAMPLES=OFF',
        '-DVERSE_BUILD_WITH_QT=OFF',
        '-DVERSE_BUILD_EXPORTERS=OFF',
        '-DVERSE_BUILD_WITH_CUDA=OFF',
        '-DVERSE_BUILD_WITH_MUSA=OFF',
        "-DCMAKE_PREFIX_PATH=$cmakePrefixPath",
        $Src
    )

    & cmake @configureArgs
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    & cmake --build . --config $BuildKind
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    if ($BuildKind -eq 'Release') {
        & cmake --install . --config Release
    }
    else {
        & cmake --install . --config Debug
    }
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

New-OsgVerseThirdPartyStub -StubRoot $VerseThirdPartyStub -DracoRelPrefix $dracoRelease -DracoDbgPrefix $dracoDebug

$outRel = Join-Path $Root "build\$ProjName\vs2022-x64-release"
$outDbg = Join-Path $Root "build\$ProjName\vs2022-x64-debug"

Invoke-OsgVerseConfigureBuildInstall -OutDir $outRel -BuildKind 'Release' -OsgPrefix $osgRelease `
    -FreetypePrefix $freetypeRelease -LibpngPrefix $libpngRelease -ZlibPrefix $zlibRelease -JpegPrefix $jpegRelease `
    -InstallPrefix $Prefix -Verse3rdPartyPath $VerseThirdPartyStub

Invoke-OsgVerseConfigureBuildInstall -OutDir $outDbg -BuildKind 'Debug' -OsgPrefix $osgDebug `
    -FreetypePrefix $freetypeDebug -LibpngPrefix $libpngDebug -ZlibPrefix $zlibDebug -JpegPrefix $jpegDebug `
    -InstallPrefix $PrefixDebug -Verse3rdPartyPath $VerseThirdPartyStub

Write-Host 'Done.'
Write-Host "osgVerse stub (Draco + optional SDL2 for FIND): $VerseThirdPartyStub"
Write-Host "CMake build Release: $outRel"
Write-Host "CMake build Debug:   $outDbg"
Write-Host "Install Release: $Prefix"
Write-Host "Install Debug:   $PrefixDebug"
