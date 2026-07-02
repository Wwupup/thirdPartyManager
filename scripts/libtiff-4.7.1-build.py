#!/usr/bin/env python3
"""Build and install libtiff 4.7.1 (cross-platform).

libtiff chooses STATIC vs SHARED per BUILD_SHARED_LIBS; MSVC import lib
and static lib would both be named tiff.lib, so this script uses two
configure trees (shared/static) and separate install prefixes.

Requires zlib and libjpeg-turbo installed from this repo.

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.
"""

import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'libtiff-4.7.1'
SRC = ROOT / 'source' / PROJ_NAME

ZLIB_PROJ_NAME = 'zlib-1.3.2'
JPEG_PROJ_NAME = 'libjpeg-turbo-3.1.4.1'

COMMON_OPTIONS = [
    '-Dzlib=ON',
    '-Djpeg=ON',
    '-Dtiff-docs=OFF',
    '-Dtiff-deprecated=OFF',
    '-Dlibdeflate=OFF',
    '-Dlerc=OFF',
    '-Djbig=OFF',
    '-Dlzma=OFF',
    '-Dzstd=OFF',
    '-Dwebp=OFF',
    '-Dold-jpeg=OFF',
    '-Dtiff-opengl=OFF',
    '-Dfatal-warnings=OFF',
    '-Dextra-warnings=OFF',
    '-Dtiff-tools=ON',
    '-Dtiff-tests=OFF',
    '-Dtiff-contrib=OFF',
    '-Dtiff-cxx=ON',
]


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True)


def _build_one_windows(*, subdir, shared, install_release, install_debug, cmake_prefix_path):
    build_dir = ROOT / 'build' / PROJ_NAME / subdir
    build_dir.mkdir(parents=True, exist_ok=True)

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DBUILD_SHARED_LIBS={"ON" if shared else "OFF"}',
        f'-DCMAKE_PREFIX_PATH={cmake_prefix_path}',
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

    zlib_release = ROOT / 'lib' / ZLIB_PROJ_NAME / f'{tag}-release'
    zlib_debug = ROOT / 'lib' / ZLIB_PROJ_NAME / f'{tag}-debug'
    jpeg_release = ROOT / 'lib' / JPEG_PROJ_NAME / f'{tag}-release'
    jpeg_debug = ROOT / 'lib' / JPEG_PROJ_NAME / f'{tag}-debug'

    if not zlib_release.is_dir():
        print(f'Warning: Zlib Release install not found: {zlib_release} — build zlib first (zlib-1.3.2-build.py).')
    if not jpeg_release.is_dir():
        print(f'Warning: libjpeg-turbo Release install not found: {jpeg_release} — build libjpeg-turbo first (libjpeg-turbo-3.1.4.1-build.py).')

    cmake_prefix_path = f'{zlib_release};{zlib_debug};{jpeg_release};{jpeg_debug}'

    _build_one_windows(
        subdir='shared',
        shared=True,
        install_release=lib_root / f'{tag}-release',
        install_debug=lib_root / f'{tag}-debug',
        cmake_prefix_path=cmake_prefix_path,
    )
    _build_one_windows(
        subdir='static',
        shared=False,
        install_release=lib_root / f'{tag}-release-static',
        install_debug=lib_root / f'{tag}-debug-static',
        cmake_prefix_path=cmake_prefix_path,
    )


def _build_one_macos(*, subdir, shared, build_type, install_prefix, cmake_prefix_path):
    build_dir = ROOT / 'build' / PROJ_NAME / subdir
    build_dir.mkdir(parents=True, exist_ok=True)

    args = [
        'cmake',
        '-DCMAKE_BUILD_TYPE=' + build_type,
        f'-DBUILD_SHARED_LIBS={"ON" if shared else "OFF"}',
        f'-DCMAKE_PREFIX_PATH={cmake_prefix_path}',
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
    zlib_root = ROOT / 'lib' / ZLIB_PROJ_NAME
    jpeg_root = ROOT / 'lib' / JPEG_PROJ_NAME

    variants = [
        ('shared-release',  True,  'Release', lib_root / f'{tag}-release'),
        ('shared-debug',    True,  'Debug',   lib_root / f'{tag}-debug'),
        ('static-release',  False, 'Release', lib_root / f'{tag}-release-static'),
        ('static-debug',    False, 'Debug',   lib_root / f'{tag}-debug-static'),
    ]

    for subdir, shared, build_type, prefix in variants:
        variant_tag = 'release' if 'release' in subdir else 'debug'
        cmake_prefix_path = f'{zlib_root / f"{tag}-{variant_tag}"};{jpeg_root / f"{tag}-{variant_tag}"}'

        _build_one_macos(
            subdir=subdir,
            shared=shared,
            build_type=build_type,
            install_prefix=prefix,
            cmake_prefix_path=cmake_prefix_path,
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
