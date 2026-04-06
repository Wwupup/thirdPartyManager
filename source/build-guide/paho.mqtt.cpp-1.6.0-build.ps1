# Build and install Eclipse Paho MQTT C++ 1.6.0 for Windows x64 (VS2022).
# Uses pre-installed eclipse-paho-mqtt-c (PAHO_WITH_MQTT_C=OFF) and OpenSSL (PAHO_WITH_SSL=ON).
# Build Paho C first: eclipse-paho_paho.mqtt.c-1.3.16-build.ps1
# Run in "Developer PowerShell for VS 2022" (x64 host).
#
# Usage:
#   Set-Location <repo>\source\build-guide
#   .\paho.mqtt.cpp-1.6.0-build.ps1

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'paho.mqtt.cpp-1.6.0'
$PahoCProjName = 'eclipse-paho_paho.mqtt.c-1.3.16'

# OPENSSL_ROOT_DIR env overrides thirdParty/thirdparty-config.ps1 (e.g. CI); must match Paho C SSL build.
$OpenSslRoot = $null
if ($env:OPENSSL_ROOT_DIR -and $env:OPENSSL_ROOT_DIR.Trim()) {
    $OpenSslRoot = ($env:OPENSSL_ROOT_DIR.Trim().TrimEnd('\') -replace '\\', '/')
} elseif ($ThirdParty_OpenSslRoot -and $ThirdParty_OpenSslRoot.Trim()) {
    $OpenSslRoot = ($ThirdParty_OpenSslRoot.Trim().TrimEnd('\') -replace '\\', '/')
}
if (-not $OpenSslRoot) {
    Write-Error "OpenSSL: set ThirdParty_OpenSslRoot in thirdParty/thirdparty-config.ps1 or set environment OPENSSL_ROOT_DIR."
}

$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

$PahoCPrefix = ((Join-Path $Root "lib\$PahoCProjName\vs2022-x64-release") -replace '\\', '/')
$PahoCPrefixDebug = ((Join-Path $Root "lib\$PahoCProjName\vs2022-x64-debug") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

$pahoCConfig = Join-Path $Root "lib\$PahoCProjName\vs2022-x64-release\lib\cmake\eclipse-paho-mqtt-c\eclipse-paho-mqtt-cConfig.cmake"
if (-not (Test-Path -LiteralPath $pahoCConfig)) {
    Write-Error @"
Paho C CMake package not found: $pahoCConfig
Build and install Paho C first: eclipse-paho_paho.mqtt.c-1.3.16-build.ps1
"@
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

# CMAKE_PREFIX_PATH with both Paho C prefixes helps find_package pick Release/Debug for VS multi-config.
$cmakePrefixPath = "$PahoCPrefix;$PahoCPrefixDebug"

$configureArgs = @(
    '-G', 'Visual Studio 17 2022',
    '-A', 'x64',
    '-DPAHO_WITH_MQTT_C=OFF',
    '-DPAHO_BUILD_SHARED=ON',
    '-DPAHO_BUILD_STATIC=ON',
    '-DPAHO_WITH_SSL=ON',
    "-DOPENSSL_ROOT_DIR=$OpenSslRoot",
    "-DCMAKE_PREFIX_PATH=$cmakePrefixPath",
    '-DPAHO_BUILD_TESTS=OFF',
    '-DPAHO_BUILD_EXAMPLES=OFF',
    '-DPAHO_BUILD_DOCUMENTATION=OFF'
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
Write-Host "CMAKE_PREFIX_PATH: $cmakePrefixPath"
Write-Host "OPENSSL_ROOT_DIR: $OpenSslRoot"
