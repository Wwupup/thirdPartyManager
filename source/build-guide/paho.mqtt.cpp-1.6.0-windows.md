# Eclipse Paho MQTT C++ 1.6.0 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/paho.mqtt.cpp-1.6.0`。

[Paho MQTT C++](https://github.com/eclipse/paho.mqtt.cpp) 使用 **CMake**（要求 **3.13+**，见顶层 `CMakeLists.txt`）。库为 **C++17**。上游说明见源码根目录 `README.md`。

**本仓库默认流程**：先单独编译并安装 **Eclipse Paho C**（`source/eclipse-paho_paho.mqtt.c-1.3.16`，见 `eclipse-paho_paho.mqtt.c-1.3.16-windows.md`），再编译 C++，且 **`PAHO_WITH_MQTT_C=OFF`**，通过 **`find_package(eclipse-paho-mqtt-c 1.3.14 REQUIRED)`** 与 **`CMAKE_PREFIX_PATH`** 使用已安装的 C 库。**OpenSSL** 默认启用（**`PAHO_WITH_SSL=ON`**），需与 Paho C 的 SSL 构建一致。

可选：若改为 **`PAHO_WITH_MQTT_C=ON`**，可从子模块 `externals/paho.mqtt.c` 捆绑编译（需初始化子模块）；本说明以 **外置 Paho C** 为主。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.13 及以上** |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64**；需支持 **C++17** |
| **eclipse-paho-mqtt-c** | **≥ 1.3.14**（建议 **1.3.16**）。须已按本仓库 **`eclipse-paho_paho.mqtt.c-1.3.16-build.ps1`** 安装到约定前缀（Release 与 Debug 两套） |
| **OpenSSL** | **默认启用 SSL**：路径在 **`thirdParty/thirdparty-config.ps1`** 的 **`$ThirdParty_OpenSslRoot`**；**`OPENSSL_ROOT_DIR`** 环境变量优先 |

在 **Developer PowerShell for VS 2022** 中操作。

---

## 2. 目录约定

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\paho.mqtt.cpp-1.6.0` |
| 构建 | `{ROOT}\build\paho.mqtt.cpp-1.6.0` |
| Paho C 安装 | `{ROOT}\lib\eclipse-paho_paho.mqtt.c-1.3.16\vs2022-x64-release` 与 `...\vs2022-x64-debug` |
| C++ 安装 Release / Debug | `{ROOT}\lib\paho.mqtt.cpp-1.6.0\vs2022-x64-release`、`...\vs2022-x64-debug` |

---

## 3. 逐步执行（VS2022 x64）

### 3.1 顺序

1. 编译并安装 **Paho C**（含 SSL）：`source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-build.ps1`
2. 编译并安装 **Paho C++**：`source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1`

### 3.2 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（含 **`$ThirdParty_OpenSslRoot`**，或改用 **`OPENSSL_ROOT_DIR`**）。若 Paho C 未安装到默认前缀，需改脚本中的 **`$PahoCProjName`** / 相关路径。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\paho.mqtt.cpp-1.6.0-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 3.3 等价：单段 PowerShell（可复制粘贴）

```powershell
$ErrorActionPreference = 'Stop'
$Root = 'E:\projects\thirdParty'  # change if your clone path differs
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = 'paho.mqtt.cpp-1.6.0'
$PahoCProjName = 'eclipse-paho_paho.mqtt.c-1.3.16'
$OpenSslRoot = if ($env:OPENSSL_ROOT_DIR -and $env:OPENSSL_ROOT_DIR.Trim()) {
    ($env:OPENSSL_ROOT_DIR.Trim().TrimEnd('\') -replace '\\', '/')
} else {
    ($ThirdParty_OpenSslRoot.Trim().TrimEnd('\') -replace '\\', '/')
}
$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')
$PahoCPrefix = ((Join-Path $Root "lib\$PahoCProjName\vs2022-x64-release") -replace '\\', '/')
$PahoCPrefixDebug = ((Join-Path $Root "lib\$PahoCProjName\vs2022-x64-debug") -replace '\\', '/')
$cmakePrefixPath = "$PahoCPrefix;$PahoCPrefixDebug"

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

& cmake '-G' 'Visual Studio 17 2022' '-A' 'x64' `
  '-DPAHO_WITH_MQTT_C=OFF' `
  '-DPAHO_BUILD_SHARED=ON' `
  '-DPAHO_BUILD_STATIC=ON' `
  '-DPAHO_WITH_SSL=ON' `
  "-DOPENSSL_ROOT_DIR=$OpenSslRoot" `
  "-DCMAKE_PREFIX_PATH=$cmakePrefixPath" `
  '-DPAHO_BUILD_TESTS=OFF' `
  '-DPAHO_BUILD_EXAMPLES=OFF' `
  '-DPAHO_BUILD_DOCUMENTATION=OFF' `
  "-DCMAKE_INSTALL_PREFIX=$Prefix" `
  $Src

& cmake --build . --config Release
& cmake --build . --config Debug
& cmake --install . --config Release
& cmake --install . --config Debug --prefix $PrefixDebug
```

---

## 4. 关键 CMake 选项

| 选项 | 本脚本取值 | 含义 |
|------|------------|------|
| `PAHO_WITH_MQTT_C` | `OFF` | 不捆绑 `externals/paho.mqtt.c`，使用已安装的 **eclipse-paho-mqtt-c** |
| `CMAKE_PREFIX_PATH` | 见脚本 | 包含 Paho C 的 Release 与 Debug **安装前缀**，便于多配置查找 |
| `PAHO_WITH_SSL` | `ON` | 链接 SSL 版 Paho C（`paho-mqtt3as` 等），并要求 **`find_package(OpenSSL)`** 成功 |
| `OPENSSL_ROOT_DIR` | 见脚本 | 与编译 Paho C 时使用的 OpenSSL 根目录一致 |
| `PAHO_BUILD_SHARED` | `ON` | 构建动态库（如 `paho-mqttpp3.dll`） |
| `PAHO_BUILD_STATIC` | `ON` | 构建静态库 |
| `PAHO_BUILD_TESTS` | `OFF` | 单元测试需 Catch2 |
| `PAHO_BUILD_EXAMPLES` | `OFF` | 示例程序 |
| `PAHO_BUILD_DOCUMENTATION` | `OFF` | API 文档需 Doxygen |

若 **`PAHO_WITH_SSL=OFF`**，须同步使用 **未启用 SSL 的 Paho C 安装**，否则链接目标不一致。

---

## 5. 产物说明

安装前缀下常见内容（名称以实际生成结果为准）：

- **C++ 动态库**：`bin/paho-mqttpp3.dll`（及 PDB 等），`lib/paho-mqttpp3.lib`（导入库）
- **C++ 静态库**：`lib/paho-mqttpp3-static.lib` 等
- **CMake 包**：`lib/cmake/PahoMqttCpp/`，供 `find_package(PahoMqttCpp)`

**Paho C** 由单独前缀提供，不再随本工程重复安装。

使用静态 C++ 库时通常需定义 **`PAHO_MQTTPP_STATIC`** 等（见上游头文件 `mqtt/export.h` 与示例）。

---

## 6. 验证构建

若将 `PAHO_BUILD_TESTS` 设为 `ON` 并配置好 Catch2，可在构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\paho.mqtt.cpp-1.6.0
ctest -C Release
```

---

## 7. 参考

- 上游：`source/paho.mqtt.cpp-1.6.0/README.md`
- Paho C（本仓库）：`source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md`
- 本仓库脚本：`source/build-guide/paho.mqtt.cpp-1.6.0-build.ps1`
