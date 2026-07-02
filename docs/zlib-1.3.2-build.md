# zlib 1.3.2 — 编译说明

源码路径：`source/zlib-1.3.2`。

zlib 1.3.x 使用 **CMake**（要求 **3.12+**），支持 **`ZLIB_BUILD_SHARED` 与 `ZLIB_BUILD_STATIC` 同时为 ON**，一次配置即可生成动态库与静态库。无外部依赖。

---

## 1. 快速开始

### 推荐：Python 脚本（跨平台统一）

```bash
# Windows (Developer PowerShell for VS 2022)
python scripts/zlib-1.3.2-build.py

# macOS
python3 scripts/zlib-1.3.2-build.py
```

---

## 2. Windows (VS2022 x64)

**环境要求：**

| 依赖 | 说明 |
|------|------|
| CMake | 3.12 及以上 |
| Visual Studio 2022 | 工作负载：使用 C++ 的桌面开发；x64 |

在 **Developer PowerShell for VS 2022** 中操作。

**目录约定：**

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\zlib-1.3.2` |
| 构建 | `{ROOT}\build\zlib-1.3.2` |
| 安装 | `{ROOT}\lib\zlib-1.3.2\vs2022-x64-release`、`...\vs2022-x64-debug` |

**关键 CMake 选项：**

| 选项 | 默认 | 含义 |
|------|------|------|
| `ZLIB_BUILD_SHARED` | `ON` | 构建动态库 |
| `ZLIB_BUILD_STATIC` | `ON` | 构建静态库 |
| `ZLIB_BUILD_TESTING` | `ON` | 构建测试；脚本默认 `OFF` |

**产物：**
- 头文件：`include/zlib.h`、`include/zconf.h`
- 动态库：`bin/` 下 DLL，`lib/` 下导入库
- 静态库：`lib/` 下 `zs` 系列
- CMake 包：`lib/cmake/zlib/ZLIBConfig.cmake`

---

## 3. macOS

**环境要求：**

| 依赖 | 说明 |
|------|------|
| Xcode Command Line Tools | `xcode-select --install` |
| CMake | 3.12+. `brew install cmake` |
| Python 3 | macOS 自带 |

**目录约定：**

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}/source/zlib-1.3.2` |
| 构建 | `{ROOT}/build/zlib-1.3.2/release`、`debug` |
| 安装 | `{ROOT}/lib/zlib-1.3.2/macos-{arch}-release`、`macos-{arch}-debug` |

其中 `{arch}` 为当前架构（`arm64` 或 `x86_64`）。

**产物（arm64 Release 为例）：**
- 头文件：`include/zlib.h`、`include/zconf.h`
- 动态库：`lib/libz.1.3.2.dylib`
- 静态库：`lib/libz.a`
- CMake 包：`lib/cmake/zlib/ZLIBConfig.cmake`

Debug 库名带 `d` 后缀。

---

## 4. 验证构建

```bash
# Windows
cd build/zlib-1.3.2 && ctest -C Release

# macOS
cd build/zlib-1.3.2/release && ctest
```

---

## 5. 与其它库的配合

- **libpng** 依赖 zlib。请先完成 zlib 安装，再编译 libpng。
- libpng 通过 `CMAKE_PREFIX_PATH` 指向 zlib 的 Release/Debug 安装前缀。

---

## 6. 参考

- 上游：`source/zlib-1.3.2/README`
- 构建脚本：`scripts/zlib-1.3.2-build.py`
