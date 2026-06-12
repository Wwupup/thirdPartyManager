# zlib 1.3.2 — macOS 编译说明

本文档针对仓库内源码路径：`source/zlib-1.3.2`。

zlib 1.3.x 使用 **CMake**（要求 **3.12+**），支持 **`ZLIB_BUILD_SHARED` 与 `ZLIB_BUILD_STATIC` 同时为 ON**，一次配置即可生成动态库与静态库。无外部依赖。

macOS 使用**单配置** CMake 生成器，因此 Release 与 Debug 需分两个 build 目录。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **Xcode Command Line Tools** | 提供 Apple Clang、make。`xcode-select --install` 安装 |
| **CMake** | **3.12 及以上**。`brew install cmake` 或从 [cmake.org](https://cmake.org/download/) 下载 |
| **Python 3** | macOS 自带 `/usr/bin/python3` |

---

## 2. 目录约定

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}/source/zlib-1.3.2` |
| 构建（Release / Debug） | `{ROOT}/build/zlib-1.3.2/release`、`debug` |
| 安装 Release / Debug | `{ROOT}/lib/zlib-1.3.2/macos-{arch}-release`、`macos-{arch}-debug` |

其中 `{arch}` 为当前架构（`arm64` 或 `x86_64`）。

---

## 3. 逐步执行

### 3.1 推荐：Python 脚本（跨平台统一）

```bash
python3 source/build-guide/zlib-1.3.2-build.py
```

### 3.2 等价：逐步手动执行

```bash
ROOT="/path/to/thirdpartyManager"
ARCH=$(uname -m)
SRC="$ROOT/source/zlib-1.3.2"
BUILD="$ROOT/build/zlib-1.3.2"
LIB="$ROOT/lib/zlib-1.3.2/macos-${ARCH}"

# --- Release ---
cmake -S "$SRC" -B "$BUILD/release" \
    -DCMAKE_BUILD_TYPE=Release \
    -DZLIB_BUILD_SHARED=ON \
    -DZLIB_BUILD_STATIC=ON \
    -DZLIB_BUILD_TESTING=OFF \
    -DCMAKE_INSTALL_PREFIX="$LIB-release"

cmake --build "$BUILD/release"
cmake --install "$BUILD/release"

# --- Debug ---
cmake -S "$SRC" -B "$BUILD/debug" \
    -DCMAKE_BUILD_TYPE=Debug \
    -DZLIB_BUILD_SHARED=ON \
    -DZLIB_BUILD_STATIC=ON \
    -DZLIB_BUILD_TESTING=OFF \
    -DCMAKE_INSTALL_PREFIX="$LIB-debug"

cmake --build "$BUILD/debug"
cmake --install "$BUILD/debug"
```

---

## 4. 关键 CMake 选项

| 选项 | 默认 | 含义 |
|------|------|------|
| `ZLIB_BUILD_SHARED` | `ON` | 构建动态库（`.dylib`） |
| `ZLIB_BUILD_STATIC` | `ON` | 构建静态库（`.a`） |
| `ZLIB_BUILD_TESTING` | `ON` | 构建测试；脚本默认 `OFF` |
| `ZLIB_PREFIX` | `OFF` | 为符号加前缀（高级用法） |

---

## 5. 产物说明

以 arm64 Release 为例：

- **头文件**：`include/zlib.h`、`include/zconf.h`
- **动态库**：`lib/libz.1.3.2.dylib`（带版本符号链接 `libz.1.dylib` → `libz.dylib`）
- **静态库**：`lib/libz.a`
- **CMake 包**：`lib/cmake/zlib/ZLIBConfig.cmake`

Debug 库名带 `d` 后缀（如 `libzd.1.3.2.dylib`、`libzd.a`）。

---

## 6. 验证构建

若将 `ZLIB_BUILD_TESTING` 设为 `ON` 重新配置：

```bash
cd build/zlib-1.3.2/release
ctest
```

---

## 7. 与其它库的配合

- **libpng** 依赖 zlib。请先完成 zlib 安装，再编译 libpng。libpng 通过 `CMAKE_PREFIX_PATH` 指向 zlib 安装前缀来查找。

---

## 8. 参考

- 上游：`source/zlib-1.3.2/README`
- 本仓库脚本：`source/build-guide/zlib-1.3.2-build.py`
- Windows 编译说明：`source/build-guide/zlib-1.3.2-windows.md`
