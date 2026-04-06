# Build and install Eclipse Paho MQTT C 1.3.16 for Windows x64 (VS2022).
# Default: shared + static, SSL via OpenSSL (PAHO_WITH_SSL=ON).
# Run in "Developer PowerShell for VS 2022" (x64 host).
#
# Usage:
#   Set-Location E:\projects\thirdParty\source\build-guide
#   .\eclipse-paho_paho.mqtt.c-1.3.16-build.ps1

$ErrorActionPreference = 'Stop'

$Root = 'E:\projects\thirdParty'
$ProjName = 'eclipse-paho_paho.mqtt.c-1.3.16'

# OpenSSL Win64 (CMake FindOpenSSL). Override if your layout differs.
$OpenSslRoot = 'E:/ThirdParty/OpenSSL-Win64'

$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

$configureArgs = @(
    '-G', 'Visual Studio 17 2022',
    '-A', 'x64',
    '-DPAHO_BUILD_SHARED=ON',
    '-DPAHO_BUILD_STATIC=ON',
    '-DPAHO_WITH_SSL=ON',
    "-DOPENSSL_ROOT_DIR=$OpenSslRoot",
    '-DPAHO_HIGH_PERFORMANCE=ON',
    '-DPAHO_ENABLE_TESTING=OFF',
    '-DPAHO_BUILD_DOCUMENTATION=OFF',
    '-DPAHO_BUILD_SAMPLES=OFF',
    '-DPAHO_ENABLE_CPACK=OFF'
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
Write-Host "OPENSSL_ROOT_DIR used: $OpenSslRoot"
