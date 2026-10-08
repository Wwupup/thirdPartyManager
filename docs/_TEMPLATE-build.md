# <显示名称> — 编译说明

本文档针对仓库内源码路径：`source/<源码文件夹名>/`。

<!-- 简介：官方构建系统（CMake / Meson / 其它）、版本要求、重要限制（例如不能在源码树内 configure、是否支持 add_subdirectory）、以及「静态库与动态库能否在同一次配置里共存」「Release/Debug 能否共用一个构建目录」这两点必须写清楚。 -->

---

## 1. 快速开始

### 推荐：Python 脚本（跨平台统一）

```bash
# Windows (Developer PowerShell for VS 2022)
python scripts/<源码文件夹名>-build.py

# macOS
python3 scripts/<源码文件夹名>-build.py
```

脚本自己解析仓库根（`ROOT = Path(__file__).resolve().parent.parent`），所以请在**仓库根目录**执行，不需要预先设置任何路径变量。

<!-- 若本库不支持 macOS，删掉上面那条 python3 并在此说明原因（例如上游 CMakeLists.txt 在非 WIN32 直接 return）。 -->

---

## 2. Windows (VS2022 x64)

**环境要求：**

| 依赖 | 说明 |
|------|------|
| CMake | <!-- 版本要求 --> |
| Visual Studio 2022 | 工作负载：使用 C++ 的桌面开发；**x64** |
| 其它 | <!-- NASM、Python、Perl 等；仓库外 SDK 路径走 thirdParty/thirdparty-config.py --> |

在 **Developer PowerShell for VS 2022** 中操作，以便 PATH 中带 x64 的 `cl` 与相关工具。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

**目录约定：**

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\<源码文件夹名>` |
| 构建 | `{ROOT}\build\<源码文件夹名>` |
| 安装 | Release → `{ROOT}\lib\<源码文件夹名>\vs2022-x64-release`，Debug → `{ROOT}\lib\<源码文件夹名>\vs2022-x64-debug` |

<!-- 两种常见情形，二选一写清楚：
     (a) 静/动能在一次配置里共存（如 zlib、libpng、SpoutGL）→ 只需 Release / Debug 分离构建目录或前缀；
     (b) 静/动在同一次配置里二选一（如 Assimp、Highway、libtiff 的 BUILD_SHARED_LIBS）→ 拆
         build/<源码文件夹名>/shared 与 /static 两套，且静/动各用不同安装前缀，避免同名 .lib 互相覆盖。
     另注：若上游用绝对路径安装（DESTINATION ${CMAKE_INSTALL_PREFIX}/include/...），则
     cmake --install --prefix 无法改写，Release 与 Debug 必须各有一个自己的构建目录。 -->

**仓库外依赖（若有）：** 在仓库根的 **`thirdParty`** 文件夹内，从 **`thirdparty-config.example.py`** 复制出 **`thirdparty-config.py`**（已列入 `.gitignore`，不提交），按本机情况填写 **`THIRD_PARTY_*`**。需要用到时脚本会经 `thirdparty_load_config` 读取；若本库不需要仓库外依赖，请写明「本脚本不读取仓库外配置」而不是让读者去准备它。

**关键 CMake 选项：**

| 选项 | 默认 | 含义 |
|------|------|------|
| <!-- ID，须与 scripts/wizard/<源码文件夹名>.yaml 中 cmakeOptionDefs[].id 及脚本里字面量 -D 一致 --> | <!-- 默认值 --> | <!-- 说明 --> |

<!-- 不在向导里管理的上游选项，另用一张表列出，注明「按需在命令行手工追加」。 -->

**产物：**

- 头文件：<!-- include/... -->
- 动态库：<!-- bin/ 下 DLL，lib/ 下导入库 -->
- 静态库：<!-- lib/ 下 .lib -->
- CMake 包：<!-- lib/cmake/...，导出的命名空间（如 Spout2::） -->

---

## 3. macOS

<!-- 上游不支持则整节删除，并在第 1 节说明原因。 -->

**环境要求：**

| 依赖 | 说明 |
|------|------|
| Xcode Command Line Tools | `xcode-select --install` |
| CMake | <!-- 版本要求 -->，`brew install cmake` |
| Python 3 | macOS 自带 |

**目录约定：** 源码 `{ROOT}/source/<源码文件夹名>`；构建 `{ROOT}/build/<源码文件夹名>/<变体>`；安装 `{ROOT}/lib/<源码文件夹名>/macos-{arch}-{release,debug}`，其中 `{arch}` 为 `arm64` 或 `x86_64`。

---

## 4. 等价手工命令（可复制粘贴）

在仓库根目录执行（与脚本行为一致；路径按需替换）：

```bash
cmake -G "Visual Studio 17 2022" -A x64 \
      -S source/<源码文件夹名> -B build/<源码文件夹名> \
      -DCMAKE_INSTALL_PREFIX=<仓库根>/lib/<源码文件夹名>/vs2022-x64-release \
      <!-- 与向导一致的 -D<Id>=ON|OFF 字面量 -->
cmake --build   build/<源码文件夹名> --config Release
cmake --build   build/<源码文件夹名> --config Debug
cmake --install build/<源码文件夹名> --config Release
cmake --install build/<源码文件夹名> --config Debug --prefix <仓库根>/lib/<源码文件夹名>/vs2022-x64-debug
```

---

## 5. 验证构建

```bash
# Windows
cd build/<源码文件夹名> && ctest -C Release
```

<!-- 上游无测试目标时，改为「检查安装产物是否齐全」并列出预期文件。 -->

---

## 6. 参考

- 上游：`source/<源码文件夹名>/<!-- BUILDING.md、CMakeLists.txt 等 -->`
- 本仓库脚本：`scripts/<源码文件夹名>-build.py`；向导配置：`scripts/wizard/<源码文件夹名>.yaml`
- 向导同步约定：`docs/WIZARD-CMAKE-SYNC.md`
