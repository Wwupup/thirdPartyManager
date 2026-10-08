# thirdParty

本仓库用于存放常用第三方库的 **源码** 与跨平台 **编译说明、构建脚本**（Windows x64 / VS2022；逐步扩展 macOS arm64/x86_64）。默认目标为 Release 与 Debug、静态与动态（在上游支持时）、并完成安装到约定前缀。

完整约定见 Cursor Skill **`thirdparty-windows-build`**：[`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)；仓库根 [`AGENTS.md`](AGENTS.md) 为指向该 Skill 的**索引**。

---

## 仓库目录约定

| 内容 | 路径 |
|------|------|
| 第三方源码 | `source/<源码文件夹名>/` |
| 编译说明 | `docs/<源码文件夹名>-build.md` |
| 构建脚本（跨平台 Python） | `scripts/<源码文件夹名>-build.py` |
| 构建向导包配置（CMake 意向，YAML） | `scripts/wizard/<源码文件夹名>.yaml` |
| CMake 生成目录 | `build/<源码文件夹名>/` |
| 安装前缀（示例） | `lib/<源码文件夹名>/vs2022-x64-release`、`.../macos-arm64-release` 等 |
| 本机依赖路径配置（示例 / 本机） | `thirdParty/thirdparty-config.example.py` / `thirdParty/thirdparty-config.py`（不入库） |

`<源码文件夹名>` 在源码目录与 `scripts`、`docs` 下的文档、脚本及 **`wizard` YAML** 中保持一致，便于检索。

---

## 当前已支持的库

下表中的「源码目录」对应 `source/` 下的文件夹名；文档与脚本路径均相对于仓库根目录。

| 库 | 源码目录 | 说明 | 编译说明 | 构建脚本 |
|----|----------|------|----------|----------|
| libjpeg-turbo | `libjpeg-turbo-3.1.4.1` | JPEG 编解码（含 TurboJPEG） | [`docs/libjpeg-turbo-3.1.4.1-build.md`](docs/libjpeg-turbo-3.1.4.1-build.md) | [`scripts/libjpeg-turbo-3.1.4.1-build.py`](scripts/libjpeg-turbo-3.1.4.1-build.py) |
| zlib | `zlib-1.3.2` | DEFLATE 压缩库 | [`docs/zlib-1.3.2-build.md`](docs/zlib-1.3.2-build.md) | [`scripts/zlib-1.3.2-build.py`](scripts/zlib-1.3.2-build.py) |
| libpng | `libpng-1.6.56` | PNG 图像库（依赖 zlib） | [`docs/libpng-1.6.56-build.md`](docs/libpng-1.6.56-build.md) | [`scripts/libpng-1.6.56-build.py`](scripts/libpng-1.6.56-build.py) |
| FreeType | `freetype` | 字体渲染库（TrueType/OpenType 等） | [`docs/freetype-build.md`](docs/freetype-build.md) | [`scripts/freetype-build.py`](scripts/freetype-build.py) |
| OpenSceneGraph | `OpenSceneGraph-3.6` | 3D 场景图形引擎与插件体系（3.6 维护分支 + GL3/4.5 定制） | [`docs/OpenSceneGraph-3.6-build.md`](docs/OpenSceneGraph-3.6-build.md) | [`scripts/OpenSceneGraph-3.6-build.py`](scripts/OpenSceneGraph-3.6-build.py) |
| Assimp | `assimp-6.0.4` | 3D 模型导入与场景处理 | [`docs/assimp-6.0.4-build.md`](docs/assimp-6.0.4-build.md) | [`scripts/assimp-6.0.4-build.py`](scripts/assimp-6.0.4-build.py) |
| OpenCV | `opencv-4.5.1` | 计算机视觉库（静/动双配置、四前缀安装；可选 contrib、FFmpeg、NASM，见文档） | [`docs/opencv-4.5.1-build.md`](docs/opencv-4.5.1-build.md) | [`scripts/opencv-4.5.1-build.py`](scripts/opencv-4.5.1-build.py) |
| Highway | `highway-1.3.0` | SIMD / 可移植向量抽象 | [`docs/highway-1.3.0-build.md`](docs/highway-1.3.0-build.md) | [`scripts/highway-1.3.0-build.py`](scripts/highway-1.3.0-build.py) |
| Eclipse Paho MQTT C | `eclipse-paho_paho.mqtt.c-1.3.16` | MQTT C 客户端库 | [`docs/eclipse-paho_paho.mqtt.c-1.3.16-build.md`](docs/eclipse-paho_paho.mqtt.c-1.3.16-build.md) | [`scripts/eclipse-paho_paho.mqtt.c-1.3.16-build.py`](scripts/eclipse-paho_paho.mqtt.c-1.3.16-build.py) |
| Eclipse Paho MQTT C++ | `paho.mqtt.cpp-1.6.0` | MQTT C++ 客户端（依赖 Paho C） | [`docs/paho.mqtt.cpp-1.6.0-build.md`](docs/paho.mqtt.cpp-1.6.0-build.md) | [`scripts/paho.mqtt.cpp-1.6.0-build.py`](scripts/paho.mqtt.cpp-1.6.0-build.py) |
| libtiff | `libtiff-4.7.1` | TIFF 图像库（推荐先编 zlib、libjpeg-turbo） | [`docs/libtiff-4.7.1-build.md`](docs/libtiff-4.7.1-build.md) | [`scripts/libtiff-4.7.1-build.py`](scripts/libtiff-4.7.1-build.py) |
| Draco | `draco-1.5.7` | 3D 网格与点云压缩库 | [`docs/draco-1.5.7-build.md`](docs/draco-1.5.7-build.md) | [`scripts/draco-1.5.7-build.py`](scripts/draco-1.5.7-build.py) |
| Spout2-lean | `Spout2-lean` | Spout 2.007.011 精简分支：Windows 上应用间共享 OpenGL/DirectX 纹理（SpoutGL 静态+动态、可选 SpoutLibrary / SpoutDX），附 `SpoutSender` / `SpoutReceiver` 收发验证工具。**仅 Windows** | [`docs/Spout2-lean-build.md`](docs/Spout2-lean-build.md) | [`scripts/Spout2-lean-build.py`](scripts/Spout2-lean-build.py) |
| miniz | `miniz-3.1.1` | 单文件压缩库（zlib / Deflate 兼容，另含 PNG 与 ZIP 归档接口）；**静态单库**，构建入口 `CMakeLists.txt` 为本仓库新增 | [`docs/miniz-3.1.1-build.md`](docs/miniz-3.1.1-build.md) | [`scripts/miniz-3.1.1-build.py`](scripts/miniz-3.1.1-build.py) |

新增库时：复制 `scripts/_TEMPLATE-build.py` 与 `docs/_TEMPLATE-build.md`，并按 Skill **`thirdparty-windows-build`**（[`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)）落地；**完成后请在本表增加一行**，便于检索。

---

## 用法

### Windows

1. 安装 **Visual Studio 2022**（含「使用 C++ 的桌面开发」）与 **CMake**。
2. 在仓库根目录的 **`thirdParty`** 文件夹内，将 [`thirdparty-config.example.py`](thirdParty/thirdparty-config.example.py) 复制为 **`thirdparty-config.py`**（该文件已列入 `.gitignore`，不提交），并按本机情况填写其中的 **`THIRD_PARTY_*`**。
3. 打开 **Developer PowerShell for VS 2022**（x64），在仓库根目录执行：
   ```powershell
   python scripts/<库名>-build.py
   ```
4. 具体依赖以各库的 **`docs/<库名>-build.md`** 为准；OpenSSL / NASM 等仓库外路径见 **`thirdParty/thirdparty-config.py`**。

### macOS

1. 安装 **Xcode Command Line Tools**：`xcode-select --install`
2. 安装 **CMake** 3.22+：`brew install cmake`
3. 运行 Python 构建脚本（自动检测平台与架构）：
   ```bash
   python3 scripts/<库名>-build.py
   ```
4. 产物安装到 `lib/<库名>/macos-{arm64|x86_64}-{release|debug}[-static]`

---

## 构建向导（可选，Web）

[`tools/build-wizard/`](tools/build-wizard) 提供基于 **Next.js** 的本地网页工具，用于：

- 在浏览器中阅读 **`docs/*-build.md`** 等 Markdown 说明；
- 勾选或填写 **`scripts/wizard/<projName>.yaml`** 中的 CMake 相关意向（`schemaVersion: 2`），保存后直接写回该 YAML；
- 在单独页面编辑本机 **`thirdParty/thirdparty-config.py`**（若不存在则从 `thirdparty-config.example.py` 预填）。

该工具**不替代**各库的 **`*-build.py`** 实际编译流程；真实构建仍按上一节在终端中执行脚本。**Save** 会按 [`WIZARD-CMAKE-SYNC.md`](docs/WIZARD-CMAKE-SYNC.md) 尽量同步 **`cmakeOptions`** 到同名的 **`*-build.py`** 字面量 **`-D`**。

### 环境与启动

1. 安装 **Node.js**（建议 LTS），本机需能运行 `npm`。
2. 在仓库根目录下进入向导目录并安装依赖、启动开发服务：

   ```powershell
   Set-Location <仓库根>\tools\build-wizard
   npm install
   npm run dev
   ```

3. 浏览器访问 **`http://localhost:3000`**。

若启动进程的工作目录不是 `tools/build-wizard`，可设置环境变量 **`THIRD_PARTY_REPO_ROOT`** 为仓库根目录的绝对路径。

---

## 参考

- **完整维护约定**（路径、文档结构、脚本、`thirdParty`、向导流程）：Cursor Skill **`thirdparty-windows-build`** — [`.cursor/skills/thirdparty-windows-build/SKILL.md`](.cursor/skills/thirdparty-windows-build/SKILL.md)
- 仓库根索引（指向 Skill）：[`AGENTS.md`](AGENTS.md)
- 构建向导细节与英文说明：[`tools/build-wizard/README.md`](tools/build-wizard/README.md)
