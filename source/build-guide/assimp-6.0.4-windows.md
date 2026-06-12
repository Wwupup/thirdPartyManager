# Assimp 6.0.4 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/assimp-6.0.4`。

Assimp 使用 **CMake**（要求 **3.22+**），官方说明见源码根目录 `Build.md`。

**重要：** 标准 CMake 选项 **`BUILD_SHARED_LIBS` 在一次配置中只能为 ON 或 OFF**，无法像 libjpeg-turbo 那样在同一次 configure 里同时生成静态库与动态库。本仓库脚本通过 **`build/assimp-6.0.4/shared` 与 `build/assimp-6.0.4/static` 两次独立配置** 满足「动态 + 静态」需求；安装前缀也分为共享库用与静态库用，避免 `assimp-*.lib` 互相覆盖。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.22 及以上**（`CMakeLists.txt` 要求） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64**；需 **C++17** |
| **可选** | 构建 **Assimp View** 等工具需旧版 DirectX SDK（本方案默认不编工具） |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\assimp-6.0.4` |
| 构建（动态） | `{ROOT}\build\assimp-6.0.4\shared` |
| 构建（静态） | `{ROOT}\build\assimp-6.0.4\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\assimp-6.0.4\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\assimp-6.0.4\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：Python 脚本（跨平台统一）

仓库内脚本：`source/build-guide/assimp-6.0.4-build.py`

Windows 与 macOS 共用同一脚本，自动检测平台并使用对应生成器与路径。在 **Developer PowerShell for VS 2022**（或普通 PowerShell / 命令提示符，需确保 `cmake` 在 PATH 中）执行：

```powershell
python source/build-guide/assimp-6.0.4-build.py
```

或进入脚本所在目录：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
python assimp-6.0.4-build.py
```

### 2.2 备选：PowerShell 脚本

仓库内另有 PowerShell 版本：`source/build-guide/assimp-6.0.4-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\assimp-6.0.4-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.3 等价要点（自行执行时）

对每个构建子目录依次：`cmake` 配置 → `cmake --build`（Release 与 Debug）→ `cmake --install`（Release 到 `CMAKE_INSTALL_PREFIX`，Debug 到 `--prefix` 的 Debug 前缀）。

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到上表「动态」两个前缀。  
- **static**：`-DBUILD_SHARED_LIBS=OFF`，安装到上表「静态」两个前缀。  

脚本中还默认关闭：`ASSIMP_BUILD_TESTS`、`ASSIMP_WARNINGS_AS_ERRORS`、`ASSIMP_BUILD_ASSIMP_TOOLS`、`ASSIMP_BUILD_SAMPLES`，以加快编译并减少无关依赖；需要时在 `cmake` 参数中改为 `ON`。

---

## 3. 关键 CMake 选项

| 选项 | 默认（上游） | 含义 |
|------|----------------|------|
| `BUILD_SHARED_LIBS` | `ON` | `ON`：动态库（DLL）；`OFF`：静态库 |
| `ASSIMP_BUILD_ZLIB` | Windows 上多为 `ON` | 使用仓库内自带 zlib |
| `USE_STATIC_CRT` | `OFF` | `ON`：链接静态 MSVC 运行库（/MT） |
| `ASSIMP_INJECT_DEBUG_POSTFIX` | `ON` | Debug 库名带后缀，便于与 Release 并存 |
| `ASSIMP_BUILD_TESTS` | `ON` | 单元测试（本脚本默认 `OFF` 以缩短时间） |
| `ASSIMP_WARNINGS_AS_ERRORS` | `ON` | 警告视为错误（本脚本默认 `OFF` 以降低工具链升级带来的失败率） |
| `ASSIMP_BUILD_ASSIMP_TOOLS` | `OFF` | 命令行工具 `assimp_cmd` 等 |
| `ASSIMP_NO_EXPORT` | `OFF` | `ON` 时禁用导出功能 |

更多选项见 `Build.md` 与 `cmake-gui` / `ccmake`。

---

## 4. 产物说明

MSVC 下库文件名随运行库后缀变化（如 `assimp-vc143-mt.dll` / `.lib` 等，以实际生成为准）。

- **动态库**：`bin` 下为 `.dll`，`lib` 下为导入库 `.lib`。  
- **静态库**：`lib` 下为静态 `.lib`（无对应业务 DLL）。  
- **头文件与 CMake 包**：安装后位于各前缀下的 `include`、`lib/cmake/assimp-6.0/` 等。

Debug 构建在默认 `ASSIMP_INJECT_DEBUG_POSTFIX=ON` 时，通常带 Debug 后缀，与 Release 安装到不同前缀时不会冲突。

---

## 5. 验证构建

若将某次配置的 `ASSIMP_BUILD_TESTS` 设为 `ON`，可在对应构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\assimp-6.0.4\shared
ctest -C Release
```

（需先完成该目录下的 Release 构建。）

---

## 6. 参考

- 上游：`source/assimp-6.0.4/Build.md`
- 本仓库脚本：`source/build-guide/assimp-6.0.4-build.py`（跨平台）、`source/build-guide/assimp-6.0.4-build.ps1`（仅 Windows）
- macOS 编译说明：`source/build-guide/assimp-6.0.4-macos.md`
