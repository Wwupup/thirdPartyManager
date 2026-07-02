#!/usr/bin/env python3
"""Build and install Eclipse Paho MQTT C++ 1.6.0 (cross-platform).

Uses pre-installed eclipse-paho-mqtt-c (PAHO_WITH_MQTT_C=OFF) and OpenSSL (PAHO_WITH_SSL=ON).
Build Paho C first: eclipse-paho_paho.mqtt.c-1.3.16-build.py

Windows: Visual Studio 2022, x64 host.
macOS:   Apple Clang (Xcode Command Line Tools), native arch.
"""

import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'paho.mqtt.cpp-1.6.0'
SRC = ROOT / 'source' / PROJ_NAME

PAHO_C_PROJ_NAME = 'eclipse-paho_paho.mqtt.c-1.3.16'

COMMON_OPTIONS = [
    '-DPAHO_WITH_MQTT_C=OFF',
    '-DPAHO_BUILD_SHARED=ON',
    '-DPAHO_BUILD_STATIC=ON',
    '-DPAHO_WITH_SSL=ON',
    '-DPAHO_BUILD_TESTS=OFF',
    '-DPAHO_BUILD_EXAMPLES=OFF',
    '-DPAHO_BUILD_DOCUMENTATION=OFF',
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

    paho_c_release = ROOT / 'lib' / PAHO_C_PROJ_NAME / f'{tag}-release'
    paho_c_debug = ROOT / 'lib' / PAHO_C_PROJ_NAME / f'{tag}-debug'

    paho_c_config = paho_c_release / 'lib' / 'cmake' / 'eclipse-paho-mqtt-c' / 'eclipse-paho-mqtt-cConfig.cmake'
    if not paho_c_config.is_file():
        sys.exit(
            f'Paho C CMake package not found: {paho_c_config}\n'
            f'Build and install Paho C first: eclipse-paho_paho.mqtt.c-1.3.16-build.py'
        )

    openssl_root = _get_openssl_root()

    build_dir.mkdir(parents=True, exist_ok=True)

    cmake_prefix_path = f'{paho_c_release};{paho_c_debug}'

    args = [
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DOPENSSL_ROOT_DIR={openssl_root}',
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
    print(f'CMAKE_PREFIX_PATH: {cmake_prefix_path}')
    print(f'OPENSSL_ROOT_DIR: {openssl_root}')


def build_macos():
    arch = platform.machine()
    tag = f'macos-{arch}'
    lib_root = ROOT / 'lib' / PROJ_NAME
    paho_c_root = ROOT / 'lib' / PAHO_C_PROJ_NAME

    openssl_root = _get_openssl_root()

    variants = [
        ('release', 'Release', lib_root / f'{tag}-release'),
        ('debug',   'Debug',   lib_root / f'{tag}-debug'),
    ]

    for subdir, build_type, prefix in variants:
        build_dir = ROOT / 'build' / PROJ_NAME / subdir
        build_dir.mkdir(parents=True, exist_ok=True)

        cmake_prefix_path = f'{paho_c_root / f"{tag}-{subdir}"}'

        args = [
            'cmake',
            '-DCMAKE_BUILD_TYPE=' + build_type,
            f'-DOPENSSL_ROOT_DIR={openssl_root}',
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
    print(f'OPENSSL_ROOT_DIR: {openssl_root}')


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
