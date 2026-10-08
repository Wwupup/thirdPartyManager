# libjpeg-turbo 3.1.4.1 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/libjpeg-turbo-3.1.4.1`。

官方构建系统为 **CMake**，且 **不支持** 通过 `add_subdirectory()` 嵌入其他工程；若需集成，应使用 `ExternalProject_Add()` 或独立预编译产物（见上游 `CMakeLists.txt` 顶部说明）。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | 2.8.12+（建议 3.15+，与 MSVC 运行时选项配合更好） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；本机已安装 **MSVC x64** |
| **NASM** | x86/x64 SIMD 汇编需要；**2.13+**。需加入 **PATH**，或见下文「逐步执行」中在 `cmake` 行追加 `CMAKE_ASM_NASM_COMPILER` |

在 **Developer PowerShell for VS 2022** 中操作（开始菜单搜索即可），以便 **PATH** 中带 **x64** 的 `cl`、链接器与 CMake。若使用普通 PowerShell，需先加载 MSVC 环境（例如执行对应版本的 `vcvars64.bat`，或改用 Developer PowerShell）。

---

## 2. 逐步执行（VS2022 x64）

目录约定（与当前脚本一致）：

- 源码：`{ROOT}\source\libjpeg-turbo-3.1.4.1`
- 构建：`{ROOT}\build\libjpeg-turbo-3.1.4.1`
- 安装：Release → `{ROOT}\lib\libjpeg-turbo-3.1.4.1\vs2022-x64-release`，Debug → `{ROOT}\lib\libjpeg-turbo-3.1.4.1\vs2022-x64-debug`

### 2.1 推荐：Python 脚本

仓库内脚本：`scripts/libjpeg-turbo-3.1.4.1-build.py`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.py`**（从 **`thirdparty-config.example.py`** 复制）；脚本会自动加载，脚本自身解析仓库根 `ROOT`、工程名为常量 `PROJ_NAME`，无需修改。若该文件不存在，加载器会报错并提示从示例复制。
2. 若 NASM 不在 `PATH`，在 **`thirdParty/thirdparty-config.py`** 中设置 **`THIRD_PARTY_NasmCompiler`** 为 `nasm.exe` 的完整路径（留空则依赖 `PATH`）。
3. 在仓库根目录执行（**Developer PowerShell for VS 2022**）：

```powershell
python scripts/libjpeg-turbo-3.1.4.1-build.py
```

### 2.2 等价手工命令

假定仓库根为 `E:\projects\thirdPartyManager`。须先在 **`thirdParty`** 目录下存在 **`thirdparty-config.py`**（可与示例相同，含空的 `THIRD_PARTY_NasmCompiler` 亦可）。在仓库根依次执行「配置 → 构建 → 安装」等价命令：

```powershell
# 配置
cmake -G "Visual Studio 17 2022" -A x64 `
  -DENABLE_SHARED=ON -DENABLE_STATIC=ON `
  -DCMAKE_INSTALL_PREFIX=E:/projects/thirdPartyManager/lib/libjpeg-turbo-3.1.4.1/vs2022-x64-release `
  -S source/libjpeg-turbo-3.1.4.1 -B build/libjpeg-turbo-3.1.4.1

# 构建
cmake --build build/libjpeg-turbo-3.1.4.1 --config Release
cmake --build build/libjpeg-turbo-3.1.4.1 --config Debug

# 安装
cmake --install build/libjpeg-turbo-3.1.4.1 --config Release
cmake --install build/libjpeg-turbo-3.1.4.1 --config Debug --prefix E:/projects/thirdPartyManager/lib/libjpeg-turbo-3.1.4.1/vs2022-x64-debug
```

执行成功后：

- **构建目录**：`build\libjpeg-turbo-3.1.4.1\Release\`、`build\libjpeg-turbo-3.1.4.1\Debug\`（含 `jpeg62.dll`、`jpeg-static.lib`、`turbojpeg.dll`、`turbojpeg-static.lib` 等）
- **安装目录**：Release → `lib\libjpeg-turbo-3.1.4.1\vs2022-x64-release`；Debug → `lib\libjpeg-turbo-3.1.4.1\vs2022-x64-debug`（各自含 `bin`、`lib`、`include` 等）

若 CMake 提示找不到 NASM，在首次 `cmake` 配置参数中增加：

```powershell
'-DCMAKE_ASM_NASM_COMPILER=c:/nasm/nasm.exe'
```

（与 `'-DENABLE_STATIC=ON'` 等并列传入 `cmake`。）

---

## 3. 与目标相关的 CMake 选项

| 选项 | 默认 | 含义 |
|------|------|------|
| `ENABLE_SHARED` | `ON` | 生成 DLL + 导入库（`jpeg.lib`、`turbojpeg.lib`） |
| `ENABLE_STATIC` | `ON` | 生成静态库（`jpeg-static.lib`、`turbojpeg-static.lib`） |
| `WITH_TURBOJPEG` | `ON` | TurboJPEG API；一般保持开启 |
| `WITH_CRT_DLL` | `OFF` | `OFF` 时倾向 **静态链接 CRT（/MT）**；若你的工程用 **/MD**，通常应设为 `ON` 以避免 CRT 混用问题 |

**一次配置即可同时得到静态库与动态库**：保持 `ENABLE_SHARED=ON` 且 `ENABLE_STATIC=ON`（默认即如此）。

若只要其中一种，可显式关闭另一种，例如仅静态：`ENABLE_SHARED=OFF`。

---

## 4. 产物说明（默认 libjpeg v6b API，版本号为 62）

在 **Visual Studio** 构建目录下，库文件位于 `{Debug|Release}/`：

| 文件 | 类型 |
|------|------|
| `jpeg-static.lib` | libjpeg API 静态库 |
| `jpeg62.dll` | libjpeg API 动态库（若启用 `WITH_JPEG7`/`WITH_JPEG8` 则为 `jpeg7.dll` / `jpeg8.dll`） |
| `jpeg.lib` | 上述 DLL 的导入库 |
| `turbojpeg-static.lib` | TurboJPEG 静态库 |
| `turbojpeg.dll` / `turbojpeg.lib` | TurboJPEG 动态库及导入库 |

头文件在源码中；安装后 Release 在 `{PREFIX}/include/`，Debug 在 `{PREFIX_DEBUG}/include/`（与各自 `lib`、`bin` 同前缀；即上文 `lib\libjpeg-turbo-3.1.4.1\vs2022-x64-release` / `lib\libjpeg-turbo-3.1.4.1\vs2022-x64-debug`）。

---

## 5. 验证构建

在已配置好的构建目录下执行（`build\libjpeg-turbo-3.1.4.1` 与上文一致）：

```powershell
Set-Location E:\projects\thirdPartyManager\build\libjpeg-turbo-3.1.4.1
cmake --build . --config Release --target RUN_TESTS
```

---

## 6. 参考

- 上游详细说明：`source/libjpeg-turbo-3.1.4.1/BUILDING.md`
- 高级选项：在已配置的 build 目录运行 `cmake-gui` 或 `ccmake` 查看全部变量
