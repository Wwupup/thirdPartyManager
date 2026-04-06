# Google Highway 1.3.0 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/highway-1.3.0`。

Highway 使用 **CMake**（要求 **3.10+**），官方说明见源码根目录 `README.md` 与 [在线文档](https://google.github.io/highway/en/master/)。

**重要：** 与 Assimp 相同，**`BUILD_SHARED_LIBS` 在一次配置中只能为 ON 或 OFF**，`hwy` / `hwy_contrib` / `hwy_test` 同为静态或同为动态。本脚本使用 **`build/highway-1.3.0/shared` 与 `build/highway-1.3.0/static` 两次配置**；安装前缀分为共享库与静态库两套，避免 Windows 下 `hwy.lib` 等文件名冲突。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.10 及以上**（与 `CMakeLists.txt` 一致；建议 3.15+） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64**；需 **C++11**（工程可升至 C++14/17） |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\highway-1.3.0` |
| 构建（动态） | `{ROOT}\build\highway-1.3.0\shared` |
| 构建（静态） | `{ROOT}\build\highway-1.3.0\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\highway-1.3.0\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\highway-1.3.0\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/highway-1.3.0-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）；脚本会自动加载，一般无需改 `$Root`。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\highway-1.3.0-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2 等价要点（自行执行时）

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到上表「动态」两个前缀。  
- **static**：`-DBUILD_SHARED_LIBS=OFF`（亦为上游默认倾向），安装到上表「静态」两个前缀。  

脚本中默认 **`HWY_ENABLE_TESTS=OFF`**、**`HWY_ENABLE_EXAMPLES=OFF`**，以缩短编译时间；需要测试或示例时在 `cmake` 参数中改为 `ON`。

---

## 3. 关键 CMake 选项

| 选项 | 默认（上游） | 含义 |
|------|----------------|------|
| `BUILD_SHARED_LIBS` | `OFF`（高级变量） | `ON`：动态库；`OFF`：静态库 |
| `HWY_FORCE_STATIC_LIBS` | `OFF` | 为 `ON` 时强制静态，忽略 `BUILD_SHARED_LIBS` |
| `HWY_ENABLE_INSTALL` | `ON` | 是否安装库与头文件 |
| `HWY_ENABLE_CONTRIB` | `ON` | 构建 `hwy_contrib`（依赖 Threads） |
| `HWY_ENABLE_TESTS` | `ON` | 测试（本脚本默认 `OFF`） |
| `HWY_ENABLE_EXAMPLES` | `ON` | 示例（本脚本默认 `OFF`） |
| `HWY_CMAKE_HEADER_ONLY` | `OFF` | 仅头文件模式（与常规模块库不同） |
| `HWY_WARNINGS_ARE_ERRORS` | `OFF` | 警告视为错误 |
| `HWY_TEST_STANDALONE` | MSVC 上多为 `ON` | 不依赖 GoogleTest 的测试路径 |

更多选项见 `CMakeLists.txt` 与 `cmake-gui` / `ccmake`。

---

## 4. 产物说明

安装后通常包含：

- **库**：`hwy`；若启用 contrib，另有 `hwy_contrib`；若启用测试安装，还有 `hwy_test`。  
- **动态库**：`bin` 下为 `.dll`，`lib` 下为导入库 `.lib`。  
- **静态库**：`lib` 下为 `.lib`。  
- **头文件**：`include/hwy/...` 等；CMake 包位于 `lib/cmake/hwy/`（以实际安装为准）。

具体文件名（如 `hwy.dll`）以生成结果为准。

---

## 5. 验证构建

若将某次配置的 `HWY_ENABLE_TESTS` 设为 `ON`，可在对应构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\highway-1.3.0\shared
ctest -C Release
```

（需先完成该目录下的 Release 构建。）

---

## 6. 参考

- 上游：`source/highway-1.3.0/README.md`
- 本仓库脚本：`source/build-guide/highway-1.3.0-build.ps1`
