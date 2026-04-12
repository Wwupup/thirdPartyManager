# Draco 1.5.7 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/draco-1.5.7`。

Draco 使用 **CMake**（`CMakeLists.txt` 要求 **CMake 3.12+**）。官方构建说明见源码根目录 [`BUILDING.md`](../draco-1.5.7/BUILDING.md)。

**重要（MSVC）：** 上游在 `CMakeLists.txt` 中说明：在 Windows 上 **同一次 CMake 配置无法同时产出 DLL（及导入库）与静态 `.lib`**，只能二选一。本仓库脚本通过 **`build/draco-1.5.7/shared` 与 `build/draco-1.5.7/static` 两次独立配置** 满足「动态 + 静态」约定；安装前缀分为共享库用与静态库用，避免 `draco.lib` 互相覆盖。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.12 及以上** |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64**；主库为 **C++11**（打开转码器时为 **C++17**） |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

**转码器（`DRACO_TRANSCODER_SUPPORTED`）：** 打开前需在 Draco 源码根执行 `git submodule update --init`，以拉取 `third_party`（Eigen、tinygltf 等）。本仓库默认脚本为 **OFF**，不依赖子模块即可编核心编解码库。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\draco-1.5.7` |
| 构建（动态） | `{ROOT}\build\draco-1.5.7\shared` |
| 构建（静态） | `{ROOT}\build\draco-1.5.7\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\draco-1.5.7\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\draco-1.5.7\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/draco-1.5.7-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）；脚本会自动加载。
2. 在 **Developer PowerShell for VS 2022** 中执行（将路径改为你的克隆根目录）：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\draco-1.5.7-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2 等价要点（自行执行时）

对每个构建子目录依次：`cmake` 配置 → `cmake --build`（Release 与 Debug）→ `cmake --install`（Release 到 `CMAKE_INSTALL_PREFIX`，Debug 到 `--prefix` 的 Debug 前缀）。

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到上表「动态」两个前缀。  
- **static**：`-DBUILD_SHARED_LIBS=OFF`，安装到上表「静态」两个前缀。  

源码必须在 **构建目录之外** 调用 CMake（Draco 会在源码树内构建时报错）。

---

## 3. 关键 CMake 选项

| 选项 | 说明 |
|------|------|
| `BUILD_SHARED_LIBS` | MSVC 上控制 `draco` 目标为 **SHARED** 或 **STATIC**（见上文「二选一」） |
| `DRACO_INSTALL` | 默认 `ON`；关闭则跳过 install 规则 |
| `DRACO_TESTS` | 默认 `OFF`；本脚本显式关闭以缩短时间 |
| `DRACO_FAST` | Release 下更激进优化（见 `BUILDING.md`） |
| `DRACO_TRANSCODER_SUPPORTED` | 转码器；需子模块与 C++17 |
| `DRACO_MESH_COMPRESSION` / `DRACO_POINT_CLOUD_COMPRESSION` 等 | 功能裁剪，见 `cmake/draco_options.cmake` |

更多选项见 [`BUILDING.md`](../draco-1.5.7/BUILDING.md) 与 **CMake Build Configuration** 章节。

---

## 4. 产物说明

- **动态前缀**：`bin` 下为 `draco.dll`、`draco_encoder.exe`、`draco_decoder.exe` 等；`lib` 下为导入库 `draco.lib`。  
- **静态前缀**：`lib` 下为静态库 `draco.lib`（与动态导入库同名，故须分前缀安装）。  
- **头文件与 CMake 包**：各前缀下 `include/draco/...`、`share/cmake/draco`（及 `lib/pkgconfig/draco.pc` 等，以实际安装为准）。

---

## 5. 验证构建

若在某次配置中将 `DRACO_TESTS` 设为 `ON` 并完成构建，可在对应构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\draco-1.5.7\shared
ctest -C Release
```

---

## 6. 参考

- 上游：[`BUILDING.md`](../draco-1.5.7/BUILDING.md)、[`CMakeLists.txt`](../draco-1.5.7/CMakeLists.txt)  
- 本仓库构建规范：Cursor Skill **`thirdparty-windows-build`**
