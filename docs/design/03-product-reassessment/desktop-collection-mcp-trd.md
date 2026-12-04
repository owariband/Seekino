# 1. 问题与现状

需求：Desktop 自主选材闭环与本地 MCP。日期：2026-12-04。分支：`feat/desktop-collection-mcp`。PR：[#197](https://github.com/owariband/Seekino/pull/197)，目标 `dev`。

依赖 [Chat 视频导入](chat-video-ingestion-trd.md)（[#194](https://github.com/owariband/Seekino/pull/194)）、[OpenCLI 调研](chat-opencli-research-trd.md)（[#195](https://github.com/owariband/Seekino/pull/195)）、[共享装配与参数](chat-harness-parameters-trd.md)（[#196](https://github.com/owariband/Seekino/pull/196)），三者已依序合入 dev。

现有 Desktop 已用同一个 `SupervisorRuntime` 搜索 Bilibili、读取字幕、下载、导入、控制解析。前两条链路分别有真实试点，但尚未以一个主题连续完成选材、建系列、下载、解析和来源回看。`SupervisorRuntime.kick` 固定初始系列范围，空库新建的系列只能下一轮检索；Desktop 没有供 Codex 连接的 MCP 工具入口。下载回执只在应用进程内保存，解析与素材已由 SQLite 持久化。不能把几段分别成功等同于完整验收。

本次复用既有 Supervisor、Gateway、工具注册表和本地业务服务；Cloud 功能规则保持关闭。无 MySQL、ES、Redis 新依赖，无数据库迁移，不扩展下载来源或任意命令执行。应用运行中由 Agent 持续查询任务直至完成或明确失败；跨应用重启自动恢复下载/Agent 暂不宣称可用。

# 2. 影响因素、假设与评价指标

同轮检索的授权范围由宿主提供：全部资料库可以读取新增系列，显式选择系列不得因新建而扩大。MCP 与 Chat 必须通过同一工具权限检查，协议层仅处理鉴权、序列化、取消和宿主生命周期。浏览器登录及扩展连接决定 OpenCLI 能否取得内容证据；拿不到字幕时不得编造内容判断。

| 指标 | 基线 | 目标与验证方法 |
| --- | --- | --- |
| 一个主题到完成系列 | 分段验证，无连续证据 | 隔离库真实 Chat 自主搜索、比较内容、选片、导入；观察 COMPLETE、检索及来源回看 |
| 同轮新素材可见 | 下一轮才可检索 | 空库同轮新增系列后可检索；选择范围用例仍拒绝越权 |
| Codex MCP 操作 | Desktop 无入口 | 真实 MCP initialize/list/call，再由 Codex 完成选材及导入跟进 |
| 本地边界 | Cloud 新功能关闭 | loopback、随机凭据、Origin/Host、请求大小、未注册工具、关闭与重开回归 |
| 结果真实性 | 字幕缺失和浏览器断连曾发生 | 保留失败记录；下载回执不能替代解析与索引事实；报告内容证据覆盖范围 |

试点记录总耗时、工具调用、模型用量与阶段状态；单次样本不报告 p95/p99 或长期稳定性。

# 3. 改造方案与建模

1. 在共享 Supervisor 的每次检索前支持宿主重新解析可信素材范围。Desktop 只在“全部资料库”输入时提供该回调；显式选择范围与 Cloud 既有路径不变。仍使用既有检索工具、证据校验和卡片提交。
2. Desktop MCP 作为应用进程内的可选 loopback HTTP 服务，随资料库打开和关闭。使用已有 MCP SDK；不启动另一个 Agent 或另一个资料库进程。通过启动选项启用，连接信息保存到当前库的私有文件，凭据仅供本机客户端使用。
3. MCP 从共享工具声明产生 schema，调用与 Chat 相同的执行校验。平台搜索、下载、系列与解析控制复用当前服务。外部客户端的来源检索与读取复用 `DesktopLibrary.search/open_result`，由服务核实来源与毫秒范围，提供本机可读原片。
4. 现有下载及解析状态工具负责有界等待；提示模型在用户要求完成采集时继续跟进，失败则核对真实状态后处理。不会通过调大模型 step 上限掩盖任务设计问题；已有动态压缩和模型参数保持共享配置。

调用链：`Desktop Chat → 共享 Supervisor → ChatTools → DesktopLibrary/VideoDownloads/OpenCLI`；`Codex → 本地 MCP → 同一 ChatTools → 同一业务服务`。选择与规划属于各自调用方，解析及状态事实属于 Desktop 业务服务。

实现顺序：先范围回归，再 MCP 传输/权限/生命周期与真实 SQLite 流程，最后修复测试浏览器连接，执行真实 Chat 和 Codex 验收。若真实平台不可用，保留明确阻塞证据，不将模拟测试写成验收通过。

# 4. 对照实验与结果分析

初稿：待执行。以 dev `31cd5af5` 为基线；受控测试替换外部下载和模型响应，保留真实 SQLite、导入、解析、索引与来源校验。测试取消、任务失败、陈旧版本、范围限制、MCP 错误鉴权及关闭后无法调用。与真实试点分别记录。

# 5. 试点验证与方案取舍

使用隔离资料库及此前已登录的测试浏览器。仅给主题、视频数量和合理时长约束，不给预选视频链接或预制选片答案。真实模型由 Gateway 既有配置装配，凭据不写入报告。先短视频两条验证完整链路，再按实际结果决定是否扩大样本。完整字幕与登录数据不提交。

# 6. 结果验收与闭环

初稿，尚未实现或验收。状态统一维护于[工作台](../../dev/workbench.html)，本文件保存设计与验证依据。交付分别报告已合并基础、当前实现、受控测试、真实 Chat、真实 Codex MCP，以及跨重启下载恢复等剩余边界。
