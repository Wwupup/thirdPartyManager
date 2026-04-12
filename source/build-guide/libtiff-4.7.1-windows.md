# libtiff 4.7.1 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/libtiff-4.7.1`。

libtiff 使用 **CMake**（要求 **3.10+**，见根目录 `CMakeLists.txt`）。上游变更说明与选项可参考源码内 `ChangeLog`、`README.md`。

**重要：** 主库目标 **`tiff` 在一次 CMake 配置中只能是 `SHARED` 或 `STATIC`**（由 `BUILD_SHARED_LIBS` 决定）。在 MSVC 下，共享库的 **导入库**与静态库常见同名 **`tiff.lib`**，不能安装到同一前缀而不互相覆盖。本仓库脚本因此使用 **`build/libtiff-4.7.1/shared` 与 `build/libtiff-4.7.1/static` 两次独立配置**，安装前缀分为 **动态** 与 **静态** 两套（与 `assimp-6.0.4-build.ps1` 思路一致）。

**依赖（推荐按顺序先编译）：**

1. **zlib**（Deflate、PixarLog 等）：`source/build-guide/zlib-1.3.2-windows.md`  
2. **libjpeg-turbo**（JPEG 编解码）：`source/build-guide/libjpeg-turbo-3.1.4.1-windows.md`  

脚本将 **`CMAKE_PREFIX_PATH`** 设为上述两库的 **Release 与 Debug 安装根**（分号分隔），以便 VS 多配置生成器下正确解析 `ZLIB::ZLIB` 与 `JPEG::JPEG`。若将 **`jpeg`** 设为不需要，可在向导或脚本中改为 **`OFF`**（仅当不需要 JPEG 支持时）。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.10 及以上** |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |
| **zlib** | **推荐**；默认脚本 `zlib=ON`，需能找到已安装 zlib |
| **libjpeg-turbo** | **推荐**；默认脚本 `jpeg=ON`，需能找到已安装 JPEG |

在 **Developer PowerShell for VS 2022** 中操作。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\libtiff-4.7.1` |
| 构建（动态） | `{ROOT}\build\libtiff-4.7.1\shared` |
| 构建（静态） | `{ROOT}\build\libtiff-4.7.1\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\libtiff-4.7.1\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\libtiff-4.7.1\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/libtiff-4.7.1-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）。  
2. 先完成 **zlib**、**libjpeg-turbo** 的安装（见上表默认路径）。  
3. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\libtiff-4.7.1-build.ps1
```

将 `E:\projects\thirdParty` 换为你的仓库根路径。若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`。

### 2.2 等价要点（自行执行时）

对每个构建子目录：`cmake` 配置 → `cmake --build`（Release 与 Debug）→ `cmake --install`（Release 到 `CMAKE_INSTALL_PREFIX`，Debug 到 `--prefix` 的 Debug 前缀）。

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到「动态」两个前缀。  
- **static**：`-DBUILD_SHARED_LIBS=OFF`（此时上游默认 **`tiff-static`** 为启用静态主库），安装到「静态」两个前缀。  

脚本中默认 **`CMAKE_PREFIX_PATH`** 包含 zlib 与 libjpeg-turbo 的 Release/Debug 前缀；默认关闭文档、可选编解码器（libdeflate、LERC、JBIG、LZMA、ZSTD、WebP）及 OpenGL 相关，以减少外部依赖。需要时在 `cmake` 参数中按需打开。

---

## 3. 关键 CMake 选项（摘录）

| 选项 | 说明 |
|------|------|
| `BUILD_SHARED_LIBS` | `ON`：生成 `tiff` 动态库；`OFF`：生成 `tiff` 静态库 |
| `zlib` / `jpeg` | 是否启用 zlib、libjpeg 支持（需 `find_package` 成功） |
| `tiff-tools` / `tiff-tests` / `tiff-contrib` / `tiff-docs` | 工具、测试、contrib、文档子目录 |
| `tiff-cxx` | C++ 库 **tiffxx**（Windows/MSVC 上 **tiffxx** 目标常为静态，见上游 `libtiff/CMakeLists.txt`） |
| `CMAKE_PREFIX_PATH` | 本脚本设为 zlib 与 libjpeg-turbo 的 **双前缀**（分号分隔） |

更多选项见源码 `cmake/*.cmake` 与配置阶段输出。

---

## 4. 产物说明

安装后常见内容（具体以生成结果为准）：

- **动态前缀**：`bin/tiff.dll`（及工具可执行文件）、`lib/tiff.lib`（导入库）、头文件与 **`lib/cmake/tiff/`** 下的 **`TiffConfig.cmake`** 等。  
- **静态前缀**：`lib/tiff.lib`（静态库）、头文件与 CMake 包文件。  

链接时请选择与 **Release/Debug** 及 **静/动** 需求一致的前缀；`find_package(TIFF)` 时可将 **`TIFF_ROOT`** 或 **`CMAKE_PREFIX_PATH`** 指向对应安装根。

---

## 5. 验证构建

若将 **`tiff-tests`** 设为 **`ON`** 并完成配置，可在对应构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\libtiff-4.7.1\shared
ctest -C Release
```

---

## 6. 参考

- **zlib**：`source/build-guide/zlib-1.3.2-windows.md`  
- **libjpeg-turbo**：`source/build-guide/libjpeg-turbo-3.1.4.1-windows.md`  
- **类似双目录方案**：`source/build-guide/assimp-6.0.4-windows.md`  
- 本仓库脚本：`source/build-guide/libtiff-4.7.1-build.ps1`  
- 构建向导：`source/build-guide/wizard/libtiff-4.7.1.yaml`  
