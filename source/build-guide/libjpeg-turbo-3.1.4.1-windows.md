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

在 **“x64 Native Tools Command Prompt for VS 2022”** 中操作（开始菜单搜索即可），以确保使用 64 位 `cl`。

---

## 2. 逐步执行（VS2022 x64，可直接整段复制）

下面假定第三方根目录为 `E:\projects\thirdParty`。若你的路径不同，请修改下面 **`ROOT` / `SRC` / `OUT` / `PREFIX` / `PREFIX_DEBUG` 五个 `set`**。其中 `PREFIX`、`PREFIX_DEBUG` 为安装根路径，须使用 **正斜杠**（CMake 惯例）；Release 与 Debug 分两个前缀，避免安装时同名 `.lib` 互相覆盖。

**步骤：** 打开 **x64 Native Tools Command Prompt for VS 2022**，将以下内容整段粘贴回车执行。

```bat
set ROOT=E:\projects\thirdParty
set PROJ_NAME=libjpeg-turbo-3.1.4.1
set SRC=%ROOT%\source\%PROJ_NAME%
set OUT=%ROOT%\build\vs2022-x64
set PREFIX=%ROOT%/lib/%PROJ_NAME%/vs2022-x64-release
set PREFIX_DEBUG=%ROOT%/lib/%PROJ_NAME%/vs2022-x64-debug

mkdir "%OUT%" 2>nul
cd /d "%OUT%"

cmake -G "Visual Studio 17 2022" -A x64 ^
  -DENABLE_SHARED=ON ^
  -DENABLE_STATIC=ON ^
  -DCMAKE_INSTALL_PREFIX=%PREFIX% ^
  "%SRC%"

cmake --build . --config Release
cmake --build . --config Debug

cmake --install . --config Release
cmake --install . --config Debug --prefix "%PREFIX_DEBUG%"
```

执行成功后：

- **构建目录**：Release 在 `%OUT%\Release\`，Debug 在 `%OUT%\Debug\`（含 `jpeg62.dll`、`jpeg-static.lib`、`turbojpeg.dll`、`turbojpeg-static.lib` 等）
- **安装目录**：Release 装入 `%PREFIX%`（`bin`、`lib`、`include` 等）；Debug 装入 `%PREFIX_DEBUG%`

若 CMake 提示找不到 NASM，在首次 `cmake` 命令中增加一行（把路径改成你本机 `nasm.exe` 位置，使用正斜杠）：

```bat
  -DCMAKE_ASM_NASM_COMPILER=c:/nasm/nasm.exe ^
```

（加在 `"%SRC%"` 上一行，与其他 `-D` 一样用 `^` 续行。）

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

头文件在源码中；安装后 Release 在 `%PREFIX%/include/`，Debug 在 `%PREFIX_DEBUG%/include/`（与各自 `lib`、`bin` 同前缀）。

---

## 5. 验证构建

在已配置好的构建目录 `"%OUT%"` 下执行：

```bat
cmake --build . --config Release --target RUN_TESTS
```

---

## 6. 参考

- 上游详细说明：`source/libjpeg-turbo-3.1.4.1/BUILDING.md`
- 高级选项：在已配置的 build 目录运行 `cmake-gui` 或 `ccmake` 查看全部变量
