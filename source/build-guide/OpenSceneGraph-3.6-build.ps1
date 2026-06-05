# Build and install OpenSceneGraph 3.6 branch for Windows x64 (VS2022).
# Strategy: dynamic-only, GL3 profile, UTF-8 filenames, plugins/apps ON, examples OFF.
# Run in "Developer PowerShell for VS 2022" (x64 host).

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'OpenSceneGraph-3.6'

$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

# Required in-repo dependencies for OSG build plan.
$freetypeRelease = Join-Path $Root 'lib\freetype\vs2022-x64-release'
$freetypeDebug = Join-Path $Root 'lib\freetype\vs2022-x64-debug'
$libpngRelease = Join-Path $Root 'lib\libpng-1.6.56\vs2022-x64-release'
$libpngDebug = Join-Path $Root 'lib\libpng-1.6.56\vs2022-x64-debug'
$zlibRelease = Join-Path $Root 'lib\zlib-1.3.2\vs2022-x64-release'
$zlibDebug = Join-Path $Root 'lib\zlib-1.3.2\vs2022-x64-debug'
$jpegRelease = Join-Path $Root 'lib\libjpeg-turbo-3.1.4.1\vs2022-x64-release'
$jpegDebug = Join-Path $Root 'lib\libjpeg-turbo-3.1.4.1\vs2022-x64-debug'

$requiredPaths = @(
    $freetypeRelease, $freetypeDebug,
    $libpngRelease, $libpngDebug,
    $zlibRelease, $zlibDebug,
    $jpegRelease, $jpegDebug
)

foreach ($path in $requiredPaths) {
    if (-not (Test-Path -LiteralPath $path)) {
        Write-Error "Required dependency path missing: $path"
    }
}

if (-not $ThirdParty_FFmpegRoot -or -not $ThirdParty_FFmpegRoot.Trim()) {
    Write-Error "Set ThirdParty_FFmpegRoot in thirdParty/thirdparty-config.ps1."
}
if (-not $ThirdParty_SDL2Root -or -not $ThirdParty_SDL2Root.Trim()) {
    Write-Error "Set ThirdParty_SDL2Root in thirdParty/thirdparty-config.ps1."
}

$ffmpegRoot = ($ThirdParty_FFmpegRoot.Trim().TrimEnd([char]47, [char]92) -replace '\\', '/')
$sdl2Root = ($ThirdParty_SDL2Root.Trim().TrimEnd([char]47, [char]92) -replace '\\', '/')

if (-not (Test-Path -LiteralPath $ffmpegRoot)) {
    Write-Error "FFmpeg root path not found: $ffmpegRoot"
}
if (-not (Test-Path -LiteralPath $sdl2Root)) {
    Write-Error "SDL2 root path not found: $sdl2Root"
}

$sdl2IncludeDir = Join-Path $sdl2Root 'include\SDL2'
$sdl2LibMain = Join-Path $sdl2Root 'lib\x64\SDL2main.lib'
$sdl2Lib = Join-Path $sdl2Root 'lib\x64\SDL2.lib'
if (-not (Test-Path -LiteralPath $sdl2IncludeDir)) {
    Write-Error "SDL2 include path not found: $sdl2IncludeDir"
}
if (-not (Test-Path -LiteralPath $sdl2LibMain)) {
    Write-Error "SDL2 main library not found: $sdl2LibMain"
}
if (-not (Test-Path -LiteralPath $sdl2Lib)) {
    Write-Error "SDL2 library not found: $sdl2Lib"
}

$cmakePrefixPath = @(
    ($freetypeRelease -replace '\\', '/'),
    ($freetypeDebug -replace '\\', '/'),
    ($libpngRelease -replace '\\', '/'),
    ($libpngDebug -replace '\\', '/'),
    ($zlibRelease -replace '\\', '/'),
    ($zlibDebug -replace '\\', '/'),
    ($jpegRelease -replace '\\', '/'),
    ($jpegDebug -replace '\\', '/'),
    $ffmpegRoot,
    $sdl2Root
) -join ';'

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

# Avoid stale CMake cache values from previous configure runs.
$cacheFile = Join-Path $Out 'CMakeCache.txt'
$cacheDir = Join-Path $Out 'CMakeFiles'
if (Test-Path -LiteralPath $cacheFile) {
    Remove-Item -LiteralPath $cacheFile -Force
}
if (Test-Path -LiteralPath $cacheDir) {
    Remove-Item -LiteralPath $cacheDir -Recurse -Force
}

$env:FFMPEG_DIR = $ffmpegRoot.Replace('/', [char]92)
$env:SDL2DIR = $sdl2Root.Replace('/', [char]92)

$ffmpegStdIntIncludeDir = $null
if ($ThirdParty_FFmpegStdIntIncludeDir -and $ThirdParty_FFmpegStdIntIncludeDir.Trim()) {
    $candidateConfigured = ($ThirdParty_FFmpegStdIntIncludeDir.Trim().TrimEnd([char]47, [char]92) -replace '\\', '/')
    if (-not (Test-Path -LiteralPath (Join-Path $candidateConfigured 'stdint.h'))) {
        Write-Error "Configured ThirdParty_FFmpegStdIntIncludeDir has no stdint.h: $candidateConfigured"
    }
    $ffmpegStdIntIncludeDir = $candidateConfigured
} elseif ($env:INCLUDE) {
    foreach ($incDir in ($env:INCLUDE -split ';')) {
        if (-not $incDir) { continue }
        $candidate = Join-Path $incDir 'stdint.h'
        if (Test-Path -LiteralPath $candidate) {
            $ffmpegStdIntIncludeDir = ($incDir -replace '\\', '/')
            break
        }
    }
}
if (-not $ffmpegStdIntIncludeDir) {
    Write-Error "Failed to locate stdint.h. Set ThirdParty_FFmpegStdIntIncludeDir in thirdParty/thirdparty-config.ps1 or run from Developer PowerShell for VS 2022."
}

$configureArgs = @(
    '-G', 'Visual Studio 17 2022',
    '-A', 'x64',
    '-DDYNAMIC_OPENSCENEGRAPH=ON',
    '-DDYNAMIC_OPENTHREADS=ON',
    '-DBUILD_OSG_APPLICATIONS=ON',
    '-DBUILD_OSG_PLUGINS=ON',
    '-DBUILD_OSG_PLUGINS_BY_DEFAULT=ON',
    '-DBUILD_OSG_EXAMPLES=OFF',
    '-DOPENGL_PROFILE=GL3',
    '-DOSG_GL_CONTEXT_VERSION=4.5',
    '-DOSG_TEXT_USE_FONTCONFIG=OFF',
    '-DWIN32_USE_MP=ON',
    '-DOSG_USE_UTF8_FILENAME=ON',
    '-DOSG_MSVC_VERSIONED_DLL=ON',
    '-DOSG_NOTIFY_DISABLED=OFF',
    '-DOSG_USE_DEPRECATED_API=ON',
    "-DFFMPEG_ROOT=$ffmpegRoot",
    "-DFFMPEG_STDINT_INCLUDE_DIR=$ffmpegStdIntIncludeDir",
    "-DSDL2_INCLUDE_DIR=$($sdl2IncludeDir -replace '\\', '/')",
    "-DSDL2MAIN_LIBRARY=$($sdl2LibMain -replace '\\', '/')",
    "-DSDL2_LIBRARY_TEMP=$($sdl2Lib -replace '\\', '/')",
    "-DSDL2_LIBRARY=$($sdl2LibMain -replace '\\', '/');$($sdl2Lib -replace '\\', '/')",
    "-DCMAKE_PREFIX_PATH=$cmakePrefixPath",
    "-DCMAKE_INSTALL_PREFIX=$Prefix",
    $Src
)

& cmake @configureArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# Ensure configured cache detected required dependencies.
$cacheFile = Join-Path $Out 'CMakeCache.txt'
if (-not (Test-Path -LiteralPath $cacheFile)) {
    Write-Error "CMakeCache.txt not found after configure: $cacheFile"
}

$requiredCachePatterns = @(
    '^FREETYPE_LIBRARY_RELEASE:FILEPATH=.+$',
    '^FREETYPE_LIBRARY_DEBUG:FILEPATH=.+$',
    '^ZLIB_LIBRARY_RELEASE:FILEPATH=.+$',
    '^ZLIB_LIBRARY_DEBUG:FILEPATH=.+$',
    '^PNG_PNG_INCLUDE_DIR:PATH=.+$',
    '^JPEG_INCLUDE_DIR:PATH=.+$',
    '^JPEG_LIBRARY_RELEASE:FILEPATH=.+$',
    '^FFMPEG_LIBAVFORMAT_LIBRARIES:FILEPATH=.+$',
    '^FFMPEG_LIBAVCODEC_LIBRARIES:FILEPATH=.+$',
    '^FFMPEG_LIBAVUTIL_LIBRARIES:FILEPATH=.+$',
    '^FFMPEG_LIBAVDEVICE_LIBRARIES:FILEPATH=.+$',
    '^FFMPEG_LIBSWRESAMPLE_LIBRARIES:FILEPATH=.+$',
    '^SDL2_INCLUDE_DIR:PATH=.+$',
    '^SDL2MAIN_LIBRARY:FILEPATH=.+$',
    '^SDL2_LIBRARY:STRING=.+$'
)

foreach ($pattern in $requiredCachePatterns) {
    $match = Select-String -Path $cacheFile -Pattern $pattern
    if (-not $match) {
        Write-Error "Required dependency cache entry missing: $pattern"
    }
}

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
Write-Host "OPENGL_PROFILE:  GL3"
Write-Host "OSG_USE_UTF8_FILENAME: ON"
Write-Host "CMAKE_PREFIX_PATH: $cmakePrefixPath"
