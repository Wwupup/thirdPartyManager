# OpenCV 4.5.1 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/opencv-4.5.1`。

OpenCV 使用 **CMake**（要求 **3.5.1+**；建议使用与 **Visual Studio 2022** 配套的较新 CMake）。上游构建说明见官方文档：[OpenCV: Installation in Windows](https://docs.opencv.org/4.5.1/d3/d52/tutorial_windows_install.html) 及源码中的 `platforms/winpack_*` 等说明。

**重要：** 标准选项 **`BUILD_SHARED_LIBS` 在一次 CMake 配置中只能为 ON 或 OFF**。本仓库脚本通过 **`build/opencv-4.5.1/shared` 与 `build/opencv-4.5.1/static` 两次独立配置** 满足「动态 + 静态」约定；安装前缀分为四组（共享/静态 × Release/Debug），避免同名 `.lib` 互相覆盖。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.5.1+**（建议 3.20+ 以匹配 VS2022 常用组合） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |
| **磁盘与时间** | 完整编译体量大，请预留 **数十 GB** 磁盘与 **较长** 编译时间（视 CPU 与选项而定） |
| **网络** | 本仓库脚本默认 **`-DWITH_IPP=OFF`**，减少首次配置时的自动下载；若需要 IPP 加速，请从 `opencv-4.5.1-build.ps1` 中移除该选项并接受可能的联网下载 |
| **NASM（可选）** | 部分 SIMD 路径可受益；在 `thirdParty/thirdparty-config.ps1` 中设置 **`$ThirdParty_NasmCompiler`**（见示例 `thirdparty-config.example.ps1`） |
| **FFmpeg（可选）** | 若希望 CMake 在系统/前缀中查找 FFmpeg，可设置 **`$ThirdParty_FFmpegRoot`**；脚本会传入 **`CMAKE_PREFIX_PATH`**（空则省略） |
| **opencv_contrib（可选）** | 与主源码**同一次发行 / 同 tag** 的 contrib（推荐目录名 **`source/opencv_contrib-4.5.1`**，其中含 **`modules`**）。脚本会**自动检测**并设置 **`OPENCV_EXTRA_MODULES_PATH`**；详见下文「contrib 与版本」 |
| **环境变量 `OPENCV_EXTRA_MODULES_PATH`（可选）** | 若设置，须为 contrib 下 **`modules`** 目录的**绝对路径**；脚本**优先**使用该路径，不再扫描 `source/opencv_contrib-*` |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\opencv-4.5.1` |
| contrib（可选，与主库同为 4.5.1） | `{ROOT}\source\opencv_contrib-4.5.1\modules`（由脚本自动检测或环境变量，见 2.3 节） |
| 构建（动态） | `{ROOT}\build\opencv-4.5.1\shared` |
| 构建（静态） | `{ROOT}\build\opencv-4.5.1\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\opencv-4.5.1\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\opencv-4.5.1\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/opencv-4.5.1-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）；按需填写 **`$ThirdParty_*`**（NASM、FFmpeg 等可选）。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\opencv-4.5.1-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2 等价要点（自行执行时）

对每个构建子目录依次：`cmake` 配置 → `cmake --build`（Release 与 Debug，建议加 `--parallel`）→ `cmake --install`（Release 到 `CMAKE_INSTALL_PREFIX`，Debug 到 `--prefix` 的 Debug 前缀）。

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到上表「动态」两个前缀。  
- **static**：`-DBUILD_SHARED_LIBS=OFF`，安装到上表「静态」两个前缀。  

脚本中还默认：`BUILD_opencv_world=ON`、`BUILD_TESTS`/`BUILD_PERF_TESTS`/`BUILD_EXAMPLES`/`BUILD_DOCS`/`BUILD_opencv_apps`/`BUILD_JAVA`/`BUILD_opencv_python2`/`BUILD_opencv_python3` 关闭，`BUILD_WITH_STATIC_CRT=OFF`（与常见 **`/MD`** 动态 CRT 一致），`WITH_CUDA=OFF`，`WITH_IPP=OFF`。需要时在 `opencv-4.5.1-build.ps1` 中增删 `-D...` 参数。

### 2.3 contrib 与版本（`OPENCV_EXTRA_MODULES_PATH`）

OpenCV 官方要求 **`opencv` 与 `opencv_contrib` 使用同一版本（同一 tag）**，否则 CMake 或编译阶段常出现模块缺失、API 不匹配等问题。本仓库主源码为 **4.5.1** 时，contrib 请优先使用 **`opencv_contrib-4.5.1`**（解压到 `source/opencv_contrib-4.5.1`，使存在目录 **`source/opencv_contrib-4.5.1/modules`**）。

**`opencv-4.5.1-build.ps1` 的检测顺序：**

1. 若设置了环境变量 **`OPENCV_EXTRA_MODULES_PATH`**（指向某一 contrib 下的 **`modules`** 目录的绝对路径），则**仅使用该路径**（便于 CI 或多套 contrib 切换）。  
2. 否则若存在 **`source/opencv_contrib-4.5.1/modules`**，则自动使用（与主版本一致，无额外警告）。  
3. 否则若在 **`source/`** 下**恰好只有一个**名匹配 **`opencv_contrib-*`** 的目录且其中存在 **`modules`**，则自动使用该路径；若该目录名**不是** `opencv_contrib-4.5.1`，脚本会打印 **英文警告**，提示应与主版本对齐。  
4. 若存在**多个** `source/opencv_contrib-*`，脚本会**报错退出**，避免误选；请只保留所需一套，或改用 **`OPENCV_EXTRA_MODULES_PATH`** 明确指定。

按上述布局放置 **`source/opencv_contrib-4.5.1`**（内含 **`modules`**）时，会命中第 2 步，与主库 **4.5.1** 对齐且无版本警告。若将来改用其它 tag 的 contrib，目录名仍须与主源码 OpenCV 版本一致（或仅用环境变量显式指定路径）。

自行执行 `cmake` 时，等价选项为  
`-DOPENCV_EXTRA_MODULES_PATH=<path-to-contrib>/modules`（Windows 上多个路径可用**分号**分隔，见上游说明）。

---

## 3. 关键 CMake 选项

| 选项 | 脚本默认 | 含义 |
|------|-----------|------|
| `BUILD_SHARED_LIBS` | `ON` / `OFF`（两次配置） | `ON`：生成 DLL + 导入库；`OFF`：生成静态 `.lib` |
| `BUILD_opencv_world` | `ON` | Windows 下将多数模块打入 **`opencv_world451`** 单一目标（具体版本号以生成为准），减少 DLL 数量 |
| `BUILD_WITH_STATIC_CRT` | `OFF` | `OFF`：使用动态 CRT（**/MD**），便于与其它第三方库一致 |
| `BUILD_TESTS` / `BUILD_PERF_TESTS` | `OFF` | 关闭测试以缩短构建时间 |
| `BUILD_EXAMPLES` / `BUILD_DOCS` / `BUILD_opencv_apps` | `OFF` | 关闭示例、文档、应用 |
| `BUILD_JAVA` / `BUILD_opencv_python*` | `OFF` | 避免依赖 JDK / Python 开发环境 |
| `WITH_CUDA` | `OFF` | 不探测 CUDA；若本机已装 CUDA 可自行改为 `ON` 并配置工具链 |
| `WITH_IPP` | 脚本 **`OFF`**（与 CMake 行一致） | 脚本为离线友好默认关闭；删除该行可恢复上游自动探测/下载行为 |
| `OPENCV_EXTRA_MODULES_PATH` | 由脚本按 2.3 节规则设置，或由环境变量覆盖 | contrib 额外模块路径（须指向 **`.../modules`**） |

更多选项见官方 [Configuration parameters](https://docs.opencv.org/4.5.1/db/d05/tutorial_config_reference.html) 或使用 `cmake-gui` 浏览缓存。

---

## 4. 产物说明

安装前缀下典型布局：

- **`include/opencv2/`**：公共头文件。  
- **`x64/vc17/lib`（或 `lib`）**：`.lib`（动态构建下多为 **导入库** + `opencv_world451.lib` 等；静态构建下为静态库）。  
- **`x64/vc17/bin`（或 `bin`）**：**动态构建**下的 **`opencv_world451.dll`** 等（Debug 带 **`d`** 后缀，如 `opencv_world451d.dll`）。  
- **`OpenCVConfig.cmake`**：位于 `lib/cmake/opencv4/`（具体子路径以安装结果为准），供 `find_package(OpenCV)` 使用。

**在工程中使用**：将 **`CMAKE_PREFIX_PATH`** 指向所需前缀（仅动态 / 仅静态 / 多配置分别指向对应前缀），并确保运行时 **`PATH`** 包含动态前缀下的 **`bin`**。

---

## 5. 验证构建

OpenCV 测试目标默认未构建（脚本关闭 `BUILD_TESTS`）。若自行开启 `BUILD_TESTS` 并完成构建，可在对应构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\opencv-4.5.1\shared
ctest -C Release --output-on-failure
```

（耗时与依赖较大，一般不必在首次集成时开启。）

---

## 6. 参考

- 上游安装指南：<https://docs.opencv.org/4.5.1/d3/d52/tutorial_windows_install.html>  
- contrib 源码（与主库**同 tag**）：<https://github.com/opencv/opencv_contrib/releases>（例如 **4.5.1** 与 `opencv-4.5.1` 配套）  
- 本仓库约定：根目录 `AGENTS.md`  
- 本仓库脚本：`source/build-guide/opencv-4.5.1-build.ps1`  
- 类似「双配置 + 四前缀」示例：`source/build-guide/assimp-6.0.4-windows.md`
