#!/usr/bin/env python3
"""Build and install libpng 1.6.56 (cross-platform).

Requires zlib: install both Release and Debug prefixes first (see zlib-1.3.2-build.py).

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.
"""

import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'libpng-1.6.56'
SRC = ROOT / 'source' / PROJ_NAME

ZLIB_PROJ_NAME = 'zlib-1.3.2'

COMMON_OPTIONS = [
    '-DPNG_SHARED=ON',
    '-DPNG_STATIC=ON',
    '-DPNG_TESTS=OFF',
]


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True)


def build_windows():
    tag = 'vs2022-x64'
    build_dir = ROOT / 'build' / PROJ_NAME
    install_release = ROOT / 'lib' / PROJ_NAME / f'{tag}-release'
    install_debug = ROOT / 'lib' / PROJ_NAME / f'{tag}-debug'

    zlib_release = ROOT / 'lib' / ZLIB_PROJ_NAME / f'{tag}-release'
    zlib_debug = ROOT / 'lib' / ZLIB_PROJ_NAME / f'{tag}-debug'

    if not zlib_release.is_dir():
        print(f'Warning: Zlib Release install not found: {zlib_release} — build zlib first (zlib-1.3.2-build.py).')

    build_dir.mkdir(parents=True, exist_ok=True)

    cmake_prefix_path = f'{zlib_release};{zlib_debug}'

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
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

    print(f'  Release -> {install_release}')
    print(f'  Debug   -> {install_debug}')


def build_macos():
    arch = platform.machine()
    tag = f'macos-{arch}'
    lib_root = ROOT / 'lib' / PROJ_NAME
    zlib_root = ROOT / 'lib' / ZLIB_PROJ_NAME

    variants = [
        ('release', 'Release', lib_root / f'{tag}-release'),
        ('debug',   'Debug',   lib_root / f'{tag}-debug'),
    ]

    for subdir, build_type, prefix in variants:
        build_dir = ROOT / 'build' / PROJ_NAME / subdir
        build_dir.mkdir(parents=True, exist_ok=True)

        cmake_prefix_path = f'{zlib_root / f"{tag}-{subdir}"}'

        args = [
            'cmake',
            '-DCMAKE_BUILD_TYPE=' + build_type,
            f'-DCMAKE_PREFIX_PATH={cmake_prefix_path}',
            f'-DCMAKE_INSTALL_PREFIX={prefix}',
            '-S', str(SRC),
            '-B', str(build_dir),
            *COMMON_OPTIONS,
        ]
        run(args)
        run(['cmake', '--build', str(build_dir)])
        run(['cmake', '--install', str(build_dir)])

        print(f'  {build_type} -> {prefix}')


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
