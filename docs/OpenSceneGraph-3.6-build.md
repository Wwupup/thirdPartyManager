# OpenSceneGraph 3.6 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/OpenSceneGraph-3.6`。

源码基线为上游 **OpenSceneGraph 3.6 维护分支**（CMake 版本号仍为 3.6.5），并包含本仓库相对该分支的少量定制（默认 GL3/4.5、FFmpeg 插件增强等）。

OpenSceneGraph（OSG）构建选项较多，且插件体系依赖广泛。本文档与本仓库脚本保持一致，默认采用：

- `DYNAMIC_OPENSCENEGRAPH=ON`（动态库）
- `BUILD_OSG_APPLICATIONS=ON`
- `BUILD_OSG_PLUGINS=ON`
- `BUILD_OSG_EXAMPLES=OFF`
- `OPENGL_PROFILE=GL3`
- `OSG_GL_CONTEXT_VERSION=4.5`
- `OSG_USE_UTF8_FILENAME=ON`

并且按本仓库约定，**强制使用已准备依赖**，缺失则直接报错停止。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | 建议 3.15+（上游 `CMakeLists.txt` 兼容较老版本） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；x64 |
| **OpenGL** | 默认使用 `OPENGL_PROFILE=GL3` |
| **仓库内依赖** | `freetype`、`libpng-1.6.56`、`zlib-1.3.2`、`libjpeg-turbo-3.1.4.1`（Release/Debug 双前缀） |
| **仓库外依赖（配置文件）** | `THIRD_PARTY_FFmpegRoot`、`THIRD_PARTY_SDL2Root`、`THIRD_PARTY_FFmpegStdIntIncludeDir`（可选） |

推荐在 **Developer PowerShell for VS 2022**（x64）中执行；若不使用该终端，请在配置中显式设置 `THIRD_PARTY_FFmpegStdIntIncludeDir`。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\OpenSceneGraph-3.6` |
| 构建 | `{ROOT}\build\OpenSceneGraph-3.6` |
| 安装 Release | `{ROOT}\lib\OpenSceneGraph-3.6\vs2022-x64-release` |
| 安装 Debug | `{ROOT}\lib\OpenSceneGraph-3.6\vs2022-x64-debug` |

### 2.1 推荐：Python 脚本

仓库内脚本：`scripts/OpenSceneGraph-3.6-build.py`

1. 在 `thirdParty/thirdparty-config.py` 中确认：
   - `THIRD_PARTY_FFmpegRoot`
   - `THIRD_PARTY_SDL2Root`
   - `THIRD_PARTY_FFmpegStdIntIncludeDir`（可选，未设置则脚本尝试从 `INCLUDE` 自动探测）
2. 确认以下仓库内依赖已完成安装（Release/Debug 都存在）：
   - `lib/freetype`
   - `lib/libpng-1.6.56`
   - `lib/zlib-1.3.2`
   - `lib/libjpeg-turbo-3.1.4.1`
3. 在仓库根目录执行脚本：

```bash
# Windows (Developer PowerShell for VS 2022)
python scripts/OpenSceneGraph-3.6-build.py
```

### 2.2 等价：手工 CMake 命令（可复制粘贴）

```bash
# 在仓库根目录执行；<repo-prepared-prefixes> / <release-prefix> / <debug-prefix> 按实际前缀替换
cmake -G "Visual Studio 17 2022" -A x64 \
  -DDYNAMIC_OPENSCENEGRAPH=ON \
  -DDYNAMIC_OPENTHREADS=ON \
  -DBUILD_OSG_APPLICATIONS=ON \
  -DBUILD_OSG_PLUGINS=ON \
  -DBUILD_OSG_EXAMPLES=OFF \
  -DOPENGL_PROFILE=GL3 \
  -DOSG_GL_CONTEXT_VERSION=4.5 \
  -DOSG_USE_UTF8_FILENAME=ON \
  -DCMAKE_PREFIX_PATH=<repo-prepared-prefixes> \
  -DCMAKE_INSTALL_PREFIX=<release-prefix> \
  -S source/OpenSceneGraph-3.6 \
  -B build/OpenSceneGraph-3.6
cmake --build build/OpenSceneGraph-3.6 --config Release
cmake --build build/OpenSceneGraph-3.6 --config Debug
cmake --install build/OpenSceneGraph-3.6 --config Release
cmake --install build/OpenSceneGraph-3.6 --config Debug --prefix <debug-prefix>
```

---

## 3. 关键 CMake 选项

| 选项 | 默认值（本仓库） | 说明 |
|------|------------------|------|
| `DYNAMIC_OPENSCENEGRAPH` | `ON` | 构建 OSG 动态库 |
| `DYNAMIC_OPENTHREADS` | `ON` | 构建 OpenThreads 动态库 |
| `BUILD_OSG_APPLICATIONS` | `ON` | 构建 `osgviewer` 等应用 |
| `BUILD_OSG_PLUGINS` | `ON` | 构建 OSG 插件 |
| `BUILD_OSG_PLUGINS_BY_DEFAULT` | `ON` | 默认启用可构建插件 |
| `BUILD_OSG_EXAMPLES` | `OFF` | 不构建示例，减少构建体量 |
| `OPENGL_PROFILE` | `GL3` | 使用 GL3 特性路径 |
| `OSG_GL_CONTEXT_VERSION` | `4.5` | 默认 OpenGL 上下文版本 |
| `OSG_USE_UTF8_FILENAME` | `ON` | Windows UTF-8 文件名支持 |

---

## 4. 依赖映射（强制）

脚本会把以下路径拼入 `CMAKE_PREFIX_PATH`，并在配置前检查路径存在：

- `lib/freetype/vs2022-x64-release` 与 `...-debug`
- `lib/libpng-1.6.56/vs2022-x64-release` 与 `...-debug`
- `lib/zlib-1.3.2/vs2022-x64-release` 与 `...-debug`
- `lib/libjpeg-turbo-3.1.4.1/vs2022-x64-release` 与 `...-debug`
- `THIRD_PARTY_FFmpegRoot`
- `THIRD_PARTY_SDL2Root`
- `THIRD_PARTY_FFmpegStdIntIncludeDir`（当未使用 Developer PowerShell 时建议设置）

此外，配置完成后脚本会检查 `CMakeCache.txt` 中以下探测标记是否为 true：

- `FREETYPE_FOUND`
- `ZLIB_FOUND`
- `PNG_FOUND`
- `JPEG_FOUND`
- `FFMPEG_FOUND`
- `SDL2_FOUND`

任一缺失均会报错退出。

---

## 5. 产物说明

安装完成后常见产物：

- `bin/`：OSG 动态库与可执行程序
- `lib/`：导入库与插件库
- `lib/osgPlugins-3.6.5/`：插件目录（上游 CMake 版本号仍为 3.6.5）
- `include/`：头文件

插件数量取决于依赖探测结果及平台能力。

---

## 6. 验证构建

```powershell
Test-Path E:\projects\thirdPartyManager\lib\OpenSceneGraph-3.6\vs2022-x64-release\include\osg\Version
Test-Path E:\projects\thirdPartyManager\lib\OpenSceneGraph-3.6\vs2022-x64-release\bin
Test-Path E:\projects\thirdPartyManager\lib\OpenSceneGraph-3.6\vs2022-x64-release\lib\osgPlugins-3.6.5
```

---

## 7. 参考

- 上游：`source/OpenSceneGraph-3.6/CMakeLists.txt`
- 上游说明：`source/OpenSceneGraph-3.6/README.md`
- 本仓库脚本：`scripts/OpenSceneGraph-3.6-build.py`
