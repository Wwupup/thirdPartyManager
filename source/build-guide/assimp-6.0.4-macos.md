# Assimp 6.0.4 — macOS 编译说明

本文档针对仓库内源码路径：`source/assimp-6.0.4`。

Assimp 使用 **CMake**（要求 **3.22+**），在 macOS 上通过 **Apple Clang**（Xcode Command Line Tools 自带）编译，支持 arm64（Apple Silicon）与 x86_64（Intel）架构。

**与 Windows 的关键区别**：macOS 使用**单配置** CMake 生成器（Unix Makefiles），`CMAKE_BUILD_TYPE` 在 configure 阶段确定，同一 build 目录只出一种配置。因此 shared/static × Release/Debug 共需 **4 个独立 build 目录**。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **Xcode Command Line Tools** | 提供 Apple Clang、make 等。终端运行 `xcode-select --install` 安装（或 `xcode-select -p` 检查是否已安装） |
| **CMake** | **3.22 及以上**。推荐 `brew install cmake`，或从 [cmake.org](https://cmake.org/download/) 下载 `.pkg` |
| **Python 3** | macOS 自带 `/usr/bin/python3`，用于运行构建脚本 |

可选：安装 **Ninja**（`brew install ninja`）可加速编译，脚本默认使用 Unix Makefiles。

---

## 2. 目录约定

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}/source/assimp-6.0.4` |
| 构建（4 个目录） | `{ROOT}/build/assimp-6.0.4/shared-release`、`shared-debug`、`static-release`、`static-debug` |
| 安装（动态 Release / Debug） | `{ROOT}/lib/assimp-6.0.4/macos-{arch}-release`、`macos-{arch}-debug` |
| 安装（静态 Release / Debug） | `{ROOT}/lib/assimp-6.0.4/macos-{arch}-release-static`、`macos-{arch}-debug-static` |

其中 `{arch}` 为当前机器架构（`arm64` 或 `x86_64`），脚本通过 `platform.machine()` 自动检测。

---

## 3. 逐步执行

### 3.1 推荐：Python 脚本（跨平台统一）

仓库内脚本：`source/build-guide/assimp-6.0.4-build.py`

在仓库根目录或任意位置执行：

```bash
python3 source/build-guide/assimp-6.0.4-build.py
```

或先 `cd` 到脚本目录：

```bash
cd source/build-guide
python3 assimp-6.0.4-build.py
```

脚本会自动检测平台为 macOS，依次执行 shared-release、shared-debug、static-release、static-debug 四个变体的配置、编译与安装。

### 3.2 等价：逐步手动执行

如需自定义参数或理解每一步，以下是等价的手动命令。

```bash
# 切换到仓库根目录
cd /path/to/thirdpartyManager

# 定义路径
SRC="source/assimp-6.0.4"
ARCH=$(uname -m)  # arm64 或 x86_64
BUILD="build/assimp-6.0.4"
LIB="lib/assimp-6.0.4/macos-${ARCH}"

# --- shared, Release ---
cmake -S "$SRC" -B "$BUILD/shared-release" \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=ON \
    -DASSIMP_BUILD_TESTS=OFF \
    -DASSIMP_WARNINGS_AS_ERRORS=OFF \
    -DASSIMP_BUILD_ASSIMP_TOOLS=OFF \
    -DASSIMP_BUILD_SAMPLES=OFF \
    -DCMAKE_INSTALL_PREFIX="$LIB-release"

cmake --build "$BUILD/shared-release"
cmake --install "$BUILD/shared-release"

# --- shared, Debug ---
cmake -S "$SRC" -B "$BUILD/shared-debug" \
    -DCMAKE_BUILD_TYPE=Debug \
    -DBUILD_SHARED_LIBS=ON \
    -DASSIMP_BUILD_TESTS=OFF \
    -DASSIMP_WARNINGS_AS_ERRORS=OFF \
    -DASSIMP_BUILD_ASSIMP_TOOLS=OFF \
    -DASSIMP_BUILD_SAMPLES=OFF \
    -DCMAKE_INSTALL_PREFIX="$LIB-debug"

cmake --build "$BUILD/shared-debug"
cmake --install "$BUILD/shared-debug"

# --- static, Release ---
cmake -S "$SRC" -B "$BUILD/static-release" \
    -DCMAKE_BUILD_TYPE=Release \
    -DBUILD_SHARED_LIBS=OFF \
    -DASSIMP_BUILD_TESTS=OFF \
    -DASSIMP_WARNINGS_AS_ERRORS=OFF \
    -DASSIMP_BUILD_ASSIMP_TOOLS=OFF \
    -DASSIMP_BUILD_SAMPLES=OFF \
    -DCMAKE_INSTALL_PREFIX="$LIB-release-static"

cmake --build "$BUILD/static-release"
cmake --install "$BUILD/static-release"

# --- static, Debug ---
cmake -S "$SRC" -B "$BUILD/static-debug" \
    -DCMAKE_BUILD_TYPE=Debug \
    -DBUILD_SHARED_LIBS=OFF \
    -DASSIMP_BUILD_TESTS=OFF \
    -DASSIMP_WARNINGS_AS_ERRORS=OFF \
    -DASSIMP_BUILD_ASSIMP_TOOLS=OFF \
    -DASSIMP_BUILD_SAMPLES=OFF \
    -DCMAKE_INSTALL_PREFIX="$LIB-debug-static"

cmake --build "$BUILD/static-debug"
cmake --install "$BUILD/static-debug"
```

---

## 4. 关键 CMake 选项

| 选项 | 默认（上游） | 含义 |
|------|----------------|------|
| `BUILD_SHARED_LIBS` | `ON` | `ON`：动态库（`.dylib`）；`OFF`：静态库（`.a`） |
| `ASSIMP_BUILD_ZLIB` | 非 Windows 上为 `OFF` | `OFF` 时搜索系统 zlib（macOS 自带）；`ON` 时用仓库内自带 zlib |
| `ASSIMP_INJECT_DEBUG_POSTFIX` | `ON` | Debug 库名带 `d` 后缀，便于与 Release 并存 |
| `ASSIMP_BUILD_TESTS` | `ON` | 单元测试（脚本默认 `OFF`） |
| `ASSIMP_WARNINGS_AS_ERRORS` | `ON` | 警告视为错误（脚本默认 `OFF`） |
| `ASSIMP_BUILD_ASSIMP_TOOLS` | `OFF` | 命令行工具 `assimp_cmd` 等 |
| `ASSIMP_NO_EXPORT` | `OFF` | `ON` 时禁用导出功能 |
| `ASSIMP_BUILD_FRAMEWORK` | `OFF` | `ON` 时构建 macOS `.framework` 包（通常不需要） |

更多选项见上游 `source/assimp-6.0.4/Build.md`。

---

## 5. 产物说明

以 arm64 Release 为例（Debug 库名带 `d` 后缀）：

- **动态库**：`lib/macos-arm64-release/lib/libassimp.6.dylib`（带版本符号链接）
- **静态库**：`lib/macos-arm64-release-static/lib/libassimp.a`
- **头文件**：各安装前缀下的 `include/assimp/`
- **CMake 包**：`lib/cmake/assimp-6.0/`

---

## 6. 验证构建

若在某次 configure 中将 `ASSIMP_BUILD_TESTS` 设为 `ON`：

```bash
cd build/assimp-6.0.4/shared-release
ctest
```

---

## 7. 参考

- 上游：`source/assimp-6.0.4/Build.md`
- 本仓库脚本：`source/build-guide/assimp-6.0.4-build.py`
- Windows 编译说明：`source/build-guide/assimp-6.0.4-windows.md`
