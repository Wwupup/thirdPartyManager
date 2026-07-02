# Machine-local dependency paths for tools and prebuilt SDKs NOT stored in this repository.
# Copy this file to thirdparty-config.py in this directory (gitignored) and edit for your PC.
#
# Loaded by *-build.py via: from thirdparty_load_config import config

# OpenSSL Win64 (CMake FindOpenSSL). Required when building Eclipse Paho MQTT C/C++ with PAHO_WITH_SSL=ON.
THIRD_PARTY_OPENSSL_ROOT = 'E:/ThirdParty/OpenSSL-Win64'

# Optional: full path to nasm.exe if NASM is not on PATH (e.g. libjpeg-turbo SIMD). Use '' to rely on PATH.
THIRD_PARTY_NASM_COMPILER = 'E:/ThirdParty/nasm-3.01/nasm.exe'

# FFmpeg Win64 (CMake FindFFmpeg). Required when building ffmpeg-based tools.
THIRD_PARTY_FFMPEG_ROOT = 'E:/ThirdParty/ffmpeg-4.4.1-full_build-shared'

# Optional: include directory that contains stdint.h for OSG FindFFmpeg on MSVC.
# If empty, build script tries to auto-detect from INCLUDE environment.
THIRD_PARTY_FFMPEG_STDINT_INCLUDE_DIR = 'C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.36.32532/include'

# SDL2 Win64 (CMake FindSDL2). Required when building SDL2-based tools.
THIRD_PARTY_SDL2_ROOT = 'E:/ThirdParty/SDL2-2.32.10'
