# libpng 1.6.56 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/libpng-1.6.56`。

libpng 使用 **CMake**（要求 **3.14–4.2**，见 `CMakeLists.txt`）。官方 CMake 相关说明见 `scripts/cmake/README.md`；构建说明亦可参考源码根目录 `README`。

**与 libjpeg-turbo 类似**：**`PNG_SHARED` 与 `PNG_STATIC` 可同时为 ON**，一次配置即可同时生成动态库与静态库，无需像 Assimp 那样拆两套 build 目录。

**依赖**：**zlib** 为必需。请 **先** 按 `source/build-guide/zlib-1.3.2-windows.md`（及 `zlib-1.3.2-build.ps1`）将 zlib 安装到本仓库约定目录：`lib/zlib-1.3.2/vs2022-x64-release` 与 `lib/zlib-1.3.2/vs2022-x64-debug`。

本仓库的 `libpng-1.6.56-build.ps1` 默认设置 **`CMAKE_PREFIX_PATH`** 为上述 **两个** zlib 前缀（分号分隔），以便在 Visual Studio 多配置生成器下，`find_package(ZLIB REQUIRED)` 能同时解析 Release 与 Debug 的 `ZLIB::ZLIB`。若 zlib 安装于其它路径，请修改脚本中的 `$ZlibPrefix` / `$ZlibPrefixDebug`（或等价地传入 `-DCMAKE_PREFIX_PATH=...`）。也可单独使用 **`ZLIB_ROOT`** 指向单一前缀（仅 Release 时，Debug 配置可能链接不当，不推荐）。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.14 及以上**（与 `CMakeLists.txt` 一致） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |
| **zlib** | **必须**；推荐先编译本仓库 **`source/zlib-1.3.2`** 并安装到 `lib/zlib-1.3.2/...`（见 zlib 编译说明） |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\libpng-1.6.56` |
| 构建 | `{ROOT}\build\libpng-1.6.56` |
| 安装 Release / Debug | `{ROOT}\lib\libpng-1.6.56\vs2022-x64-release`、`...\vs2022-x64-debug` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/libpng-1.6.56-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）；若 zlib 未按默认路径安装，可改脚本中的 **`$ZlibProjName`** 或相关前缀变量。
2. 确保已执行 **`zlib-1.3.2-build.ps1`**，且 `lib/zlib-1.3.2/vs2022-x64-release` 与 `...\vs2022-x64-debug` 存在。
3. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\libpng-1.6.56-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2 等价：单段 PowerShell（可复制粘贴）

```powershell
$ErrorActionPreference = 'Stop'
$Root = 'E:\projects\thirdParty'  # change if your clone path differs
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'libpng-1.6.56'
$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

$ZlibProjName = 'zlib-1.3.2'
$ZlibPrefix = ((Join-Path $Root "lib\$ZlibProjName\vs2022-x64-release") -replace '\\', '/')
$ZlibPrefixDebug = ((Join-Path $Root "lib\$ZlibProjName\vs2022-x64-debug") -replace '\\', '/')
$CMakePrefixPath = "$ZlibPrefix;$ZlibPrefixDebug"

& cmake '-G' 'Visual Studio 17 2022' '-A' 'x64' `
  '-DPNG_SHARED=ON' `
  '-DPNG_STATIC=ON' `
  '-DPNG_TESTS=OFF' `
  "-DCMAKE_PREFIX_PATH=$CMakePrefixPath" `
  "-DCMAKE_INSTALL_PREFIX=$Prefix" `
  $Src

& cmake --build . --config Release
& cmake --build . --config Debug
& cmake --install . --config Release
& cmake --install . --config Debug --prefix $PrefixDebug
```

若 zlib 在其它目录，将 `$ZlibPrefix` / `$ZlibPrefixDebug` 改为你的前缀，或单独传入 `-DZLIB_ROOT=E:/path/to/zlib`（单前缀时请注意与 Debug/Release 运行库一致）。

---

## 3. 关键 CMake 选项

| 选项 | 默认 | 含义 |
|------|------|------|
| `PNG_SHARED` | `ON` | 构建动态库（Windows 下为 `libpng16.dll` 等） |
| `PNG_STATIC` | `ON` | 构建静态库（MSVC 下一般为 `libpng16_static.lib`） |
| `PNG_TESTS` | `ON` | 测试（本仓库脚本默认 `OFF` 以加快编译） |
| `PNG_TOOLS` | Windows 上多为 `ON` | 构建 `pngfix` 等工具 |
| `PNG_HARDWARE_OPTIMIZATIONS` | `ON` | x64 上含 Intel SSE 等优化 |
| `CMAKE_PREFIX_PATH` | — | 本仓库脚本设为 zlib 的 Release 与 Debug 安装根（分号分隔），供 `find_package(ZLIB)` |
| `ZLIB_ROOT` | — | 单一 zlib 前缀（可选；多配置时不如双前缀的 `CMAKE_PREFIX_PATH` 稳妥） |
| `PNG_DEBUG_POSTFIX` | `d` | Debug 库名后缀 |

已废弃：`PNG_BUILD_ZLIB`；请使用 `ZLIB_ROOT` 指向已有 zlib。

---

## 4. 产物说明（MSVC / 默认命名）

在构建目录的 `Release` / `Debug` 下常见：

- **动态库**：`libpng16.dll`，导入库 **`libpng16.lib`**（无 `_static` 后缀）。
- **静态库**：**`libpng16_static.lib`**（与导入库区分命名，可同时安装到同一前缀）。

头文件安装后位于 `include/libpng16/`（以实际 `CMAKE_INSTALL_INCLUDEDIR` 为准）；另有 `libpng16-config.cmake` 等供 `find_package` 使用。

---

## 5. 验证构建

若将 `PNG_TESTS` 设为 `ON` 并完成配置，可在构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\libpng-1.6.56
ctest -C Release
```

---

## 6. 参考

- **zlib（先编译）**：`source/build-guide/zlib-1.3.2-windows.md`、`source/build-guide/zlib-1.3.2-build.ps1`
- 上游：`source/libpng-1.6.56/README`、`source/libpng-1.6.56/scripts/cmake/README.md`
- 本仓库脚本：`source/build-guide/libpng-1.6.56-build.ps1`
