# Eclipse Paho MQTT C 1.3.16 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/eclipse-paho_paho.mqtt.c-1.3.16`。

[Eclipse Paho C](https://github.com/eclipse/paho.mqtt.c) 使用 **CMake**（要求 **3.12+**，见顶层 `CMakeLists.txt`）。本仓库脚本默认 **同时构建静态库与动态库**，并 **默认启用 OpenSSL（`PAHO_WITH_SSL=ON`）**，以便后续与 **`paho.mqtt.cpp`**（同样默认 SSL）对齐。

上游说明见源码根目录 `README.md`。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.12 及以上** |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |
| **OpenSSL** | **本仓库默认需要**：用于 `PAHO_WITH_SSL=ON`。路径在 **`thirdParty/thirdparty-config.py`** 的 **`THIRD_PARTY_OpensslRoot`**；环境变量 **`OPENSSL_ROOT_DIR`** 若已设置则优先（与脚本一致） |

在 **Developer PowerShell for VS 2022** 中操作。

---

## 2. 目录约定

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\eclipse-paho_paho.mqtt.c-1.3.16` |
| 构建 | `{ROOT}\build\eclipse-paho_paho.mqtt.c-1.3.16` |
| 安装 Release / Debug | `{ROOT}\lib\eclipse-paho_paho.mqtt.c-1.3.16\vs2022-x64-release`、`...\vs2022-x64-debug` |

`{ROOT}` 为仓库根目录；脚本自身解析仓库根 **`ROOT`**（`Path(__file__).resolve().parent.parent`），勿硬编码。

---

## 3. 逐步执行（VS2022 x64）

### 3.1 推荐：Python 脚本

仓库内脚本：`scripts/eclipse-paho_paho.mqtt.c-1.3.16-build.py`

1. 在仓库根目录的 **`thirdParty`** 文件夹内，从 **`thirdparty-config.example.py`** 复制 **`thirdparty-config.py`**，填写 **`THIRD_PARTY_OpensslRoot`**（或改用环境变量 **`OPENSSL_ROOT_DIR`**）。
2. 确认已安装 OpenSSL 开发文件（头文件与导入库等），路径与上述配置一致。
3. 在 **Developer PowerShell for VS 2022** 中，于仓库根目录执行：

```bash
# Windows (Developer PowerShell for VS 2022)
python scripts/eclipse-paho_paho.mqtt.c-1.3.16-build.py
```

### 3.2 等价：手工 CMake 命令（可复制粘贴）

```powershell
$Src = 'E:\projects\thirdPartyManager\source\eclipse-paho_paho.mqtt.c-1.3.16'
$Out = 'E:\projects\thirdPartyManager\build\eclipse-paho_paho.mqtt.c-1.3.16'
$Prefix      = 'E:/projects/thirdPartyManager/lib/eclipse-paho_paho.mqtt.c-1.3.16/vs2022-x64-release'
$PrefixDebug = 'E:/projects/thirdPartyManager/lib/eclipse-paho_paho.mqtt.c-1.3.16/vs2022-x64-debug'
# OpenSSL 根目录：设为 thirdParty/thirdparty-config.py 中 THIRD_PARTY_OpensslRoot 的值（或环境变量 OPENSSL_ROOT_DIR）
$OpenSslRoot = 'E:/ThirdParty/OpenSSL-Win64'

cmake -G "Visual Studio 17 2022" -A x64 -S $Src -B $Out `
  -DPAHO_BUILD_SHARED=ON `
  -DPAHO_BUILD_STATIC=ON `
  -DPAHO_WITH_SSL=ON `
  "-DOPENSSL_ROOT_DIR=$OpenSslRoot" `
  -DPAHO_HIGH_PERFORMANCE=ON `
  -DPAHO_ENABLE_TESTING=OFF `
  -DPAHO_BUILD_DOCUMENTATION=OFF `
  -DPAHO_BUILD_SAMPLES=OFF `
  -DPAHO_ENABLE_CPACK=OFF `
  "-DCMAKE_INSTALL_PREFIX=$Prefix"

cmake --build   $Out --config Release
cmake --build   $Out --config Debug
cmake --install $Out --config Release
cmake --install $Out --config Debug --prefix $PrefixDebug
```

---

## 4. 关键 CMake 选项

| 选项 | 本脚本取值 | 含义 |
|------|------------|------|
| `PAHO_BUILD_SHARED` / `PAHO_BUILD_STATIC` | `ON` | 同时产出动态库与静态库 |
| `PAHO_WITH_SSL` | `ON` | 构建带 TLS 的变体（如 `paho-mqtt3as` / `paho-mqtt3as-static` 等） |
| `OPENSSL_ROOT_DIR` | 见脚本 | 指向 OpenSSL 安装根目录，供 `find_package(OpenSSL)` |
| `PAHO_HIGH_PERFORMANCE` | `ON` | 关闭部分跟踪/堆跟踪（与 Paho C++ 捆绑构建时常用设置一致） |
| `PAHO_ENABLE_TESTING` | `OFF` | 不构建/运行测试套件 |
| `PAHO_BUILD_SAMPLES` | `OFF` | 示例程序 |
| `PAHO_ENABLE_CPACK` | `OFF` | 关闭 CPack 打包（简化安装） |

---

## 5. 产物说明

安装前缀下（路径以实际为准）：

- **CMake 包**：`lib/cmake/eclipse-paho-mqtt-c/`，供 `find_package(eclipse-paho-mqtt-c)`
- **头文件**：`include/` 下 `MQTTAsync.h`、`MQTTClient.h` 等
- **库**：启用 SSL 时包含异步 SSL 相关目标（如 `paho-mqtt3as` 及对应 static 变体）；具体文件名见 `lib/`、`bin/`

供 **`paho.mqtt.cpp`** 使用时，请保持 **先安装本库**（Release/Debug 两个前缀），再在 C++ 工程中设置 **`CMAKE_PREFIX_PATH`** 包含上述两个前缀（见 `docs/paho.mqtt.cpp-1.6.0-build.md`）。

---

## 6. 验证构建

若将 `PAHO_ENABLE_TESTING` 设为 `ON`，可在构建目录执行：

```powershell
Set-Location E:\projects\thirdPartyManager\build\eclipse-paho_paho.mqtt.c-1.3.16
ctest -C Release
```

---

## 7. 参考

- 上游：`source/eclipse-paho_paho.mqtt.c-1.3.16/README.md`
- 本仓库脚本：`scripts/eclipse-paho_paho.mqtt.c-1.3.16-build.py`
- 下游：`docs/paho.mqtt.cpp-1.6.0-build.md`
