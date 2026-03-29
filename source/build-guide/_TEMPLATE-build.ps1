# Template: build and install <library> for Windows x64 (VS2022).
# Run in "Developer PowerShell for VS 2022" (x64 host).
#
# Copy this file to "<source-folder-name>-build.ps1" and fill in configure/build/install steps.

$ErrorActionPreference = 'Stop'

$Root = 'E:\projects\thirdParty'
$ProjName = 'REPLACE_WITH_SOURCE_FOLDER_NAME'

$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

# Optional tool paths (uncomment and set if not on PATH)
# $NasmCompiler = 'c:/nasm/nasm.exe'

if (-not (Test-Path -LiteralPath $Src)) {
    Write-Error "Source directory not found: $Src"
}

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

# --- Configure (example: CMake — replace with upstream options) ---
$configureArgs = @(
    '-G', 'Visual Studio 17 2022',
    '-A', 'x64'
    # '-DENABLE_SHARED=ON',
    # '-DENABLE_STATIC=ON',
)
if ($NasmCompiler) {
    $configureArgs += "-DCMAKE_ASM_NASM_COMPILER=$NasmCompiler"
}
$configureArgs += "-DCMAKE_INSTALL_PREFIX=$Prefix"
$configureArgs += $Src

& cmake @configureArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# --- Build Release + Debug ---
& cmake --build . --config Release
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& cmake --build . --config Debug
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

# --- Install (required for third-party libs in this repo) ---
& cmake --install . --config Release
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& cmake --install . --config Debug --prefix $PrefixDebug
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Done. Build: $Out"
Write-Host "Install Release: $Prefix"
Write-Host "Install Debug:   $PrefixDebug"
