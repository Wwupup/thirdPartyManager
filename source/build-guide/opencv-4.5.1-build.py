#!/usr/bin/env python3
"""Build and install OpenCV 4.5.1 (cross-platform).

Windows: Visual Studio 2022, x64 host, multi-config (Release + Debug
         from one configure per shared/static).
macOS:   Apple Clang (Xcode Command Line Tools), native arch,
         single-config (separate configure per build type).

Features:
- Both shared (.dll/.dylib) and static (.lib/.a) library builds
- Auto-detection of opencv_contrib modules
- Optional NASM compiler (for SIMD) from thirdparty-config.ps1
- Optional FFmpeg (for video I/O) from thirdparty-config.ps1
"""

import os
import platform
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PROJ_NAME = 'opencv-4.5.1'
SRC = ROOT / 'source' / PROJ_NAME

COMMON_OPTIONS = [
    '-DBUILD_opencv_world=OFF',
    '-DBUILD_TESTS=OFF',
    '-DBUILD_PERF_TESTS=OFF',
    '-DBUILD_EXAMPLES=OFF',
    '-DBUILD_DOCS=OFF',
    '-DBUILD_opencv_apps=OFF',
    '-DBUILD_JAVA=OFF',
    '-DBUILD_opencv_python2=OFF',
    '-DBUILD_opencv_python3=OFF',
    '-DBUILD_WITH_STATIC_CRT=OFF',
    '-DWITH_CUDA=OFF',
    '-DWITH_IPP=OFF',
    '-DWITH_FFMPEG=ON',
    '-DBUILD_opencv_gapi=OFF',
]

CONTRIB_OPTIONS = [
    '-DBUILD_opencv_face=OFF',
    '-DBUILD_opencv_xfeatures2d=OFF',
    '-DBUILD_opencv_wechat_qrcode=OFF',
]


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}')
    subprocess.run(cmd, check=True)


def load_thirdparty_config(root):
    config_path = root / 'thirdParty' / 'thirdparty-config.ps1'
    if not config_path.is_file():
        example = root / 'thirdParty' / 'thirdparty-config.example.ps1'
        raise FileNotFoundError(
            f'Missing third-party config: {config_path}\n'
            f'Copy {example} to {config_path} and set ThirdParty_* variables.'
        )

    result = {}
    pattern = re.compile(r'^\$(ThirdParty_\w+)\s*=\s*(["\'])(.*?)\2\s*(?:#.*)?$')

    with open(config_path, 'r', encoding='utf-8') as f:
        for line in f:
            m = pattern.match(line.strip())
            if m:
                key = m.group(1).replace('ThirdParty_', '')
                val = m.group(3).strip()
                result[key] = val

    return result


def find_contrib_modules_path(root, proj_name):
    env_path = os.environ.get('OPENCV_EXTRA_MODULES_PATH', '').strip()
    if env_path:
        p = Path(env_path)
        if not p.is_dir():
            sys.exit(f'OPENCV_EXTRA_MODULES_PATH is set but path not found: {p}')
        print(f'Using extra modules path (env:OPENCV_EXTRA_MODULES_PATH): {p}')
        return str(p)

    version = None
    m = re.match(r'^opencv-(.+)$', proj_name)
    if m:
        version = m.group(1)

    source_root = root / 'source'
    exact = source_root / f'opencv_contrib-{version}' / 'modules' if version else None
    if exact and exact.is_dir():
        print(f'Using extra modules path (matched OpenCV tag): {exact}')
        return str(exact)

    candidates = sorted(source_root.glob('opencv_contrib-*/modules'))
    if not candidates:
        print('No opencv_contrib modules found (build without contrib)')
        return None

    if len(candidates) > 1:
        names = ', '.join(c.parent.name for c in candidates)
        sys.exit(
            f'Multiple opencv_contrib trees under source/: {names}. '
            f'Keep only one, or set OPENCV_EXTRA_MODULES_PATH to the desired .../modules directory.'
        )

    only = candidates[0]
    folder = only.parent.name
    if version and folder != f'opencv_contrib-{version}':
        print(f'Warning: contrib folder "{folder}" does not match main OpenCV '
              f'folder "{proj_name}". Mixed versions may fail.')

    print(f'Using extra modules path (auto: {folder}): {only}')
    return str(only)


def _add_config_args(args, config):
    nasm = config.get('NasmCompiler', '').strip()
    if nasm:
        args.append(f'-DCMAKE_ASM_NASM_COMPILER={nasm}')

    ffmpeg = config.get('FFmpegRoot', '').strip()
    if ffmpeg:
        args.append(f'-DCMAKE_PREFIX_PATH={ffmpeg}')

    contrib_path = config.get('_contrib_path')
    if contrib_path:
        args.append(f'-DOPENCV_EXTRA_MODULES_PATH={contrib_path}')
        args.extend(CONTRIB_OPTIONS)


def _build_one_windows(*, subdir, shared, install_release, install_debug, config):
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
    _add_config_args(args, config)

    run(args)
    run(['cmake', '--build', str(build_dir), '--config', 'Release', '--parallel'])
    run(['cmake', '--build', str(build_dir), '--config', 'Debug', '--parallel'])
    run(['cmake', '--install', str(build_dir), '--config', 'Release'])
    run(['cmake', '--install', str(build_dir), '--config', 'Debug',
         '--prefix', str(install_debug)])

    print(f'  shared={shared}  Release -> {install_release}')
    print(f'  shared={shared}  Debug   -> {install_debug}')


def build_windows(config):
    tag = 'vs2022-x64'
    lib_root = ROOT / 'lib' / PROJ_NAME

    print('--- shared ---')
    _build_one_windows(
        subdir='shared',
        shared=True,
        install_release=lib_root / f'{tag}-release',
        install_debug=lib_root / f'{tag}-debug',
        config=config,
    )

    print('--- static ---')
    _build_one_windows(
        subdir='static',
        shared=False,
        install_release=lib_root / f'{tag}-release-static',
        install_debug=lib_root / f'{tag}-debug-static',
        config=config,
    )


def _build_one_macos(*, subdir, shared, build_type, install_prefix, config):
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
    _add_config_args(args, config)

    run(args)
    run(['cmake', '--build', str(build_dir), '--parallel'])
    run(['cmake', '--install', str(build_dir)])

    print(f'  shared={shared}  {build_type} -> {install_prefix}')


def build_macos(config):
    arch = platform.machine()
    tag = f'macos-{arch}'
    lib_root = ROOT / 'lib' / PROJ_NAME

    variants = [
        ('shared-release', True,  'Release', lib_root / f'{tag}-release'),
        ('shared-debug',   True,  'Debug',   lib_root / f'{tag}-debug'),
        ('static-release', False, 'Release', lib_root / f'{tag}-release-static'),
        ('static-debug',   False, 'Debug',   lib_root / f'{tag}-debug-static'),
    ]

    for subdir, shared, build_type, prefix in variants:
        print(f'--- {subdir} ---')
        _build_one_macos(
            subdir=subdir,
            shared=shared,
            build_type=build_type,
            install_prefix=prefix,
            config=config,
        )


def main():
    if not SRC.is_dir():
        sys.exit(f'Source directory not found: {SRC}')

    config = load_thirdparty_config(ROOT)
    config['_contrib_path'] = find_contrib_modules_path(ROOT, PROJ_NAME)

    system = platform.system()
    if system == 'Windows':
        build_windows(config)
    elif system == 'Darwin':
        build_macos(config)
    else:
        sys.exit(f'Unsupported platform: {system} (only Windows and macOS are supported)')

    print('Done.')
    print(f'Build:   {ROOT / "build" / PROJ_NAME}')
    print(f'Install: {ROOT / "lib" / PROJ_NAME}')


if __name__ == '__main__':
    main()
