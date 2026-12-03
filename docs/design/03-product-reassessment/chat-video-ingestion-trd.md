# 1. 问题与现状

需求：Chat Agent 自主查资料、下载、导入并控制监控视频解析，优先 Bilibili。提出日期：2026-12-01；本次修订：2026-12-03。
分支：`feat/chat-video-ingestion`；PR：[#194](https://github.com/owariband/Seekino/pull/194)，目标分支 `dev`。
执行状态统一见[工作台](../../dev/workbench.html) `CHAT-INGEST-01`。2026-12-03 开始按统一工具管理与共享 Supervisor 方案实施；验收结果随后补入第 4、5 节。

用户希望在 Chat 中交代“帮我查这个主题，找到视频并下载导入，解析后告诉我进度与结果”，不再手工搬运链接、下载文件、导入和检查任务。Desktop 与 Cloud 应共用 `agent/chat/supervisor.py` 的 `SupervisorRuntime`，共用 Prompt、上下文、Query 编排、工具调用和证据合同。当前先在 Desktop 开放新增执行能力；Cloud 暂不开放自动下载和 Sandbox，收费开放由后续明确的权益规则决定。本需求不新建计费系统。

以 `ca9b4c4b` 为源码核对基线：Server 已在 `server/bootstrap.py` 装配共享 Supervisor；Desktop 的 `watch_conversation.py` 仍先检索，再由 `ask_watch` 调一次视觉模型，没有进入 Supervisor。这是入口接线缺口，不能据此再写 Desktop Agent。恢复本分支时，已提交内容只有 TRD 初稿 `8060de53`；此前临时工作区的未提交实现当前不可访问，不作为本 PR 已交付代码。

另有独立工作分支 `feat/chat-video-url-import`，本地工作区中已经出现下载执行、任务管理和 UI，以及单独的 `library_agent.py`。本轮仅只读核对；这些未提交内容不是本 PR 的实现或上游已交付事实。后续应复用其中经提交和验证的执行服务、任务合同与 UI，并将独立 Agent 编排接回共享 Supervisor，不复制它的 Prompt 或循环。上游 PR/提交尚未确认；代码集成前必须登记准确版本及先后顺序，不直接搬入别人的工作区。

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

首稿错误的 Server 优先方案、后续独立 Desktop Agent 方案及其撤回理由保留在第 6 节。

# 2. 影响因素、假设与评价指标

影响流程的因素是入口是否复用 Supervisor、工具开放是否有统一依据、执行服务是否可用，以及结果是否仍遵守持久任务与证据合同。SQLite / 本地索引和 Server 存储的差异已经由业务服务承担；不把数据库部署当成本次前置工作。

| 指标 | 基线 | 验收标准 | 验证方法 |
| --- | --- | --- | --- |
| 唯一 Agent 编排 | Desktop 固定问答绕过 Supervisor；另一工作分支有独立 Agent | 两端 Chat 都实际调用同一个 `SupervisorRuntime.kick`，不新增桌面 Prompt/循环 | 从 Qt 与 HTTP 入口分别做集成测试，记录同一 Runtime 的调用 |
| 工具能力决策 | 各入口分别拼列表，没有统一政策模块 | 相同可信上下文得出相同工具集合；未开放能力在注册和执行时都不能产生副作用 | 部署、授权、执行器可用性组合测试，含伪造工具调用 |
| 业务复用 | Desktop 已有导入、解析与任务服务 | 新工具调用已有接口，不复制上传/解析算法，不增加数据库服务或迁移 | 核对实际调用和持久状态；独立临时资料库验收 |
| Bilibili 全流程 | 尚未按共享 Supervisor 方案验证 | 搜索/读来源 → 下载 → 导入 → 任务控制/状态 → 解析完成 → 检索回看 | 受控响应贯通后，再做一个真实短公开视频试点 |
| 会话与取消 | 共享 Supervisor 已有 confirm/discard、cancel 和事件合同 | 持久化成功才确认，失败/取消丢弃未提交状态；停止不撤销已入库任务 | 失败注入、重开会话、取消期间检查副作用 |
| 证据保真 | Supervisor 卡片与 Desktop 旧 event `sourceRef` 合同不同 | 保留真实任务/版本和时间范围，不能伪造引用或让第二模型重生成来源 | 检索、范围回源、点击回看与陈旧证据拒绝 |
| 资源与产品边界 | Cloud 当前不提供新增下载/Sandbox 能力 | Cloud 不创建相关执行资源；Desktop 在本机执行；代码继续共用 | 工具集合与执行器初始化断言，独立运行观察 |

用户权益尚无本需求已接通的收费授权源，不能声称已经完成付费校验。性能、内存、token 和真实模型决策质量均待测，不以源码可复用推定实际效果达标。

# 3. 改造方案与建模

## 一套 Supervisor，两个入口适配

```mermaid
flowchart TD
    D[Desktop Qt 输入与事件适配] --> A[共享 Chat 装配]
    C[Cloud HTTP 输入与事件适配] --> A
    P[共享能力策略模块] --> A
    X[部署配置 / 可信权益结果 / 执行服务可用性] --> P
    A --> S[同一个 agent/chat/supervisor.py]
    S --> Q[共用 Query / Prompt / Context / 工具编排]
    S --> T[经策略筛选的共享工具]
    T --> E[当前运行环境提供的执行服务]
    E --> B[既有导入 / 解析 / 任务 / 检索服务]
    S --> R[统一结果与来源合同]
    R --> D
    R --> C
```

本次目标同时覆盖 Desktop 的 `askLibrary` 与 `askWatch`：前者适配资料库范围，后者适配当前视频、冻结播放位置和引用，两者都进入同一个 Supervisor。观看场景复用现有 realtime/取帧工具合同，不保留另一条独立 Agent 或最终回答编排。Cloud HTTP 入口也调用同一 Runtime。三个入口分别验收，不能只测资料库对话就声称全部接通。

这些入口只负责输入、身份与模型配置、事件输出、结果呈现以及资源生命周期。Agent 的决策、Prompt、上下文管理和工具执行继续由共享 Supervisor 负责。不能把“共用 Gateway”当作“共用 Agent”；禁止用 `library_chat.py` 或 `library_agent.py` 另建一份独立 Agent 编排。

## 共享工具管理与执行装配

在 `server/service/chat_tools.py` 集中注册工具及其所需服务、功能开关和操作权限。它属于两端共用的业务层，`server/` 目录名不代表仅部署在 Cloud。Gateway 不判断套餐、部署产品或视频业务权限。部署入口装配具体服务；公共工具模块消费已解析配置，不维护 `Desktop → 能力集 / Cloud → 能力集` 的硬编码总表。

模块提供注册、生成本轮工具和执行三个操作。每个工具声明稳定名称、参数 Schema、所需服务、功能开关、操作权限和 handler。生成给模型的工具回调必须进入同一个执行入口；执行前依次检查注册记录、部署开关、执行服务和可信权限，再调用 handler。未知工具和未明确开放的功能拒绝执行。输入来自应用配置、经过验证的权益结果和实际执行服务，不读取模型生成的环境声明。

这不是第二个 Agent 循环。Supervisor 继续选择和调用工具；管理模块通过既有 AgentTool 合同提供受控回调，不直接调用模型。业务对象归属、素材范围与 task/lease 版本仍由已有服务校验，不能被粗粒度许可替代。现有基础问答和检索行为保持；新增执行工具先完整经过公共入口，不借此重写全部工具框架。

三类输入分别回答不同问题：部署是否开放、用户是否获准、实际执行服务是否就绪。最终开放条件是三者同时满足。权益合同区分“当前产品政策不要求付费权益”和“要求权益但尚未取得可信结果”：前者按显式政策判断，后者拒绝，不能将未知当作允许。首版接明确部署策略和执行器可用性，为权益提供可信输入合同；不用 `is_desktop` 冒充付费判断，不自行增加账户表或许可证系统。本次开发授权不等于产品付费授权；开发验收使用显式测试权益，真实收费开放仍需接通实际授权源。

当前产品策略是 Cloud 暂不开放新增自动下载/Sandbox，Desktop 提供本机执行路径。Desktop 在开发验收中使用明确的测试策略；生产是否要求及如何取得付费权益，必须在实际开放前按产品规则配置，不能以缺少授权源为由默认放行。该策略不关闭 Cloud 已有网页搜索、手动上传或解析接口。未来可改变策略和执行资源，而不复制 Supervisor。

## 共享装配与实际需要适配的接缝

| 位置 | 调整 | 保持的职责 |
| --- | --- | --- |
| `server/bootstrap.py` 内的 `build_agent_runtime` / `build_supervisor_runtime` | 提取成两端调用的共享装配函数，接受现有 VideoServices、模型、配置与媒体读取器 | 不让 Desktop 调用 Cloud 的数据库、认证或服务启动代码 |
| 模型装配 | 复用现有 Ark/OpenAI factory 与 ChatAPI adapter，注入应用生命周期的 SessionStore | 使用同一 Supervisor 模型合同；只改变模型连接和资源装配 |
| `gateway/agent_model/factory.py` | 可选 Claude/Codex adapter 按选定 source 加载 | Desktop API 模型无需为了 import factory 安装未使用的 CLI SDK |
| Desktop 检索 | 使用现有 event retrieval 的 chunk 兼容结果，或明确只注册实际支持的检索合同 | 不为旧 Chunk 回调恢复 ES；不另写 `query_library` Agent |
| `VideoFrameReader` | 区间取帧像已有单点取帧一样允许注入 extractor，Desktop 提供进程内实现 | 身份、来源指纹、版本与时间范围校验继续共用 |
| 会话适配 | 复用 `SupervisorSessionContext` 和现有 AgentRepository 的历史/runtimeSessions 字段 | 不新建会话表；成功保存后 confirm，失败 discard，删除对话同步清理 |
| Desktop 结果适配 | 保存统一 content/search_result/render_blocks，Qt 只做展示和播放参数转换 | 不让模型再生成一次答案；不把任意卡片区间伪装成旧 event sourceRef |
| 工具装配 | 共享工具定义与执行合同，经能力策略筛选后注入 Supervisor | 不在 Desktop 和 Cloud 入口各维护一份业务政策 |

DeepAgents 的内存 StateBackend 用于 Agent 上下文，不是视频下载 Sandbox。API 模型共享 harness 的依赖应在 Desktop 安装包中明确声明并测试；不能因当前 dependency group 缺少 `deepagents` 就另写 Agent。是否持久恢复工具级 checkpoint 另行按已有会话合同核对，不将内存恢复说成完整持久恢复。

## 查资料、下载、导入与解析工具

网页搜索复用 Supervisor 已有工具；网页读取、视频来源发现和下载作为工具能力加入同一清单。下载执行服务接受受控来源、目的系列和集数，返回任务或文件回执，再调用已有 Desktop 导入接口。相同能力在其他部署开放时复用同一合同，不复制业务算法。

本次不因包装工具而改上传 repository。优先使用现有下载任务、导入幂等键和业务返回值；只有查明现有合同无法满足目标后，才针对具体缺口调整公共服务。来源 URL、video_id、task_id 和真实阶段要在回执与现有对话/任务记录中可追溯。下载成功、入库完成、解析 COMPLETE 和可检索分别报告。

暂停、继续、失败重试和查询包装现有任务接口。Task/lease 版本冲突后先查询，不盲目重放。监控使用已有任务状态与 UI 更新；Chat 本轮可查询或有界等待，不能承诺尚未实现的常驻 Agent 主动通知。下载任务能否重启续传按已验证的执行服务合同说明，不临时新增一套状态库。

新素材检索从下一轮对话开始：共享 Supervisor 当前会复制本轮输入并按初始 `video_available` 注册检索工具，宿主更新系列列表不会自动改变正在运行的工具清单。本轮可下载入库、查询或控制任务；解析完成后，下一轮重新解析可信素材范围并检索回看。空范围代表全部当前本地系列，下一轮应包含新导入；显式选定系列继续保留选择语义。首版不增加动态重建工具清单机制，也不允许模型参数扩大授权。这个跨轮合同必须在验收中覆盖，不能用“刷新 scope”概括尚未实现的同轮检索。

## 依赖与实施顺序

1. 本分支先修正同一份 TRD、PR 描述及工作台，保留首个 TRD-only 提交。
2. 从现有 Server 装配提取共享函数并验证行为不变；完成能力策略模块和工具注册/执行一致性测试。
3. Desktop 入口接同一个 Supervisor，补齐会话、取消、取帧和结果适配，回归已有问答/检索行为。
4. `feat/chat-video-url-import` 的执行服务截至本次核对仍未提交，不作为稳定上游。本分支实现最小单视频下载执行服务，下载后调用已有 Desktop 导入接口，不接入独立 Agent 循环或新数据库。以协议、来源、大小和时限约束下载，不为单视频下载增加通用 shell 工具。
5. 受控全流程测试通过后，做 Bilibili 真实试点。Cloud 新能力保持关闭；不部署、合并或改动用户现有资料库。

# 4. 对照实验与结果分析

本轮已完成源码审计，尚未实施共享 Supervisor 接线。此前独立 Desktop Agent 的测试不作为本方案通过证据；测试数量无法证明架构符合要求。

| 对照项 | 当前观察 | 调整后必须取得的证据 |
| --- | --- | --- |
| Desktop Agent 调用链 | 基线固定视觉问答绕过 Supervisor | Qt 的 askLibrary 和 askWatch 分别实际进入共享 `SupervisorRuntime.kick` |
| Cloud 调用链 | 已经进入 Supervisor | 提取装配后原 Prompt、工具、会话与渲染行为回归通过 |
| 策略执行 | 入口手工注册工具，尚无统一政策 | 同一策略决定注册与执行；Cloud 伪造下载调用也无副作用 |
| 本地运行依赖 | 源码支持内存 SessionStore、现有 SQLite 业务服务 | Desktop 专用依赖环境在不加载 MySQL/ES 驱动时完成共享 Agent 调用 |
| 结果与恢复 | Desktop 旧来源结构不同于 Supervisor 卡片 | 原片区间、来源版本、持久历史、取消与重开均通过 |
| 业务全流程 | 未按新架构验证 | 同一会话首轮下载入库、查询控制，解析完成后后续轮次检索回看；模型/网络夹具与真实试点分别记录 |

验证输入包含空库、已有素材、网页仅含视频链接、重复请求、失败重试、取消、索引未就绪及陈旧引用。前后对照使用相同素材与模型配置；真实供应商耗时和 token 待试点采集。

# 5. 试点验证与方案取舍

先以隔离 SQLite、本地索引、受控网络和模型响应验证完整调用链，确认没有调用第二个 Desktop Agent。再用一个短 Bilibili 公共视频，经 Desktop Chat 完成搜索或读取来源、下载、入库、解析、查询和原片回看。不得用手动文件导入成功替代 Chat 下载导入接入验收。

原始失败需要保留：此前本机下载探针遇到 FakeIP 公网校验失败，尚不证明 Bilibili 平台拒绝，也不证明真实下载成功。新架构试点重新记录网络、来源、执行器、模型配置角色、版本、状态、用时和 token；不记录密钥。若执行服务或真实模型不可用，保留具体缺口，不用开 MySQL/ES 或借用用户资料库代替。

本次设计选择共享 Supervisor 与现有服务适配，接受必要的依赖打包和结果投影工作。独立 Desktop Agent 即使能运行，也因重复业务编排和长期行为分叉而不采用。完整 Sandbox 和收费体系的推广须另有明确交付条件，本轮不以设计接口存在宣称它们已完成。

# 6. 结果验收与闭环

本轮结论：共享架构有源码依据，现行设计已纠正；功能尚未按新设计实现、测试或部署。原问题仍需通过第 4、5 节验收后才能关闭。下一项实施是提取公共装配并从 Desktop 接入相同 Supervisor；上游执行服务的准确提交与合并顺序必须在接线前补齐。

| 日期 | 原判断或方案 | 新证据与要求 | 调整及影响 |
| --- | --- | --- | --- |
| 2026-12-01 初稿 | 先接 Server Chat，再看 Desktop 是否复用；把 MySQL/ES 写成验收依赖 | 本次面向 Desktop，Cloud 暂不开放新增执行能力 | 撤回该范围，不新增数据库或启动服务；原始目标不变 |
| 2026-12-02 早期纠偏 | 为 Desktop 新增 `library_chat` 或沿另一工作分支的 `library_agent` 编排 | 两端必须共用 `supervisor.py`；现有 Supervisor/DeepAgents 可进程内装配 | 否决独立 Agent 方案，其测试不能算新架构验收 |
| 2026-12-02 本次修订 | 以“宿主决定”概括功能开放，却没有对应统一代码 | 目前只是各入口拼 tools；执行白名单不等于能力策略 | 设计共享策略模块，明确输入来源、注册/执行规则和未实施项 |

[源码核对与方案纠偏](../../dev/devlog.md)记录本次决策；工作台保留唯一执行状态。后续实现继续修订本 TRD，不另建另一份共享 Agent 设计。
