#!/usr/bin/env python3
"""Rebuilds ONLY the OSG FFmpeg plugin, against an already-installed OSG.

WHY THIS EXISTS

  A full OpenSceneGraph build takes tens of minutes and is not needed to change the
  plugin: `osgdb_ffmpeg.dll` is a plugin DLL that links the installed OSG's import
  libraries, so it can be compiled on its own in seconds. That turnaround is what makes
  the seek/playback work inside `src/osgPlugins/ffmpeg/` practical to iterate on.

  It never writes into the OSG install. The result goes to --out (default:
  <repo>/build/ffmpeg-plugin) as `osgPlugins-3.6.5/osgdb_ffmpeg.dll`, and can be selected
  at run time by pointing OSG_LIBRARY_PATH at the PARENT of that directory (OSG appends
  the versioned plugin directory itself). --install-to copies it over a running app's
  plugin directory instead, keeping a `.shipping-backup` of what was there.

  Note for the app side: `mapping_app`'s POST_BUILD step re-copies the plugin from the
  OSG install, so an installed plugin only survives until the next app rebuild. Run this
  again after one, or land the change in the OSG source and rebuild the install.

USAGE

  python scripts/OpenSceneGraph-3.6-ffmpeg-plugin-devloop.py --osg-dist <dist> --ffmpeg-sdk <sdk>
  python ... --install-to <app>/engine/build/Release/osgPlugins-3.6.5 --kill mapping_app.exe

  <dist> is an OSG install (include/ + lib/); <sdk> is an FFmpeg shared build with
  include/ + lib/ import libraries (see thirdparty-config.py's THIRD_PARTY_FFmpegRoot).
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGIN_DIR = "source/OpenSceneGraph-3.6/src/osgPlugins/ffmpeg"
SOURCES = ("FFmpegClocks.cpp", "FFmpegDecoderAudio.cpp", "FFmpegDecoder.cpp",
           "FFmpegDecoderVideo.cpp", "FFmpegImageStream.cpp", "FFmpegAudioStream.cpp",
           "FFmpegParameters.cpp", "ReaderWriterFFmpeg.cpp")
# System libraries the plugin's own code plus the FFmpeg import libraries pull in.
SYSTEM_LIBS = ("osgDB.lib", "osg.lib", "OpenThreads.lib",
               "avformat.lib", "avcodec.lib", "avutil.lib", "swscale.lib",
               "swresample.lib", "avdevice.lib")
DEFINES = ("USE_SWSCALE", "USE_SWRESAMPLE", "__STDC_CONSTANT_MACROS", "_CRT_SECURE_NO_WARNINGS")


def find_vcvars() -> Path:
    vswhere = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / \
        "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    if vswhere.is_file():
        out = subprocess.run([str(vswhere), "-latest", "-property", "installationPath"],
                             capture_output=True, text=True).stdout.strip()
        if out:
            candidate = Path(out) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
            if candidate.is_file():
                return candidate
    for edition in ("Community", "Professional", "Enterprise", "BuildTools"):
        candidate = Path(r"C:\Program Files\Microsoft Visual Studio\2022") / edition / \
            "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
        if candidate.is_file():
            return candidate
    raise SystemExit("vcvars64.bat not found; run this from a VS2022 x64 developer shell "
                     "or install the C++ workload")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--osg-dist", required=True,
                        help="installed OSG (the dist the app builds against)")
    parser.add_argument("--ffmpeg-sdk", required=True,
                        help="FFmpeg shared build with include/ and lib/")
    parser.add_argument("--out", default="",
                        help="output root (default: <repo>/build/ffmpeg-plugin)")
    parser.add_argument("--install-to", default="",
                        help="an app's osgPlugins-3.6.5 directory to install into")
    parser.add_argument("--source-dir", default="",
                        help="the plugin sources (default: this repo's OpenSceneGraph-3.6)")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    src = Path(args.source_dir) if args.source_dir else (repo / PLUGIN_DIR)
    osg_dist = Path(args.osg_dist).resolve()
    sdk = Path(args.ffmpeg_sdk).resolve()
    out = Path(args.out).resolve() if args.out else (repo / "build" / "ffmpeg-plugin")
    plugin_out = out / "osgPlugins-3.6.5"
    obj_dir = out / "obj"

    for label, path in (("plugin sources", src), ("OSG dist", osg_dist), ("FFmpeg SDK", sdk)):
        if not path.is_dir():
            print(f"ERROR: {label} not found: {path}")
            return 1

    plugin_out.mkdir(parents=True, exist_ok=True)
    obj_dir.mkdir(parents=True, exist_ok=True)
    dll = plugin_out / "osgdb_ffmpeg.dll"

    # The MSVC environment only reaches a child process through a shell that has run
    # vcvars64, so the compile lives in a generated batch file.
    lines = [
        "@echo off",
        f'call "{find_vcvars()}" >nul 2>&1',
        "if errorlevel 1 ( echo ERROR: vcvars64 failed & exit /b 1 )",
        f'pushd "{obj_dir}"',
        "cl /nologo /LD /O2 /EHsc /MD /W3 "
        + " ".join(f"/D{d}" for d in DEFINES)
        + f' /I"{osg_dist / "include"}" /I"{sdk / "include"}" '
        + " ".join(f'"{src / name}"' for name in SOURCES)
        + f' /Fe"{dll}"'
        + f' /link /LIBPATH:"{osg_dist / "lib"}" /LIBPATH:"{sdk / "lib"}" '
        + " ".join(SYSTEM_LIBS) + " /OPT:NOREF",
        "set RC=%errorlevel%",
        "popd",
        "exit /b %RC%",
    ]
    with tempfile.NamedTemporaryFile("w", suffix=".bat", delete=False, encoding="ascii") as handle:
        handle.write("\r\n".join(lines) + "\r\n")
        batch = handle.name
    try:
        result = subprocess.run(["cmd", "/c", batch], text=True)
    finally:
        os.unlink(batch)
    if result.returncode != 0 or not dll.is_file():
        print(f"ERROR: build failed (rc={result.returncode})")
        return 1
    print(f"built {dll}")

    if args.install_to:
        target_dir = Path(args.install_to).resolve()
        target = target_dir / "osgdb_ffmpeg.dll"
        if not target.is_file():
            print(f"ERROR: nothing to replace at {target}")
            return 1
        backup = target.with_name("osgdb_ffmpeg.dll.last-install")
        shutil.copy2(target, backup)
        shutil.copy2(dll, target)
        print(f"installed into {target} (previous copy kept at {backup})")
        print("NOTE: the app's own build re-copies this from the OSG install; rerun after "
              "a mapping_app rebuild.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
