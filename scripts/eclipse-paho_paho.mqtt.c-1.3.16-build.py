#!/usr/bin/env python3
"""Build and install Eclipse Paho MQTT C 1.3.16 (cross-platform).

Default: shared + static, SSL via OpenSSL (PAHO_WITH_SSL=ON).

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.
"""

import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'eclipse-paho_paho.mqtt.c-1.3.16'
SRC = ROOT / 'source' / PROJ_NAME

COMMON_OPTIONS = [
    '-DPAHO_BUILD_SHARED=ON',
    '-DPAHO_BUILD_STATIC=ON',
    '-DPAHO_WITH_SSL=ON',
    '-DPAHO_HIGH_PERFORMANCE=ON',
    '-DPAHO_ENABLE_TESTING=OFF',
    '-DPAHO_BUILD_DOCUMENTATION=OFF',
    '-DPAHO_BUILD_SAMPLES=OFF',
    '-DPAHO_ENABLE_CPACK=OFF',
]


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True)


def _get_openssl_root():
    env_val = os.environ.get('OPENSSL_ROOT_DIR', '').strip()
    if env_val:
        return env_val.rstrip('/\\')

    sys.path.insert(0, str(ROOT / 'thirdParty'))
    from thirdparty_load_config import config
    val = config.get('OpensslRoot', '').strip()
    if val:
        return val.rstrip('/\\')

    sys.exit(
        'OpenSSL: set THIRD_PARTY_OPENSSL_ROOT in thirdParty/thirdparty-config.py '
        'or set environment OPENSSL_ROOT_DIR.'
    )


def build_windows():
    tag = 'vs2022-x64'
    build_dir = ROOT / 'build' / PROJ_NAME
    install_release = ROOT / 'lib' / PROJ_NAME / f'{tag}-release'
    install_debug = ROOT / 'lib' / PROJ_NAME / f'{tag}-debug'

    openssl_root = _get_openssl_root()

    build_dir.mkdir(parents=True, exist_ok=True)

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DOPENSSL_ROOT_DIR={openssl_root}',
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
    print(f'OPENSSL_ROOT_DIR used: {openssl_root}')


def build_macos():
    arch = platform.machine()
    tag = f'macos-{arch}'
    lib_root = ROOT / 'lib' / PROJ_NAME

    openssl_root = _get_openssl_root()

    variants = [
        ('release', 'Release', lib_root / f'{tag}-release'),
        ('debug',   'Debug',   lib_root / f'{tag}-debug'),
    ]

    for subdir, build_type, prefix in variants:
        build_dir = ROOT / 'build' / PROJ_NAME / subdir
        build_dir.mkdir(parents=True, exist_ok=True)

        args = [
            'cmake',
            '-DCMAKE_BUILD_TYPE=' + build_type,
            f'-DOPENSSL_ROOT_DIR={openssl_root}',
            f'-DCMAKE_INSTALL_PREFIX={prefix}',
            '-S', str(SRC),
            '-B', str(build_dir),
            *COMMON_OPTIONS,
        ]
        run(args)
        run(['cmake', '--build', str(build_dir)])
        run(['cmake', '--install', str(build_dir)])

        print(f'  {build_type} -> {prefix}')
    print(f'OPENSSL_ROOT_DIR used: {openssl_root}')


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
