# FreeType 2.14.3 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/freetype`。

FreeType 使用 **CMake**（要求 **3.12+**，见顶层 `CMakeLists.txt`）。

**重要：** `BUILD_SHARED_LIBS` 在一次配置中只能是 `ON` 或 `OFF`。本仓库脚本采用两次配置：

- `build/freetype/shared`：动态库
- `build/freetype/static`：静态库

并分别安装到不同前缀，避免 Windows 下 `.lib` 同名覆盖。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.12 及以上** |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |

脚本默认关闭 `bzip2/png/harfbuzz/brotli/hvf`，因此无需额外仓库外依赖；`zlib` 保持可选自动检测。

在 **Developer PowerShell for VS 2022** 中操作。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\freetype` |
| 构建（动态） | `{ROOT}\build\freetype\shared` |
| 构建（静态） | `{ROOT}\build\freetype\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\freetype\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\freetype\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/freetype-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）；脚本会自动加载，一般无需改 `$Root`。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\freetype-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2 等价要点（自行执行时）

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到动态库前缀。
- **static**：`-DBUILD_SHARED_LIBS=OFF`，安装到静态库前缀。
- 默认关闭：`FT_DISABLE_BZIP2/PNG/HARFBUZZ/BROTLI/HVF=ON`。
- 默认保留 `FT_DISABLE_ZLIB=OFF`，让 CMake 自动检测是否启用 zlib 支持。

---

## 3. 关键 CMake 选项

| 选项 | 说明 |
|------|------|
| `BUILD_SHARED_LIBS` | `ON` 生成 DLL，`OFF` 生成静态库 |
| `FT_DISABLE_ZLIB` | `ON` 使用内部 zlib；`OFF` 尝试使用系统 zlib |
| `FT_REQUIRE_ZLIB` | `ON` 时强制要求系统 zlib |
| `FT_DISABLE_BZIP2` | 关闭 BZip2 压缩字体支持 |
| `FT_DISABLE_PNG` | 关闭 OpenType 嵌入 PNG 支持 |
| `FT_DISABLE_HARFBUZZ` | 关闭 HarfBuzz 自动 hint 改进 |
| `FT_DISABLE_BROTLI` | 关闭 WOFF2（Brotli）支持 |
| `FT_ENABLE_ERROR_STRINGS` | 开启更可读的错误字符串 |
| `SKIP_INSTALL_HEADERS/LIBRARIES/ALL` | 控制安装阶段是否跳过某些组件 |

---

## 4. 产物说明

安装后主要内容：

- **头文件**：`include/freetype2/...`
- **库文件**：`lib` 下 `freetype` 相关 `.lib`
- **动态库构建**：`bin` 下对应 `.dll`
- **CMake 包**：`lib/cmake/freetype/`（`freetype-config.cmake` 等）

具体文件名以后缀与编译器输出为准。

---

## 5. 验证构建

FreeType 默认未配置单独测试目标；可做最小验证：

```powershell
Test-Path E:\projects\thirdParty\lib\freetype\vs2022-x64-release\include\freetype2\ft2build.h
Test-Path E:\projects\thirdParty\lib\freetype\vs2022-x64-release\lib
```

---

## 6. 参考

- 上游：`source/freetype/CMakeLists.txt`、`source/freetype/README`
- 本仓库脚本：`source/build-guide/freetype-build.ps1`
