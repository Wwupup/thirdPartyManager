# 构建向导与 `*-build.py` 的 CMake 同步约定

`tools/build-wizard` 在 **Save** 时会根据 `scripts/wizard/<projName>.yaml` 中的 **`cmakeOptionDefs` / `cmakeOptions`**，用文本替换方式回写 **`scripts/<projName>-build.py`** 里对应的 CMake 开关。为减少漏改、误改，仓库内脚本与 YAML 须遵守下列约定。

---

## 1. 变量名一致

- **`cmakeOptionDefs[].id`** 必须等于 CMake 缓存变量名（与 `cmake -D` 中名称一致，大小写一致）。
- 脚本中出现的 `-D<Id>=...` 中的 **`<Id>`** 与 YAML 中 **`id`** 完全一致。

---

## 2. 布尔开关：只用字面量 `ON` / `OFF`

- 脚本中每一处需要与向导同步的布尔选项，必须写成字面量字符串：

  ```python
  '-DPAHO_BUILD_SHARED=ON',
  '-DPAHO_BUILD_STATIC=ON',
  ```

- **禁止**在「向导管理的 `id`」对应的 `-D` 右侧使用变量或表达式，例如：

  - `f'-DFOO={some_var}'`
  - `'-DFOO=' + ('ON' if cond else 'OFF')`
  - `f'-DBAR={"ON" if shared else "OFF"}'`

  否则 Save **不会**改写该处（或会跳过以避免破坏脚本）。

- 若同一脚本内 **多次** `cmake` 配置（如 shared / static 两套函数），**每一套**里都要出现相同的 `-D<Id>=ON|OFF` 行，且与 YAML 默认值一致，以便全局替换后两套仍一致。

---

## 3. 字符串 / 枚举：字面量、右侧不变量

- **`type: string`**（如 `OPENGL_PROFILE=GL3`）：脚本中写 **`'-D<Id>=<字面量>'`**。
- **`type: path`**：若希望向导能回写，脚本中必须是 **字面路径**；若路径只能来自 `thirdparty-config.py` 或运行时变量，**不要**把该键放进 `cmakeOptionDefs`，改在文档里说明手工改 `thirdParty` 配置。

- 与布尔相同：**`-D<Id>=` 右侧不能是变量**，否则向导跳过该键。

---

## 4. 条件块（如 OpenCV contrib）

- 若某开关**仅在有 contrib 路径时**才传给 CMake，仍应在 `if contrib_path:`（或等价分支）内写出 **完整的字面量** `'-D<Id>=ON'` 或 `'-D<Id>=OFF'`，而不是仅在「关闭」时 `+=` 一行。
- 当本机**没有** contrib 时，这些行不存在 → 向导 Save 会提示该 `id` 在脚本中**未匹配**；属预期，可在 YAML `help` 中说明。

---

## 5. 实现参考

同步逻辑源码：`tools/build-wizard/lib/syncBuildScriptCmakeOptions.ts`。

---

## 6. 参考

- 构建脚本：`scripts/` 目录下各 `*-build.py`
- 向导 YAML：`scripts/wizard/` 目录下各 `*.yaml`
- 配置文件：`thirdParty/thirdparty-config.py`
