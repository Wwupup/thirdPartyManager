# 构建向导与 `*-build.ps1` 的 CMake 同步约定

`tools/build-wizard` 在 **Save** 时会根据 `source/build-guide/wizard/<projName>.yaml` 中的 **`cmakeOptionDefs` / `cmakeOptions`**，用文本替换方式回写 **`source/build-guide/<projName>-build.ps1`** 里对应的 CMake 开关。为减少漏改、误改，仓库内脚本与 YAML 须遵守下列约定。

---

## 1. 变量名一致

- **`cmakeOptionDefs[].id`** 必须等于 CMake 缓存变量名（与 `cmake -D` 中名称一致，大小写一致）。
- 脚本中出现的 `-D<Id>=...` 中的 **`<Id>`** 与 YAML 中 **`id`** 完全一致。

---

## 2. 布尔开关：只用字面量 `ON` / `OFF`

- 脚本中每一处需要与向导同步的布尔选项，必须写成字面量：

  ```powershell
  '-DPAHO_BUILD_SHARED=ON',
  '-DPAHO_BUILD_STATIC=ON',
  ```

- **禁止**在「向导管理的 `id`」对应的 `-D` 右侧使用 PowerShell 展开，例如：

  - `-DFOO=$(Get-CmakeOnOff $Bar)`
  - `-DFOO=$SomeVariable`
  - `-DFOO=$(if ($x) { 'ON' } else { 'OFF' })`

  否则 Save **不会**改写该处（或会跳过以避免破坏脚本）。

- 若同一脚本内 **多次** `cmake` 配置（如 shared / static 两套 `Invoke-*Build`），**每一套**里都要出现相同的 `-D<Id>=ON|OFF` 行，且与 YAML 默认值一致，以便全局替换后两套仍一致。

---

## 3. 字符串 / 枚举：字面量、右侧无 `$`

- **`type: string`**（如 `OPENGL_PROFILE=GL3`）：脚本中写 **`-D<Id>=<字面量>`**（可用单引号包裹含特殊字符的值）。
- **`type: path`**：若希望向导能回写，脚本中必须是 **字面路径**；若路径只能来自 `thirdparty-config.ps1` 或运行时变量，**不要**把该键放进 `cmakeOptionDefs`，改在文档里说明手工改 `thirdParty` 配置。

- 与布尔相同：**`-D<Id>=` 右侧不能含 `$`**，否则向导跳过该键。

---

## 4. 条件块（如 OpenCV contrib）

- 若某开关**仅在有 contrib 路径时**才传给 CMake，仍应在 `if ($ExtraModulesArg) { ... }`（或等价分支）内写出 **完整的字面量** `-D<Id>=ON|OFF`，而不是仅在「关闭」时 `+=` 一行。
- 当本机**没有** contrib 时，这些行不存在 → 向导 Save 会提示该 `id` 在脚本中**未匹配**；属预期，可在 YAML `help` 中说明。

---

## 5. 与 Skill 的关系

- 新增库：Agent 在编写 **`*-build.ps1`** 与 **`wizard/*.yaml`** 时同时遵守本文件；正式包须在 **同一任务** 内交付 **`*-windows.md` + `*-build.ps1` + `wizard/<ProjName>.yaml`**（见 Skill **§1.1**）。完成后在 Cursor Skill **`thirdparty-windows-build`**（`.cursor/skills/thirdparty-windows-build/SKILL.md`）的检查清单中自检。
- **全文**路径、文档结构、脚本规范、Agent 流程等与向导并列的约定，以该 **Skill** 为准；仓库根 **`AGENTS.md`** 仅为指向 Skill 的索引。

---

## 6. 实现参考

同步逻辑源码：`tools/build-wizard/lib/syncBuildScriptCmakeOptions.ts`。
