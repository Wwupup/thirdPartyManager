# osgVerse（osgverse-master）Windows 编译说明

本文说明在本仓库 **Windows x64 / Visual Studio 2022** 下，如何与现有 **OpenSceneGraph 3.6.5**、**zlib / libpng / libjpeg-turbo / freetype**、**Draco 1.5.7（共享库）** 一并编译安装 **osgVerse**，满足「用本工程已编好的依赖、并启用 Draco 以支持压缩 glTF」的用法。

上游工程位于：`source/osgverse-master/`。

## 环境与依赖

| 项目 | 说明 |
|------|------|
| Shell | **Developer PowerShell for VS 2022**（x64） |
| 本机配置 | 已复制并填写 `thirdParty/thirdparty-config.ps1`（由 `thirdparty-config.example.ps1` 复制）；**可选**填写 `$ThirdParty_SDL2Root`，便于 osgVerse 在内部 `THIRDPARTY_ROOT` 下发现 SDL2 |
| OpenSceneGraph | 已按 `OpenSceneGraph-3.6.5-build.ps1` 安装到 `lib/OpenSceneGraph-3.6.5/vs2022-x64-release` 与 `.../vs2022-x64-debug` |
| zlib / libpng / libjpeg-turbo / freetype | 与本仓库其它脚本一致的双前缀安装（Release/Debug 各一套） |
| Draco | 已按 `draco-1.5.7-build.ps1` 安装 **共享库** 到 `lib/draco-1.5.7/vs2022-x64-release` 与 `.../vs2022-x64-debug`（需存在 `lib/draco.lib`） |

## 目录约定

| 变量 | 路径 |
|------|------|
| 仓库根 `{ROOT}` | 由 `osgverse-master-build.ps1` 从 `source/build-guide` 向上两级解析 |
| 源码 `$Src` | `{ROOT}/source/osgverse-master` |
| CMake 生成目录 | `{ROOT}/build/osgverse-master/vs2022-x64-release` 与 `.../vs2022-x64-debug`（两次独立配置，分别对应 OSG Release / Debug 前缀） |
| 安装前缀 | `{ROOT}/lib/osgverse-master/vs2022-x64-release` 与 `.../vs2022-x64-debug` |
| Draco 发现用聚合目录 | `{ROOT}/lib/osgverse-master-osgverse-deps`（脚本自动生成：`x64/include`、`x64/lib`，见下文） |

## 推荐：一键脚本

在仓库根或任意目录执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\osgverse-master-build.ps1
```

若执行策略限制，可先：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`。

脚本会：

1. 校验上述依赖路径是否存在。  
2. 在 `lib/osgverse-master-osgverse-deps` 下生成 **osgVerse 的 `VERSE_3RDPARTY_PATH` 布局**：`x64/include`、`x64/lib`。  
   - 将 Draco 头文件与 **Release** 的 `draco.lib` 放入该树。  
   - 将 **Debug** 安装的 `draco.lib` **复制为** `draco_Debug.lib`（与 osgVerse 默认 `VERSE_DEBUG_POSTFIX=_Debug` 的链接名一致）。  
3. 使用 **`-DVERSE_BUILD_3RDPARTIES=OFF`**，通过 **`CMAKE_PREFIX_PATH`** 指向本仓库的 freetype/libpng/zlib/libjpeg-turbo 对应 **Release 或 Debug** 前缀，不再使用 osgVerse 自带的 toolchain 编 zlib/png 等。  
   **说明**：上游 osgVerse 原 CMake 在 `VERSE_BUILD_3RDPARTIES=OFF` 时曾**未**调用 `find_package(ZLIB/JPEG/PNG/Freetype)`，仅检查变量，易导致日志出现 *Common third-party libraries ... not provided* 且编译 `osgVerseDependency` 报缺 `zlib.h`。本仓库已在 `source/osgverse-master/CMakeLists.txt` 中补上上述 `FIND_PACKAGE` 与 `*_LIBRARY_RELEASE` 回退，使 `CMAKE_PREFIX_PATH` 生效。  
4. 使用 **两套独立 CMake 生成目录**，并设置 **`-DCMAKE_CONFIGURATION_TYPES=Release`** 或 **`Debug`**，使 **`-DOSG_ROOT`** 分别指向 OSG 的 Release / Debug 安装前缀（解决「OSG 双前缀、单缓存无法同时满足两种链接后缀」的问题）。  
5. 关闭示例与 Qt、导出器：`VERSE_BUILD_EXAMPLES=OFF`、`VERSE_BUILD_WITH_QT=OFF`、`VERSE_BUILD_EXPORTERS=OFF`。

## 关键 CMake 选项

| 选项 | 值 | 说明 |
|------|----|------|
| `OSG_ROOT` | OSG 安装根（含 `include`、`lib`） | Release 构建指向 `.../vs2022-x64-release`，Debug 指向 `.../vs2022-x64-debug` |
| `VERSE_BUILD_3RDPARTIES` | `OFF` | 使用仓库已有 zlib/png/jpeg/freetype，不再编 osgVerse 自带 toolchain 中的同名库 |
| `VERSE_3RDPARTY_PATH` | `lib/osgverse-master-osgverse-deps` | 供 osgVerse 在 `.../x64` 下查找 **Draco**（及可选 **SDL2**） |
| `CMAKE_PREFIX_PATH` | 多个本仓库 `lib/.../vs2022-x64-*` | 让 `FindJPEG` / `FindPNG` / `FindZLIB` / `FindFreetype` 填好 `JPEG_INCLUDE_DIR` 等，满足 `VERSE_BUILD_3RDPARTIES=OFF` 分支 |
| `VERSE_BUILD_EXAMPLES` | `OFF` | 不编 tests |
| `VERSE_BUILD_WITH_QT` | `OFF` | 不编 Qt 示例 |
| `VERSE_BUILD_EXPORTERS` | `OFF` | 不编 3ds Max 导出器 |

**说明**：osgVerse 根 CMake 仍会 **`ADD_SUBDIRECTORY(helpers/toolchain_builder/GLFW)`**，GLFW 仍从上游子目录编译，与 `VERSE_BUILD_3RDPARTIES` 无关。

**SDL2**：若通过 `lib/osgverse-master-osgverse-deps` 或 `THIRDPARTY_ROOT` 找到 SDL2，官方 Windows 预编译包仅有 **`SDL2main.lib` / `SDL2.lib`**。上游 `readerwriter` 曾按 `VERSE_DEBUG_POSTFIX` 链接 **`SDL2main_Debug.lib`**，会导致 Debug 下 **LNK1104**。本仓库已在 **`source/osgverse-master/readerwriter/CMakeLists.txt`** 中对 **MSVC + WIN32** 改为直接链接 **`SDL2main` `SDL2`**。

## Draco 与运行期

- 若使用 **Draco 共享库**，除 `draco.lib` 外，运行时需要 **与主程序架构一致的 `draco.dll`**（来自对应 Draco 安装的 `bin`）。请与 `osgdb_verse_gltf.dll`、`osgVerseReaderWriter.dll` 等一并部署或在 `PATH` 中可见。  
- 聚合目录中的 `draco_Debug.lib` 仅为满足 osgVerse 对 Debug 导入库命名的链接约定，**不替代** Debug 版 `draco.dll` 的运行期需求。

## 产物与接入主工程

安装后请关注：

- 插件：`bin/osgPlugins-3.6.5/` 下的 **`osgdb_verse_gltf.dll`**（版本号以本机 OSG 为准）。  
- 动态库：如 **`osgVerseReaderWriter.dll`**、**`osgVerseWrappers.dll`** 等（以实际 install 为准）。  
- 将 **`OSG_FILE_PATH` / 插件目录** 指向上述 `osgPlugins-*`，主工程继续链接现有 OSG 即可。

## 验证（可选）

在已设置好 `PATH`（含 OSG、osgVerse、Draco 的 `bin`）的环境中，用 osgVerse 自带或你的程序通过 `osgDB::readNodeFile` 加载 `.gltf` / `.glb` 做冒烟测试。

## 构建向导

本包已在 **`source/build-guide/wizard/osgverse-master.yaml`**（`schemaVersion: 2`）注册。向导 Save 会按 **`WIZARD-CMAKE-SYNC.md`** 回写 **`osgverse-master-build.ps1`** 中与 YAML 一致的 **`VERSE_BUILD_*`** 字面量 **`-D`** 行（脚本内若多次 `cmake` 配置，每处均含相同行）。**路径类**（`OSG_ROOT`、`CMAKE_PREFIX_PATH`、`VERSE_3RDPARTY_PATH` 等）仍由脚本与 `thirdparty-config.ps1` 维护，不在向导表单中。

## 参考

- 上游：`source/osgverse-master/README.md`  
- 本仓库：`source/build-guide/OpenSceneGraph-3.6.5-build.ps1`、`draco-1.5.7-build.ps1`、`thirdParty/thirdparty-config.example.ps1`
