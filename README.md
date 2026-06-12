# thirdParty

本仓库用于存放常用第三方库的 **源码** 与跨平台 **编译说明、构建脚本**（Windows x64 / VS2022；逐步扩展 macOS arm64/x86_64）。默认目标为 Release 与 Debug、静态与动态（在上游支持时）、并完成安装到约定前缀。

完整约定见 Cursor Skill **`thirdparty-windows-build`**：[`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)；仓库根 [`AGENTS.md`](AGENTS.md) 为指向该 Skill 的**索引**。

---

## 仓库目录约定

| 内容 | 路径 |
|------|------|
| 第三方源码 | `source/<源码文件夹名>/` |
| 编译说明（Windows） | `source/build-guide/<源码文件夹名>-windows.md` |
| 编译说明（macOS） | `source/build-guide/<源码文件夹名>-macos.md` |
| 构建脚本（跨平台 Python） | `source/build-guide/<源码文件夹名>-build.py` |
| 构建脚本（仅 Windows PS） | `source/build-guide/<源码文件夹名>-build.ps1` |
| 构建向导包配置（CMake 意向，YAML） | `source/build-guide/wizard/<源码文件夹名>.yaml`（与说明、脚本同属 `build-guide`） |
| CMake 生成目录（示例） | `build/<源码文件夹名>/` |
| 安装前缀（示例） | `lib/<源码文件夹名>/vs2022-x64-release`、`.../macos-arm64-release` 等 |
| 本机依赖路径配置（示例 / 本机） | `thirdParty/thirdparty-config.example.ps1` / `thirdParty/thirdparty-config.ps1`（不入库） |

`<源码文件夹名>` 在源码目录与 `build-guide` 下的文档、脚本及 **`wizard` YAML** 中保持一致，便于检索。

---

## 当前已支持的库

下表中的「源码目录」对应 `source/` 下的文件夹名；文档与脚本路径均相对于仓库根目录。

| 库 | 源码目录 | 说明 | 编译说明 | 构建脚本 |
|----|----------|------|----------|----------|
| libjpeg-turbo | `libjpeg-turbo-3.1.4.1` | JPEG 编解码（含 TurboJPEG） | [`source/build-guide/libjpeg-turbo-3.1.4.1-windows.md`](source/build-guide/libjpeg-turbo-3.1.4.1-windows.md) | [`source/build-guide/libjpeg-turbo-3.1.4.1-build.ps1`](source/build-guide/libjpeg-turbo-3.1.4.1-build.ps1) |
| zlib | `zlib-1.3.2` | DEFLATE 压缩库 | Windows: [`*-windows.md`](source/build-guide/zlib-1.3.2-windows.md)<br>macOS: [`*-macos.md`](source/build-guide/zlib-1.3.2-macos.md) | Python (跨平台): [`*-build.py`](source/build-guide/zlib-1.3.2-build.py)<br>PS (仅 Windows): [`*-build.ps1`](source/build-guide/zlib-1.3.2-build.ps1) |
| libpng | `libpng-1.6.56` | PNG 图像库（依赖 zlib） | [`source/build-guide/libpng-1.6.56-windows.md`](source/build-guide/libpng-1.6.56-windows.md) | [`source/build-guide/libpng-1.6.56-build.ps1`](source/build-guide/libpng-1.6.56-build.ps1) |
| FreeType | `freetype` | 字体渲染库（TrueType/OpenType 等） | [`source/build-guide/freetype-windows.md`](source/build-guide/freetype-windows.md) | [`source/build-guide/freetype-build.ps1`](source/build-guide/freetype-build.ps1) |
| OpenSceneGraph | `OpenSceneGraph-3.6` | 3D 场景图形引擎与插件体系（3.6 维护分支 + GL3/4.5 定制） | [`source/build-guide/OpenSceneGraph-3.6-windows.md`](source/build-guide/OpenSceneGraph-3.6-windows.md) | [`source/build-guide/OpenSceneGraph-3.6-build.ps1`](source/build-guide/OpenSceneGraph-3.6-build.ps1) |
| Assimp | `assimp-6.0.4` | 3D 模型导入与场景处理 | Windows: [`*-windows.md`](source/build-guide/assimp-6.0.4-windows.md)<br>macOS: [`*-macos.md`](source/build-guide/assimp-6.0.4-macos.md) | Python (跨平台): [`*-build.py`](source/build-guide/assimp-6.0.4-build.py)<br>PS (仅 Windows): [`*-build.ps1`](source/build-guide/assimp-6.0.4-build.ps1) |
| OpenCV | `opencv-4.5.1` | 计算机视觉库（静/动双配置、四前缀安装；可选 contrib、FFmpeg、NASM，见文档） | [`source/build-guide/opencv-4.5.1-windows.md`](source/build-guide/opencv-4.5.1-windows.md) | [`source/build-guide/opencv-4.5.1-build.ps1`](source/build-guide/opencv-4.5.1-build.ps1) |
| Highway | `highway-1.3.0` | SIMD / 可移植向量抽象 | [`source/build-guide/highway-1.3.0-windows.md`](source/build-guide/highway-1.3.0-windows.md) | [`source/build-guide/highway-1.3.0-build.ps1`](source/build-guide/highway-1.3.0-build.ps1) |
| Eclipse Paho MQTT C | `eclipse-paho_paho.mqtt.c-1.3.16` | MQTT C 客户端库 | [`source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md`](source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md) | [`source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-build.ps1`](source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-build.ps1) |
| Eclipse Paho MQTT C++ | `paho.mqtt.cpp-1.6.0` | MQTT C++ 客户端（依赖 Paho C） | [`source/build-guide/paho.mqtt.cpp-1.6.0-windows.md`](source/build-guide/paho.mqtt.cpp-1.6.0-windows.md) | [`source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1`](source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1) |
| libtiff | `libtiff-4.7.1` | TIFF 图像库（推荐先编 zlib、libjpeg-turbo） | [`source/build-guide/libtiff-4.7.1-windows.md`](source/build-guide/libtiff-4.7.1-windows.md) | [`source/build-guide/libtiff-4.7.1-build.ps1`](source/build-guide/libtiff-4.7.1-build.ps1) |
| Draco | `draco-1.5.7` | 3D 网格与点云压缩库 | [`source/build-guide/draco-1.5.7-windows.md`](source/build-guide/draco-1.5.7-windows.md) | [`source/build-guide/draco-1.5.7-build.ps1`](source/build-guide/draco-1.5.7-build.ps1) |

新增库时：复制 `source/build-guide/_TEMPLATE-windows.md` 与 `_TEMPLATE-build.ps1`，并按 Skill **`thirdparty-windows-build`**（[`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)）落地；**完成后请在本表增加一行**，便于检索。

---

## 用法（推荐）

1. 安装 **Visual Studio 2022**（含「使用 C++ 的桌面开发」）与 **CMake**（若未随 VS 安装则单独安装）。
2. 在仓库根目录的 **`thirdParty`** 文件夹内，将 [`thirdParty/thirdparty-config.example.ps1`](thirdParty/thirdparty-config.example.ps1) 复制为 **`thirdparty-config.ps1`**（该文件已列入 `.gitignore`，不提交），并按本机情况填写其中的 **`$ThirdParty_*`**（如 OpenSSL、可选 NASM）。详见 Skill **`thirdparty-windows-build`** 中 **§2.1 仓库外依赖路径**。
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

### macOS

对于已适配 macOS 的库（当前仅 Assimp），使用跨平台 Python 脚本：

1. 安装 **Xcode Command Line Tools**：`xcode-select --install`
2. 安装 **CMake** 3.22+：`brew install cmake`
3. 运行 Python 构建脚本（自动检测平台与架构）：
   ```bash
   python3 source/build-guide/assimp-6.0.4-build.py
   ```
4. 产物安装到 `lib/<库名>/macos-{arm64|x86_64}-{release|debug}[-static]`

---

## 构建向导（可选，Web）

[`tools/build-wizard/`](tools/build-wizard) 提供基于 **Next.js** 的本地网页工具，用于：

- 在浏览器中阅读 **`source/build-guide/*-windows.md`** 等 Markdown 说明；
- 勾选或填写 **`source/build-guide/wizard/<projName>.yaml`** 中的 CMake 相关意向（`schemaVersion: 2`），保存后直接写回该 YAML；
- 在单独页面编辑本机 **`thirdParty/thirdparty-config.ps1`**（若不存在则从 `thirdparty-config.example.ps1` 预填）。

该工具**不替代**各库的 **`*-build.ps1`** 实际编译流程；真实构建仍按上一节在 **Developer PowerShell for VS 2022** 中执行脚本。**Save** 会按 [`WIZARD-CMAKE-SYNC.md`](source/build-guide/WIZARD-CMAKE-SYNC.md) 尽量同步 **`cmakeOptions`** 到同名的 **`*-build.ps1`** 字面量 **`-D`**（详见 Skill **`thirdparty-windows-build`** §6）。

### 环境与启动

1. 安装 **Node.js**（建议 LTS），本机需能运行 `npm`。
2. 在仓库根目录下进入向导目录并安装依赖、启动开发服务：

   ```powershell
   Set-Location <仓库根>\tools\build-wizard
   npm install
   npm run dev
   ```

3. 浏览器访问 **`http://localhost:3000`**。

若启动进程的工作目录不是 `tools/build-wizard`，可设置环境变量 **`THIRD_PARTY_REPO_ROOT`** 为仓库根目录的绝对路径，以便正确解析 `source/`、`thirdParty/` 与 `wizard` 下的文件。

### 界面说明

- **Packages**：列出在 `source/` 下一级存在源码目录、且在 **`source/build-guide/wizard/`** 中存在同名 **`*.yaml`** 且通过校验的包；点 **Open** 进入工作台。
- **包工作台**：页面中展示文档 Markdown；**在 PowerShell 中运行构建脚本** 区块提供可编辑预览的 **`Set-Location` + `.\<projName>-build.ps1`** 命令，点 **复制命令** 后粘贴到「适用于 VS 2022 的开发者 PowerShell」即可执行；**CMake options** 按 YAML 渲染，**Save** 写回 **`source/build-guide/wizard/<projName>.yaml`**，并尽量把相同开关同步进 **`source/build-guide/<projName>-build.ps1`** 中对应的 **`-D…=ON|OFF`**（保存结果里会列出未在脚本中找到的项）。
- **thirdparty-config.ps1**（顶栏链接）：编辑本机依赖路径脚本并保存到 **`thirdParty/thirdparty-config.ps1`**。

### 新增向导包（概要）

在已有 **`source/<projName>/`** 与 **`source/build-guide/<projName>-windows.md`**、**`*-build.ps1`** 的前提下，按 [`tools/build-wizard/schema/package.schema.json`](tools/build-wizard/schema/package.schema.json) 新增 **`source/build-guide/wizard/<projName>.yaml`**（`projName` 与源码文件夹名一致）。**`*-build.ps1` 与向导的 `-D` 同步约定**见 [`source/build-guide/WIZARD-CMAKE-SYNC.md`](source/build-guide/WIZARD-CMAKE-SYNC.md)。其余说明见 [`tools/build-wizard/README.md`](tools/build-wizard/README.md) 与 Skill **`thirdparty-windows-build`**（[`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)）。

---

## 参考

- **完整维护约定**（路径、文档结构、脚本、`thirdParty`、向导流程）：Cursor Skill **`thirdparty-windows-build`** — [`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)
- 仓库根索引（指向 Skill）：[`AGENTS.md`](AGENTS.md)
- 构建向导细节与英文说明：[`tools/build-wizard/README.md`](tools/build-wizard/README.md)
