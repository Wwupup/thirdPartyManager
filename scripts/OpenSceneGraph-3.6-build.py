#!/usr/bin/env python3
"""Build and install OpenSceneGraph 3.6 (cross-platform).

Strategy: dynamic-only, GL3 profile, UTF-8 filenames, plugins/apps ON, examples OFF.

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.
"""

import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'OpenSceneGraph-3.6'
SRC = ROOT / 'source' / PROJ_NAME

COMMON_OPTIONS = [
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
]


def run(cmd, **kwargs):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True, **kwargs)


def _load_config():
    sys.path.insert(0, str(ROOT / 'thirdParty'))
    from thirdparty_load_config import config
    return config


def _check_dep_dir(path, name):
    if not path.is_dir():
        sys.exit(f'Required dependency path missing: {path} ({name})')


def _find_stdint_h(config):
    cfg_dir = config.get('FFmpegStdIntIncludeDir', '').strip()
    if cfg_dir:
        candidate = Path(cfg_dir.rstrip('/\\'))
        if not (candidate / 'stdint.h').is_file():
            sys.exit(f'Configured THIRD_PARTY_FFMPEG_STDINT_INCLUDE_DIR has no stdint.h: {candidate}')
        return str(candidate)

    include_env = os.environ.get('INCLUDE', '')
    if include_env:
        for inc_dir in include_env.split(';'):
            if not inc_dir:
                continue
            if (Path(inc_dir) / 'stdint.h').is_file():
                return str(Path(inc_dir))

    sys.exit(
        'Failed to locate stdint.h. Set THIRD_PARTY_FFMPEG_STDINT_INCLUDE_DIR in '
        'thirdParty/thirdparty-config.py or run from Developer PowerShell for VS 2022.'
    )


def build_windows():
    config = _load_config()
    tag = 'vs2022-x64'
    build_dir = ROOT / 'build' / PROJ_NAME
    install_release = ROOT / 'lib' / PROJ_NAME / f'{tag}-release'
    install_debug = ROOT / 'lib' / PROJ_NAME / f'{tag}-debug'

    # Dependency paths
    freetype_release = ROOT / 'lib' / 'freetype' / f'{tag}-release'
    freetype_debug = ROOT / 'lib' / 'freetype' / f'{tag}-debug'
    libpng_release = ROOT / 'lib' / 'libpng-1.6.56' / f'{tag}-release'
    libpng_debug = ROOT / 'lib' / 'libpng-1.6.56' / f'{tag}-debug'
    zlib_release = ROOT / 'lib' / 'zlib-1.3.2' / f'{tag}-release'
    zlib_debug = ROOT / 'lib' / 'zlib-1.3.2' / f'{tag}-debug'
    jpeg_release = ROOT / 'lib' / 'libjpeg-turbo-3.1.4.1' / f'{tag}-release'
    jpeg_debug = ROOT / 'lib' / 'libjpeg-turbo-3.1.4.1' / f'{tag}-debug'

    for p, name in [
        (freetype_release, 'freetype release'), (freetype_debug, 'freetype debug'),
        (libpng_release, 'libpng release'), (libpng_debug, 'libpng debug'),
        (zlib_release, 'zlib release'), (zlib_debug, 'zlib debug'),
        (jpeg_release, 'jpeg release'), (jpeg_debug, 'jpeg debug'),
    ]:
        _check_dep_dir(p, name)

    # FFmpeg
    ffmpeg_root = config.get('FFmpegRoot', '').strip()
    if not ffmpeg_root:
        sys.exit('Set THIRD_PARTY_FFMPEG_ROOT in thirdParty/thirdparty-config.py.')
    ffmpeg_root = ffmpeg_root.rstrip('/\\')
    if not Path(ffmpeg_root).is_dir():
        sys.exit(f'FFmpeg root path not found: {ffmpeg_root}')

    # SDL2
    sdl2_root = config.get('SDL2Root', '').strip()
    if not sdl2_root:
        sys.exit('Set THIRD_PARTY_SDL2_ROOT in thirdParty/thirdparty-config.py.')
    sdl2_root = sdl2_root.rstrip('/\\')
    if not Path(sdl2_root).is_dir():
        sys.exit(f'SDL2 root path not found: {sdl2_root}')

    sdl2_include = Path(sdl2_root) / 'include' / 'SDL2'
    sdl2_lib_main = Path(sdl2_root) / 'lib' / 'x64' / 'SDL2main.lib'
    sdl2_lib = Path(sdl2_root) / 'lib' / 'x64' / 'SDL2.lib'
    for p, name in [
        (sdl2_include, 'SDL2 include'), (sdl2_lib_main, 'SDL2main.lib'), (sdl2_lib, 'SDL2.lib')
    ]:
        if not p.exists():
            sys.exit(f'{name} not found: {p}')

    # stdint.h
    ffmpeg_stdint = _find_stdint_h(config)

    # CMAKE_PREFIX_PATH
    cmake_prefix_path = ';'.join(str(p) for p in [
        freetype_release, freetype_debug,
        libpng_release, libpng_debug,
        zlib_release, zlib_debug,
        jpeg_release, jpeg_debug,
        Path(ffmpeg_root),
        Path(sdl2_root),
    ])

    # Clear stale CMake cache
    for f in ['CMakeCache.txt', 'CMakeFiles']:
        p = build_dir / f
        if p.is_file():
            p.unlink()
        elif p.is_dir():
            shutil.rmtree(p)

    build_dir.mkdir(parents=True, exist_ok=True)

    os.environ['FFMPEG_DIR'] = str(Path(ffmpeg_root))
    os.environ['SDL2DIR'] = str(Path(sdl2_root))

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DFFMPEG_ROOT={ffmpeg_root}',
        f'-DFFMPEG_STDINT_INCLUDE_DIR={ffmpeg_stdint}',
        f'-DSDL2_INCLUDE_DIR={sdl2_include}',
        f'-DSDL2MAIN_LIBRARY={sdl2_lib_main}',
        f'-DSDL2_LIBRARY_TEMP={sdl2_lib}',
        f'-DSDL2_LIBRARY={sdl2_lib_main};{sdl2_lib}',
        f'-DCMAKE_PREFIX_PATH={cmake_prefix_path}',
        f'-DCMAKE_INSTALL_PREFIX={install_release}',
        '-S', str(SRC),
        '-B', str(build_dir),
        *COMMON_OPTIONS,
    ]
    run(args)

    # Verify required dependencies in CMake cache
    cache_file = build_dir / 'CMakeCache.txt'
    if not cache_file.is_file():
        sys.exit(f'CMakeCache.txt not found after configure: {cache_file}')

    required_patterns = [
        r'^FREETYPE_LIBRARY_RELEASE:FILEPATH=.+$',
        r'^FREETYPE_LIBRARY_DEBUG:FILEPATH=.+$',
        r'^ZLIB_LIBRARY_RELEASE:FILEPATH=.+$',
        r'^ZLIB_LIBRARY_DEBUG:FILEPATH=.+$',
        r'^PNG_PNG_INCLUDE_DIR:PATH=.+$',
        r'^JPEG_INCLUDE_DIR:PATH=.+$',
        r'^JPEG_LIBRARY_RELEASE:FILEPATH=.+$',
        r'^FFMPEG_LIBAVFORMAT_LIBRARIES:FILEPATH=.+$',
        r'^FFMPEG_LIBAVCODEC_LIBRARIES:FILEPATH=.+$',
        r'^FFMPEG_LIBAVUTIL_LIBRARIES:FILEPATH=.+$',
        r'^FFMPEG_LIBAVDEVICE_LIBRARIES:FILEPATH=.+$',
        r'^FFMPEG_LIBSWRESAMPLE_LIBRARIES:FILEPATH=.+$',
        r'^SDL2_INCLUDE_DIR:PATH=.+$',
        r'^SDL2MAIN_LIBRARY:FILEPATH=.+$',
        r'^SDL2_LIBRARY:STRING=.+$',
    ]

    with open(cache_file, 'r', encoding='utf-8') as f:
        cache_content = f.read()

    for pattern in required_patterns:
        if not re.search(pattern, cache_content, re.MULTILINE):
            sys.exit(f'Required dependency cache entry missing: {pattern}')

    run(['cmake', '--build', str(build_dir), '--config', 'Release'])
    run(['cmake', '--build', str(build_dir), '--config', 'Debug'])
    run(['cmake', '--install', str(build_dir), '--config', 'Release'])
    run(['cmake', '--install', str(build_dir), '--config', 'Debug',
         '--prefix', str(install_debug)])

    print(f'  Release -> {install_release}')
    print(f'  Debug   -> {install_debug}')
    print('OPENGL_PROFILE:  GL3')
    print('OSG_USE_UTF8_FILENAME: ON')
    print(f'CMAKE_PREFIX_PATH: {cmake_prefix_path}')


def build_macos():
    sys.exit('macOS build for OpenSceneGraph is not yet implemented.')


def main():
    if not SRC.is_dir():
        sys.exit(f'Source directory not found: {SRC}')

    system = platform.system()
    if system == 'Windows':
        build_windows()
    elif system == 'Darwin':
        build_macos()
    else:
        sys.exit(f'Unsupported platform: {system}')

    print('Done.')
    print(f'Build:   {ROOT / "build" / PROJ_NAME}')
    print(f'Install: {ROOT / "lib" / PROJ_NAME}')


if __name__ == '__main__':
    main()
