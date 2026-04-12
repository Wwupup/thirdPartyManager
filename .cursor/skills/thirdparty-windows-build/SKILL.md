---
name: thirdparty-windows-build
description: >-
  Canonical Windows x64 VS2022 third-party build spec for this repo: paths,
  *-windows.md structure, *-build.ps1 rules, thirdParty-config, mandatory
  build-wizard YAML v2 per formal package, WIZARD-CMAKE-SYNC, agent workflows,
  in-repo dependency reuse, and README updates for new packages. (AGENTS.md is a
  stub index only.)
---

# thirdParty 第三方库编译方法论（Windows / VS2022）

本 Skill 为仓库 **Windows x64 / Visual Studio 2022** 第三方编译方案的 **单一信息源**：路径表、`*-windows.md` 结构、`*-build.ps1` 规范、`thirdParty` 配置、默认构建目标、Agent 流程、构建向导与参考示例等 **均在本文件**。仓库根 **`AGENTS.md`** 仅作 **索引**（指向本 Skill），避免智能体在多处读到重复或冲突的条文。

## 适用范围

- 目标：**Windows x64 + Visual Studio 2022**，在 **Developer PowerShell for VS 2022 (x64)** 下操作。
- 仓库角色：存放上游源码与**可复现**的编译说明 + 构建脚本。

---

## 1. 文件位置与命名

| 类型 | 路径与命名 |
|------|------------|
| 源码目录 | `source/<ProjName>/`（与上游解压目录名一致，常带版本号） |
| 编译说明 | `source/build-guide/<ProjName>-windows.md`（**中文**） |
| 构建脚本 | `source/build-guide/<ProjName>-build.ps1` |
| 构建向导包配置（YAML，`schemaVersion: 2`） | `source/build-guide/wizard/<ProjName>.yaml`（与上列同属 `build-guide`）；**正式落地为可构建包时强制提交**（见 **§1.1**） |
| 构建产物（约定） | `{ROOT}/build/<ProjName>/` |
| 安装产物（约定） | `{ROOT}/lib/<ProjName>/vs2022-x64-release` 与 `{ROOT}/lib/<ProjName>/vs2022-x64-debug` |
| 仓库外依赖配置（示例，可提交） | `{ROOT}/thirdParty/thirdparty-config.example.ps1` |
| 仓库外依赖配置（本机，不入库） | `{ROOT}/thirdParty/thirdparty-config.ps1`（由示例复制，见 `.gitignore`） |
| 依赖配置加载脚本（可提交） | `{ROOT}/thirdParty/thirdparty-load-config.ps1` |

- **`<ProjName>`** 在源码目录、`-windows.md`、`-build.ps1`、**`wizard/<ProjName>.yaml`** 四处**同名**，脚本内变量 `$ProjName` 与之对应。
- 模版（仅作复制起点，勿当正式库成品提交）：`source/build-guide/_TEMPLATE-windows.md`、`_TEMPLATE-build.ps1`。
- **`wizard/<ProjName>.yaml` 与 `*-build.ps1` 中出现在 YAML 的 CMake 键**：须遵守 **`source/build-guide/WIZARD-CMAKE-SYNC.md`**（字面量 **`-D<Id>=ON|OFF`** 等），Save 才能可靠回写脚本。

### 1.1 完整编译方案（单次任务强制交付）

凡在本仓库 **新增或补全「可复现的正式第三方包」编译方案**（即：以 `source/<ProjName>/` 为源码、在 `build-guide` 中落地为可照做的一套），**同一任务 / 同一变更集** 内必须 **全部** 实现，**不得**拆成「先脚本后向导」或只交文档：

1. **`source/build-guide/<ProjName>-windows.md`**（中文，含步骤与目录约定）  
2. **`source/build-guide/<ProjName>-build.ps1`**（符合 **§4**）  
3. **`source/build-guide/wizard/<ProjName>.yaml`**（**`schemaVersion: 2`**，满足 **`tools/build-wizard/schema/package.schema.json`**；至少包含与脚本中需被向导 Save 管理的 **`-D`** 对应的 **`cmakeOptionDefs` / `cmakeOptions`**）  
4. **仓库根 `README.md`**：作为本仓库的**关键介绍入口**，在**新增**可复现正式包时须在**同一变更集**内同步更新（例如在「已收录库 / 构建索引」类小节中增加该 `ProjName`、`source/<ProjName>/` 与对应 `*-windows.md` 的指引），避免入口文档与 `source/build-guide/` 及向导列表脱节。

**说明**：上述第 3 项为 **强制**；否则构建向导无法注册该包（见 **§6** 扫描规则），也不满足本仓库「完整方案」定义。第 4 项仅适用于 **新增**正式包（非纯修订已有包、非仅维护模版）；若 `README.md` 尚无合适小节，可最小增量增补一节或一段列表，**禁止**以「不扩散文档」为由跳过。

**窄豁免**（须在 PR/提交说明或用户消息中显式写出理由，且不得默认适用）：

- 仅维护 **`_TEMPLATE-*`** 复制模版、**不**作为正式包名落地时，可无 `wizard/*.yaml`。  
- **纯修订**已有包（例如只改文档错别字、只修脚本非 CMake 逻辑）且不改变 `cmakeOptionDefs` 契约时，可不新建 YAML；若变更了向导管理的 CMake 键，则须同步改 **YAML + 脚本 + `WIZARD-CMAKE-SYNC`**。

---

## 2. 目录与构建目标（固定约定）

除非用户明确要求其它布局，**默认**采用：

- **`$Root`**：第三方根目录；由 `*-build.ps1` 根据脚本路径解析（`source/build-guide` 的上两级），**禁止**硬编码盘符路径。
- **`$Src`**：`Join-Path $Root "source\$ProjName"`。
- **`$Out`**：`Join-Path $Root "build\$ProjName"`（CMake 生成目录，多配置时含 `Release/`、`Debug/`）。
- **`$Prefix`**：Release 安装前缀；**`$PrefixDebug`**：Debug 安装前缀（**两个前缀分离**，避免同名 `.lib` 在安装目录互相覆盖）。
- 传给 CMake 的安装路径建议将反斜杠规范为 **正斜杠**（对路径字符串做 `-replace '\\', '/'`），日志与跨工具更一致。

**默认构建目标**（在库的上游能力允许时）：

1. **Release** 与 **Debug** 均编译（`cmake --build . --config Release` / `Debug`）。
2. **静态库与动态库**均产出（CMake 项目常见为 `BUILD_SHARED_LIBS` / `ENABLE_SHARED` / `ENABLE_STATIC` 等，按上游实际选项填写）。
3. **默认执行 install**：`cmake --install . --config Release`，以及 `cmake --install . --config Debug --prefix $PrefixDebug`（或等价方式），不能只写编译不写安装。

若单次 CMake **只能**选静或动（如 Assimp、Highway 的 `BUILD_SHARED_LIBS`）：拆成 `build/<ProjName>/shared` 与 `build/<ProjName>/static`（或等价），且**静/动使用不同安装前缀**，避免同名 `.lib` 覆盖。参考：`source/build-guide/assimp-6.0.4-*`、`highway-1.3.0-*`。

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

**向导同步（摘要）**：凡将出现在 `wizard/*.yaml` 中的 CMake 键，在脚本中须为 **`WIZARD-CMAKE-SYNC.md`** 规定的字面量 **`-D<Id>=ON|OFF`**（或字面量 string/path，**`-D` 右侧无 `$`**）；详见 [`source/build-guide/WIZARD-CMAKE-SYNC.md`](../../../source/build-guide/WIZARD-CMAKE-SYNC.md)。正式包须具备 **§1.1** 所列 `wizard/<ProjName>.yaml`；不得依赖「以后再补向导」。

---

## 5. Agent 新增一库时的流程

1. 读上游 `BUILDING.md` / `README` / `CMakeLists.txt`（或 `meson.build`）：依赖、选项、是否可同时静+动、测试命令。
2. **第三方依赖与本仓库已有库（强制）**  
   - 梳理上游**构建期/链接期**依赖（其它库、工具链除外：如 NASM、Python 仍按 **§2.1** / 文档说明）。  
   - **优先复用本仓库已收录的包**：对照 `source/` 一级目录与已有 `source/build-guide/*-windows.md`，在脚本与文档中通过 **`CMAKE_PREFIX_PATH`**、`XXX_ROOT`、上游支持的「前缀」类变量等，指向本仓库约定安装前缀（例如 `{ROOT}/lib/<已有ProjName>/vs2022-x64-release` 与 `...-debug`，或本 Skill **§7** 中同类做法）。  
   - 若某依赖**尚未**在本仓库以 **`source/<DepProjName>/` + `build-guide` 正式方案（§1.1）** 的形式提供：**不得**默认写成依赖使用者本机任意路径来完成当前库的「正式包」交付；应**明确提示用户**先将该依赖作为**新库**按本 Skill 导入本工程（满足 **§1.1** 所列全部交付项，含向导与根 **`README.md`**），再落地当前库的方案。仅当用户显式同意「仅文档/实验性、不保证可复现」时方可偏离，且须在消息或提交说明中写明。  
   - 仓库外 SDK（OpenSSL 预编译包等）仍通过 **`thirdParty/thirdparty-config.ps1`**（**§2.1**），与「应先在本仓库落地为正式包的**其它第三方源码库**」区分对待。
3. 从模板复制并重命名为 `<ProjName>-windows.md`、`<ProjName>-build.ps1`，改占位符与命令。**同一任务** 内按 **§1.1** 编写 **`source/build-guide/wizard/<ProjName>.yaml`**（**`schemaVersion: 2`**，校验 **`tools/build-wizard/schema/package.schema.json`**）：维护 **`docs.buildGuideMd`**、**`cmakeOptionDefs` + `cmakeOptions`**（`id` 与脚本中字面量 **`-D`** 一致）。**不在 Web 内实现「新建库向导」**；应用通过扫描 `source/` + `wizard/*.yaml` 注册包；**Save** 按 **`WIZARD-CMAKE-SYNC.md`** 回写 `*-build.ps1`。`*-build.ps1` 中所有出现在该 YAML 的 CMake 开关须为字面量 **`-D<Id>=ON|OFF`**（或允许的字面量 string/path，**`-D` 右侧无 `$`**）；若同一脚本内多次调用 `cmake` 配置，**每一套**调用中须含相同的这些 `-D` 行。需要新本机路径则改 **`thirdparty-config.example.ps1`** 并在 **`*-windows.md`** 中说明，由用户填 **`thirdparty-config.ps1`**。
4. 按 **§2** 默认目标检查：Release+Debug、静+动（若支持）、双前缀 **install**。
5. **更新仓库根 `README.md`（强制，与 §1.1 第 4 项一致）**：新增正式包交付时，在**同一变更集**内把该库纳入入口介绍（路径、文档链接或索引方式与 README 现有体例对齐）。  
6. 不扩散**与编译无关**的长篇文档；不擅自改仓库结构约定（`source/`、`build/`、`lib/`、`thirdParty/thirdparty-config.example.ps1` 等）。**例外**：根 `README.md` 的上述增量更新**不属于**「无关扩散」，而是新库任务的组成部分。

---

## 6. Node / Next 构建向导（`tools/build-wizard/`）

目标：在网页上 **阅读** 编译说明（Markdown）、**勾选/填写** CMake 意向（写入 wizard YAML，**Save** 回写 **`source/build-guide/<projName>-build.ps1`** 中匹配的字面量 **`-D`**）、**编辑** `thirdParty/thirdparty-config.ps1`。**不**以从零生成整份 `*-build.ps1` 为主流程。

### 扫描注册规则（无「在线创建新库」）

1. 扫描 **`source/`** 下**一级子目录**，目录名即为 **`projName`**（排除 `build-guide` 等非包目录）。
2. 当且仅当存在 **`source/build-guide/wizard/<projName>.yaml`**（文件名与 `projName` 一致）且 **`schemaVersion: 2`** 通过校验时，进入向导列表。
3. 仅有源码、无 yaml：列表不展示该库（或显示缺少配置）；**不**在应用内自动生成 yaml。Agent **不得**将「无 yaml 的包」当作已完成的正式编译方案交付（见 **§1.1**）。
4. 新库：人或 Agent **在落地正式包时与 md/ps1 同任务** 手写 yaml；详见 **`tools/build-wizard/README.md`**。

### 包配置字段（wizard `source/build-guide/wizard/<projName>.yaml`，`schemaVersion: 2`）

| 字段 | 说明 |
|------|------|
| `projName` / `displayName` | 与 `source/<projName>` 一致；展示名 |
| `docs.buildGuideMd` | 仓库相对路径，通常 `source/build-guide/<projName>-windows.md` |
| `docs.extraReadmes` | 可选：更多 Markdown 相对路径 |
| `cmakeOptionDefs` | 表单定义：`id`、`type`（`bool` \| `path` \| `string`）、可选 `label`；**`help`** 为紧邻开关/输入框展示的短说明（建议中文） |
| `cmakeOptions` | 与 `cmakeOptionDefs` 的 `id` **一一对应**；`bool` 用 YAML 布尔，`path`/`string` 用字符串 |

本机路径变量仍放在 **`thirdParty/thirdparty-config.ps1`**（向导单独页面编辑）；与 **`thirdparty-config.example.ps1`** 同步新增键的约定不变。

### Agent 编写新库 wizard yaml 时的检查清单

- [ ] **§1.1**：正式包与 **`*-windows.md`、`*-build.ps1`** 同任务交付 **`wizard/<ProjName>.yaml`**（非可选）；**新增**正式包时同任务更新根 **`README.md`**（见 **§1.1** 第 4 项、**§5** 第 5 步）  
- [ ] **依赖**：已对照 `source/` / 既有 `build-guide`，**优先**用本仓库已有库作构建依赖；缺依赖时已提示用户先导入依赖库，而非默认本机路径（**§5** 第 2 步）  
- [ ] `projName` 与 `source/` 下文件夹名一致  
- [ ] `docs.buildGuideMd` 指向已存在的 **中文** `*-windows.md`（或与用户约定的主文档）  
- [ ] `cmakeOptionDefs[].id` 与 **`source/build-guide/<ProjName>-build.ps1`** 中 CMake 变量名一致，且脚本中为 **`WIZARD-CMAKE-SYNC.md`** 允许的字面量 **`-D<Id>=ON|OFF`**（或字面量 string/path，**RHS 无 `$`**）；多阶段 `cmake` 时**每阶段**含相同 `-D` 行  
- [ ] `cmakeOptionDefs` / `cmakeOptions` 键集合完全一致；默认值与脚本首次提交中的 **`-D`** 一致，便于首次 Save 不引入无意义 diff  
- [ ] 新增 **`$ThirdParty_*`** 时更新 **`thirdparty-config.example.ps1`** 与 **`*-windows.md`** 说明；本机值在向导里编辑 **`thirdparty-config.ps1`**  
- [ ] 制式 **`*-build.ps1`** 仍遵守本 Skill **§4**（`thirdparty-load-config`、`$Root`、`$LASTEXITCODE`、双前缀 install 等；向导不替代该文件）

---

## 7. 已落地参考示例（对照完整度）

已按本 Skill 约定落地的示例（路径均相对于仓库根）：

- `source/build-guide/libjpeg-turbo-3.1.4.1-windows.md` / `libjpeg-turbo-3.1.4.1-build.ps1`
- `source/build-guide/zlib-1.3.2-windows.md` / `zlib-1.3.2-build.ps1`（静/动、双前缀 install）
- `source/build-guide/assimp-6.0.4-windows.md` / `assimp-6.0.4-build.ps1`（双配置静/动）
- `source/build-guide/highway-1.3.0-windows.md` / `highway-1.3.0-build.ps1`（双配置静/动）
- `source/build-guide/libpng-1.6.56-windows.md` / `libpng-1.6.56-build.ps1`（`PNG_SHARED`+`PNG_STATIC`，依赖 zlib，`CMAKE_PREFIX_PATH` 指向本仓库 zlib 前缀）
- `source/build-guide/eclipse-paho_paho.mqtt.c-1.3.16-windows.md` / `eclipse-paho_paho.mqtt.c-1.3.16-build.ps1`（静/动双库，`PAHO_WITH_SSL=ON` 与 `OPENSSL_ROOT_DIR`）
- `source/build-guide/paho.mqtt.cpp-1.6.0-windows.md` / `paho.mqtt.cpp-1.6.0-build.ps1`（`PAHO_WITH_MQTT_C=OFF`，`CMAKE_PREFIX_PATH` 指向本仓库 Paho C 双前缀；`PAHO_WITH_SSL=ON`；静/动双库）
- `source/build-guide/opencv-4.5.1-windows.md` / `opencv-4.5.1-build.ps1`（`BUILD_SHARED_LIBS` 双配置、四前缀 install；向导与 `WIZARD-CMAKE-SYNC`）
- `source/build-guide/freetype-*`、`OpenSceneGraph-*` 等见 `source/build-guide/` 目录

新增库时除遵循 **§5** 流程外，应对照上表与 **§3** 的完整度（逐步执行、install、双前缀），并确认 **§1.1** 所列交付项齐备（含 **`wizard/<ProjName>.yaml`** 与根 **`README.md`**）。

---

## 8. 延伸阅读与索引

| 资源 | 说明 |
|------|------|
| [`AGENTS.md`](../../../AGENTS.md) | 仓库根 **索引**：指向本 Skill，无重复条文 |
| [`source/build-guide/WIZARD-CMAKE-SYNC.md`](../../../source/build-guide/WIZARD-CMAKE-SYNC.md) | 向导 Save 与 `*-build.ps1` 字面量 `-D` 约定 |
| [`tools/build-wizard/README.md`](../../../tools/build-wizard/README.md) | Node 应用运行与功能说明 |
| [`tools/build-wizard/schema/package.schema.json`](../../../tools/build-wizard/schema/package.schema.json) | wizard YAML schema |
