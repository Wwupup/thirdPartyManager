# Machine-local dependency paths for tools and prebuilt SDKs NOT stored in this repository.
# Copy this file to thirdparty-config.ps1 in this directory (gitignored) and edit for your PC.
#
# Loaded by *-build.ps1 via: . (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
# Script comments and messages: English (repo convention).

# OpenSSL Win64 (CMake FindOpenSSL). Required when building Eclipse Paho MQTT C/C++ with PAHO_WITH_SSL=ON.
$ThirdParty_OpenSslRoot = 'E:/ThirdParty/OpenSSL-Win64'

# Optional: full path to nasm.exe if NASM is not on PATH (e.g. libjpeg-turbo SIMD). Use '' to rely on PATH.
$ThirdParty_NasmCompiler = 'E:/ThirdParty/nasm-3.01/nasm.exe'

# FFmpeg Win64 (CMake FindFFmpeg). Required when building ffmpeg-based tools.
$ThirdParty_FFmpegRoot = 'E:/ThirdParty/ffmpeg-4.4.1-full_build-shared'

# Optional: include directory that contains stdint.h for OSG FindFFmpeg on MSVC.
# If empty, build script tries to auto-detect from INCLUDE environment.
$ThirdParty_FFmpegStdIntIncludeDir = 'C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.36.32532/include'

# SDL2 Win64 (CMake FindSDL2). Required when building SDL2-based tools.
$ThirdParty_SDL2Root = 'E:/ThirdParty/SDL2-2.32.10'
