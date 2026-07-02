#!/usr/bin/env python3
"""Build and install FreeType (cross-platform).

FreeType builds either shared or static per CMake configure; this script runs both.

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.
"""

import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'freetype'
SRC = ROOT / 'source' / PROJ_NAME

COMMON_OPTIONS = [
    '-DFT_DISABLE_BZIP2=ON',
    '-DFT_DISABLE_PNG=ON',
    '-DFT_DISABLE_HARFBUZZ=ON',
    '-DFT_DISABLE_BROTLI=ON',
    '-DFT_DISABLE_HVF=ON',
    '-DFT_DISABLE_ZLIB=OFF',
    '-DFT_REQUIRE_ZLIB=OFF',
    '-DFT_ENABLE_ERROR_STRINGS=ON',
]


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True)


def _build_one_windows(*, subdir, shared, install_release, install_debug):
    build_dir = ROOT / 'build' / PROJ_NAME / subdir
    build_dir.mkdir(parents=True, exist_ok=True)

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DBUILD_SHARED_LIBS={"ON" if shared else "OFF"}',
        f'-DCMAKE_INSTALL_PREFIX={install_release}',
        '-S', str(SRC),
        '-B', str(build_dir),
        *COMMON_OPTIONS,
    ]
    run(args)
    run(['cmake', '--build', str(build_dir), '--config', 'Release'])
    run(['cmake', '--build', str(build_dir), '--config', 'Debug'])
    run(['cmake', '--install', str(build_dir), '--config', 'Release'])
    run(['cmake', '--install', str(build_dir), '--config', 'Debug',
         '--prefix', str(install_debug)])

    print(f'  shared={shared}  Release -> {install_release}')
    print(f'  shared={shared}  Debug   -> {install_debug}')


def build_windows():
    tag = 'vs2022-x64'
    lib_root = ROOT / 'lib' / PROJ_NAME

    _build_one_windows(
        subdir='shared',
        shared=True,
        install_release=lib_root / f'{tag}-release',
        install_debug=lib_root / f'{tag}-debug',
    )
    _build_one_windows(
        subdir='static',
        shared=False,
        install_release=lib_root / f'{tag}-release-static',
        install_debug=lib_root / f'{tag}-debug-static',
    )


def _build_one_macos(*, subdir, shared, build_type, install_prefix):
    build_dir = ROOT / 'build' / PROJ_NAME / subdir
    build_dir.mkdir(parents=True, exist_ok=True)

    args = [
        'cmake',
        '-DCMAKE_BUILD_TYPE=' + build_type,
        f'-DBUILD_SHARED_LIBS={"ON" if shared else "OFF"}',
        f'-DCMAKE_INSTALL_PREFIX={install_prefix}',
        '-S', str(SRC),
        '-B', str(build_dir),
        *COMMON_OPTIONS,
    ]
    run(args)
    run(['cmake', '--build', str(build_dir)])
    run(['cmake', '--install', str(build_dir)])

    print(f'  shared={shared}  {build_type} -> {install_prefix}')


def build_macos():
    arch = platform.machine()
    tag = f'macos-{arch}'
    lib_root = ROOT / 'lib' / PROJ_NAME

    variants = [
        ('shared-release',  True,  'Release', lib_root / f'{tag}-release'),
        ('shared-debug',    True,  'Debug',   lib_root / f'{tag}-debug'),
        ('static-release',  False, 'Release', lib_root / f'{tag}-release-static'),
        ('static-debug',    False, 'Debug',   lib_root / f'{tag}-debug-static'),
    ]

    for subdir, shared, build_type, prefix in variants:
        _build_one_macos(
            subdir=subdir,
            shared=shared,
            build_type=build_type,
            install_prefix=prefix,
        )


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
