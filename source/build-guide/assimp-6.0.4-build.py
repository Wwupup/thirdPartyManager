#!/usr/bin/env python3
"""Build and install Assimp 6.0.4 (cross-platform).

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.

Run from the repo root or any directory — paths are resolved relative to this script.
"""

import platform
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent.parent
PROJ_NAME = 'assimp-6.0.4'
SRC = ROOT / 'source' / PROJ_NAME

# ---- shared CMake options for all variants ----
COMMON_OPTIONS = [
    '-DASSIMP_BUILD_TESTS=OFF',
    '-DASSIMP_WARNINGS_AS_ERRORS=OFF',
    '-DASSIMP_BUILD_ASSIMP_TOOLS=OFF',
    '-DASSIMP_BUILD_SAMPLES=OFF',
]


def run(cmd, **kwargs):
    """Print and run a command, raising on failure."""
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True, **kwargs)


def build_windows():
    """Windows: multi-config VS2022 generator.

    Two build dirs (shared / static); each produces Release + Debug from one
    configure.  Debug is installed with a --prefix override.
    """
    tag = 'vs2022-x64'
    build_root = ROOT / 'build' / PROJ_NAME
    lib_root = ROOT / 'lib' / PROJ_NAME

    # shared
    _build_one_windows(
        subdir='shared',
        shared=True,
        install_release=lib_root / f'{tag}-release',
        install_debug=lib_root / f'{tag}-debug',
    )
    # static
    _build_one_windows(
        subdir='static',
        shared=False,
        install_release=lib_root / f'{tag}-release-static',
        install_debug=lib_root / f'{tag}-debug-static',
    )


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
    if not shared:
        args += [
            '-DCMAKE_POLICY_DEFAULT_CMP0091=NEW',
            '-DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded$<$<CONFIG:Debug>:Debug>',
        ]

    run(args)
    run(['cmake', '--build', str(build_dir), '--config', 'Release'])
    run(['cmake', '--build', str(build_dir), '--config', 'Debug'])
    run(['cmake', '--install', str(build_dir), '--config', 'Release'])
    run(['cmake', '--install', str(build_dir), '--config', 'Debug',
         '--prefix', str(install_debug)])

    print(f'  shared={shared}  Release -> {install_release}')
    print(f'  shared={shared}  Debug   -> {install_debug}')


def build_macos():
    """macOS: single-config generator (Unix Makefiles).

    Four build dirs; each gets CMAKE_BUILD_TYPE set at configure time.
    """
    arch = platform.machine()  # 'arm64' or 'x86_64'
    tag = f'macos-{arch}'
    build_root = ROOT / 'build' / PROJ_NAME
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


def main():
    if not SRC.is_dir():
        sys.exit(f'Source directory not found: {SRC}')

    system = platform.system()
    if system == 'Windows':
        build_windows()
    elif system == 'Darwin':
        build_macos()
    else:
        sys.exit(f'Unsupported platform: {system} (only Windows and macOS are supported)')

    print('Done.')
    print(f'Build:   {ROOT / "build" / PROJ_NAME}')
    print(f'Install: {ROOT / "lib" / PROJ_NAME}')


if __name__ == '__main__':
    main()
