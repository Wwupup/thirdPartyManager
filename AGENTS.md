# thirdParty 编译文档与脚本约定

本仓库用于存放第三方库源码与 **Windows x64 / Visual Studio 2022** 下的编译说明。新增或维护某一库的编译方案时，请遵守下文规则。

---

## 1. 文件位置与命名

| 类型 | 路径与命名 |
|------|------------|
| 源码目录 | `source/<源码文件夹名>/`（与上游解压目录名一致，常带版本号） |
| 编译说明 | `source/build-guide/<源码文件夹名>-windows.md` |
| 构建脚本 | `source/build-guide/<源码文件夹名>-build.ps1` |
| 构建向导包配置（YAML，`schemaVersion: 2`） | `source/build-guide/wizard/<源码文件夹名>.yaml`（与上两项同属 build-guide，供 Skill / 网页维护 CMake 意向） |
| 构建产物（约定） | `{ROOT}/build/<源码文件夹名>/` |
| 安装产物（约定） | `{ROOT}/lib/<源码文件夹名>/vs2022-x64-release` 与 `.../vs2022-x64-debug` |
| 仓库外依赖配置（示例，可提交） | `{ROOT}/thirdParty/thirdparty-config.example.ps1` |
| 仓库外依赖配置（本机，不入库） | `{ROOT}/thirdParty/thirdparty-config.ps1`（由示例复制，见 `.gitignore`） |
| 依赖配置加载脚本（可提交） | `{ROOT}/thirdParty/thirdparty-load-config.ps1` |

- **`<源码文件夹名>`** 三处必须一致（与 `source` 下文件夹同名），便于检索与脚本共用变量 `$ProjName`。
- 模版文件（仅作复制起点，勿当正式文档提交为「某库成品」）：`source/build-guide/_TEMPLATE-windows.md`、`_TEMPLATE-build.ps1`。

---

## 2. 目录与构建目标（固定约定）

除非用户明确要求其它布局，**默认**采用：

- `$Root`：第三方根目录；由 `*-build.ps1` 根据脚本路径解析（`source/build-guide` 的上两级），**不要**在脚本中硬编码盘符路径。
- `$Src = Join-Path $Root "source\$ProjName"`。
- `$Out = Join-Path $Root "build\$ProjName"`（CMake 生成目录，多配置时含 `Release/`、`Debug/`）。
- `$Prefix`：Release 安装前缀；`$PrefixDebug`：Debug 安装前缀（**两个前缀分离**，避免同名 `.lib` 在安装目录互相覆盖）。
- 传给 CMake 的安装路径建议将反斜杠规范为 **正斜杠**（对路径字符串做 `-replace '\\', '/'`），日志与跨工具更一致。

**默认构建目标**（在库的上游能力允许时）：

1. **Release** 与 **Debug** 均编译（`cmake --build . --config Release` / `Debug`）。
2. **静态库与动态库**均产出（CMake 项目常见为 `BUILD_SHARED_LIBS` / `ENABLE_SHARED` / `ENABLE_STATIC` 等，按上游实际选项填写）。
3. **默认执行 install**：`cmake --install . --config Release`，以及 `cmake --install . --config Debug --prefix $PrefixDebug`（或等价方式），不能只写编译不写安装。

### 2.1 仓库外依赖路径（预编译 SDK、工具等）

不放入本仓库的依赖（如 OpenSSL Win64 预编译包、未加入 PATH 的 NASM）的**本机绝对路径**，统一放在 **`thirdParty/thirdparty-config.ps1`** 中（由 **`thirdParty/thirdparty-config.example.ps1`** 复制而来，变量名以 **`$ThirdParty_`** 为前缀）。

- **`thirdParty/thirdparty-load-config.ps1`**：在 `*-build.ps1` 中于**设置 `$Root` 之后**执行  
  `. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')`，  
  由加载器检查 `thirdParty/thirdparty-config.ps1` 是否存在并 dot-source；若缺失则报错并提示复制示例文件。
- **示例文件**随仓库提交；**本机配置文件** `thirdParty/thirdparty-config.ps1` 列入 `.gitignore`，不提交。
- 新增键时：更新 `thirdParty/thirdparty-config.example.ps1`、在 `*-build.ps1` 或 `*-windows.md` 中说明用途；可选依赖可留空字符串。
- **OpenSSL**：构建 Paho MQTT（`PAHO_WITH_SSL=ON`）时需要。若已设置环境变量 **`OPENSSL_ROOT_DIR`**，则**优先于** `$ThirdParty_OpenSslRoot`（便于 CI 或临时覆盖）。
- **NASM**：`$ThirdParty_NasmCompiler` 可选；为空时依赖 PATH（如 libjpeg-turbo）。

---

## 3. `*-windows.md` 文档结构

用 **中文** 编写（与用户约定一致）。建议章节顺序：

1. **标题与简介**：针对哪个 `source/...` 路径；若上游有官方构建说明，一句话指向（如 `BUILDING.md`）。
2. **环境与依赖**：CMake / VS2022 / 其它工具链依赖（NASM、Python 等）表格；说明在 **Developer PowerShell for VS 2022**（x64）下操作。
3. **逐步执行**：  
   - **目录约定**（与脚本一致的 `{ROOT}`、`$ProjName` 表格）。  
   - **推荐**：引用同名的 `*-build.ps1`，给出 `Set-Location` 与 `.\xxx-build.ps1` 示例；必要时提及 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`。  
   - **等价单段**：一段可复制粘贴的 PowerShell，与脚本行为一致（配置 → 构建 Release/Debug → 安装）。  
   - 特殊依赖（如 NASM 路径）写明如何加 CMake 变量。
4. **关键编译选项**（若适用）：表格列出与静态/动态、CRT、功能开关相关的 CMake 变量（摘自上游文档）。
5. **产物说明**：构建目录与安装目录下主要库名、头文件位置。
6. **验证构建**（可选）：`ctest`、`RUN_TESTS` 或上游提供的测试命令。
7. **参考**：上游文档路径、本仓库内源码路径。

避免冗长但与编译无关的栏目；**「能复制执行即可完成编译+安装」** 的步骤必须存在。

---

## 4. `*-build.ps1` 脚本规范

- **注释与日志**：脚本内注释使用 **英文**（与用户代码约定一致）。
- 开头：`$ErrorActionPreference = 'Stop'`。
- **`$Root`**：用 `$PSScriptRoot` 解析到仓库根（见第 2 节），**禁止**硬编码本机盘符。
- **加载本机依赖配置**：在 `$Root` 赋值之后**必须**执行  
  `. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')`  
  以便所有脚本统一从 `thirdParty/thirdparty-config.ps1` 读取 `$ThirdParty_*`；需要 OpenSSL 的脚本再解析 `OPENSSL_ROOT_DIR` / `$ThirdParty_OpenSslRoot`。
- 可配置变量集中放在顶部：`$ProjName` 等；派生 `$Src`、`$Out`、`$Prefix`、`$PrefixDebug`。
- **仓库外路径**：不得在脚本内写死预编译库路径；应使用 `thirdParty/thirdparty-config.ps1` 中的变量（或上游支持的环境变量，并在文档中说明优先级）。
- 配置前若适用：`Test-Path -LiteralPath $Src`，不存在则 `Write-Error` 退出。
- 创建 `$Out` 后 `Set-Location $Out`；配置、构建、安装命令使用 `& cmake ...`，并在每步后检查 `$LASTEXITCODE`。
- 可选工具路径（如 NASM）用 **可选变量** 控制，避免复制两套完整 `cmake` 参数；未设置时不传。
- 结尾：`Write-Host` 打印 `$Out`、`$Prefix`、`$PrefixDebug` 便于核对。

非 CMake 的库：仍放在 `build-guide` 下，脚本与文档结构类比，但配置/构建步骤改为上游要求（如 `meson`/`ninja`、`bootstrap.sh`）。须在文档中写清。

---

## 5. Agent / 协助者工作流（新增其它库时）

当用户要求为 `source/<新文件夹>` 编写编译方案时：

1. 阅读上游 `BUILDING.md`、`README`、顶层 `CMakeLists.txt` 或 `meson.build` 等，确认 **依赖**、**关键选项**、**是否支持静态+动态**、**测试命令**。
2. 复制 `_TEMPLATE-windows.md` → `<文件夹名>-windows.md`，复制 `_TEMPLATE-build.ps1` → `<文件夹名>-build.ps1`，替换占位符与 CMake/构建命令；若依赖新的仓库外路径，在 **`thirdParty/thirdparty-config.example.ps1`** 增加变量并在 **`thirdParty/thirdparty-config.ps1`**（本机）中填写。
3. 按 **第 2 节** 默认目标检查：Release+Debug、静态+动态（若上游支持）、install 两步。
4. 不新增与本任务无关的文档；不随意改仓库结构约定（`source/`、`build/`、`lib/`、`thirdParty/thirdparty-config.example.ps1` 等）。

---

## 6. 参考示例

已按本约定落地的示例：

- `source/build-guide/libjpeg-turbo-3.1.4.1-windows.md`
- `source/build-guide/libjpeg-turbo-3.1.4.1-build.ps1`
- `source/build-guide/zlib-1.3.2-windows.md` / `zlib-1.3.2-build.ps1`（静/动、双前缀安装）
- `source/build-guide/assimp-6.0.4-windows.md` / `assimp-6.0.4-build.ps1`（双配置静/动）
- `source/build-guide/highway-1.3.0-windows.md` / `highway-1.3.0-build.ps1`（双配置静/动）
- `source/build-guide/libpng-1.6.56-windows.md` / `libpng-1.6.56-build.ps1`（单次配置 `PNG_SHARED`+`PNG_STATIC`，依赖 zlib，默认 `CMAKE_PREFIX_PATH` 指向本仓库 zlib 安装前缀）
- `source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md` / `eclipse-paho_paho.mqtt.c-1.3.16-build.ps1`（静/动双库，默认 `PAHO_WITH_SSL=ON` 与 `OPENSSL_ROOT_DIR`）
- `source/build-guide/paho.mqtt.cpp-1.6.0-windows.md` / `paho.mqtt.cpp-1.6.0-build.ps1`（`PAHO_WITH_MQTT_C=OFF`，`CMAKE_PREFIX_PATH` 指向本仓库 Paho C 双前缀；`PAHO_WITH_SSL=ON`；静/动双库）

新增库时应对照其完整度（逐步执行、install、双前缀安装）。

若上游 **单次 CMake 配置只能选静态或动态**（如 Assimp、Highway 的 `BUILD_SHARED_LIBS`），可拆成 `build/<项目名>/shared` 与 `build/<项目名>/static` 两次配置，并为静态/动态使用 **不同的安装前缀**，避免同名 `.lib` 覆盖。参考：`source/build-guide/assimp-6.0.4-windows.md`、`source/build-guide/highway-1.3.0-windows.md`。

- `source/build-guide/opencv-4.5.1-windows.md` / `opencv-4.5.1-build.ps1`（OpenCV：`BUILD_SHARED_LIBS` 双配置、`BUILD_opencv_world`、四前缀安装）
- **构建向导（可选）：** `tools/build-wizard/`（Next.js：阅读 `*-windows.md`、读写 **`source/build-guide/wizard/<projName>.yaml`**、编辑 `thirdParty/thirdparty-config.ps1`；说明见 `tools/build-wizard/README.md`）
