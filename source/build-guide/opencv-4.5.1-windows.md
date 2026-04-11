# OpenCV 4.5.1 — Windows x64 编译说明

本文档针对仓库内源码路径：`source/opencv-4.5.1`。

OpenCV 使用 **CMake**（要求 **3.5.1+**；建议使用与 **Visual Studio 2022** 配套的较新 CMake）。上游构建说明见官方文档：[OpenCV: Installation in Windows](https://docs.opencv.org/4.5.1/d3/d52/tutorial_windows_install.html) 及源码中的 `platforms/winpack_*` 等说明。

**重要：** 标准选项 **`BUILD_SHARED_LIBS` 在一次 CMake 配置中只能为 ON 或 OFF**。本仓库脚本通过 **`build/opencv-4.5.1/shared` 与 `build/opencv-4.5.1/static` 两次独立配置** 满足「动态 + 静态」约定；安装前缀分为四组（共享/静态 × Release/Debug），避免同名 `.lib` 互相覆盖。

---

## 1. 环境与依赖

| 依赖 | 说明 |
|------|------|
| **CMake** | **3.5.1+**（建议 3.20+ 以匹配 VS2022 常用组合） |
| **Visual Studio 2022** | 工作负载：**使用 C++ 的桌面开发**；**x64** |

**MSVC 与自带 protobuf：** OpenCV 4.5.1 自带的 **protobuf** 头文件曾写死使用 **`std::hash_compare`**（旧 STL）。从 **Visual Studio 2017（MSVC 1910）** 起该类型已从标准库移除，编译会出现 **`hash.h` 模板 / `C2143` 缺少 `,`** 一类错误。本仓库已在 **`source/opencv-4.5.1/3rdparty/protobuf/src/google/protobuf/stubs/hash.h`** 做兼容修改（新编译器走 **`std::hash` + `unordered_*`** 分支）。若你换用其它未打补丁的 OpenCV 树，可合并同一修改，或查阅上游 **`BUILD_PROTOBUF=OFF`** 使用外部 protobuf。 |
| **磁盘与时间** | 完整编译体量大，请预留 **数十 GB** 磁盘与 **较长** 编译时间（视 CPU 与选项而定） |
| **网络** | 本仓库脚本默认 **`-DWITH_IPP=OFF`**，减少首次配置时的自动下载；若需要 IPP 加速，请从 `opencv-4.5.1-build.ps1` 中移除该选项并接受可能的联网下载 |
| **NASM（可选）** | 部分 SIMD 路径可受益；在 `thirdParty/thirdparty-config.ps1` 中设置 **`$ThirdParty_NasmCompiler`**（见示例 `thirdparty-config.example.ps1`） |
| **FFmpeg（可选）** | 若希望 CMake 在系统/前缀中查找 FFmpeg，可设置 **`$ThirdParty_FFmpegRoot`**；脚本会传入 **`CMAKE_PREFIX_PATH`**（空则省略） |
| **opencv_contrib（可选）** | 与主源码**同一次发行 / 同 tag** 的 contrib（推荐目录名 **`source/opencv_contrib-4.5.1`**，其中含 **`modules`**）。脚本会**自动检测**并设置 **`OPENCV_EXTRA_MODULES_PATH`**；详见下文「contrib 与版本」 |
| **环境变量 `OPENCV_EXTRA_MODULES_PATH`（可选）** | 若设置，须为 contrib 下 **`modules`** 目录的**绝对路径**；脚本**优先**使用该路径，不再扫描 `source/opencv_contrib-*` |

在 **Developer PowerShell for VS 2022** 中操作。若使用普通 PowerShell，需先加载 MSVC 环境（如 `vcvars64.bat`）。

---

## 2. 逐步执行（VS2022 x64）

目录约定：

| 用途 | 路径 |
|------|------|
| 源码 | `{ROOT}\source\opencv-4.5.1` |
| contrib（可选，与主库同为 4.5.1） | `{ROOT}\source\opencv_contrib-4.5.1\modules`（由脚本自动检测或环境变量，见 2.3 节） |
| 构建（动态） | `{ROOT}\build\opencv-4.5.1\shared` |
| 构建（静态） | `{ROOT}\build\opencv-4.5.1\static` |
| 安装（动态 Release / Debug） | `{ROOT}\lib\opencv-4.5.1\vs2022-x64-release`、`...\vs2022-x64-debug` |
| 安装（静态 Release / Debug） | `{ROOT}\lib\opencv-4.5.1\vs2022-x64-release-static`、`...\vs2022-x64-debug-static` |

### 2.1 推荐：PowerShell 脚本

仓库内脚本：`source/build-guide/opencv-4.5.1-build.ps1`

1. 在仓库根目录的 **`thirdParty`** 文件夹内准备好 **`thirdparty-config.ps1`**（从 **`thirdparty-config.example.ps1`** 复制）；按需填写 **`$ThirdParty_*`**（NASM、FFmpeg 等可选）。
2. 在 **Developer PowerShell for VS 2022** 中执行：

```powershell
Set-Location E:\projects\thirdParty\source\build-guide
.\opencv-4.5.1-build.ps1
```

若遇执行策略限制：`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2.1.1 可选模块与联网下载（与构建向导同步）

易触发 **CMake 自动下载** 或 **contrib 大模块** 的开关（如 `WITH_FFMPEG`、`BUILD_opencv_gapi`、contrib 的 `BUILD_opencv_face` 等）在 **`opencv-4.5.1-build.ps1`** 中一律写为 **字面量** `-D...=ON|OFF`，并与 **`source/build-guide/wizard/opencv-4.5.1.yaml`** 由 **`tools/build-wizard`** 的 **Save** 保持同步；仓库约定见 **`source/build-guide/WIZARD-CMAKE-SYNC.md`**。

在仓库内改默认：使用构建向导保存，或手工同时修改 YAML 与脚本。**不再**通过 `.\opencv-4.5.1-build.ps1 -WithFfmpeg:$false` 等脚本参数覆盖（避免与向导双源）。临时实验可直接自行调用 `cmake` 并追加 `-D`。

当未配置 **contrib**（无 `OPENCV_EXTRA_MODULES_PATH` / 未命中自动检测）时，脚本**不会**传入 `BUILD_opencv_face` 等 contrib 专用行；向导 Save 会提示这些键在脚本中未匹配，属预期。

### 2.2 等价要点（自行执行时）

对每个构建子目录依次：`cmake` 配置 → `cmake --build`（Release 与 Debug，建议加 `--parallel`）→ `cmake --install`（Release 到 `CMAKE_INSTALL_PREFIX`，Debug 到 `--prefix` 的 Debug 前缀）。

- **shared**：`-DBUILD_SHARED_LIBS=ON`，安装到上表「动态」两个前缀。  
- **static**：`-DBUILD_SHARED_LIBS=OFF`，安装到上表「静态」两个前缀。  

脚本中还默认：`BUILD_opencv_world`、各类 `BUILD_*` / `WITH_*` 等与 **`wizard/opencv-4.5.1.yaml`** 中 **`cmakeOptions`** 一致（当前为 `BUILD_opencv_world=OFF`、`WITH_FFMPEG=ON`、`BUILD_opencv_gapi=OFF` 等，以仓库内文件为准），`BUILD_TESTS`/`BUILD_PERF_TESTS`/`BUILD_EXAMPLES`/`BUILD_DOCS`/`BUILD_opencv_apps`/`BUILD_JAVA`/`BUILD_opencv_python2`/`BUILD_opencv_python3` 关闭，`BUILD_WITH_STATIC_CRT=OFF`（与常见 **`/MD`** 动态 CRT 一致），`WITH_CUDA=OFF`，`WITH_IPP=OFF`。需要时在 YAML + 脚本中增删其它 `-D...` 并遵守 **`WIZARD-CMAKE-SYNC.md`**。

### 2.3 contrib 与版本（`OPENCV_EXTRA_MODULES_PATH`）

OpenCV 官方要求 **`opencv` 与 `opencv_contrib` 使用同一版本（同一 tag）**，否则 CMake 或编译阶段常出现模块缺失、API 不匹配等问题。本仓库主源码为 **4.5.1** 时，contrib 请优先使用 **`opencv_contrib-4.5.1`**（解压到 `source/opencv_contrib-4.5.1`，使存在目录 **`source/opencv_contrib-4.5.1/modules`**）。

**`opencv-4.5.1-build.ps1` 的检测顺序：**

1. 若设置了环境变量 **`OPENCV_EXTRA_MODULES_PATH`**（指向某一 contrib 下的 **`modules`** 目录的绝对路径），则**仅使用该路径**（便于 CI 或多套 contrib 切换）。  
2. 否则若存在 **`source/opencv_contrib-4.5.1/modules`**，则自动使用（与主版本一致，无额外警告）。  
3. 否则若在 **`source/`** 下**恰好只有一个**名匹配 **`opencv_contrib-*`** 的目录且其中存在 **`modules`**，则自动使用该路径；若该目录名**不是** `opencv_contrib-4.5.1`，脚本会打印 **英文警告**，提示应与主版本对齐。  
4. 若存在**多个** `source/opencv_contrib-*`，脚本会**报错退出**，避免误选；请只保留所需一套，或改用 **`OPENCV_EXTRA_MODULES_PATH`** 明确指定。

按上述布局放置 **`source/opencv_contrib-4.5.1`**（内含 **`modules`**）时，会命中第 2 步，与主库 **4.5.1** 对齐且无版本警告。若将来改用其它 tag 的 contrib，目录名仍须与主源码 OpenCV 版本一致（或仅用环境变量显式指定路径）。

自行执行 `cmake` 时，等价选项为  
`-DOPENCV_EXTRA_MODULES_PATH=<path-to-contrib>/modules`（Windows 上多个路径可用**分号**分隔，见上游说明）。

### 2.4 手动下载 CMake 拉取的文件（放哪里）

OpenCV 的 `ocv_download` 会先把文件放进**全局下载缓存**，再复制/解压到当前 `build/...` 目录。默认缓存根目录为：

- **`{ROOT}\source\opencv-4.5.1\.cache`**

（与上游 `cmake/OpenCVDownload.cmake` 中 **`OPENCV_DOWNLOAD_PATH`** 默认指向 **`OpenCV_SOURCE_DIR/.cache`** 一致。）  
若你希望缓存放在别的盘，可在配置**前**设置环境变量 **`OPENCV_DOWNLOAD_PATH`** 指向该目录；下列子路径规则不变，只是根从 `.cache` 换成你指定的路径。

**命名规则（必须一致，否则 CMake 会删缓存并重下）：**  
对有 **`ID`** 的下载项，缓存文件路径为：

`<OPENCV_DOWNLOAD_PATH>/<id 小写>/<MD5>-<原始文件名>`

其中 **`<MD5>`** 与 **`<原始文件名>`** 须与下表完全一致（连字符 `-` 不能少）。

#### A. Windows 预编译 FFmpeg 封装（`WITH_FFMPEG=ON` 时）

上游定义见 `source/opencv-4.5.1/3rdparty/ffmpeg/ffmpeg.cmake`（commit **`6152e132572dfdaa32887eabeb7199bef49b14dc`**）。在浏览器或下载工具中打开下列 **HTTPS** 链接（任选可达镜像；若 GitHub Raw 慢，可用可访问本机的中转/代理下载同一 URL）：

| 保存后的缓存相对路径（在 `.cache` 下） | MD5（小写） | 原始文件名 | 直链（官方） |
|----------------------------------------|-------------|------------|--------------|
| `ffmpeg/37e2dadf776631acc8856e281f29cf42-opencv_videoio_ffmpeg.dll` | `37e2dadf776631acc8856e281f29cf42` | `opencv_videoio_ffmpeg.dll` | `https://raw.githubusercontent.com/opencv/opencv_3rdparty/6152e132572dfdaa32887eabeb7199bef49b14dc/ffmpeg/opencv_videoio_ffmpeg.dll` |
| `ffmpeg/cf5dba83edf8619f57ccff4edb989c62-opencv_videoio_ffmpeg_64.dll` | `cf5dba83edf8619f57ccff4edb989c62` | `opencv_videoio_ffmpeg_64.dll` | `https://raw.githubusercontent.com/opencv/opencv_3rdparty/6152e132572dfdaa32887eabeb7199bef49b14dc/ffmpeg/opencv_videoio_ffmpeg_64.dll` |
| `ffmpeg/f8e65dbe4a3b4eedc0d2997e07c3f3fd-ffmpeg_version.cmake` | `f8e65dbe4a3b4eedc0d2997e07c3f3fd` | `ffmpeg_version.cmake` | `https://raw.githubusercontent.com/opencv/opencv_3rdparty/6152e132572dfdaa32887eabeb7199bef49b14dc/ffmpeg/ffmpeg_version.cmake` |

步骤示例：

1. 创建目录：`{ROOT}\source\opencv-4.5.1\.cache\ffmpeg`  
2. 将三个文件分别保存为表中**「保存后的缓存相对路径」列**所示的相对路径与文件名（即文件名前带 **MD5 和连字符**）。  
3. 可选校验（PowerShell）：`Get-FileHash -Algorithm MD5 -Path '...'` 得到的 Hash 应与表中 MD5 一致。  
4. 再运行 `cmake` / `opencv-4.5.1-build.ps1`；配置阶段应命中缓存而不再联网拉这三项。

也可设置环境变量 **`OPENCV_FFMPEG_URL`** 为你的**镜像基地址**（须以 `/` 结尾且路径结构与官方 `.../ffmpeg/` 下文件名一致）；CMake 会优先使用该 URL。详见同目录 `ffmpeg.cmake` 中的 `URL` 列表顺序。

#### B. ADE（G-API 依赖，`WITH_ADE=ON` 且未提供本地 `ade_DIR` 时）

上游见 `source/opencv-4.5.1/modules/gapi/cmake/DownloadADE.cmake`。

| 保存后的缓存相对路径 | MD5 | 原始文件名 | 直链（官方） |
|----------------------|------|------------|--------------|
| `ade/b624b995ec9c439cbc2e9e6ee940d3a2-v0.1.1f.zip` | `b624b995ec9c439cbc2e9e6ee940d3a2` | `v0.1.1f.zip` | `https://github.com/opencv/ade/archive/v0.1.1f.zip` |

1. 创建目录：`{ROOT}\source\opencv-4.5.1\.cache\ade`  
2. 将下载的 zip 保存为 **`b624b995ec9c439cbc2e9e6ee940d3a2-v0.1.1f.zip`**（文件名含 MD5 前缀）。  
3. 校验 MD5 与上表一致后再配置。

也可使用环境变量 **`OPENCV_ADE_URL`** 指向你可访问的镜像（须为**带结尾斜杠的基地址**，CMake 会再拼上 `v0.1.1f.zip`），见 `DownloadADE.cmake` 中的 `URL` 顺序。

#### C. contrib `face`：人脸对齐模型（启用 **`opencv_contrib`** 且构建 **`opencv_face`** 时）

上游见 `source/opencv_contrib-4.5.1/modules/face/CMakeLists.txt`；下载项 **`ID` 为 `data`**（缓存目录名为 **`data`**，不是 `face`）。

| 保存后的缓存相对路径（在 `.cache` 下） | MD5 | 原始文件名 | 直链（官方） |
|----------------------------------------|-----|------------|--------------|
| `data/7505c44ca4eb54b4ab1e4777cb96ac05-face_landmark_model.dat` | `7505c44ca4eb54b4ab1e4777cb96ac05` | `face_landmark_model.dat` | `https://raw.githubusercontent.com/opencv/opencv_3rdparty/8afa57abc8229d611c4937165d20e2a2d9fc5a12/face_landmark_model.dat` |

1. 创建目录：`{ROOT}\source\opencv-4.5.1\.cache\data`  
2. 将文件保存为 **`7505c44ca4eb54b4ab1e4777cb96ac05-face_landmark_model.dat`**。  
3. 可选：设置 **`OPENCV_FACE_ALIGNMENT_URL`**（CMake 缓存变量或**同名**环境变量）为可访问的镜像基地址（**须以 `/` 结尾**），见该 `CMakeLists.txt` 中的 `URL` 顺序。

#### D. contrib `xfeatures2d`：BoostDesc / VGG 描述子（启用 contrib 且构建该模块时）

上游见 `source/opencv_contrib-4.5.1/modules/xfeatures2d/cmake/download_boostdesc.cmake` 与 **`download_vgg.cmake`**。`ocv_download` 的 **`ID` 含子路径**，缓存目录为：

- **`.cache/xfeatures2d/boostdesc/`**（注意不是扁平的 `.cache/xfeatures2d` 根目录）  
- **`.cache/xfeatures2d/vgg/`**

**D.1 BoostDesc**（`opencv_3rdparty` commit **`34e4206aef44d50e6bbcd0ab06354b52e7466d26`**，基址 `https://raw.githubusercontent.com/opencv/opencv_3rdparty/34e4206aef44d50e6bbcd0ab06354b52e7466d26/`）

| 保存后的缓存相对路径 | MD5 | 原始文件名 |
|----------------------|-----|------------|
| `xfeatures2d/boostdesc/0ea90e7a8f3f7876d450e4149c97c74f-boostdesc_bgm.i` | `0ea90e7a8f3f7876d450e4149c97c74f` | `boostdesc_bgm.i` |
| `xfeatures2d/boostdesc/232c966b13651bd0e46a1497b0852191-boostdesc_bgm_bi.i` | `232c966b13651bd0e46a1497b0852191` | `boostdesc_bgm_bi.i` |
| `xfeatures2d/boostdesc/324426a24fa56ad9c5b8e3e0b3e5303e-boostdesc_bgm_hd.i` | `324426a24fa56ad9c5b8e3e0b3e5303e` | `boostdesc_bgm_hd.i` |
| `xfeatures2d/boostdesc/202e1b3e9fec871b04da31f7f016679f-boostdesc_binboost_064.i` | `202e1b3e9fec871b04da31f7f016679f` | `boostdesc_binboost_064.i` |
| `xfeatures2d/boostdesc/98ea99d399965c03d555cef3ea502a0b-boostdesc_binboost_128.i` | `98ea99d399965c03d555cef3ea502a0b` | `boostdesc_binboost_128.i` |
| `xfeatures2d/boostdesc/e6dcfa9f647779eb1ce446a8d759b6ea-boostdesc_binboost_256.i` | `e6dcfa9f647779eb1ce446a8d759b6ea` | `boostdesc_binboost_256.i` |
| `xfeatures2d/boostdesc/0ae0675534aa318d9668f2a179c2a052-boostdesc_lbgm.i` | `0ae0675534aa318d9668f2a179c2a052` | `boostdesc_lbgm.i` |

**D.2 VGG**（`opencv_3rdparty` commit **`fccf7cd6a4b12079f73bbfb21745f9babcd4eb1d`**，基址 `https://raw.githubusercontent.com/opencv/opencv_3rdparty/fccf7cd6a4b12079f73bbfb21745f9babcd4eb1d/`）

| 保存后的缓存相对路径 | MD5 | 原始文件名 |
|----------------------|-----|------------|
| `xfeatures2d/vgg/e8d0dcd54d1bcfdc29203d011a797179-vgg_generated_48.i` | `e8d0dcd54d1bcfdc29203d011a797179` | `vgg_generated_48.i` |
| `xfeatures2d/vgg/7126a5d9a8884ebca5aea5d63d677225-vgg_generated_64.i` | `7126a5d9a8884ebca5aea5d63d677225` | `vgg_generated_64.i` |
| `xfeatures2d/vgg/7cd47228edec52b6d82f46511af325c5-vgg_generated_80.i` | `7cd47228edec52b6d82f46511af325c5` | `vgg_generated_80.i` |
| `xfeatures2d/vgg/151805e03568c9f490a5e3a872777b75-vgg_generated_120.i` | `151805e03568c9f490a5e3a872777b75` | `vgg_generated_120.i` |

镜像环境变量：**`OPENCV_BOOSTDESC_URL`**、**`OPENCV_VGGDESC_URL`**（及对应环境变量），须为**以 `/` 结尾的基地址**，与上述 commit 目录结构一致。

#### E. contrib `wechat_qrcode`（仅当启用该模块时）

**说明：** **`opencv_contrib-4.5.1`** 官方压缩包中**不包含** `wechat_qrcode` 模块；若你自行合并了更高版本 contrib 中的该模块，或使用了其它带 `wechat_qrcode` 的源码树，CMake 会向 **`WeChatCV/opencv_3rdparty`** 拉取模型。以下与 **`opencv_contrib` 4.6.0–4.8.0** 中 `modules/wechat_qrcode/CMakeLists.txt` 一致（若你本地 `CMakeLists.txt` 中 commit / 哈希不同，**以你仓库内文件为准**）。

`ID` 为 **`wechat_qrcode`**，缓存目录：**`.cache/wechat_qrcode/`**。

| 保存后的缓存相对路径 | MD5 | 原始文件名 | 直链（官方，同一 commit） |
|----------------------|-----|------------|---------------------------|
| `wechat_qrcode/238e2b2d6f3c18d6c3a30de0c31e23cf-detect.caffemodel` | `238e2b2d6f3c18d6c3a30de0c31e23cf` | `detect.caffemodel` | `https://raw.githubusercontent.com/WeChatCV/opencv_3rdparty/a8b69ccc738421293254aec5ddb38bd523503252/detect.caffemodel` |
| `wechat_qrcode/6fb4976b32695f9f5c6305c19f12537d-detect.prototxt` | `6fb4976b32695f9f5c6305c19f12537d` | `detect.prototxt` | `https://raw.githubusercontent.com/WeChatCV/opencv_3rdparty/a8b69ccc738421293254aec5ddb38bd523503252/detect.prototxt` |
| `wechat_qrcode/cbfcd60361a73beb8c583eea7e8e6664-sr.caffemodel` | `cbfcd60361a73beb8c583eea7e8e6664` | `sr.caffemodel` | `https://raw.githubusercontent.com/WeChatCV/opencv_3rdparty/a8b69ccc738421293254aec5ddb38bd523503252/sr.caffemodel` |
| `wechat_qrcode/69db99927a70df953b471daaba03fbef-sr.prototxt` | `69db99927a70df953b471daaba03fbef` | `sr.prototxt` | `https://raw.githubusercontent.com/WeChatCV/opencv_3rdparty/a8b69ccc738421293254aec5ddb38bd523503252/sr.prototxt` |

可选镜像：**`OPENCV_WECHAT_QRCODE_URL`** / 环境变量 **`OPENCV_WECHAT_QRCODE_URL`**（基地址以 `/` 结尾）。

#### F. 与「两套构建目录」的关系

本仓库脚本会在 **`build/opencv-4.5.1/shared`** 与 **`static`** 各配置一次。只要 **`.cache`（或 `OPENCV_DOWNLOAD_PATH`）** 中上述文件已就位且 MD5 正确，两次配置都应复用同一份缓存，无需各下一份。

#### G. 若以后还有其它 `ocv_download`

在 **`source/opencv-4.5.1`** 与 **`source/opencv_contrib-4.5.1`** 下搜索 **`ocv_download`**，对照各 **`ID`**、**`FILENAME`**、**`HASH`**、**`URL`** 即可推出 `.cache` 子路径与手动下载 URL；配置失败时查看对应构建目录下的 **`CMakeDownloadLog.txt`** 也有记录。

---

## 3. 关键 CMake 选项

| 选项 | 脚本默认 | 含义 |
|------|-----------|------|
| `BUILD_SHARED_LIBS` | `ON` / `OFF`（两次配置） | `ON`：生成 DLL + 导入库；`OFF`：生成静态 `.lib` |
| `BUILD_opencv_world` | 与 **wizard YAML** 一致（当前 **`OFF`**） | **`ON`**：多数模块打入 **`opencv_world451`** 等单一目标；**`OFF`**：多 DLL 模块布局 |
| `BUILD_WITH_STATIC_CRT` | `OFF` | `OFF`：使用动态 CRT（**/MD**），便于与其它第三方库一致 |
| `BUILD_TESTS` / `BUILD_PERF_TESTS` | `OFF` | 关闭测试以缩短构建时间 |
| `BUILD_EXAMPLES` / `BUILD_DOCS` / `BUILD_opencv_apps` | `OFF` | 关闭示例、文档、应用 |
| `BUILD_JAVA` / `BUILD_opencv_python*` | `OFF` | 避免依赖 JDK / Python 开发环境 |
| `WITH_CUDA` | `OFF` | 不探测 CUDA；若本机已装 CUDA 可自行改为 `ON` 并配置工具链 |
| `WITH_IPP` | 脚本 **`OFF`**（与 CMake 行一致） | 脚本为离线友好默认关闭；删除该行可恢复上游自动探测/下载行为 |
| `WITH_FFMPEG` | 与 **wizard YAML** 一致（当前 **`ON`**） | **`OFF`** 跳过 Windows 预编译 FFmpeg 封装下载，仍可用 MSMF 等 |
| `BUILD_opencv_gapi` | 与 **wizard YAML** 一致（当前 **`OFF`**） | **`OFF`** 不编 G-API、不下载 ADE |
| `BUILD_opencv_face` | 有 contrib 时与 **wizard YAML** 一致（当前 **`OFF`**） | **`OFF`** 不编 contrib face、不下载 landmark 模型 |
| `BUILD_opencv_xfeatures2d` | 有 contrib 时与 **wizard YAML** 一致（当前 **`OFF`**） | **`OFF`** 不编 contrib xfeatures2d、不下载 boostdesc/vgg |
| `BUILD_opencv_wechat_qrcode` | 有 contrib 时与 **wizard YAML** 一致（当前 **`OFF`**） | **`OFF`** 关闭该模块及模型下载；4.5.1 官方 contrib 通常无 **`wechat_qrcode`** 目录 |
| `OPENCV_EXTRA_MODULES_PATH` | 由脚本按 2.3 节规则设置，或由环境变量覆盖 | contrib 额外模块路径（须指向 **`.../modules`**） |

更多选项见官方 [Configuration parameters](https://docs.opencv.org/4.5.1/db/d05/tutorial_config_reference.html) 或使用 `cmake-gui` 浏览缓存。

---

## 4. 产物说明

安装前缀下典型布局：

- **`include/opencv2/`**：公共头文件。  
- **`x64/vc17/lib`（或 `lib`）**：`.lib`（动态构建下多为 **导入库** + `opencv_world451.lib` 等；静态构建下为静态库）。  
- **`x64/vc17/bin`（或 `bin`）**：**动态构建**下的 **`opencv_world451.dll`** 等（Debug 带 **`d`** 后缀，如 `opencv_world451d.dll`）。  
- **`OpenCVConfig.cmake`**：位于 `lib/cmake/opencv4/`（具体子路径以安装结果为准），供 `find_package(OpenCV)` 使用。

**在工程中使用**：将 **`CMAKE_PREFIX_PATH`** 指向所需前缀（仅动态 / 仅静态 / 多配置分别指向对应前缀），并确保运行时 **`PATH`** 包含动态前缀下的 **`bin`**。

---

## 5. 验证构建

OpenCV 测试目标默认未构建（脚本关闭 `BUILD_TESTS`）。若自行开启 `BUILD_TESTS` 并完成构建，可在对应构建目录执行：

```powershell
Set-Location E:\projects\thirdParty\build\opencv-4.5.1\shared
ctest -C Release --output-on-failure
```

（耗时与依赖较大，一般不必在首次集成时开启。）

---

## 6. 参考

- 上游安装指南：<https://docs.opencv.org/4.5.1/d3/d52/tutorial_windows_install.html>  
- contrib 源码（与主库**同 tag**）：<https://github.com/opencv/opencv_contrib/releases>（例如 **4.5.1** 与 `opencv-4.5.1` 配套）  
- 本仓库约定：Cursor Skill **`thirdparty-windows-build`**（`.cursor/skills/thirdparty-windows-build/SKILL.md`）；根目录 `AGENTS.md` 为索引  
- 本仓库脚本：`source/build-guide/opencv-4.5.1-build.ps1`  
- 类似「双配置 + 四前缀」示例：`source/build-guide/assimp-6.0.4-windows.md`
