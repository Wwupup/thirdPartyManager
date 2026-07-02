# Assimp 6.0.4 — 编译说明

源码路径：`source/assimp-6.0.4`。

Assimp 使用 **CMake**（要求 **3.16+**），同一配置只能生成静态或动态库（`BUILD_SHARED_LIBS`）。本脚本分两个 build 子目录分别编译 shared/static。

---

## 1. 快速开始

### 推荐：Python 脚本（跨平台统一）

```bash
# Windows (Developer PowerShell for VS 2022)
python scripts/assimp-6.0.4-build.py

# macOS
python3 scripts/assimp-6.0.4-build.py
```

---

## 2. Windows (VS2022 x64)

**环境要求：**

| 依赖 | 说明 |
|------|------|
| CMake | 3.16 及以上 |
| Visual Studio 2022 | 工作负载：使用 C++ 的桌面开发；x64 |

在 **Developer PowerShell for VS 2022** 中操作。

**目录约定：**

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\assimp-6.0.4` |
| 构建 (shared) | `{ROOT}\build\assimp-6.0.4\shared` |
| 构建 (static) | `{ROOT}\build\assimp-6.0.4\static` |
| 安装 | `{ROOT}\lib\assimp-6.0.4\vs2022-x64-release`、`...-debug`、`...-release-static`、`...-debug-static` |

**关键 CMake 选项：**

| 选项 | 默认 | 含义 |
|------|------|------|
| `BUILD_SHARED_LIBS` | `ON` | 动态库 vs 静态库 |
| `ASSIMP_BUILD_TESTS` | `ON` | 构建测试；脚本默认 `OFF` |
| `ASSIMP_BUILD_ASSIMP_TOOLS` | `ON` | 构建命令行工具；脚本默认 `OFF` |
| `ASSIMP_BUILD_SAMPLES` | `ON` | 构建示例；脚本默认 `OFF` |
| `ASSIMP_WARNINGS_AS_ERRORS` | `OFF` | 警告视为错误；脚本显式 `OFF` |

**产物：**
- 头文件：`include/assimp/`
- 动态库：`bin/assimp*.dll`，导入库 `lib/assimp*.lib`
- 静态库：`lib/assimp*.lib`（static 目录下）
- CMake 包：`lib/cmake/assimp-6.0/assimp-config.cmake`

---

## 3. macOS

**环境要求：**

| 依赖 | 说明 |
|------|------|
| Xcode Command Line Tools | `xcode-select --install` |
| CMake | 3.16+. `brew install cmake` |
| Python 3 | macOS 自带 |

**目录约定：**

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}/source/assimp-6.0.4` |
| 构建 | `{ROOT}/build/assimp-6.0.4/{shared,static}-{release,debug}` |
| 安装 | `{ROOT}/lib/assimp-6.0.4/macos-{arch}-{release,debug}[-static]` |

其中 `{arch}` 为当前架构（`arm64` 或 `x86_64`）。

**产物（arm64 Release 为例）：**
- 头文件：`include/assimp/`
- 动态库：`lib/libassimp.6.dylib`
- 静态库：`lib/libassimp.a`
- CMake 包：`lib/cmake/assimp-6.0/assimp-config.cmake`

---

## 4. 参考

- 上游：`source/assimp-6.0.4/README.md`
- 构建脚本：`scripts/assimp-6.0.4-build.py`
