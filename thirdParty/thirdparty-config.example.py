# Machine-local dependency paths for tools and prebuilt SDKs NOT stored in this repository.
# Copy this file to thirdparty-config.py in this directory (gitignored) and edit for your PC.
#
# Loaded by *-build.py via: from thirdparty_load_config import config
#
# NOTE: the part after the THIRD_PARTY_ prefix must match the camelCase key each
# build script reads via config.get(...). e.g. THIRD_PARTY_FFmpegRoot -> 'FFmpegRoot'.
# thirdparty-load-config.py only strips the THIRD_PARTY_ prefix; it does not rename.

# OpenSSL Win64 (CMake FindOpenSSL). Required when building Eclipse Paho MQTT C/C++ with PAHO_WITH_SSL=ON.
THIRD_PARTY_OpensslRoot = 'E:/ThirdParty/OpenSSL-Win64'

# Optional: full path to nasm.exe if NASM is not on PATH (e.g. libjpeg-turbo SIMD). Use '' to rely on PATH.
THIRD_PARTY_NasmCompiler = 'E:/ThirdParty/nasm-3.01/nasm.exe'

# FFmpeg Win64 (CMake FindFFmpeg). Required when building the OSG ffmpeg plugin.
# IMPORTANT: use the LGPL "essentials" build, NOT the GPL "full" build.
# Download from https://github.com/GyanD/codexffmpeg/releases
THIRD_PARTY_FFmpegRoot = 'E:/ThirdParty/ffmpeg-4.4.1-essentials_build-shared'

# Optional: include directory that contains stdint.h for OSG FindFFmpeg on MSVC.
# If empty, build script tries to auto-detect from INCLUDE environment.
THIRD_PARTY_FFmpegStdIntIncludeDir = 'C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.36.32532/include'

# SDL2 Win64 (CMake FindSDL2). Required when building SDL2-based tools.
THIRD_PARTY_SDL2Root = 'E:/ThirdParty/SDL2-2.32.10'
