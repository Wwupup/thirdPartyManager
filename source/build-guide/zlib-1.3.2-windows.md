# zlib 1.3.2 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/zlib-1.3.2`。

zlib 1.3.x 在源码根目录提供 **CMake**（`CMakeLists.txt`，要求 **CMake 3.12–3.31**）。与 libjpeg-turbo、libpng 类似：**`ZLIB_BUILD_SHARED` 与 `ZLIB_BUILD_STATIC` 可同时为 ON**，一次配置即可生成动态库与静态库。

**无额外第三方依赖**（标准 C 库即可）。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.12 及以上**（与 `CMakeLists.txt` 一致） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\zlib-1.3.2` |
| 构建 | `{ROOT}\build\zlib-1.3.2` |
| 安装 Release / Debug | `{ROOT}\lib\zlib-1.3.2\vs2022-x64-release`、`...\vs2022-x64-debug` |

### 2.1 推荐：Python 脚本（跨平台统一）

仓库内脚本：`source/build-guide/zlib-1.3.2-build.py`

```powershell
python source/build-guide/zlib-1.3.2-build.py
```

### 2.2 备选：PowerShell 脚本

仓库内另有 PowerShell 版本：`source/build-guide/zlib-1.3.2-build.ps1`

1. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\zlib-1.3.2-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.3 等价：单段 PowerShell（可复制粘贴）

```powershell
$ErrorActionPreference = 'Stop'
$Root = 'E:\projects\thirdParty'  # change if your clone path differs
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'zlib-1.3.2'
$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

& cmake '-G' 'Visual Studio 17 2022' '-A' 'x64' `
  '-DZLIB_BUILD_SHARED=ON' `
  '-DZLIB_BUILD_STATIC=ON' `
  '-DZLIB_BUILD_TESTING=OFF' `
  "-DCMAKE_INSTALL_PREFIX=$Prefix" `
  $Src

& cmake --build . --config Release
& cmake --build . --config Debug
& cmake --install . --config Release
& cmake --install . --config Debug --prefix $PrefixDebug
```

---

## 3. 关键 CMake 选项

| 选项 | 默认 | 含义 |
|------|------|------|
| `ZLIB_BUILD_SHARED` | `ON` | 构建动态库（MSVC 下输出名多为 `z`，带 `zlib1.rc` 等） |
| `ZLIB_BUILD_STATIC` | `ON` | 构建静态库（Windows 下导入/静态名为 `zs`，见上游 `OUTPUT_NAME`） |
| `ZLIB_BUILD_TESTING` | `ON` | 构建测试；本仓库脚本默认 **`OFF`** 以加快编译 |
| `ZLIB_INSTALL` | `ON` | 安装目标与 `ZLIBConfig.cmake` |
| `ZLIB_PREFIX` | `OFF` | 为符号加前缀（高级用法，默认关闭） |

MSVC 下 CMake 会为 Debug 配置设置 **`CMAKE_DEBUG_POSTFIX`** 为 `d`（例如动态库带 `d` 后缀的 `.lib`/`.dll` 命名，与上游一致）。

---

## 4. 产物说明（安装后）

安装前缀下常见内容：

- **头文件**：`include/zlib.h`、`include/zconf.h`
- **动态库**：`bin/` 下 DLL，`lib/` 下导入库（名称随配置为 `z` + 可选 `d` 后缀等）
- **静态库**：`lib/` 下 `zs` 系列（Debug 带 `d` 后缀时与动态区分）
- **CMake 包**：`lib/cmake/zlib/` 下的 `ZLIBConfig.cmake` 等，可供 `find_package(ZLIB CONFIG)` 使用

具体文件名以生成器与配置为准，可在 `build/zlib-1.3.2/Release`、`Debug` 与安装目录中核对。

---

## 5. 验证构建

若将 `ZLIB_BUILD_TESTING` 设为 `ON` 并重新配置，可在构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\zlib-1.3.2
ctest -C Release
```

---

## 6. 与其它库的配合

- **libpng** 依赖 zlib。请先按本文档完成 zlib 的安装，再编译 `libpng-1.6.56`（见 `source/build-guide/libpng-1.6.56-windows.md`）。
- libpng 的 `find_package(ZLIB)` 在本仓库脚本中通过 **`CMAKE_PREFIX_PATH`** 同时包含 zlib 的 Release 与 Debug 安装前缀，以便 Visual Studio 多配置工程正确链接对应 zlib。

---

## 7. 参考

- 上游：`source/zlib-1.3.2/README`
- 本仓库脚本：`source/build-guide/zlib-1.3.2-build.py`（跨平台）、`source/build-guide/zlib-1.3.2-build.ps1`（仅 Windows）
- macOS 编译说明：`source/build-guide/zlib-1.3.2-macos.md`
