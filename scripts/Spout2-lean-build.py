#!/usr/bin/env python3
"""Build and install Spout2-lean (Spout 2.007.011 lean fork) — Windows x64.

Spout is Windows-only: the top-level CMakeLists.txt returns early on non-WIN32.

A single CMake configure already yields both link flavours, so shared and static
builds share one build directory:
    SPOUTSDK/SpoutGL      -> Spout.dll + Spout.lib (shared), Spout_static.lib (static)
    SPOUTSDK/SpoutLibrary -> SpoutLibrary.dll + SpoutLibrary.lib (SPOUT_BUILD_LIBRARY=ON)
    SPOUTSDK/SpoutDirectX -> SpoutDX.dll + SpoutDX_static.lib (SPOUT_BUILD_SPOUTDX=ON)

Release and Debug do need separate build directories, not just separate install
prefixes: upstream installs the headers with an absolute
`DESTINATION ${CMAKE_INSTALL_PREFIX}/include/...`, which is baked in at configure
time, so `cmake --install --prefix <dir>` cannot redirect them. Each build
directory is therefore configured with its own CMAKE_INSTALL_PREFIX.

Requires Visual Studio 2022 with the "Desktop development with C++" workload.

The library is then followed by the two local verification tools in source/,
spout_sender and spout_receiver, each built against the prefix just installed.
"""

import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ_NAME = 'Spout2-lean'
SRC = ROOT / 'source' / PROJ_NAME

# Wizard-managed CMake cache variables. Keep each as a literal '-D<Id>=ON|OFF'
# string (see docs/WIZARD-CMAKE-SYNC.md) so the build wizard can rewrite it.
# Both configure calls below carry the same lines, as that document requires.
#
# SPOUT_BUILD_CMT=OFF keeps the default dynamic MSVC runtime (/MD), matching the
# other libraries in this repository. Upstream defaults it to ON, which builds
# /MT (static runtime) — only switch it ON if the consuming project does too.
COMMON_OPTIONS = [
    '-DSPOUT_BUILD_CMT=OFF',
    '-DSPOUT_BUILD_LIBRARY=ON',
    '-DSPOUT_BUILD_SPOUTDX=OFF',
    '-DSPOUT_BUILD_SPOUTDX_EXAMPLES=OFF',
]

# Verification tools built against the installed prefix (link Spout2::SpoutLibrary).
TOOLS = ['spout_sender', 'spout_receiver']


def run(cmd):
    print(f'>>> {" ".join(str(c) for c in cmd)}', flush=True)
    subprocess.run(cmd, check=True)


def build_tool(*, name, config, install_prefix):
    """Build and install one verification tool against an installed prefix."""
    src = SRC / name
    build_dir = ROOT / 'build' / PROJ_NAME / f'{name}-{config.lower()}'
    build_dir.mkdir(parents=True, exist_ok=True)

    # These configure calls carry no SPOUT_BUILD_* knobs: those set up the Spout
    # library itself, whereas each tool is a separate project that only consumes
    # the installed prefix.
    run([
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DCMAKE_PREFIX_PATH={install_prefix.as_posix()}',
        f'-DCMAKE_INSTALL_PREFIX={install_prefix.as_posix()}',
        '-S', str(src),
        '-B', str(build_dir),
    ])
    run(['cmake', '--build', str(build_dir), '--config', config])
    run(['cmake', '--install', str(build_dir), '--config', config])

    print(f'  {config} {name} -> {install_prefix / "bin"}')


def build_one(*, subdir, config, install_prefix):
    build_dir = ROOT / 'build' / PROJ_NAME / subdir
    build_dir.mkdir(parents=True, exist_ok=True)

    run([
        'cmake',
        '-G', 'Visual Studio 17 2022',
        '-A', 'x64',
        f'-DCMAKE_INSTALL_PREFIX={install_prefix.as_posix()}',
        '-S', str(SRC),
        '-B', str(build_dir),
        *COMMON_OPTIONS,
    ])
    run(['cmake', '--build', str(build_dir), '--config', config])
    run(['cmake', '--install', str(build_dir), '--config', config])

    print(f'  {config} -> {install_prefix}')

    # The tools link the library, so they come after its install.
    for name in TOOLS:
        build_tool(name=name, config=config, install_prefix=install_prefix)


def build_windows():
    tag = 'vs2022-x64'
    lib_root = ROOT / 'lib' / PROJ_NAME

    build_one(subdir='release', config='Release',
              install_prefix=lib_root / f'{tag}-release')
    build_one(subdir='debug', config='Debug',
              install_prefix=lib_root / f'{tag}-debug')


def main():
    if not SRC.is_dir():
        sys.exit(f'Source directory not found: {SRC}')

    system = platform.system()
    if system != 'Windows':
        sys.exit(f'Spout only supports Windows (this host: {system}); '
                 f'upstream CMakeLists.txt returns early on non-WIN32.')

    build_windows()

    print('Done.')
    print(f'Build:   {ROOT / "build" / PROJ_NAME}')
    print(f'Install: {ROOT / "lib" / PROJ_NAME}')


if __name__ == '__main__':
    main()
