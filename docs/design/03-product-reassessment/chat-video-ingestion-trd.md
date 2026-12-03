# 1. 问题与现状

需求：Chat Agent 自主查资料、下载、导入并控制监控视频解析，优先 Bilibili。提出日期：2026-12-01；本次修订：2026-12-03。
分支：`feat/chat-video-ingestion`；PR：[#194](https://github.com/owariband/Seekino/pull/194)，目标分支 `dev`。
执行状态统一见[工作台](../../dev/workbench.html) `CHAT-INGEST-01`。2026-12-03 已接通共享 Supervisor、工具管理和 Desktop 下载导入链路；受控全流程与真实 Bilibili 下载已通过。真实短样本已完成搜索、下载、导入、解析索引、检索来源卡及 Qt 点击播放。验收发现并修复了文本 Schema 在严格输出语法下退化为单字符的问题，同模型对照恢复了两只猫的完整描述。长样本失败及显式试点配置边界见第 5、6 节。

用户希望在 Chat 中交代“帮我查这个主题，找到视频并下载导入，解析后告诉我进度与结果”，不再手工搬运链接、下载文件、导入和检查任务。Desktop 与 Cloud 应共用 `agent/chat/supervisor.py` 的 `SupervisorRuntime`，共用 Prompt、上下文、Query 编排、工具调用和证据合同。当前先在 Desktop 开放新增执行能力；Cloud 暂不开放自动下载和 Sandbox，收费开放由后续明确的权益规则决定。本需求不新建计费系统。

以 `ca9b4c4b` 为源码核对基线：Server 已在 `server/bootstrap.py` 装配共享 Supervisor；Desktop 的 `watch_conversation.py` 仍先检索，再由 `ask_watch` 调一次视觉模型，没有进入 Supervisor。这是入口接线缺口，不能据此再写 Desktop Agent。恢复本分支时，已提交内容只有 TRD 初稿 `8060de53`；此前临时工作区的未提交实现当前不可访问，不作为本 PR 已交付代码。

另有独立工作分支 `feat/chat-video-url-import`，本地工作区中已经出现下载执行、任务管理和 UI，以及单独的 `library_agent.py`。本轮仅只读核对；这些未提交内容不是本 PR 的实现或上游已交付事实。先前考虑在其提交并验证后复用执行服务、任务合同与 UI，同时将独立 Agent 编排接回共享 Supervisor；由于上游 PR/提交仍未确认，本次没有引入这条未提交依赖。本分支实现了最小单视频下载服务，直接调用既有导入接口。后续如有集成，仍须先登记准确版本及合并顺序，不直接搬入别人的工作区。

## 已核对的代码事实

| 事实 | 代码依据 | 对方案的约束 |
| --- | --- | --- |
| Supervisor 通过对象和回调接收业务能力，构造函数没有数据库参数 | [SupervisorRuntime](../../../agent/chat/supervisor.py)，`__init__`、`kick` | Desktop 复用同一个类，不调用整段 Server bootstrap |
| 空 `series_ids` 可进入 Supervisor；是否有视频只影响视频工具注册 | [SupervisorRuntime.kick](../../../agent/chat/supervisor.py) | 空库查资料、下载不需要第二套 Agent |
| API 模型的 DeepAgents 在当前进程调用 `run_graph.invoke`，默认 checkpoint 是 `InMemorySaver` | [DeepAgents](../../../gateway/agent_model/deepagents.py)，`DeepAgentSessionStore`、`StateBackend`、`run_agent` | 共用 Supervisor 不要求启动 MySQL，也不等于启动 Sandbox |
| ChatAPI 已有 Supervisor 和 Query 模型适配 | [personal_models.py](../../../gateway/personal_models.py) | 复用 `build_personal_supervisor` / `build_personal_structured`，不新增 Desktop 模型循环 |
| Desktop 已使用同一个 `build_video_services` 和 `AgentRepository` | [runtime.py](../../../server/desktop/runtime.py)、[watch_history.py](../../../server/desktop/watch_history.py) | 本地 SQLite、索引与媒体实现继续沿既有接口使用 |
| 模型执行器按调用方传入的工具名查找函数，未注册名称不能执行 | [tool_loop.py](../../../gateway/agent_model/tool_loop.py)，`tools_by_name` | 这是执行白名单，不是完整的部署或收费权益策略 |
| `enable_supervisor=False` 控制 Gateway 是否自动创建会话存储 | [model_factory.py](../../../gateway/model_factory.py) | 不能将此参数作为 Desktop / Cloud 功能权限开关 |
| 两端已调用同一个 `build_chat_runtime`，返回同一个 `SupervisorRuntime` | [chat_runtime.py](../../../server/service/chat_runtime.py)、[Desktop chat.py](../../../server/desktop/chat.py)、[bootstrap.py](../../../server/bootstrap.py) | 平台适配限于模型连接、媒体读取和业务服务，不另建 Prompt 或 Agent 循环 |
| 配置、工具声明和执行校验已分开接入 | [chat-tools.yaml](../../../config/chat-tools.yaml)、[chat_tools.py](../../../server/service/chat_tools.py)、[chat_video_tools.py](../../../server/service/chat_video_tools.py) | 配置决定开放功能，服务实例决定可执行资源，可信上下文决定本轮权限与范围；模型参数不能改变这些输入 |

首稿错误的 Server 优先方案、后续独立 Desktop Agent 方案及其撤回理由保留在第 6 节。

# 2. 影响因素、假设与评价指标

影响流程的因素是入口是否复用 Supervisor、工具开放是否有统一依据、执行服务是否可用，以及结果是否仍遵守持久任务与证据合同。SQLite / 本地索引和 Server 存储的差异已经由业务服务承担；不把数据库部署当成本次前置工作。

| 指标 | 基线 | 验收标准 | 验证方法 |
| --- | --- | --- | --- |
| 唯一 Agent 编排 | Desktop 固定问答绕过 Supervisor；另一工作分支有独立 Agent | 两端 Chat 都实际调用同一个 `SupervisorRuntime.kick`，不新增桌面 Prompt/循环 | 从 Qt 与 HTTP 入口分别做集成测试，记录同一 Runtime 的调用 |
| 工具能力决策 | 各入口分别拼列表，没有统一政策模块 | 相同可信上下文得出相同工具集合；未开放能力在注册和执行时都不能产生副作用 | 部署、授权、执行器可用性组合测试，含伪造工具调用 |
| 业务复用 | Desktop 已有导入、解析与任务服务 | 新工具调用已有接口，不复制上传/解析算法，不增加数据库服务或迁移 | 核对实际调用和持久状态；独立临时资料库验收 |
| Bilibili 全流程 | 尚未按共享 Supervisor 方案验证 | 网页搜索核对来源 → 下载 → 导入 → 任务控制/状态 → 解析完成 → 检索回看 | 受控响应贯通后，再做一个真实短公开视频试点；本次不提供任意网页正文读取工具 |
| 会话与取消 | 共享 Supervisor 已有 confirm/discard、cancel 和事件合同 | 持久化成功才确认，失败/取消丢弃未提交状态；停止不撤销已入库任务 | 失败注入、重开会话、取消期间检查副作用 |
| 证据保真 | Supervisor 卡片与 Desktop 旧 event `sourceRef` 合同不同 | 保留真实任务/版本和时间范围，不能伪造引用或让第二模型重生成来源 | 检索、范围回源、点击回看与陈旧证据拒绝 |
| 资源与产品边界 | Cloud 当前不提供新增下载/Sandbox 能力 | Cloud 不创建相关执行资源；Desktop 在本机执行；代码继续共用 | 工具集合与执行器初始化断言，独立运行观察 |

用户权益尚无本需求已接通的收费授权源，不能声称已经完成付费校验。第 4 节记录受控测试耗时和一个真实下载样本；内存与长期稳定性未测。第 5 节记录短样本各阶段耗时及解析索引用量，缺失的 Chat 用量不记为零；单样本不代表总体性能。

# 3. 改造方案与建模

## 一套 Supervisor，两个入口适配

```mermaid
flowchart TD
    D[Desktop Qt / watch_conversation / chat.py] --> A[server/service/chat_runtime.py]
    C[Cloud HTTP / server/bootstrap.py] --> A
    P[ChatTools 注册与执行校验] --> A
    X[chat-tools.yaml / 可信 ToolContext / services] --> P
    A --> S[同一个 agent/chat/supervisor.py]
    S --> Q[共用 Query / Prompt / Context / 工具编排]
    S --> T[经策略筛选的共享工具]
    T --> E[当前运行环境提供的执行服务]
    E --> B[既有导入 / 解析 / 任务 / 检索服务]
    S --> R[统一结果与来源合同]
    R --> D
    R --> C
```

本次已接通 Desktop 的 `askLibrary` 与 `askWatch`：前者适配资料库范围，后者适配当前视频、冻结播放位置和引用，两者经 `watch_conversation.answer_turn`、`chat.open_chat_runtime` 进入共享装配函数和同一个 Supervisor。观看场景已验证 `get_video_frame` 按冻结位置读取原片；Desktop 当前没有装配 Cloud 使用的 `RealtimeUnderstandingRuntime`，不能据此宣称 `understand_current_video` 已接通。Cloud HTTP 入口经 `server/bootstrap.py` 调用同一装配函数。三个入口分别验证，不能只测资料库对话就声称全部接通。

这些入口只负责输入、身份与模型配置、事件输出、结果呈现以及资源生命周期。Agent 的决策、Prompt、上下文管理和工具执行继续由共享 Supervisor 负责。不能把“共用 Gateway”当作“共用 Agent”；禁止用 `library_chat.py` 或 `library_agent.py` 另建一份独立 Agent 编排。

## 共享工具管理与执行装配

现行实现由四处代码协作：[chat-tools.yaml](../../../config/chat-tools.yaml) 保存入口配置，[server/config/chat_tools.py](../../../server/config/chat_tools.py) 加载并校验配置，[server/service/chat_video_tools.py](../../../server/service/chat_video_tools.py) 声明业务工具，[server/service/chat_tools.py](../../../server/service/chat_tools.py) 统一生成回调和校验执行。它们属于两端共用的业务层，`server/` 目录名不代表仅部署在 Cloud。Gateway 不判断套餐、部署产品或视频业务权限。部署入口装配具体服务；公共工具模块消费已解析配置，不维护 `Desktop → 能力集 / Cloud → 能力集` 的硬编码总表。

`ChatTools.register()` 接收 `ToolSpec`，每项声明名称、参数 Schema、`service`、`feature`、`permission` 和 handler。`tools()` 用 `_denial()` 筛选本轮工具，交给模型的回调统一调用 `invoke()`；执行时再次校验注册记录、功能开关、服务实例、操作权限，以及配置要求的权益，再校验参数并调用 handler。未知工具和未明确开放的功能拒绝执行。输入来自应用配置、应用构造的 `ToolContext` 和服务实例映射，不读取模型生成的环境声明。`SupervisorRuntime` 通过 `tool_provider` 接收这些工具，并计入原有工具预算、取消检查和进度事件。

这不是第二个 Agent 循环。Supervisor 继续选择和调用工具；管理模块通过既有 AgentTool 合同提供受控回调，不直接调用模型。业务对象归属、素材范围与 task/lease 版本仍由已有服务校验，不能被粗粒度许可替代。现有基础问答和检索行为保持；新增执行工具先完整经过公共入口，不借此重写全部工具框架。

三类输入分别回答不同问题：部署是否开放、用户是否获准、实际执行服务是否就绪。最终开放条件是三者同时满足。当前 Desktop 配置为 `execution_backend: local`，启用 `video_ingestion`、`parse_management`，且 `required_entitlements: {}`；[DesktopChatTools](../../../server/desktop/chat_tools.py) 按现有本地所有者身份提供 `library.read`、`library.write`、`parse.manage`，仅在下载服务存在时提供 `video.import`。这些权限不是付费凭证；Desktop 运行和端到端验收使用上述本地权限，不使用测试权益。

权益合同保留在 `required_entitlements` 和 `ToolContext.entitlements`：某功能声明了权益要求但可信上下文没有对应值时，注册和执行均拒绝；这项拒绝与通过规则已有单元测试，但本次没有接通账单、套餐或许可证。未来收费开放需要可信授权源，不能由模型参数、`is_desktop` 或开发授权代替。

Cloud 对应的 `server` 配置为 `execution_backend: disabled`、空 `enabled_features`；`bootstrap.py` 给同一个注册器传入空服务映射和空新增操作权限，不构造 `VideoDownloads`。因此仅改功能开关也不能启动本地下载，仍会因缺少执行服务而拒绝。这些限制不关闭 Cloud 已有网页搜索、手动上传或解析接口。Desktop 只有在本地执行配置与导入功能同时启用时才构造下载器，并分别注册 `video_library`、`video_downloads` 服务；缺少下载器时，下载状态与控制工具也不暴露。未来新增工具在公共清单声明所需服务、功能和权限，由可信入口装配对应资源后沿同一校验路径执行，无须复制或修改 Supervisor 决策循环。

## 共享装配与实际需要适配的接缝

| 位置 | 调整 | 保持的职责 |
| --- | --- | --- |
| [chat_runtime.py](../../../server/service/chat_runtime.py) | 已提取 `build_chat_runtime`；Cloud bootstrap 与 Desktop `chat.py` 都传入现有 VideoServices、模型、配置与媒体读取器 | Desktop 不调用 Cloud 的数据库、认证或服务启动代码 |
| [Desktop chat.py](../../../server/desktop/chat.py) | 已复用 Ark/OpenAI factory 与 ChatAPI adapter，注入资料库生命周期的 SessionStore；运行结束关闭本轮模型 | 使用同一 Supervisor 模型合同；不继承仅供解析的模型 fallback |
| [factory.py](../../../gateway/agent_model/factory.py) | 可选 Claude/Codex adapter 已改为按选定 source 加载 | Desktop API 模型无需为了 import factory 安装未使用的 CLI SDK |
| Desktop 检索 | 共享装配在缺少 Chunk retrieval 时使用既有 Event retrieval 的 `chunk_result` | 不为旧 Chunk 回调恢复 ES；不另写 `query_library` Agent |
| [VideoFrameReader](../../../server/service/video_frame_reader.py) | 单点与区间读取均可注入 extractor，Desktop 提供 PyAV 进程内实现 | 身份、来源指纹、版本与时间范围校验继续共用 |
| [会话适配](../../../server/desktop/watch_conversation.py) | 已复用 `SupervisorSessionContext` 和现有 AgentRepository 的历史/runtimeSessions 字段 | 不新建会话表；持久化成功后 confirm，失败 discard，删除对话同步清理 |
| [Desktop 结果适配](../../../server/desktop/watch_history.py) | 已保存统一 content/search_result/render_blocks；`chat.*` 来源回看时逐项回源校验卡片引用，再转换为播放区间 | 不让模型再生成一次答案；不把任意卡片区间伪装成旧 event sourceRef |
| 工具装配 | 公共 ToolSpec 经 `ChatTools` 校验后由 `tool_provider` 注入 Supervisor | 不在 Desktop 和 Cloud 入口各维护一份业务政策 |

DeepAgents 的内存 StateBackend 用于 Agent 上下文，不是视频下载 Sandbox。[pyproject.toml](../../../pyproject.toml) 的 Desktop 依赖组已声明共享 harness 所需依赖和 `yt-dlp==2026.11.23`；独立 Desktop 环境已用于测试，不需要加载 MySQL/ES 驱动。对话历史和 runtimeSessions 沿现有 SQLite 合同保存；内存 checkpoint 不代表工具执行或下载任务具备崩溃恢复能力。

## 查资料、下载、导入与解析工具

查资料复用 Supervisor 已有 `search_web`，用搜索结果核对并取得 Bilibili 来源；本次没有新增任意网页正文读取工具。公共清单新增 `list_series`、`create_series`、`download_video`、`get_download_status`、`list_downloads`、`control_download`、`list_parse_tasks`、`get_parse_status`、`control_parse`。系列与任务操作受本轮可信素材范围限制；创建系列只在全部资料库范围开放。

[VideoDownloads](../../../server/service/video_download.py) 接受公开 Bilibili 单视频 HTTPS 链接或 BV/av 标识、目的系列和可选集号，返回应用本次运行内的任务回执。模型不能传本地路径、下载器参数或命令。执行器在进程内使用 yt-dlp 下载，在 PyAV 中合流，不启动 ffmpeg 或通用 shell；当前不支持 YouTube、任意直接视频链接、短链、播放列表、登录凭据提取或通用 Sandbox。默认并发为 1，任务数上限 128，单次下载上限 512 MiB、画质不高于 720p、协作式时限 900 秒；网络读取另有 socket 超时，不能将这些检查说成可强制中断任意阻塞调用。

下载成功后由 `DesktopChatTools._import` 调用 `Application.import_local`，继续使用 `library.import_file`、既有上传幂等键和解析队列；本次未增加数据库表，也未复制上传 repository。每个下载任务使用稳定键 `chat-download:<task_id>`，首次导入确定的系列和集号在重试时复用。导入提交后丢失回执的 SQLite 回归已确认重试不会生成第二个 Video 或解析任务。来源 URL、`task_id`、`video_id`、`parse_task_id` 和真实阶段在回执中可查；下载成功、入库完成、解析 COMPLETE 和可检索分别报告。

暂停、继续、失败重试和查询包装现有任务接口。`control_parse` 带上刚读取的 `version`、`leaseVersion`，现有事务在锁定任务后再次校验；版本冲突后先查询，不盲目重放。监控使用已有任务状态与 UI 更新；Chat 查询最多有界等待 10 秒，没有常驻 Agent 主动通知。Qt 沿用原有 1.5 秒轮询，在回答、后台下载或解析运行期间刷新；任意对话结束后再刷新一次，覆盖空库新增、停止回答后继续导入和切走页面。下载回执明确标注 `persistent: false`，应用重启后不恢复下载任务；已入库的 Video、解析任务和 Chat 历史继续由现有 SQLite 保存。

取消 Chat 不撤销已经接受的后台下载，后续轮次可用 `list_downloads` 找回回执；下载正在提交导入时拒绝取消，以免把已提交的 Video 报成取消成功。可恢复的导入失败保留已下载文件与稳定幂等键供重试；原上传已经过期或取消时返回 `IMPORT_EXPIRED / retryable:false`，拒绝继续排队并提示核对库后重开应用再显式发起。不会静默换键。下载失败或取消清理未完成文件。应用关闭、切换资料库或重建模型配置前，先关闭下载执行器并等待导入提交结束，再关闭资料库。

新素材检索从下一轮对话开始：共享 Supervisor 当前会复制本轮输入并按初始 `video_available` 注册检索工具，宿主更新系列列表不会自动改变正在运行的工具清单。本轮可下载入库、查询或控制任务；解析完成后，下一轮重新解析可信素材范围并检索回看。空范围代表全部当前本地系列，下一轮应包含新导入；显式选定系列继续保留选择语义。首版不增加动态重建工具清单机制，也不允许模型参数扩大授权。这个跨轮合同必须在验收中覆盖，不能用“刷新 scope”概括尚未实现的同轮检索。

## 依赖与实施顺序

1. 本分支先修正同一份 TRD、PR 描述及工作台，保留首个 TRD-only 提交。
2. 从现有 Server 装配提取共享函数并验证行为不变；完成能力策略模块和工具注册/执行一致性测试。
3. Desktop 入口接同一个 Supervisor，补齐会话、取消、取帧和结果适配，回归已有问答/检索行为。
4. `feat/chat-video-url-import` 的执行服务截至本次核对仍未提交，不作为稳定上游。本分支实现最小单视频下载执行服务，下载后调用已有 Desktop 导入接口，不接入独立 Agent 循环或新数据库。以协议、来源、大小和时限约束下载，不为单视频下载增加通用 shell 工具。
5. 受控全流程测试通过后，做 Bilibili 真实试点。Cloud 新能力保持关闭；不部署、合并或改动用户现有资料库。

# 4. 对照实验与结果分析

2026-12-03 已完成共享 Supervisor 接线和受控全流程验证。下表依据现行调用点及相关测试列出结论；此前独立 Desktop Agent 的测试不计入本方案。受控测试保留真实 Application、SQLite 导入、解析任务、索引和来源回看，替换外部搜索、下载和模型响应，因此不能代替真实模型试点。

| 对照项 | 基线观察 | 现行证据及适用边界 |
| --- | --- | --- |
| Desktop Agent 调用链 | 固定视觉问答绕过 Supervisor | [入口测试](../../../tests/server/test_desktop_chat_supervisor.py) 分别记录 `askLibrary`、`askWatch` 实际进入共享 `SupervisorRuntime.kick`，覆盖空库、下一轮范围、冻结位置取帧、取消及会话确认 |
| Cloud 调用链 | 已经进入 Supervisor | [共享装配测试](../../../tests/server/test_chat_runtime.py) 保留既有 Chunk retrieval；Cloud/共享相关回归 297 项通过。尚不等于实际 Cloud 部署验收 |
| 策略执行 | 入口手工注册工具，尚无统一政策 | [工具管理测试](../../../tests/server/test_chat_tools.py) 验证功能关闭、服务缺失、权限不足和权益不足时列表与直接执行均拒绝；[范围及版本测试](../../../tests/server/test_desktop_chat_tool_scope.py) 验证跨系列拒绝和事务版本检查 |
| 本地运行依赖 | 源码支持内存 SessionStore、现有 SQLite 业务服务 | 独立 Desktop 环境执行本轮验收；共享装配测试禁止 import MySQL、ES、Redis 与未选择的 CLI SDK，确认装配仍可导入 |
| 结果与恢复 | Desktop 旧来源结构不同于 Supervisor 卡片 | [来源测试](../../../tests/server/test_desktop_chat_sources.py) 覆盖跨段回源、素材范围及陈旧来源拒绝；受控全流程验证重新打开资料库后仍可通过持久卡片回看原片 |
| 业务全流程 | 未按新架构验证 | [Desktop Chat 导入测试](../../../tests/server/test_desktop_chat_ingestion.py) 共 2 项通过，耗时 7.48 秒：首轮搜索、下载、导入、暂停/恢复，完成解析后下一轮真实 SQLite 检索与卡片回看；另一个用例验证导入提交后丢失回执的幂等重试 |

本轮 Desktop 相关测试合计 83 项通过，耗时 35.53 秒；随后新增来源用例 1 项通过。下载执行器的 35 项测试覆盖来源限制、大小与时限、取消、部分文件清理、原生合流及重试；范围与旧版本控制的 3 项测试已通过。上述专项计数可能包含在合集内，不累加成更大的独立样本数。测试耗时是相应命令的执行时间，不是产品请求延迟。

验证输入已覆盖空库、已有素材、重复请求、失败重试、取消、陈旧引用及提交后丢失回执。来源发现以 `search_web` 结果为输入，未测试任意网页正文抓取；真实搜索命中、解析、供应商耗时与用量见第 5 节试点。Chat 会区分搜索失败、后续成功和标题不等于原片内容；目前样本不足，不报告 p95/p99 或长期稳定性。

# 5. 试点验证与方案取舍

受控调用链已在隔离 SQLite、本地索引与固定外部响应下通过，确认没有调用第二个 Desktop Agent。真实短样本现已通过 Desktop Chat 完成下载、入库、解析、索引与来源回源；搜索首次失败、同会话后续查询准确命中。下面保留实际配置、重试及失败边界，不用独立下载探针替代接入验收。

2026-12-03 真实下载探针使用现行 `download_bilibili` 和 `yt-dlp 2026.11.23`，成功取得 [BV1nx411u79K](https://www.bilibili.com/video/BV1nx411u79K)：媒体时长 80,174 毫秒，文件 9,135,726 字节，下载与原生封装检查共 9.044 秒，样本数为 1。探针边界为 32 MiB、180 秒，没有登录或浏览器凭据提取。它证明当前网络条件下下载执行器可处理这一公开视频，尚不证明模型会正确完成所有工具决策。原始脱敏记录和媒体保留于实施机器 `outputs/worktrees/chat-download-executor/outputs/bilibili-download-pilot/`，最终验收时需将可提交证据归档到报告目录。

原始失败继续保留：此前探针遇到 FakeIP 公网校验失败；本轮又记录了默认沙箱中的 DNS 解析失败，以及加载白名单代理后的连接权限拒绝。这些失败不归因于 Bilibili 平台。成功探针仅加载进程内的 `HTTP_PROXY`、`HTTPS_PROXY`、`NO_PROXY`，没有修改全局网络配置，也未记录代理值或密钥。

真实 Chat 已实际搜索、创建系列、下载、导入并查询解析状态。试点定位并修复 Ark 流式工具参数后续 delta 的空身份字段，以及重复 assistant 角色的兼容问题；修复位于共享 Gateway，保留严格身份校验。80,174 毫秒样本在默认推理配置下有一个 Chunk 耗尽 8,192 输出 token，其中全部为 reasoning；真实 Chat 重试同一任务仍失败。另一份隔离资料库通过既有配置显式设定 `vision.reasoning_effort=none`：首轮供应商返回非法字符串转义，重试后两个 Chunk 完成，但细化连续三次输出超限，最终维持 `PARSING_FAILED`。这些失败不作为通过，也没有修改产品默认配置、冻结任务配置或持久完成状态。原始证据保留于 `outputs/chat-ingestion-live/` 与 `outputs/chat-ingestion-live-no-thinking/`。后续短样本、用量和原生界面结果统一归档至[验收报告](../../report/server/desktop/chat-video-ingestion-2026-12-03.md)。

短样本 `BV1Cc411i7yS` 实测 9,199 毫秒、212,952 字节。首个短样本隔离库在解析与细化完成后因示例 embedding 250615 返回 404 而失败；第二个隔离库改用已验证可用的 `doubao-embedding-vision-251215 / 1024`，解析完成却只写出“绿”。Qt 原片截图有两只猫，揭示内容错误；真实 `askWatch → get_video_frame` 能识别两只猫，不能用来源可播放代替解析质量验收。

对照原始草稿发现，Chunk/Refine 各 17 个非空文本字段全部是单字符。`engine/parsev2/schemas.py` 与 `camera.py` 的非空白规则使用 `\S`，在全字符串匹配的严格输出语法中只允许一个字符。本次改为 `^[\s\S]*\S[\s\S]*$`，保持字段、非空白语义和长度上限；171 项 Schema、camera 与 understanding 回归通过。相同 Pro 模型、相同 none 推理设置与同一视频在修正后的全新库中，只有两个合法短语音字段仍是单字符，5 个视觉字段包含猫，SCENE 明确写出两只猫。供应商全匹配是依据输出与 Schema 的原因判断，旧临时媒体已清理，不能补称做过上传字节对照。

最终同一 Supervisor 先搜索命中该 BV，再下载、导入与查询；第 57.473 秒到达 `COMPLETE / 100%`，下一轮检索并提交猫咪来源卡，两轮共 83.462 秒。原生 Qt 重开会话后点击 `[0,9199)` 毫秒卡片，原片两只猫可见，播放时钟由 85 前进至 256 毫秒，QML warnings 为空。解析索引共记录 32,393 tokens，Chat 完整用量缺失不记为零。Schema 修正后两个受控全流程用例再次通过，耗时 7.75 秒。详细阶段、对照与原始截图见[验收报告](../../report/server/desktop/chat-video-ingestion-2026-12-03.md)。

本次设计选择共享 Supervisor 与现有服务适配，接受必要的依赖打包和结果投影工作。独立 Desktop Agent 即使能运行，也因重复业务编排和长期行为分叉而不采用。完整 Sandbox 和收费体系的推广须另有明确交付条件，本轮不以设计接口存在宣称它们已完成。

# 6. 结果验收与闭环

本轮结论：本需求限定的 Desktop 闭环已经完成并取得真实模型与原生界面证据。两端共用 Supervisor；新增工具在 Desktop 本机执行，Cloud 当前不装配执行服务并关闭新功能。实际搜索、下载、导入、解析、索引、来源检索和点击播放全部接通；测试期间发现的流式身份、空库刷新、终止上传重试和解析字符串约束问题已修复。该结论不代表已经合并、部署或发布安装包。

最终试点显式使用 Pro vision 的 none 推理与可用的 embedding 251215，未修改产品默认配置。80 秒声乐视频的原默认推理超时和输出上限没有在 Schema 修正后复验，不能宣称已解决。范围仍为公开 Bilibili 单视频；下载不跨应用重启恢复、新素材下一轮检索、无常驻主动通知、无任意网页正文读取、通用 Sandbox、收费系统或 Desktop `understand_current_video`。Windows 和签名安装包未验收。工作台保存唯一需求状态，原问题在上述范围内完成闭环，其余边界不记作已交付能力。

| 日期 | 原判断或方案 | 新证据与要求 | 调整及影响 |
| --- | --- | --- | --- |
| 2026-12-01 初稿 | 先接 Server Chat，再看 Desktop 是否复用；把 MySQL/ES 写成验收依赖 | 本次面向 Desktop，Cloud 暂不开放新增执行能力 | 撤回该范围，不新增数据库或启动服务；原始目标不变 |
| 2026-12-02 早期纠偏 | 为 Desktop 新增 `library_chat` 或沿另一工作分支的 `library_agent` 编排 | 两端必须共用 `supervisor.py`；现有 Supervisor/DeepAgents 可进程内装配 | 否决独立 Agent 方案，其测试不能算新架构验收 |
| 2026-12-02 本次修订 | 以“宿主决定”概括功能开放，却没有对应统一代码 | 目前只是各入口拼 tools；执行白名单不等于能力策略 | 设计共享策略模块，明确输入来源、注册/执行规则和未实施项 |
| 2026-12-03 实施核对 | 共享接线尚未实施；Desktop 开发验收拟使用测试权益 | 两端已调用公共装配；配置中的 Desktop `required_entitlements` 为空，权限来自现有本地所有者；注册与执行规则有对应测试 | 按实际实现描述配置、服务与权限检查，撤回虚构测试权益的说法；收费授权仍未接通 |
| 2026-12-03 分层验收 | 下载及业务链路尚无新架构证据 | 受控全流程与相关回归通过，真实下载 1 个样本成功；真实模型暴露流式工具兼容性失败 | 下载执行器和受控业务链路分别记为通过，真实模型全流程继续试点，不提前关闭需求 |
| 2026-12-03 真实闭环 | COMPLETE 和可回源曾被误当作内容正确 | 原生截图发现漏猫；同配置修正非空白 Schema 后，持久解析与实际原片一致，最终两轮 83.462 秒并通过原生点击播放 | 保留失败记录，区分工具接入、内容正确与发布；本需求范围内验收完成 |

[源码核对与方案纠偏](../../dev/devlog.md)记录本次决策；工作台保留唯一执行状态。后续实现继续修订本 TRD，不另建另一份共享 Agent 设计。
