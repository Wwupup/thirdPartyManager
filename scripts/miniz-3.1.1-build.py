#!/usr/bin/env python3
"""Build and install miniz 3.1.1 (cross-platform).

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.

miniz is a single-file amalgamated library. A minimal CMakeLists.txt is
generated since the upstream release only ships miniz.c + miniz.h.
"""

import platform
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'miniz-3.1.1'
SRC = ROOT / 'source' / PROJ_NAME

CMAKE_CONTENT = '''cmake_minimum_required(VERSION 3.16)
project(miniz LANGUAGES C)

add_library(miniz STATIC miniz.c miniz.h)
target_include_directories(miniz PUBLIC "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>" "$<INSTALL_INTERFACE:include>")

install(TARGETS miniz ARCHIVE DESTINATION lib)
install(FILES miniz.h DESTINATION include)
'''


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True)


def ensure_cmake():
    cmake_file = SRC / 'CMakeLists.txt'
    if not cmake_file.exists():
        cmake_file.write_text(CMAKE_CONTENT, encoding='utf-8')
        print(f'  Generated {cmake_file}')


def build_windows():
    ensure_cmake()

    tag = 'vs2022-x64'
    build_dir = ROOT / 'build' / PROJ_NAME
    install_release = ROOT / 'lib' / PROJ_NAME / f'{tag}-release-static'
    install_debug = ROOT / 'lib' / PROJ_NAME / f'{tag}-debug-static'

    build_dir.mkdir(parents=True, exist_ok=True)

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DCMAKE_INSTALL_PREFIX={install_release}',
        '-S', str(SRC),
        '-B', str(build_dir),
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
    ensure_cmake()

    arch = platform.machine()
    tag = f'macos-{arch}'
    lib_root = ROOT / 'lib' / PROJ_NAME

    variants = [
        ('release', 'Release', lib_root / f'{tag}-release-static'),
        ('debug',   'Debug',   lib_root / f'{tag}-debug-static'),
    ]

    for subdir, build_type, prefix in variants:
        build_dir = ROOT / 'build' / PROJ_NAME / subdir
        build_dir.mkdir(parents=True, exist_ok=True)

        args = [
            'cmake',
            '-DCMAKE_BUILD_TYPE=' + build_type,
            f'-DCMAKE_INSTALL_PREFIX={prefix}',
            '-S', str(SRC),
            '-B', str(build_dir),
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
