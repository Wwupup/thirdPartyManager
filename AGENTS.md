# thirdParty 编译约定（索引）

本仓库用于存放第三方库源码与 **Windows x64 / Visual Studio 2022** 下的编译说明与构建脚本。

**完整条文**（路径与命名、目录与构建目标、`thirdParty` 配置、`*-windows.md` 文档结构、`*-build.ps1` 脚本规范、向导与 `WIZARD-CMAKE-SYNC`、Agent 新增库流程、参考示例等）已迁至 Cursor Skill，**请勿**在 README 或其它文档中再抄写同级细节，以免智能体读到两处不一致的表述：

- **Skill 名称**：`thirdparty-windows-build`
- **Skill 文件**：`.cursor/skills/thirdparty-windows-build/SKILL.md`

处理本仓库的 Windows 编译、新增库、`build-guide` 或 `tools/build-wizard` 相关任务时，**优先加载并遵循上述 Skill**。
