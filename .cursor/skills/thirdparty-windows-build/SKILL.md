---
name: thirdparty-windows-build
description: >-
  Canonical Windows x64 VS2022 third-party build spec for this repo: paths,
  docs/<ProjName>-build.md structure, scripts/<ProjName>-build.py rules,
  thirdParty-config, mandatory build-wizard YAML v2 per formal package,
  WIZARD-CMAKE-SYNC, agent workflows, in-repo dependency reuse, and README
  updates for new packages. (AGENTS.md is a stub index only.)
---

# thirdParty 第三方库编译方法论（Windows / VS2022）

本 Skill 为仓库 **Windows x64 / Visual Studio 2022** 第三方编译方案的 **单一信息源**：路径表、`docs/<ProjName>-build.md` 结构、`scripts/<ProjName>-build.py` 规范、`thirdParty` 配置、默认构建目标、Agent 流程、构建向导与参考示例等 **均在本文件**。仓库根 **`AGENTS.md`** 仅作 **索引**（指向本 Skill），避免智能体在多处读到重复或冲突的条文。

> **历史说明**：本仓库早期使用 PowerShell（`source/build-guide/*-build.ps1`、`*-windows.md`、`thirdparty-config.ps1`、`thirdparty-load-config.ps1`）。该布局 **已废弃**，现为 **Python 脚本 + `docs/` + `scripts/`**。若在仓库中看到 `.ps1`、`source/build-guide/`、`*-windows.md` 之类说法，属遗留内容，应改成本文件的约定（`docs/` 下仅保留 `*-build.md`）。

## 适用范围

- 目标：**Windows x64 + Visual Studio 2022**（在 **Developer PowerShell for VS 2022 (x64)** 下操作）；上游支持时，同一脚本同时提供 **macOS** 分支。
- 仓库角色：存放上游源码与**可复现**的编译说明 + 构建脚本。

---

## 1. 文件位置与命名

| 类型 | 路径与命名 |
|------|------------|
| 源码目录 | `source/<ProjName>/`（与上游解压目录名一致，常带版本号） |
| 编译说明 | `docs/<ProjName>-build.md`（**中文**；Windows 为主，支持 macOS 时在同一文件内另设 macOS 节） |
| 构建脚本 | `scripts/<ProjName>-build.py`（Python 3） |
| 构建向导包配置（YAML，`schemaVersion: 2`） | `scripts/wizard/<ProjName>.yaml`；**正式落地为可构建包时强制提交**（见 **§1.1**） |
| 构建产物（约定） | `{ROOT}/build/<ProjName>/...` |
| 安装产物（约定） | `{ROOT}/lib/<ProjName>/vs2022-x64-{release,debug}`；macOS 为 `macos-{arch}-{release,debug}`；静/动分离时追加 `-static` |
| 仓库外依赖配置（示例，可提交） | `{ROOT}/thirdParty/thirdparty-config.example.py` |
| 仓库外依赖配置（本机，不入库） | `{ROOT}/thirdParty/thirdparty-config.py`（由示例复制，见 `.gitignore`） |
| 依赖配置加载脚本（可提交） | `{ROOT}/thirdParty/thirdparty_load_config.py` |
| 向导同步约定 | `docs/WIZARD-CMAKE-SYNC.md` |

- **`<ProjName>`** 在源码目录、`-build.md`、`-build.py`、**`wizard/<ProjName>.yaml`** 四处**同名**，脚本内常量 `PROJ_NAME` 与之对应。
- 模版（仅作复制起点，勿当正式库成品提交）：`docs/_TEMPLATE-build.md`、`scripts/_TEMPLATE-build.py`。
- **`wizard/<ProjName>.yaml` 与 `*-build.py` 中出现在 YAML 的 CMake 键**：须遵守 **`docs/WIZARD-CMAKE-SYNC.md`**（字面量 **`-D<Id>=ON|OFF`** 等），Save 才能可靠回写脚本。

### 1.0 `source/<ProjName>/` 保持上游纯净

该目录应与上游一致。若确需放入自建内容（例如收发验证工具），必须：

- 在 `docs/<ProjName>-build.md` 中**明确标注哪些目录/文件是本地新增**，并说明将来刷新上游源码时要保留；
- 不要把它们混进上游的 CMake 配置里——单独 configure，或作为独立小节交付。

参考：`source/Spout2-lean/spout_sender`、`spout_receiver`、`spout_common`（本地新增，文档第 6 节已标注）。

### 1.1 完整编译方案（单次任务强制交付）

凡在本仓库 **新增或补全「可复现的正式第三方包」编译方案**（即：以 `source/<ProjName>/` 为源码、在 `docs/` + `scripts/` 中落地为可照做的一套），**同一任务 / 同一变更集** 内必须 **全部** 实现，**不得**拆成「先脚本后向导」或只交文档：

1. **`docs/<ProjName>-build.md`**（中文，含步骤与目录约定）
2. **`scripts/<ProjName>-build.py`**（符合 **§4**）
3. **`scripts/wizard/<ProjName>.yaml`**（**`schemaVersion: 2`**，满足 **`tools/build-wizard/schema/package.schema.json`**；至少包含与脚本中需被向导 Save 管理的 **`-D`** 对应的 **`cmakeOptionDefs` / `cmakeOptions`**）
4. **仓库根 `README.md`**：作为本仓库的**关键介绍入口**，在**新增**可复现正式包时须在**同一变更集**内同步更新（在「当前已支持的库」表中增加该 `ProjName`、`source/<ProjName>/` 与对应 `docs/<ProjName>-build.md` 的指引），避免入口文档与 `source/` 及向导列表脱节。

**说明**：上述第 3 项为 **强制**；否则构建向导无法注册该包（见 **§6** 扫描规则），也不满足本仓库「完整方案」定义。第 4 项仅适用于 **新增**正式包（非纯修订已有包、非仅维护模版）；若 `README.md` 尚无合适小节，可最小增量增补一节或一段列表，**禁止**以「不扩散文档」为由跳过。

**窄豁免**（须在 PR/提交说明或用户消息中显式写出理由，且不得默认适用）：

- 仅维护 **`_TEMPLATE-*`** 复制模版、**不**作为正式包名落地时，可无 `wizard/*.yaml`。
- **纯修订**已有包（例如只改文档错别字、只修脚本非 CMake 逻辑）且不改变 `cmakeOptionDefs` 契约时，可不新建 YAML；若变更了向导管理的 CMake 键，则须同步改 **YAML + 脚本 + `WIZARD-CMAKE-SYNC`**。
- 附属于某个包、**只提供源码**的伴随目录（如 `source/opencv_contrib-4.5.1`，供 opencv 通过 `-DOPENCV_EXTRA_MODULES_PATH` 使用）不算独立包，不需要 md / py / yaml。

---

## 2. 目录与构建目标（固定约定）

除非用户明确要求其它布局，**默认**采用：

- **`ROOT`**：仓库根；由脚本按自身位置解析——`ROOT = Path(__file__).resolve().parent.parent`（即 `scripts/` 的上一级），**禁止**硬编码盘符路径。
- **`SRC`**：`ROOT / 'source' / PROJ_NAME`。
- **构建目录**：`ROOT / 'build' / PROJ_NAME`（多配置/多变体时含子目录，见下）。
- **安装前缀**：`ROOT / 'lib' / PROJ_NAME / f'{tag}-release'` 与 `...-debug`，`tag` 为 `vs2022-x64`（Windows）或 `macos-{arch}`；**Release 与 Debug 前缀必须分离**，避免同名 `.lib` 在安装目录互相覆盖。
- 传给 CMake 的路径建议用正斜杠（`Path.as_posix()`），日志与跨工具更一致。

**默认构建目标**（在库的上游能力允许时）：

1. **Release** 与 **Debug** 均编译（`cmake --build --config Release` / `Debug`）。
2. **静态库与动态库**均产出（按上游实际选项，如 `BUILD_SHARED_LIBS` / `ENABLE_SHARED` / `ENABLE_STATIC`）。
3. **默认执行 install**：Release 装到 Release 前缀，Debug 装到 Debug 前缀；不能只写编译不写安装。

**两种常见情形，按上游实际能力二选一：**

- **静/动可在一次配置里共存**（如 zlib 的 `ZLIB_BUILD_SHARED`+`ZLIB_BUILD_STATIC`、libpng、SpoutGL 同时 `add_library(SHARED)` 与 `STATIC`）：只需 **Release / Debug 各自一个构建目录**，共两套前缀。
- **单次配置只能二选一**（如 Assimp、Highway 的 `BUILD_SHARED_LIBS`，libtiff、Draco）：拆 `build/<ProjName>/shared` 与 `build/<ProjName>/static` 两次独立配置，**静/动使用不同安装前缀**（追加 `-static`）。参考 `scripts/assimp-6.0.4-build.py`、`highway-1.3.0-build.py`、`libtiff-4.7.1-build.py`、`draco-1.5.7-build.py`。

**易踩的坑（绝对路径安装）**：若上游把头文件装到绝对路径，例如

```cmake
install(FILES ... DESTINATION ${CMAKE_INSTALL_PREFIX}/include/SpoutGL)
```

`${CMAKE_INSTALL_PREFIX}` 在 **配置期** 就展开写死，`cmake --install --prefix <另一个前缀>` **无法**改写它，只有走 `GNUInstallDirs` 相对路径的库/DLL/cmake 包会被改写。此时必须让 **Release 与 Debug 各有一个自己的构建目录**（各自带上自己的 `CMAKE_INSTALL_PREFIX`），否则其中一个前缀会缺 `include/`。参考 `scripts/Spout2-lean-build.py`。

### 2.1 仓库外依赖路径（预编译 SDK、工具等）

不放入本仓库的依赖（如 OpenSSL Win64 预编译包、未加入 PATH 的 NASM）的**本机绝对路径**，统一放在 **`thirdParty/thirdparty-config.py`** 中（由 **`thirdParty/thirdparty-config.example.py`** 复制而来，变量名以 **`THIRD_PARTY_`** 为前缀）。

- 脚本在**需要时**才加载（不需要仓库外依赖的脚本不要 import，否则在没配置的机器上会直接失败）：

  ```python
  sys.path.insert(0, str(ROOT / 'thirdParty'))
  from thirdparty_load_config import config
  value = config.get('OpensslRoot', '').strip()
  ```

- **`thirdParty/thirdparty_load_config.py`**：由脚本导入；它会检查 `thirdparty-config.py` 是否存在，缺失则 `sys.exit` 并提示从示例文件复制。它**只去掉 `THIRD_PARTY_` 前缀，不做改名**——因此配置变量名与脚本读取的键名必须严格对应：
  配置 `THIRD_PARTY_OpensslRoot` ↔ 脚本 `config.get('OpensslRoot')`。
  > 注意拼写：是 `OpensslRoot`（小写 `s`、大写 `O`），**不是** `OPENSSL_ROOT` 或 `OpenSslRoot`。
- **示例文件**随仓库提交；**本机配置文件** `thirdParty/thirdparty-config.py` 列入 `.gitignore`，不提交。
- 新增键时：更新 `thirdparty-config.example.py`、在 `*-build.py` 的 `config.get(...)` 与 **`docs/<ProjName>-build.md`** 中说明用途；可选依赖可留空字符串。若某脚本**不**读取仓库外配置，其文档应写明「本脚本不读取仓库外配置」，而不是让读者去准备 `thirdparty-config.py`。
- 现有键：`THIRD_PARTY_OpensslRoot`、`THIRD_PARTY_NasmCompiler`、`THIRD_PARTY_FFmpegRoot`、`THIRD_PARTY_FFmpegStdIntIncludeDir`、`THIRD_PARTY_SDL2Root`。
- **OpenSSL**：构建 Paho MQTT（`PAHO_WITH_SSL=ON`）时需要。若已设置环境变量 **`OPENSSL_ROOT_DIR`**，则**优先于** `THIRD_PARTY_OpensslRoot`（便于 CI 或临时覆盖）。
- **NASM**：`THIRD_PARTY_NasmCompiler` 可选；为空时依赖 PATH（如 libjpeg-turbo）。

---

## 3. `docs/<ProjName>-build.md` 文档结构

用 **中文** 编写。建议章节顺序：

1. **标题与简介**：针对哪个 `source/<ProjName>/` 路径；若上游有官方构建说明，一句话指向（如 `BUILDING.md`）；**必须**写明两个关键事实：静态库与动态库能否在同一次配置里共存、Release/Debug 是否需要各自的构建目录；上游仅支持 Windows 时也要在此说明。
2. **快速开始**：一节 `### 推荐：Python 脚本（跨平台统一）`，给出在**仓库根目录**执行的命令：

   ```bash
   # Windows (Developer PowerShell for VS 2022)
   python scripts/<ProjName>-build.py
   ```

   并说明脚本自己解析仓库根，无需设置任何变量。上游不支持 macOS 时不要给出 `python3` 那行。
3. **Windows (VS2022 x64)**：环境要求表（CMake 版本、VS2022 工作负载、其它工具）、**目录约定**表（源码 / 构建 / 安装前缀）、**关键 CMake 选项**表、**产物**说明。
4. **macOS**（该库支持时才写）：环境、目录约定、产物。
5. **等价手工命令（可复制粘贴）**：一段与脚本行为一致的 `cmake` 配置 → 构建 → 安装命令（保持与脚本相同的 `-D` 与安装前缀）。**不要**再写「等价单段 PowerShell」。
6. **验证构建**（可选）：`ctest` / `cmake --build ... RUN_TESTS` / 上游测试命令；上游无测试目标时改为「检查安装产物是否齐全」。
7. **参考**：上游文档路径、本仓库脚本与向导 YAML 路径。

避免冗长但与编译无关的栏目；**「能复制执行即可完成编译+安装」** 的步骤必须存在。

---

## 4. `scripts/<ProjName>-build.py` 脚本规范

- 文件头 `#!/usr/bin/env python3`；**模块 docstring 与脚本内注释用英文**（与文档的中文区分开），并写明平台与关键限制。
- 标准骨架：

  ```python
  ROOT = Path(__file__).resolve().parent.parent
  PROJ_NAME = '<源码文件夹名>'
  SRC = ROOT / 'source' / PROJ_NAME

  # 向导管理的键必须是字面量 '-D<Id>=ON|OFF' 字符串（docs/WIZARD-CMAKE-SYNC.md）
  COMMON_OPTIONS = ['-DXXX_SHARED=ON', '-DXXX_STATIC=ON']

  def run(cmd):
      print(f'>>> {" ".join(str(c) for c in cmd)}', flush=True)
      subprocess.run(cmd, check=True)

  def build_windows(): ...
  def build_macos(): ...          # 上游支持时

  def main():
      if not SRC.is_dir():
          sys.exit(f'Source directory not found: {SRC}')
      system = platform.system()
      if system == 'Windows':
          build_windows()
      elif system == 'Darwin':
          build_macos()
      else:
          sys.exit(f'Unsupported platform: {system}')
  ```

- Windows 配置用 `-G 'Visual Studio 17 2022' -A x64`；每步之后由 `run()` 的 `check=True` 兜住失败；结尾打印 `Build:` / `Install:` 路径便于核对。
- **仓库外路径**：不得在脚本内写死预编译库路径；应经 `thirdParty/thirdparty-config.py` 读取（**§2.1**），或在文档中说明上游支持的环境变量及其优先级。
- **上游仅支持 Windows 时**（如 Spout 的 `CMakeLists.txt` 在 `NOT WIN32` 直接 `return()`）：不要写 macOS 分支，非 Windows 平台显式报错退出并说明原因（可给出比 `Unsupported platform` 更具体的提示，见 `scripts/Spout2-lean-build.py`）。
- 非 CMake 的库：仍放在 `scripts/` 下，脚本与文档结构类比，配置/构建步骤改为上游要求（`meson`/`ninja`、`bootstrap.sh` 等），须在文档中写清。

**向导同步（摘要）**：凡将出现在 `wizard/*.yaml` 中的 CMake 键，在脚本中须为 **`WIZARD-CMAKE-SYNC.md`** 规定的字面量 **`-D<Id>=ON|OFF`**（或字面量 string/path，**`-D` 右侧无 `$`**）；详见 [`docs/WIZARD-CMAKE-SYNC.md`](../../../docs/WIZARD-CMAKE-SYNC.md)。正式包须具备 **§1.1** 所列 `wizard/<ProjName>.yaml`；不得依赖「以后再补向导」。

---

## 5. Agent 新增一库时的流程

1. 读上游 `BUILDING.md` / `README` / `CMakeLists.txt`（或 `meson.build`）：依赖、选项、是否可同时静+动、是否 Windows-only、测试命令。
2. **第三方依赖与本仓库已有库（强制）**
   - 梳理上游**构建期/链接期**依赖（其它库、工具链除外：如 NASM、Python 仍按 **§2.1** / 文档说明）。
   - **优先复用本仓库已收录的包**：对照 `source/` 一级目录与已有 `docs/*-build.md`，在脚本与文档中通过 **`CMAKE_PREFIX_PATH`**、`XXX_ROOT`、上游支持的「前缀」类变量等，指向本仓库约定安装前缀（例如 `{ROOT}/lib/<已有ProjName>/vs2022-x64-release` 与 `...-debug`）。参考 `scripts/libpng-1.6.56-build.py`（指向 zlib 双前缀）、`scripts/paho.mqtt.cpp-1.6.0-build.py`（指向 Paho C 双前缀）。
   - 若某依赖**尚未**在本仓库以 **`source/<DepProjName>/` + `docs/` + `scripts/` 正式方案（§1.1）** 的形式提供：**不得**默认写成依赖使用者本机任意路径来完成当前库的「正式包」交付；应**明确提示用户**先将该依赖作为**新库**按本 Skill 导入本工程（满足 **§1.1** 所列全部交付项），再落地当前库的方案。仅当用户显式同意「仅文档/实验性、不保证可复现」时方可偏离，且须在消息或提交说明中写明。
   - 仓库外 SDK（OpenSSL 预编译包等）仍通过 **`thirdParty/thirdparty-config.py`**（**§2.1**），与「应先在本仓库落地为正式包的**其它第三方源码库**」区分对待。
3. 从模板复制并重命名为 `<ProjName>-build.md`、`<ProjName>-build.py`，改占位符与命令。**同一任务** 内按 **§1.1** 编写 **`scripts/wizard/<ProjName>.yaml`**（**`schemaVersion: 2`**，校验 **`tools/build-wizard/schema/package.schema.json`**）：维护 **`docs.buildGuideMd`**（指向 `docs/<ProjName>-build.md`）、**`cmakeOptionDefs` + `cmakeOptions`**（`id` 与脚本中字面量 **`-D`** 一致）。**不在 Web 内实现「新建库向导」**；应用通过扫描 `source/` + `scripts/wizard/*.yaml` 注册包；**Save** 按 **`WIZARD-CMAKE-SYNC.md`** 回写 `*-build.py`。需要新本机路径则改 **`thirdparty-config.example.py`** 并在 **`docs/<ProjName>-build.md`** 中说明，由用户填 **`thirdparty-config.py`**。
4. 按 **§2** 默认目标检查：Release+Debug、静+动（若支持）、双前缀 install。
5. **更新仓库根 `README.md`（强制，与 §1.1 第 4 项一致）**：在「当前已支持的库」表中增加一行。
6. 不扩散**与编译无关**的长篇文档；不擅自改仓库结构约定（`source/`、`build/`、`lib/`、`docs/`、`scripts/`、`thirdParty/thirdparty-config.example.py` 等）。**例外**：根 `README.md` 的上述增量更新**不属于**「无关扩散」，而是新库任务的组成部分。
7. 交付前自查是否有遗留的旧布局说法：`grep -rn "\.ps1\|source/build-guide\|thirdparty-load-config" docs/ scripts/ README.md`。**应为空**。

---

## 6. 构建向导（`tools/build-wizard/`）

目标：在网页上 **阅读** 编译说明（Markdown）、**勾选/填写** CMake 意向（写入 wizard YAML，**Save** 回写 **`scripts/<projName>-build.py`** 中匹配的字面量 **`-D`**）、**编辑** `thirdParty/thirdparty-config.py`。**不**以从零生成整份 `*-build.py` 为主流程。

### 扫描注册规则（无「在线创建新库」）

1. 扫描 **`source/`** 下**一级子目录**，目录名即为 **`projName`**（排除 `build-guide` 等非包目录，见 `tools/build-wizard/lib/constants.ts`）。
2. 当且仅当存在 **`scripts/wizard/<projName>.yaml`**（文件名与 `projName` 一致）且 **`schemaVersion: 2`** 通过校验时，进入向导列表。
3. 仅有源码、无 yaml：列表不展示该库（或显示缺少配置）；**不**在应用内自动生成 yaml。Agent **不得**将「无 yaml 的包」当作已完成的正式编译方案交付（见 **§1.1**）。
4. 新库：人或 Agent **在落地正式包时与 md/py 同任务** 手写 yaml；详见 **`tools/build-wizard/README.md`**。

### 包配置字段（wizard `scripts/wizard/<projName>.yaml`，`schemaVersion: 2`）

| 字段 | 说明 |
|------|------|
| `projName` / `displayName` | 与 `source/<projName>` 一致；展示名 |
| `docs.buildGuideMd` | 仓库相对路径，**`docs/<projName>-build.md`** |
| `docs.extraReadmes` | 可选：更多 Markdown 相对路径。**必须指向真实存在的文件**，否则向导面板会显示 File not found |
| `cmakeOptionDefs` | 表单定义：`id`、`type`（`bool` \| `path` \| `string`）、可选 `label`；**`help`** 为紧邻开关/输入框展示的短说明（建议中文） |
| `cmakeOptions` | 与 `cmakeOptionDefs` 的 `id` **一一对应**；`bool` 用 YAML 布尔，`path`/`string` 用字符串 |

本机路径变量仍放在 **`thirdParty/thirdparty-config.py`**（向导单独页面编辑）；与 **`thirdparty-config.example.py`** 同步新增键的约定不变。

### Agent 编写新库 wizard yaml 时的检查清单

- [ ] **§1.1**：正式包与 **`docs/<ProjName>-build.md`、`scripts/<ProjName>-build.py`** 同任务交付 **`scripts/wizard/<ProjName>.yaml`**（非可选）；**新增**正式包时同任务更新根 **`README.md`**
- [ ] **依赖**：已对照 `source/` / 既有 `docs/*-build.md`，**优先**用本仓库已有库作构建依赖；缺依赖时已提示用户先导入依赖库，而非默认本机路径（**§5** 第 2 步）
- [ ] `projName` 与 `source/` 下文件夹名一致（也与文件名一致）
- [ ] `docs.buildGuideMd` 指向**已存在**的 **中文** `docs/<ProjName>-build.md`；`extraReadmes` 每一项也都存在
- [ ] `cmakeOptionDefs[].id` 与 **`scripts/<ProjName>-build.py`** 中 CMake 变量名一致，且脚本中为 **`WIZARD-CMAKE-SYNC.md`** 允许的字面量 **`-D<Id>=ON|OFF`**（或字面量 string/path，**RHS 无 `$`**）；多阶段 `cmake` 时**每阶段**含相同 `-D` 行
- [ ] `cmakeOptionDefs` / `cmakeOptions` 键集合完全一致；默认值与脚本首次提交中的 **`-D`** 一致，便于首次 Save 不引入无意义 diff
- [ ] 新增 **`THIRD_PARTY_*`** 时更新 **`thirdparty-config.example.py`** 与 **`docs/<ProjName>-build.md`** 说明；本机值在向导里编辑 **`thirdparty-config.py`**
- [ ] 制式 **`*-build.py`** 仍遵守本 Skill **§4**（`ROOT`/`PROJ_NAME`、`run()` 的 `check=True`、双前缀 install 等；向导不替代该文件）

---

## 7. 已落地参考示例（对照完整度）

已按本 Skill 约定落地的示例（路径均相对于仓库根）：

- `docs/libjpeg-turbo-3.1.4.1-build.md` / `scripts/libjpeg-turbo-3.1.4.1-build.py`（NASM 经 `THIRD_PARTY_NasmCompiler`）
- `docs/zlib-1.3.2-build.md` / `scripts/zlib-1.3.2-build.py`（静/动共存一次配置、双前缀 install）
- `docs/libpng-1.6.56-build.md` / `scripts/libpng-1.6.56-build.py`（`PNG_SHARED`+`PNG_STATIC`，`CMAKE_PREFIX_PATH` 指向本仓库 zlib 双前缀）
- `docs/libtiff-4.7.1-build.md` / `scripts/libtiff-4.7.1-build.py`（`BUILD_SHARED_LIBS` 双配置、静/动双前缀）
- `docs/assimp-6.0.4-build.md` / `scripts/assimp-6.0.4-build.py`（双配置静/动）
- `docs/highway-1.3.0-build.md` / `scripts/highway-1.3.0-build.py`（双配置静/动）
- `docs/draco-1.5.7-build.md` / `scripts/draco-1.5.7-build.py`（双配置静/动）
- `docs/eclipse-paho_paho.mqtt.c-1.3.16-build.md` / `scripts/eclipse-paho_paho.mqtt.c-1.3.16-build.py`（静/动双库，`PAHO_WITH_SSL=ON` 与 `OPENSSL_ROOT_DIR`）
- `docs/paho.mqtt.cpp-1.6.0-build.md` / `scripts/paho.mqtt.cpp-1.6.0-build.py`（`PAHO_WITH_MQTT_C=OFF`，`CMAKE_PREFIX_PATH` 指向本仓库 Paho C 双前缀）
- `docs/opencv-4.5.1-build.md` / `scripts/opencv-4.5.1-build.py`（`BUILD_SHARED_LIBS` 双配置、四前缀 install；`source/opencv_contrib-4.5.1` 为伴随源码）
- `docs/OpenSceneGraph-3.6-build.md` / `scripts/OpenSceneGraph-3.6-build.py`（FFmpeg / SDL2 经 `THIRD_PARTY_*`）
- `docs/freetype-build.md` / `scripts/freetype-build.py`
- `docs/Spout2-lean-build.md` / `scripts/Spout2-lean-build.py`（**Windows-only**；静/动共存；因上游绝对路径安装，Release/Debug 各用独立构建目录；附本地新增的 `spout_sender` / `spout_receiver` 验证工具）

新增库时除遵循 **§5** 流程外，应对照上表与 **§3** 的完整度（快速开始、目录约定、install、双前缀），并确认 **§1.1** 所列交付项齐备（含 **`wizard/<ProjName>.yaml`** 与根 **`README.md`**）。

---

## 8. 延伸阅读与索引

| 资源 | 说明 |
|------|------|
| [`AGENTS.md`](../../../AGENTS.md) | 仓库根 **索引**：指向本 Skill，无重复条文 |
| [`README.md`](../../../README.md) | 仓库介绍、「当前已支持的库」表与向导启动方式 |
| [`docs/WIZARD-CMAKE-SYNC.md`](../../../docs/WIZARD-CMAKE-SYNC.md) | 向导 Save 与 `*-build.py` 字面量 `-D` 约定 |
| [`docs/_TEMPLATE-build.md`](../../../docs/_TEMPLATE-build.md) / [`scripts/_TEMPLATE-build.py`](../../../scripts/_TEMPLATE-build.py) | 新增库的复制起点 |
| [`tools/build-wizard/README.md`](../../../tools/build-wizard/README.md) | Node 应用运行与功能说明 |
| [`tools/build-wizard/schema/package.schema.json`](../../../tools/build-wizard/schema/package.schema.json) | wizard YAML schema |
| [`thirdParty/thirdparty-config.example.py`](../../../thirdParty/thirdparty-config.example.py) | 仓库外依赖路径示例 |
