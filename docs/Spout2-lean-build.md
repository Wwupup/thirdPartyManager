# Spout2-lean（Spout 2.007.011）— Windows x64 编译说明

本文档针对仓库内源码路径：`source/Spout2-lean/`。

Spout 是 Windows 上的**视频帧共享**系统：应用之间通过共享 DirectX/OpenGL 纹理传递画面（类似 macOS 上的 Syphon）。本仓库收录的是上游的 **lean 分支**：源码完整，但所有预编译 `dll` / `lib` / `exe` 已被剥离，只能从源码构建——正适合本仓库的「源码 + 可复现编译」定位。

| 项 | 值 |
|----|----|
| 上游 lean 分支 | <https://github.com/virtual-puppet-project/Spout2-lean>（派生自 <https://github.com/leadedge/Spout2>） |
| 导入的提交 | `d4d6016`（`git describe` → `2.007.011-1-gd4d6016`） |
| 授权 | BSD 3-Clause，见 `source/Spout2-lean/LICENSE` |

`source/Spout2-lean/` 除上游源码外，另含**本仓库自带的**三个目录：`spout_sender/`、`spout_receiver/`、`spout_common/`（第 6 节的验证工具）。它们不在上游提交里——将来用上游刷新 `source/Spout2-lean/` 时请保留这三个目录。

**重要：Spout 只支持 Windows。** 顶层 `CMakeLists.txt` 在 `NOT WIN32` 时直接 `return()`，macOS / Linux 无法配置。本仓库的 `scripts/Spout2-lean-build.py` 因此在非 Windows 平台上主动报错退出，不做跨平台分支。

**重要：一次配置即同时产出静态库与动态库。** `SPOUTSDK/SpoutGL/CMakeLists.txt` 在同一次配置里既 `add_library(Spout SHARED)` 又 `add_library(Spout_static STATIC)`，所以**不需要**像 Draco / Assimp 那样拆共享库/静态库两套构建目录。

**重要：Release 与 Debug 必须分成两个构建目录。** 上游安装头文件时写的是**绝对路径**：

```cmake
install(FILES SPOUTSDK/SpoutGL/Spout.h ... DESTINATION ${CMAKE_INSTALL_PREFIX}/include/SpoutGL)
```

`${CMAKE_INSTALL_PREFIX}` 在**配置期**就被展开写死，因此 `cmake --install --prefix <Debug前缀>` 只能改写走 `GNUInstallDirs` 相对路径的库/动态库/cmake 包，**无法**改写头文件的落点——只用一个构建目录的话，Debug 前缀会缺 `include/`。所以本仓库脚本按配置各配一个构建目录，各自带上自己的 `CMAKE_INSTALL_PREFIX`，保证 Release 与 Debug 前缀都是完整可用的。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.15 及以上**（`cmake_minimum_required(VERSION 3.15)`） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；目标平台 **x64** |
| **Windows SDK** | 由 VS 安装程序一并安装；提供 `opengl32` / `d3d9` / `d3d11` / `DXGI` 等链接库 |

无第三方源码依赖：Spout 只链接 Windows 系统库，不需要本仓库的其它包，也不读取 `thirdParty/thirdparty-config.py`。

在 **Developer PowerShell for VS 2022** 中操作，以保证 `cmake` 能找到 MSVC 工具链；若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\Spout2-lean` |
| 构建（Release，含静态+动态） | `{ROOT}\build\Spout2-lean\release` |
| 构建（Debug，含静态+动态） | `{ROOT}\build\Spout2-lean\debug` |
| 安装（Release） | `{ROOT}\lib\Spout2-lean\vs2022-x64-release` |
| 安装（Debug） | `{ROOT}\lib\Spout2-lean\vs2022-x64-debug` |

### 2.1 推荐：Python 构建脚本

仓库内脚本：`scripts/Spout2-lean-build.py`（按配置各配置一次 → 构建 → 安装到对应前缀；随后一并编译并安装 `spout_sender` / `spout_receiver` 两个验证工具）。

在 **Developer PowerShell for VS 2022** 中执行（将路径改为你的克隆根目录）：

```powershell
Set-Location E:\projects\thirdPartyManager
python scripts/Spout2-lean-build.py
```

脚本会打印每一步的 `cmake` 命令行；失败时以非零码退出（`subprocess.run(..., check=True)`）。

### 2.2 等价：手工 CMake 命令（可复制粘贴）

```powershell
$Src = 'E:\projects\thirdPartyManager\source\Spout2-lean'
$Base = 'E:\projects\thirdPartyManager\build\Spout2-lean'
$Prefix      = 'E:/projects/thirdPartyManager/lib/Spout2-lean/vs2022-x64-release'
$PrefixDebug = 'E:/projects/thirdPartyManager/lib/Spout2-lean/vs2022-x64-debug'

$Common = @(
  '-DSPOUT_BUILD_CMT=OFF',
  '-DSPOUT_BUILD_LIBRARY=ON',
  '-DSPOUT_BUILD_SPOUTDX=OFF',
  '-DSPOUT_BUILD_SPOUTDX_EXAMPLES=OFF'
)

# Release：自己的构建目录 + 自己的前缀（头文件是绝对路径安装，必须配置期给定）
cmake -G "Visual Studio 17 2022" -A x64 -S $Src -B "$Base\release" `
      -DCMAKE_INSTALL_PREFIX=$Prefix @Common
cmake --build   "$Base\release" --config Release
cmake --install "$Base\release" --config Release

# Debug：另建目录，前缀不同
cmake -G "Visual Studio 17 2022" -A x64 -S $Src -B "$Base\debug" `
      -DCMAKE_INSTALL_PREFIX=$PrefixDebug @Common
cmake --build   "$Base\debug" --config Debug
cmake --install "$Base\debug" --config Debug
```

`-DCMAKE_INSTALL_PREFIX` 必须显式传入：顶层 `CMakeLists.txt` 在「前缀为默认值」时会把安装目录强制改成源码树内的 `source/Spout2-lean/INSTALL`，显式传参可避开该分支。

---

## 3. 关键编译选项

在向导（`scripts/wizard/Spout2-lean.yaml`）中可勾选，对应脚本里的字面量 `-D`：

| 选项 | 默认 | 说明 |
|------|------|------|
| `SPOUT_BUILD_CMT` | **OFF** | **MSVC 运行时库选择。** `ON` 表示按上游做法用 `/MT`、`/MTd`（静态 CRT）；`OFF` 表示用 CMake 默认的 `/MD`、`/MDd`（动态 CRT）。**本仓库默认 OFF**，与仓库内其它库（默认 `/MD`）保持一致；仅当你的工程同样使用 `/MT` 时才置 `ON`，否则会因 CRT 不匹配产生链接错误或跨模块内存问题。 |
| `SPOUT_BUILD_LIBRARY` | ON | 构建 **SpoutLibrary**：C 兼容的 `SpoutLibrary.dll` + 导入库，便于从 C 或其它语言调用。 |
| `SPOUT_BUILD_SPOUTDX` | OFF | 构建 **SpoutDX**：DirectX 11 支持类库（`SpoutDX.dll` + `SpoutDX_static.lib`）。默认关，只做 OpenGL 共享时不需要。 |
| `SPOUT_BUILD_SPOUTDX_EXAMPLES` | OFF | 构建 SpoutDX 的示例工程（Tutorial04/07、Windows Sender/Receiver）。默认关；打开需先打开 `SPOUT_BUILD_SPOUTDX`。 |

其余上游选项按需在命令行手工追加（不进入向导）：

| 选项 | 默认 | 说明 |
|------|------|------|
| `SKIP_INSTALL_ALL` | OFF | 置 `ON` 则完全跳过 `install` 规则，不产出任何安装文件。 |
| `SKIP_INSTALL_HEADERS` | OFF | 置 `ON` 则只装库、不装头文件。 |
| `SKIP_INSTALL_LIBRARIES` | OFF | 置 `ON` 则只装头文件、不装库。 |

---

## 4. 产物说明

每个安装前缀下（`lib/Spout2-lean/vs2022-x64-{release,debug}`）结构一致：

**库（`lib/`）**

| 文件 | 来源 | 说明 |
|------|------|------|
| `Spout.lib` | `Spout`（SHARED） | `Spout.dll` 的导入库 |
| `Spout_static.lib` | `Spout_static`（STATIC） | 静态库，直接链进可执行文件 |
| `SpoutLibrary.lib` | `SpoutLibrary`（SHARED） | 需 `SPOUT_BUILD_LIBRARY=ON` |
| `SpoutDX.lib` / `SpoutDX_static.lib` | 同上 | 仅在 `SPOUT_BUILD_SPOUTDX=ON` 时产出 |

**动态库与工具（`bin/`）**：`Spout.dll`、`SpoutLibrary.dll`（以及打开 SpoutDX 时的 `SpoutDX.dll`），另有本仓库自带的两个验证工具 `SpoutSender.exe`、`SpoutReceiver.exe`（见第 6 节）。运行依赖它的程序时，需把这些 DLL 放到可执行文件旁边或 PATH 上；两个工具就装在 `SpoutLibrary.dll` 同目录，可直接运行。

**头文件（`include/`）**：`SpoutGL/`（`Spout.h`、`SpoutSender.h`、`SpoutReceiver.h`、`SpoutGL.h`、`SpoutUtils.h` 等）；`SpoutLibrary/SpoutLibrary.h`；打开 SpoutDX 时另有 `SpoutDX/`。

**CMake 包（`lib/cmake/spout2/`）**：`spout2-config.cmake` + `spout2-targets*.cmake`，导出命名空间为 `Spout2::`。在消费端可用：

```cmake
find_package(spout2 CONFIG REQUIRED)
target_link_libraries(yourapp PRIVATE Spout2::Spout)        # 动态
# target_link_libraries(yourapp PRIVATE Spout2::Spout_static) # 静态
```

把对应前缀（Release 或 Debug）加入 `CMAKE_PREFIX_PATH` 即可。

---

## 5. 验证构建

上游 CMake 未提供 `ctest` 测试目标，验证方式是确认安装产物齐全。构建脚本跑完后检查：

```powershell
$p = 'E:\projects\thirdPartyManager\lib\Spout2-lean\vs2022-x64-release'
Get-ChildItem "$p\lib", "$p\bin" -Recurse | Select-Object Name, Length
```

预期至少看到 `Spout.lib`、`Spout_static.lib`、`Spout.dll` 与 `include/SpoutGL` 下的头文件；打开 `SPOUT_BUILD_LIBRARY` 时还应有 `SpoutLibrary.lib` / `SpoutLibrary.dll`。

若要真正跑通「发送 → 接收」，用第 6 节的 `SpoutSender.exe` / `SpoutReceiver.exe`；也可以用 `source/Spout2-lean/SPOUTSDK/Examples` 下的上游示例工程。

---

## 6. 验证工具：spout_sender / spout_receiver

`source/Spout2-lean/spout_sender/` 与 `source/Spout2-lean/spout_receiver/`（共用头文件 `source/Spout2-lean/spout_common/FrameCounter.h`）是**本仓库自带的**一对最小 Spout 收发工具，走 `SpoutLibrary` 的 C 接口，用来实际验证「一端发、另一端收」是否成立。它们**不是上游内容**，是随开发者本地 fork 一并带过来的，`scripts/Spout2-lean-build.py` 会一并编译并安装。

| 工具 | 源码 | 说明 |
|------|------|------|
| **`SpoutSender.exe`** | `spout_sender/` | Win32 窗口 + WGL + FBO + 片元着色器，画面完全在 GPU 上生成，不做逐帧 CPU 像素搬运；把成功送出的帧数写进一块以 sender 名命名的共享内存 |
| **`SpoutReceiver.exe`** | `spout_receiver/` | 接收端；标题栏显示 `recv`（从发送端共享内存读到的**真实**收帧速率）与 `draw`（自身渲染循环速率，通常被显示器刷新率封顶） |

**为什么自定义帧计数**：Spout 自带的 `GetSenderFrame` / `GetSenderFps` 受注册表开关 `HKCU\Software\Leading Edge\Spout\Framecount` 控制，关闭时会退回显示器刷新率，测不出真实帧率。所以 sender 自己在命名共享内存里维护计数（`spout_common/FrameCounter.h`），receiver 据此算出真实入帧速率；除这两个进程外不影响任何东西，也不写注册表。

**构建位置**：`build/Spout2-lean/spout_{sender,receiver}-{release,debug}`；**产物**安装到对应前缀的 `bin/`，与 `SpoutLibrary.dll` 同目录。

**运行**（两个进程，先开哪个都行）：

```powershell
$p = 'E:\projects\thirdPartyManager\lib\Spout2-lean\vs2022-x64-release\bin'
& "$p\SpoutSender.exe"        # 默认 sender 名 "Spout Sender"，1920x1080，不限帧率
& "$p\SpoutReceiver.exe"      # 不带参数 = 连接当前活动 sender
```

命令行参数：

| 工具 | 参数 |
|------|------|
| `SpoutSender.exe` | `[senderName] [width] [height] [-fps N]`，默认 `"Spout Sender" 1920 1080`；`-fps` 限帧率；`-h` / `--help` / `/?` 打印用法后退出 |
| `SpoutReceiver.exe` | `[senderName] [--cpu]`；不带名字则连接活动 sender；`--cpu` 走 `ReceiveImage` 的 CPU 像素路径（默认 `ReceiveTexture` 的 GPU 路径） |

**注意**：`SpoutReceiver.exe` **没有** help 开关——它的位置参数就是 sender 名，所以 `SpoutReceiver.exe -h` 会被当成「连接名为 `-h` 的 sender」并一直等下去，不会打印用法也不会退出。想看用法只能看 `spout_receiver/main.cpp` 的头部注释或本表。

实测输出（发送端 `-fps 30`）：`recv` 稳定在 30 fps，即发送端公布的真实入帧率；`draw` 是接收端自身渲染循环，约等于显示器刷新率。

```
Waiting for sender "ZCodeTest"...
Connected/updated: "ZCodeTest" 320x240 | path=GPU | senderCPU=0 senderGLDX=1
Frame counter attached to "ZCodeTest"
ZCodeTest | 320x240 | GPU | recv 30 fps (247) | draw 60 fps
```

两个程序都导出 `NvOptimusEnablement` / `AmdPowerXpressRequestHighPerformance`，把混合显卡机器钉在独显上——否则发送端与接收端可能落在不同适配器，收不到画面。

**依赖方式**：工具用 `find_package(spout2 CONFIG REQUIRED)` 链接**已安装**的前缀，因此其 `CMakeLists.txt` 要求外部传入 `CMAKE_PREFIX_PATH`（构建脚本会传对应配置的前缀）。这里刻意**不**回退到 `source/Spout2-lean/INSTALL`：那是上游提交的示例安装树，其中的 `spout2-targets-*.cmake` 指向的库文件已被上游剥离，配置能通过、链接必然失败。

---

## 7. 参考

- 上游仓库：<https://github.com/virtual-puppet-project/Spout2-lean>（lean 分支）、<https://github.com/leadedge/Spout2>
- 上游文档：`source/Spout2-lean/README.md`、`source/Spout2-lean/UPDATES.md`（版本变更）、`source/Spout2-lean/Building the libraries.pdf`
- 上游构建入口：`source/Spout2-lean/CMakeLists.txt`
- 本仓库脚本：`scripts/Spout2-lean-build.py`；向导配置：`scripts/wizard/Spout2-lean.yaml`
- 向导同步约定：`docs/WIZARD-CMAKE-SYNC.md`
