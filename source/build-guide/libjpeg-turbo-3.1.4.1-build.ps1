# Build and install libjpeg-turbo 3.1.4.1 for Windows x64 (VS2022).
# Run in "Developer PowerShell for VS 2022" (x64 host) so cl.exe and CMake find MSVC.
#
# Usage: adjust $ProjName if needed (or copy this script), then:
#   Set-Location <repo>\source\build-guide
#   .\libjpeg-turbo-3.1.4.1-build.ps1

$ErrorActionPreference = 'Stop'

# Repository root: parent of source/ (this script lives in source/build-guide)
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'libjpeg-turbo-3.1.4.1'

$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
# CMake accepts forward slashes; keeps paths unambiguous in logs.
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

# Optional NASM: set ThirdParty_NasmCompiler in thirdParty/thirdparty-config.ps1 if not on PATH
$NasmCompiler = $null
if ($ThirdParty_NasmCompiler -and $ThirdParty_NasmCompiler.Trim()) {
    $NasmCompiler = ($ThirdParty_NasmCompiler.Trim() -replace '\\', '/')
}

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

$configureArgs = @(
    '-G', 'Visual Studio 17 2022',
    '-A', 'x64',
    '-DENABLE_SHARED=ON',
    '-DENABLE_STATIC=ON'
)
if ($NasmCompiler) {
    $configureArgs += "-DCMAKE_ASM_NASM_COMPILER=$NasmCompiler"
}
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
