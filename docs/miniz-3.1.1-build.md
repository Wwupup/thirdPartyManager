# miniz 3.1.1 — 编译说明

本文档针对仓库内源码路径：`source/miniz-3.1.1/`。

miniz 是 **MIT** 授权、纯 C 的压缩库，以 **amalgamation（单文件）** 形式发行：上游只提供 `miniz.c` + `miniz.h` 两个文件，实现 zlib（RFC 1950）与 Deflate（RFC 1951）兼容的 API，另含读写 PNG 与读写/追加 ZIP 归档的接口。上游：<https://github.com/richgel999/miniz>。

> **本地新增文件**：上游对这对 amalgamation 文件**不提供构建系统**，因此 `source/miniz-3.1.1/CMakeLists.txt` 是**本仓库自己新增**的（上游仓库里的 `CMakeLists.txt`/`meson.build` 针对的是它的多文件源码树，不适用于此处的 `miniz.c`/`miniz.h`）。用上游刷新源码时请**保留该文件**。

**本包按静态单库交付。** 脚本不传 `BUILD_SHARED_LIBS`，`CMakeLists.txt` 里的 `add_library(miniz ...)` 因此取 CMake 默认值 **STATIC**，安装前缀带 `-static` 后缀。仓库内其它支持双形态的库（zlib、libpng、assimp、libtiff、Draco、OpenCV、SpoutGL 等）会同时产出静态与动态，miniz 目前**不产出 DLL**；若需要动态库，见文末「改成静+动」的说明。

---

## 1. 快速开始

### 推荐：Python 脚本（跨平台统一）

```bash
# Windows (Developer PowerShell for VS 2022)
python scripts/miniz-3.1.1-build.py

# macOS
python3 scripts/miniz-3.1.1-build.py
```

脚本自己解析仓库根（`ROOT = Path(__file__).resolve().parent.parent`），所以请在**仓库根目录**执行，不需要预先设置任何路径变量。本脚本不读取仓库外配置，无需 `thirdParty/thirdparty-config.py`。

---

## 2. Windows (VS2022 x64)

**环境要求：**

| 依赖 | 说明 |
|------|------|
| CMake | **3.16 及以上**（`source/miniz-3.1.1/CMakeLists.txt` 的 `cmake_minimum_required`） |
| Visual Studio 2022 | 工作负载：使用 C++ 的桌面开发；**x64**（编译的是 C 代码，仍需 MSVC 工具链） |
| 其它 | 无。不依赖本仓库其它库，不使用 NASM / OpenSSL 等仓库外 SDK |

在 **Developer PowerShell for VS 2022** 中操作，以便 PATH 中带 x64 的 `cl` 与相关工具。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

**目录约定：**

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\miniz-3.1.1` |
| 构建 | `{ROOT}\build\miniz-3.1.1` |
| 安装（Release 静态） | `{ROOT}\lib\miniz-3.1.1\vs2022-x64-release-static` |
| 安装（Debug 静态） | `{ROOT}\lib\miniz-3.1.1\vs2022-x64-debug-static` |

**关键编译选项：**

| 选项 | 默认 | 含义 |
|------|------|------|
| `MINIZ_NO_ARCHIVE_APIS` | `OFF` | 打开后不编译 `mz_zip_*` 归档读写接口，库体积更小。miniz 官方的「按宏裁剪」用法之一（见 `source/miniz-3.1.1/readme.md` 的 Features「Easily tuned and trimmed down by defines」）。**该宏会改变 `miniz.h` 对外声明的 API**，所以使用方必须同样定义它，见下节。 |

其余 miniz 官方裁剪宏（`MINIZ_NO_DEFLATE_APIS`、`MINIZ_NO_INFLATE_APIS`、`MINIZ_NO_STDIO`、`MINIZ_NO_TIME`、`MINIZ_NO_MALLOC`、`MINIZ_NO_ZLIB_COMPATIBLE_NAMES` 等）本仓库**未**接入向导；需要时自行给 `CMakeLists.txt` 加同名 `option()` 并按 `MINIZ_NO_ARCHIVE_APIS` 的写法 `target_compile_definitions`。

> **`MINIZ_NO_ARCHIVE_APIS=ON` 的传播**：在建树内该宏以 `PUBLIC` 方式挂到 target 上；但本包**不导出 CMake 包配置**（只装 `lib/` 与 `include/`），所以**仓库外的使用方需要自己**在编译选项中加上 `MINIZ_NO_ARCHIVE_APIS`，否则会以为归档 API 还在。

**产物：**

| 文件 | 说明 |
|------|------|
| `lib\miniz.lib` | 静态库（`miniz.c` 编译而来） |
| `include\miniz.h` | 唯一头文件 |

本包**不安装** CMake 包配置（无 `lib/cmake/...`），使用方直接把 `include` 加进包含目录、把 `miniz.lib` 加进链接输入即可。

---

## 3. macOS

**环境要求：**

| 依赖 | 说明 |
|------|------|
| Xcode Command Line Tools | `xcode-select --install` |
| CMake | 3.16+，`brew install cmake` |
| Python 3 | macOS 自带 |

**目录约定：** 源码 `{ROOT}/source/miniz-3.1.1`；构建 `{ROOT}/build/miniz-3.1.1/{release,debug}`；安装 `{ROOT}/lib/miniz-3.1.1/macos-{arch}-{release,debug}-static`，其中 `{arch}` 为 `arm64` 或 `x86_64`。

**产物：** `lib/libminiz.a` 与 `include/miniz.h`（Debug 库名同为 `libminiz.a`，故 Release / Debug 分前缀安装）。

---

## 4. 等价手工命令（可复制粘贴）

在仓库根目录执行（路径按需替换）：

```powershell
cmake -G "Visual Studio 17 2022" -A x64 `
      -S source/miniz-3.1.1 -B build/miniz-3.1.1 `
      -DCMAKE_INSTALL_PREFIX=<仓库根>/lib/miniz-3.1.1/vs2022-x64-release-static `
      -DMINIZ_NO_ARCHIVE_APIS=OFF
cmake --build   build/miniz-3.1.1 --config Release
cmake --build   build/miniz-3.1.1 --config Debug
cmake --install build/miniz-3.1.1 --config Release
cmake --install build/miniz-3.1.1 --config Debug --prefix <仓库根>/lib/miniz-3.1.1/vs2022-x64-debug-static
```

`-DCMAKE_INSTALL_PREFIX` 必须显式传入：`CMakeLists.txt` 未设置默认前缀，否则会装到 CMake 的默认位置（`C:\Program Files\...`）。

---

## 5. 验证构建

上游未提供 `ctest` 测试目标，`source/miniz-3.1.1/examples/` 下的 `example*.c` 是独立示例，未被 `CMakeLists.txt` 纳入构建。验证方式是确认安装产物齐全：

```powershell
$p = '<仓库根>\lib\miniz-3.1.1\vs2022-x64-release-static'
Get-ChildItem "$p\lib", "$p\include" | Select-Object Name, Length
```

预期看到 `miniz.lib` 与 `miniz.h`。若把 `MINIZ_NO_ARCHIVE_APIS` 打开，可自行写一段包含 `miniz.h` 的小程序，确认 `mz_zip_*` 接口确实未参与编译（头文件在打开该宏时会隐藏这些声明）。

---

## 6. 改成「静 + 动」双形态（可选）

`CMakeLists.txt` 已具备动态库条件（`if(BUILD_SHARED_LIBS AND WIN32)` 分支会给 DLL 配 `MINIZ_EXPORT=__declspec(dllexport)`）。要同时交付静态与动态，需在脚本里拆成两个构建目录（参照 `scripts/libtiff-4.7.1-build.py` 或 `scripts/draco-1.5.7-build.py`）：

- `build/miniz-3.1.1/static`：`-DBUILD_SHARED_LIBS=OFF` → 前缀 `vs2022-x64-{release,debug}-static`（即现状）
- `build/miniz-3.1.1/shared`：`-DBUILD_SHARED_LIBS=ON` → 前缀 `vs2022-x64-{release,debug}`

`BUILD_SHARED_LIBS` 是单值开关，**不能**在同一次配置里同时产出两种形态；两个目录必须分开，且静/动安装前缀必须分开，否则静态库与导入库同为 `miniz.lib` 会互相覆盖。当前本仓库**未**做这一步，miniz 仍是静态单库。

---

## 7. 参考

- 上游仓库：<https://github.com/richgel999/miniz>（MIT；amalgamation 说明见 `source/miniz-3.1.1/readme.md` 的 Usage）
- 上游变更记录：`source/miniz-3.1.1/ChangeLog.md`
- 本地新增的构建入口：`source/miniz-3.1.1/CMakeLists.txt`（上游不提供，勿删）
- 本仓库脚本：`scripts/miniz-3.1.1-build.py`；向导配置：`scripts/wizard/miniz-3.1.1.yaml`
- 向导同步约定：`docs/WIZARD-CMAKE-SYNC.md`
