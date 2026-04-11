# <显示名称> — Windows x64 编译说明

本文档针对仓库内源码路径：`source/<源码文件夹名>/`。

<!-- 简介：官方构建系统（CMake / Meson / 其它），重要限制（如不可 add_subdirectory）。 -->

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | <!-- 版本要求 --> |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** 工具链 |
| **其它** | <!-- NASM、Python、Perl 等 --> |

在 **Developer PowerShell for VS 2022** 中操作，以便 PATH 中带 x64 的 `cl` 与相关工具。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定（与 `*-build.ps1` 一致）：

- 源码：`{ROOT}\source\<源码文件夹名>`
- 构建：`{ROOT}\build\<源码文件夹名>`
- 安装：Release → `{ROOT}\lib\<源码文件夹名>\vs2022-x64-release`，Debug → `{ROOT}\lib\<源码文件夹名>\vs2022-x64-debug`

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/<源码文件夹名>-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内，从 **`thirdparty-config.example.ps1`** 复制 **`thirdparty-config.ps1`**（见根目录 `README.md` 与 Cursor Skill **`thirdparty-windows-build`**）；按需填写 **`$ThirdParty_*`**。将脚本中的 **`$ProjName`** 改为实际源码文件夹名。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location <repo>\source\build-guide
.\<源码文件夹名>-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.2 等价：单段 PowerShell（可复制粘贴）

```powershell
$ErrorActionPreference = 'Stop'
$Root = 'E:\projects\thirdParty'  # change if your clone path differs
. (Join-Path $Root 'thirdParty\thirdparty-load-config.ps1')
$ProjName = '<源码文件夹名>'
$Src = Join-Path $Root "source\$ProjName"
$Out = Join-Path $Root "build\$ProjName"
$Prefix = ((Join-Path $Root "lib\$ProjName\vs2022-x64-release") -replace '\\', '/')
$PrefixDebug = ((Join-Path $Root "lib\$ProjName\vs2022-x64-debug") -replace '\\', '/')

New-Item -ItemType Directory -Force -Path $Out | Out-Null
Set-Location $Out

# TODO: cmake or other configure
# & cmake ...

& cmake --build . --config Release
& cmake --build . --config Debug
& cmake --install . --config Release
& cmake --install . --config Debug --prefix $PrefixDebug
```

执行成功后：构建产物在 `$Out\Release\`、`\Debug\`；安装产物在 `$Prefix`、`$PrefixDebug`。

---

## 3. 关键编译选项

<!-- 表格：与静态/动态、CRT、功能相关的 CMake（或其它）选项 -->

---

## 4. 产物说明

<!-- 主要库文件名、头文件位置（构建目录与安装目录） -->

---

## 5. 验证构建

```powershell
Set-Location (Join-Path 'E:\projects\thirdParty' 'build\<源码文件夹名>')
# TODO: ctest / cmake --build ... RUN_TESTS / upstream test command
```

---

## 6. 参考

- 上游：`source/<源码文件夹名>/BUILDING.md`（若存在）
- 本仓库脚本：`source/build-guide/<源码文件夹名>-build.ps1`
