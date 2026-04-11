---
name: thirdparty-windows-build
description: >-
  Manages Windows x64 VS2022 third-party builds in the thirdParty repo: paths
  under source/build-guide, PowerShell build scripts, dual Release/Debug install
  prefixes, optional static+shared outputs, thirdParty-config.ps1, and the
  tools/build-wizard Next app (markdown docs, YAML CMake intent flags, editing
  thirdparty-config.ps1). Use when adding build guides, *-build.ps1, CMake layout,
  build-wizard package YAML v2, or AGENTS.md conventions.
---

# thirdParty 第三方库编译方法论（Windows / VS2022）

本 Skill 是仓库约定 **`AGENTS.md`** 的**执行摘要**。细节冲突时以仓库根目录 `AGENTS.md` 为准；动手前应用 **Read** 打开 `AGENTS.md` 对照。

## 适用范围

- 目标：**Windows x64 + Visual Studio 2022**，在 **Developer PowerShell for VS 2022 (x64)** 下操作。
- 仓库角色：存放上游源码与**可复现**的编译说明 + 构建脚本。

## 目录与命名（必须一致）

| 用途 | 路径 |
|------|------|
| 源码 | `source/<ProjName>/`（与上游解压目录名一致，常含版本号） |
| 文档 | `source/build-guide/<ProjName>-windows.md`（**中文**） |
| 脚本 | `source/build-guide/<ProjName>-build.ps1` |
| CMake 生成目录 | `build/<ProjName>/` |
| 安装前缀（Release） | `lib/<ProjName>/vs2022-x64-release` |
| 安装前缀（Debug） | `lib/<ProjName>/vs2022-x64-debug` |

`<ProjName>` 在源码文件夹、`-windows.md`、`-build.ps1` 三处**同名**，脚本内变量 `$ProjName` 与之对应。

模板（勿当正式库成品提交）：`source/build-guide/_TEMPLATE-windows.md`、`_TEMPLATE-build.ps1`。

## 路径与变量约定

- **`$Root`**：`build-guide` 下脚本用 `$PSScriptRoot` 解析到**仓库根**，禁止硬编码盘符。
- **`$Src`**：`source/<ProjName>`；**`$Out`**：`build/<ProjName>`。
- **`$Prefix` / `$PrefixDebug`**：Release 与 Debug **分离**，避免同名 `.lib` 互相覆盖。
- 传给 CMake 的安装路径字符串建议 **`\` → `/`**，便于日志与跨工具。

## 默认构建目标（上游允许时）

1. **Release + Debug** 均 `cmake --build`。
2. **静态 + 动态**（按上游选项，如 `BUILD_SHARED_LIBS`、`ENABLE_STATIC` / `ENABLE_SHARED` 等）。
3. **必须 install**：Release 默认前缀；Debug 使用 **`--prefix $PrefixDebug`**（或等价），不能只写编译。

若单次 CMake **只能**选静或动（如 Assimp、Highway）：拆成 `build/<ProjName>/shared` 与 `build/<ProjName>/static`（或等价），且**静/动使用不同安装前缀**，避免 `.lib` 覆盖。对照：`source/build-guide/assimp-6.0.4-*`、`highway-1.3.0-*`。

## 仓库外依赖（本机路径）

- 示例（入库）：`thirdParty/thirdparty-config.example.ps1`
- 本机（不入库）：`thirdParty/thirdparty-config.ps1`（从示例复制；变量前缀 **`$ThirdParty_`**）
- 每个 `*-build.ps1` 在赋值 **`$Root` 之后**必须：

  ```powershell
  . (Join-Path $Root 'thirdParty/thirdparty-load-config.ps1')
  ```

- 新增键：同步更新 **example**、并在 md/ps1 中说明用途；可选依赖可留空串。
- **OpenSSL**：`OPENSSL_ROOT_DIR` 环境变量**优先于** `$ThirdParty_OpenSslRoot`（若脚本支持）。
- **NASM**：`$ThirdParty_NasmCompiler` 可选；空则依赖 PATH。

## `*-build.ps1` 规范（摘要）

- `$ErrorActionPreference = 'Stop'`。
- 注释与脚本内用户面向日志：**英文**（与仓库约定一致）；`*.md` 对用户说明：**中文**。
- 不得写死本机预编译路径；用 `thirdParty-config.ps1` 或上游认可的环境变量，并在 md 中写清优先级。
- 配置前 `Test-Path $Src`，失败则 `Write-Error`。
- `New-Item` → `Set-Location $Out`；`& cmake ...`；**每步检查 `$LASTEXITCODE`**。
- 可选工具（如 NASM）用可选变量拼参，避免两套完整 cmake 命令块。
- 结尾 `Write-Host` 打印 `$Out`、`$Prefix`、`$PrefixDebug`。

非 CMake 上游：仍放 `build-guide`，步骤改为 meson/ninja 等，在 md 中写清。

## `*-windows.md` 建议章节顺序

1. 标题与简介（对应 `source/...`；可指向上游 `BUILDING.md`）
2. 环境与依赖表（CMake、VS2022、NASM、Python 等）
3. **逐步执行**：目录表；推荐 `.\<ProjName>-build.ps1`；附**等价**单段 PowerShell（配置→双配置构建→双前缀安装）；特殊 CMake 变量说明
4. 关键编译选项表（静/动、CRT、功能开关）
5. 产物说明（`.lib`/`.dll`、头文件路径）
6. （可选）验证：`ctest` 等
7. 参考链接与仓库内路径

硬性要求：存在**可复制即完成编译+安装**的步骤。

## Agent 新增一库时的流程

1. 读上游 `BUILDING.md` / `README` / `CMakeLists.txt`（或 `meson.build`）：依赖、选项、是否可同时静+动、测试命令。
2. 从模板复制并重命名为 `<ProjName>-windows.md`、`<ProjName>-build.ps1`，改占位符与命令；需要新本机路径则改 **example** 并让用户填本机 `thirdparty-config.ps1`。
3. 核对默认目标：Release+Debug、静+动（若支持）、双前缀 **install**。
4. 不扩散无关文档；不擅自改 `source/`、`build/`、`lib/`、`thirdParty/` 约定结构。
5. **（若仓库已启用 Node 构建向导）** 按 **`tools/build-wizard/schema/package.schema.json`** 在 **`source/build-guide/wizard/<ProjName>.yaml`** 新增包配置（**`schemaVersion: 2`**）：维护 **`docs.buildGuideMd`**、**`cmakeOptionDefs` + `cmakeOptions`**（关键 CMake 意向），**不在 Web 内实现「新建库向导」**；应用通过扫描 `source/` + 该目录下 yaml 注册包。制式 **`*-windows.md` / `*-build.ps1`** 仍在 `source/build-guide/` 根目录手工或单独流程维护。

---

## Node / Next 构建向导（`tools/build-wizard/`）

目标：在网页上 **阅读** 编译说明（Markdown）、**勾选/填写** 与 CMake 相关的重点选项（写入 wizard YAML）、**编辑** `thirdParty/thirdparty-config.ps1`。**不**以生成 `*-build.ps1` 为主流程。

### 扫描注册规则（无「在线创建新库」）

1. 扫描 **`source/`** 下**一级子目录**，目录名即为 **`projName`**（排除 `build-guide` 等非包目录）。
2. 当且仅当存在 **`source/build-guide/wizard/<projName>.yaml`**（文件名与 `projName` 一致）且 **`schemaVersion: 2`** 通过校验时，进入向导列表。
3. 仅有源码、无 yaml：列表不展示该库（或显示缺少配置）；**不**在应用内自动生成 yaml。
4. 新库：人或 Agent 手写 yaml；详见 **`tools/build-wizard/README.md`**。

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

- [ ] `projName` 与 `source/` 下文件夹名一致  
- [ ] `docs.buildGuideMd` 指向已存在的 **中文** `*-windows.md`（或与用户约定的主文档）  
- [ ] `cmakeOptionDefs` / `cmakeOptions` 覆盖本库「最常改」的 `-D` 或路径类意向，且键集合完全一致  
- [ ] 新增 **`$ThirdParty_*`** 时更新 **`thirdparty-config.example.ps1`** 与 **`*-windows.md`** 说明；本机值在向导里编辑 **`thirdparty-config.ps1`**  
- [ ] 制式 **`*-build.ps1`** 仍遵守 AGENTS：`thirdparty-load-config`、`$Root`、`$LASTEXITCODE`、双前缀 install 等（向导不替代该文件）

## 已落地参考示例（对照完整度）

在 `source/build-guide/` 下：`libjpeg-turbo-3.1.4.1-*`、`zlib-1.3.2-*`、`assimp-6.0.4-*`、`highway-1.3.0-*`、`libpng-1.6.56-*`、`eclipse-paho_paho.mqtt.c-1.3.16-*`、`paho.mqtt.cpp-1.6.0-*` 等。新增库应对照：**逐步执行、install、双前缀**。

## 延伸阅读

- 全文规范：仓库根目录 [`AGENTS.md`](../../../AGENTS.md)