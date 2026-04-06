# thirdParty

本仓库用于存放常用第三方库的 **源码** 与在 **Windows x64 / Visual Studio 2022** 下的 **编译说明、构建脚本**。默认目标为 Release 与 Debug、静态与动态（在上游支持时）、并完成安装到约定前缀。

更细的命名与脚本约定见仓库根目录 [`AGENTS.md`](AGENTS.md)。

---

## 仓库目录约定

| 内容 | 路径 |
|------|------|
| 第三方源码 | `source/<源码文件夹名>/` |
| Windows 编译说明 | `source/build-guide/<源码文件夹名>-windows.md` |
| 构建脚本 | `source/build-guide/<源码文件夹名>-build.ps1` |
| CMake 生成目录（示例） | `build/<源码文件夹名>/` |
| 安装前缀（示例） | `lib/<源码文件夹名>/vs2022-x64-release` 与 `lib/<源码文件夹名>/vs2022-x64-debug` |
| 本机依赖路径配置（示例 / 本机） | `thirdParty/thirdparty-config.example.ps1` / `thirdParty/thirdparty-config.ps1`（不入库） |

`<源码文件夹名>` 在源码目录与 `build-guide` 文件名中保持一致，便于检索。

---

## 当前已支持的库

下表中的「源码目录」对应 `source/` 下的文件夹名；文档与脚本路径均相对于仓库根目录。

| 库 | 源码目录 | 说明 | 编译说明 | 构建脚本 |
|----|----------|------|----------|----------|
| libjpeg-turbo | `libjpeg-turbo-3.1.4.1` | JPEG 编解码（含 TurboJPEG） | [`source/build-guide/libjpeg-turbo-3.1.4.1-windows.md`](source/build-guide/libjpeg-turbo-3.1.4.1-windows.md) | [`source/build-guide/libjpeg-turbo-3.1.4.1-build.ps1`](source/build-guide/libjpeg-turbo-3.1.4.1-build.ps1) |
| zlib | `zlib-1.3.2` | DEFLATE 压缩库 | [`source/build-guide/zlib-1.3.2-windows.md`](source/build-guide/zlib-1.3.2-windows.md) | [`source/build-guide/zlib-1.3.2-build.ps1`](source/build-guide/zlib-1.3.2-build.ps1) |
| libpng | `libpng-1.6.56` | PNG 图像库（依赖 zlib） | [`source/build-guide/libpng-1.6.56-windows.md`](source/build-guide/libpng-1.6.56-windows.md) | [`source/build-guide/libpng-1.6.56-build.ps1`](source/build-guide/libpng-1.6.56-build.ps1) |
| FreeType | `freetype` | 字体渲染库（TrueType/OpenType 等） | [`source/build-guide/freetype-windows.md`](source/build-guide/freetype-windows.md) | [`source/build-guide/freetype-build.ps1`](source/build-guide/freetype-build.ps1) |
| OpenSceneGraph | `OpenSceneGraph-3.6.5` | 3D 场景图形引擎与插件体系 | [`source/build-guide/OpenSceneGraph-3.6.5-windows.md`](source/build-guide/OpenSceneGraph-3.6.5-windows.md) | [`source/build-guide/OpenSceneGraph-3.6.5-build.ps1`](source/build-guide/OpenSceneGraph-3.6.5-build.ps1) |
| Assimp | `assimp-6.0.4` | 3D 模型导入与场景处理 | [`source/build-guide/assimp-6.0.4-windows.md`](source/build-guide/assimp-6.0.4-windows.md) | [`source/build-guide/assimp-6.0.4-build.ps1`](source/build-guide/assimp-6.0.4-build.ps1) |
| Highway | `highway-1.3.0` | SIMD / 可移植向量抽象 | [`source/build-guide/highway-1.3.0-windows.md`](source/build-guide/highway-1.3.0-windows.md) | [`source/build-guide/highway-1.3.0-build.ps1`](source/build-guide/highway-1.3.0-build.ps1) |
| Eclipse Paho MQTT C | `eclipse-paho_paho.mqtt.c-1.3.16` | MQTT C 客户端库 | [`source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md`](source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md) | [`source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-build.ps1`](source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-build.ps1) |
| Eclipse Paho MQTT C++ | `paho.mqtt.cpp-1.6.0` | MQTT C++ 客户端（依赖 Paho C） | [`source/build-guide/paho.mqtt.cpp-1.6.0-windows.md`](source/build-guide/paho.mqtt.cpp-1.6.0-windows.md) | [`source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1`](source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1) |

新增库时：复制 `source/build-guide/_TEMPLATE-windows.md` 与 `_TEMPLATE-build.ps1` 并按 [`AGENTS.md`](AGENTS.md) 填写；**完成后请在本表增加一行**，便于检索。

---

## 用法（推荐）

1. 安装 **Visual Studio 2022**（含「使用 C++ 的桌面开发」）与 **CMake**（若未随 VS 安装则单独安装）。
2. 在仓库根目录的 **`thirdParty`** 文件夹内，将 [`thirdParty/thirdparty-config.example.ps1`](thirdParty/thirdparty-config.example.ps1) 复制为 **`thirdparty-config.ps1`**（该文件已列入 `.gitignore`，不提交），并按本机情况填写其中的 **`$ThirdParty_*`**（如 OpenSSL、可选 NASM）。详见 [`AGENTS.md`](AGENTS.md) 第 2.1 节。
3. 打开 **Developer PowerShell for VS 2022**（x64）。各 `*-build.ps1` 会根据脚本所在路径自动解析仓库根目录（`source/build-guide` 的上两级），一般无需设置 `$Root`；依赖路径统一从 **`thirdParty/thirdparty-config.ps1`** 经 [`thirdParty/thirdparty-load-config.ps1`](thirdParty/thirdparty-load-config.ps1) 加载。
4. 若首次在本机运行脚本，可能需要允许当前用户执行脚本：
   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   ```
5. 进入 `source/build-guide`，运行对应库的构建脚本，例如构建 zlib：
   ```powershell
   Set-Location E:\projects\thirdParty\source\build-guide
   .\zlib-1.3.2-build.ps1
   ```
6. 具体依赖（如 `CMAKE_PREFIX_PATH` 指向已安装的 zlib / Paho C 等）以各库的 **`*-windows.md`** 为准；OpenSSL / NASM 等仓库外路径见 **`thirdParty/thirdparty-config.ps1`**。脚本末尾会打印构建目录与安装前缀，便于核对。

各文档中还提供与脚本等价的「单段 PowerShell」复制粘贴方式，便于对照或自定义参数。

---

## 参考

- 维护约定与默认构建目标：[`AGENTS.md`](AGENTS.md)
