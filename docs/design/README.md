# 设计演进与主题索引

整理日期：2026-10-28（Asia/Shanghai）。技术设计统一保存在 `docs/design/`，先按发展阶段归属，再通过本页的主题索引查找。每份文档保留独立职责；跨阶段修订保留在原文，由阶段 README 说明时间与背景。

本页的“定位”区分主设计、专项合同、草案和历史参考，不表示功能已实现或已部署。当前工作与完成状态见 [管理工作台](../dev/workbench.html)，问题分析见 [problems.md](../dev/problems.md)，决策、实验与验收记录见 [devlog.md](../dev/devlog.md)，完整文档分工见 [docs/README.md](../README.md)。

## TRD 通用规范（必读）

**每次新增 TRD，必须先完整阅读并遵循 [common/trd-principle.md](common/trd-principle.md)。** 该规范适用于 Feature、Fix、Refactor、Performance 等各类需求及所有发展阶段；实质修订已有 TRD 时，同样按规范补充本次涉及的设计与证据。

TRD 必须以 `# 1. 问题与现状` 开头，清晰呈现问题识别、因素与指标拆解、方案改造、对照实验、试点取舍和结果闭环六个流程，并随项目实际变化同步更新。初稿中的假设与计划、执行中的实测证据和最终验收结论必须区分；具体要求以 principle 原文为准。

`common/` 保存跨阶段共用的设计原则。新增需求 TRD 仍按下述阶段与主题归档；完善既有文档时保留原有大架构、关键流程和历史依据，在对应位置补充，不因套用规范擅自重写全文。

## 发展阶段

| 阶段 | 当时主要回答的问题 | 时间背景与入口 | 归入的原文件 |
|---|---|---|---|
| 01 · MVP | 从导入到可播放证据，第一条链能否成立 | [阶段 README](01-mvp/README.md)；主要为 2026 年 9 月上中旬 | 14 份文档/MDV，13 个附件 |
| 02 · Agent Harness | 已有闭环怎样更可靠、可恢复，架构怎样完善 | [阶段 README](02-agent-harness/README.md)；主要为 9 月中旬至 10 月下旬 | 39 份文档，14 个图文件 |
| 03 · 产品复审 | 从产品目标重新判断哪些能力和复杂度有价值 | [阶段 README](03-product-reassessment/README.md)；10 月 23 日面试反馈后的反思起，10 月 28 日归档整理 | 2 份衔接文档 |

阶段可以重叠，不是严格日历切片；初次提出、后续修订、首次入库、此次整理分别记录。阶段归属不等于文档失效：初版 API 仍可能持续维护，历史方案也不因迁入新目录而重新生效。

第二阶段的图统一放在 [diagram/](02-agent-harness/diagram/)。各模块原 report_docs 的 22 份报告与图已集中到 [docs/report/](../report/README.md)，按实际项目模块层级组织。

每篇文档的归类理由、日期证据和未知项见阶段 README。原根目录文件保持文件名，可从下面的主题索引定位；原 diagram/、diagrams/ 和 MDV 外置资源归入 01-mvp，原第二阶段散图归入 02-agent-harness/diagram。

## 分类导航

- [产品与整体架构](#产品与整体架构)
- [视频解析与理解](#视频解析与理解)
- [检索与索引](#检索与索引)
- [Chat 与 Agent](#chat-与-agent)
- [用户、协作与运行形态](#用户协作与运行形态)
- [模型接入、用量与训练](#模型接入用量与训练)
- [接口与字段合同](#接口与字段合同)
- [实验与历史参考](#实验与历史参考)
- [图表与附件](#图表与附件)

## 产品与整体架构

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 产品定位 | [product.md](02-agent-harness/product.md) | 产品方向草案：本地优先的视频解析、证据召回及 Local / Managed / Cloud 形态。 |
| Seekino 整体规划 | [seekino-trd.md](../dev/seekino-trd.md) | 10 月 24–25 日的产品与架构复盘：同时冷启动产品、策略、后端的背景，以及剧本、分镜与作品制作目标；原文保留在 docs/dev，作为第三阶段背景入口。 |
| 分层解析体验 | [produce_future_1.md](02-agent-harness/produce_future_1.md) | 候选思路：即时陪看、轻量处理与完整解析的产品分层。 |
| 产品阶段目标 | [各个阶段目标.md](01-mvp/各个阶段目标.md) | 早期阶段规划；用于追溯 MVP 范围，不维护当前任务进度。 |
| 工程职责拆分 | [refactor_1.md](02-agent-harness/refactor_1.md) | 历史重构设计：Engine、Server、Gateway 的职责与调用边界。 |
| 综合技术方案 | [technical_solution copy.mdv](01-mvp/technical_solution%20copy.mdv) | MDV 原始方案文档；保留原格式、Reference 与 Document。 |
| 工程边界补充 | [technical_solution copy.mdv.document.working.md](01-mvp/technical_solution%20copy.mdv.document.working.md) | 原方案的工作补充，自第 14 章记录工程结构决策；不替代原 MDV。 |
| 开发计划原稿 | [re0_dev_plan.mdv](01-mvp/re0_dev_plan.mdv) | MDV 计划材料；按原文日期与上下文阅读。 |
| 工程问题构想 | [各种工程问题构想.mdv](01-mvp/各种工程问题构想.mdv) | MDV 构想材料；保留讨论来源，不作为当前任务清单。 |
| 产品宣传 PV | [seekino-pv-design.md](02-agent-harness/seekino-pv-design.md) | 宣传短片创意、音乐分析、制作方案与历史能力验证。 |

## 视频解析与理解

阅读顺序：先看 Harness 的任务与恢复合同，再看 Engine 的结果与算法边界；声纹、摘要和分镜按各自专题阅读。Event 索引的最终合同另见 [sub-chunk-trd.md](02-agent-harness/sub-chunk-trd.md)。

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 长任务查询与 Consumer 恢复 | [parse-task-query-recovery-trd.md](03-product-reassessment/parse-task-query-recovery-trd.md) | PR #30：大 JSON 查询 1038、Consumer 异常定位与同任务成果保留；依赖 #18，当前仅设计。 |
| Parse V2 任务编排 | [video-parse-harness-trd.md](02-agent-harness/video-parse-harness-trd.md) | 主 TRD：任务与成果、Prepare、调度、租约、Refine、Prefix 和恢复；同一 ChunkTask 承担 Parse / Index。 |
| 已准备素材的批次租约校验 | [帧文件交付 TRD](03-product-reassessment/parse-media-link-lease-trd.md) | 在硬链接前后核验 chunk 租约，记录锁次数和失租交付结果。 |
| 已提交任务的派发与索引收尾 | [解析就绪调度 TRD](03-product-reassessment/parse-ready-dispatch-trd.md) | 按块和窗口领取，在进程接管时恢复，并用同一集对照 MySQL 与实际索引耗时。 |
| Parse V2 领域算法 | [video-parse-engine-trd.md](02-agent-harness/video-parse-engine-trd.md) | 领域合同：解析结果 Schema、时间与人物规则、解析和投影边界；旧检索章节结合最新 Event 合同阅读。 |
| Parse 模型输出草稿 | [parse-output-drafts-trd.md](03-product-reassessment/parse-output-drafts-trd.md) | 1,024 字节或调用退出保存独立草稿，SSE 只检查本地取消；设计与隔离验证，部署/整集性能另验。 |
| 视频解析性能与输出协议 | [video-parse-performance-trd.md](03-product-reassessment/video-parse-performance-trd.md) | 11-01 追加 Kimi 流式推理耗时诊断、全量帧时间配对试点；主 TRD：两轮协议证据与最终取舍——精简 Schema、继续 JSON，质量优先并沿用既有并行策略；dev 已接入宿主直接 JSON 与 30k；精简字段/SHOT 兼容迁移及实模验收待完成。 |
| 解析暂停与继续 | [parse-pause-resume-trd.md](03-product-reassessment/parse-pause-resume-trd.md) | 保留成果、释放容量、撤销租约，任务页显示语音转写与暂停状态。 |
| 解析任务管理 | [parse-task-control-trd.md](03-product-reassessment/parse-task-control-trd.md) | 任务页默认看进行中；历史版本单独 / 批量删除；运行中删除改为撤销租约后后台清理；替换任务历史版本筛选的交互。 |
| 模型连接失败恢复 | [model-network-failure-trd.md](03-product-reassessment/model-network-failure-trd.md) | 直接 JSON 的暂态错误分类、有限重试与异常链诊断。 |
| Kimi 流式接入 | [kimi-streaming-trd.md](03-product-reassessment/kimi-streaming-trd.md) | 正式生成入口的 Chat SSE、完整结果边界、工具推理连续性与真实素材复测。 |
| 模型 stream / temperature 通用配置 | [model-streaming-trd.md](03-product-reassessment/model-streaming-trd.md) | 默认 stream=true、temperature=0；显式覆盖、Kimi 固定温度、fallback 独立配置、共享协议接收及 Parse 配置快照。 |
| 本地 ASR、字幕证据与失败恢复 | [local-whisperx-asr-trd.md](03-product-reassessment/local-whisperx-asr-trd.md) | WhisperX/整片复用的原实现；10-30 续版跟进视频级持久成果、Metal 正式接线与跨失败恢复，实测和待实施分开。 |
| Parse XML v2 历史方案 | [parse-output-xml.md](03-product-reassessment/parse-output-xml.md) | 2026-10-26 协议原稿；新候选与验证口径见解析性能主 TRD，保留历史设计来源。 |
| 声纹与台词归属 | [voiceprint-trd.md](02-agent-harness/voiceprint-trd.md) | 专项 TRD：声纹准备、比较、原子台词及说话人归属；保留历次实验的适用边界。 |
| 整集摘要 | [video-summarize-trd.md](02-agent-harness/video-summarize-trd.md) | 专项 TRD：优先正式标题、无标题时生成内容短标题，事实简介、封面与真实集数的证据约束、职责及发布流程；系列默认封面与观看进度展示。 |
| 分镜解析 | [shot_parse_trd.md](02-agent-harness/shot_parse_trd.md) | 草稿占位，目前仅有 background 提示，尚无完整设计。 |
| Parse V2 早期拓扑 | [parse-v2-harness.md](02-agent-harness/parse-v2-harness.md) | 历史算法与拓扑设计；任务、Index 归属和恢复以 Harness 主 TRD 为入口。 |
| Parse V2 存储接入 | [refactor_2.md](02-agent-harness/refactor_2.md) | 存储与调用链重构记录，含阶段约定和历史实施结果。 |
| V1 / V2 对照 | [oldvsnew_chat.md](02-agent-harness/oldvsnew_chat.md) | 历史调查：V1 产物、compact、Timeline 与 V2 需求的差异。 |
| 多模态理解方向 | [多模态理解解析研究.md](02-agent-harness/多模态理解解析研究.md) | 研究与设计讨论：解析 scope、身份归属、声音与画面理解及能力边界。 |

## 检索与索引

Event / Sub-Chunk 的实施入口是 [sub-chunk-trd.md](02-agent-harness/sub-chunk-trd.md)。视觉媒体输入由视觉检索 TRD 说明；早期 Event、ES 迁移和评审材料保留设计演进，不覆盖后续已确认合同。

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 本地文本向量与可选视觉索引 | [local-text-embedding-trd.md](03-product-reassessment/local-text-embedding-trd.md) | 课程实验：Qwen3-Embedding-0.6B、冻结输入模式、纯文本索引与原多模态兼容。 |
| Event / Sub-Chunk 检索 | [sub-chunk-trd.md](02-agent-harness/sub-chunk-trd.md) | 主 TRD：独立 Event ES 索引、词法与文本／视觉向量、抽帧、发布及恢复合同。 |
| Event 查询有界内容读取 | [event-query-bounded-content-trd.md](03-product-reassessment/event-query-bounded-content-trd.md) | 前置只读 COMPLETE 任务、冻结 Event 目标与 INDEX 版本元数据；候选正文有界回源，完整 detail 延迟加载、仅投影 compact / camera_hints，发布写入与显式审计保留。 |
| Event 范围任务元数据排序 | [event-scope-task-sort-trd.md](02-agent-harness/event-scope-task-sort-trd.md) | 八课程完整 Event 范围因 `list_video_tasks` 同时选择 JSON 投影并用 `ORDER BY` 触发 MySQL 1038；先排序任务 ID 再读取元数据，保持原过滤、顺序与删除语义，不提高全局排序内存。 |
| 视觉媒体输入与检索 | [visual-retrieval-trd.md](02-agent-harness/visual-retrieval-trd.md) | 专项 TRD：文字与视觉查询分工，图片、GIF、MP4 输入及检索接入。 |
| Event 早期方案 | [event-retrieval-trd.md](02-agent-harness/event-retrieval-trd.md) | 历史方案与后续合同说明；当前实施依据已转到 Sub-Chunk TRD。 |
| 多模态检索需求 | [multimodel-retrieve-trd.md](02-agent-harness/multimodel-retrieve-trd.md) | 目标 Query Set、召回与评测研究记录；检索需求与候选路线的来源。 |
| ES 统一检索迁移 | [refactor_3_es_qdrant.md](02-agent-harness/refactor_3_es_qdrant.md) | ES / Qdrant 迁移设计与评审历史；混合历史提案和后续修订，按文中基线阅读。 |
| Chunk 索引评审 | [es-chunk-index-review.md](02-agent-harness/es-chunk-index-review.md) | Chunk ES 索引样例、查询设计与评审；配套图表见下文。 |
| 检索开发阶段评审 | [es-development-plan-review.md](02-agent-harness/es-development-plan-review.md) | Engine-first 检索的阶段职责、计划与当时实现评审。 |
| 构图标签 Schema | [shot-composition-schema.md](02-agent-harness/shot-composition-schema.md) | 草案：camera、composition、subjects、frame、content 等构图字段。 |
| 构图标注与排序实验 | [shot-tagging-experiment-brief.md](02-agent-harness/shot-tagging-experiment-brief.md) | 实验设计：构图标注、排序与消融评估；不等同于业务效果验收。 |

## Chat 与 Agent

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 共享 Supervisor 与视频获取工具 | [Chat 视频获取与解析控制 TRD](03-product-reassessment/chat-video-ingestion-trd.md) | Desktop 与 Cloud 共用 `agent/chat/supervisor.py`；统一装配和能力管理，先在 Desktop 验收 Bilibili 获取、导入与解析控制。Cloud 暂不开放自动下载／Sandbox。2026-12-03 已接通共享 Supervisor 与受控全流程，真实模型短样本已完成搜索至解析索引、来源卡与原生回看，配置及失败样本边界见验收报告；状态见工作台 CHAT-INGEST-01。 |
| Chat 平台研究与自主选材 | [OpenCLI 接入 TRD](03-product-reassessment/chat-opencli-research-trd.md) | 在共享 Supervisor 的工具管理中装配本地 OpenCLI 命令和 Skill；Desktop 真实 Bilibili 搜索、字幕取证与主题选片，Cloud 禁用；依赖 #194，交付见 #195 与工作台 CHAT-OPENCLI-01。 |
| Chat Harness 参数与动态压缩接线 | [参数修复 TRD](03-product-reassessment/chat-harness-parameters-trd.md) | Desktop HTTP 模型复用 Gateway 动态容量与父子配置；步数继承 SDK，输出遵循所选模型；依赖 #195，保留显式限额与失败证据。 |
| Desktop 主题采集与 MCP | [采集闭环 TRD](03-product-reassessment/desktop-collection-mcp-trd.md) | 同轮检索新素材，本地 MCP 复用 Chat 工具与业务服务；依赖已合并 #194–#196，交付与真实验收见 #197。 |
| Ark Agent 推理参数与多轮状态 | [Ark 参数修复 TRD](03-product-reassessment/ark-agent-reasoning-trd.md) | 共享主备、父子模型传递推理档位，并原样回传工具轮次的供应商状态；#198 补齐 #196 后在 #197 验收发现的缺口。 |
| 独立对话页布局 | [chat-sidebar-layout-trd.md](03-product-reassessment/chat-sidebar-layout-trd.md) | 左侧历史、居中草稿、简洁输入栏；依赖 #66，状态见工作台 CHAT-LAYOUT-01。 |
| 回答中删除提示 | [chat-delete-hint-tooltip-trd.md](03-product-reassessment/chat-delete-hint-tooltip-trd.md) | 去掉历史列表常驻说明，复用垃圾桶的原生悬停提示，保留删除保护。 |
| 公开课程解析期间的访问 | [公开观看、对话与逐集检索](03-product-reassessment/public-course-readiness-trd.md) | 显式公开、原片播放、零索引对话、按集覆盖和撤回校验。 |
| 聊天页顶栏与公开范围 | [chat-header-scope-trd.md](03-product-reassessment/chat-header-scope-trd.md) | 紧凑的 Seekino 字标导航、公开系列空态及 CPU 侧栏实测。 |
| 个人模型服务 | [personal-model-connections-trd.md](03-product-reassessment/personal-model-connections-trd.md) | 本机或 cloud 管理员编辑 YAML 中的协议、地址和模型，聊天按会话选模。 |
| 模型注册与用途 | [model-registry-roles-trd.md](03-product-reassessment/model-registry-roles-trd.md) | 具名连接、按模型登记能力、六个用途的 YAML 绑定与权限。 |
| 设置工作区 | [settings-workspace-trd.md](03-product-reassessment/settings-workspace-trd.md) | 分类设置、保留聊天草稿、共享 Kino 偏好及 Flash 与 Pro 同题对照。 |
| 对话回答模型与输入区 | [chat-composer-models-trd.md](03-product-reassessment/chat-composer-models-trd.md) | 当前对话保存回答模型，输入面板支持附件，桌面历史可调宽。依赖 #67。 |
| 观看页 Kino 入口 | [watch-kino-entry-trd.md](03-product-reassessment/watch-kino-entry-trd.md) | 打开悬浮陪看、停靠与位置记忆，窄屏使用底部抽屉。 |
| 视频内文字查找 | [watch-text-find-trd.md](03-product-reassessment/watch-text-find-trd.md) | 按台词与画面文字逐处跳转，支持繁简混排与字间空白。 |
| 片内画面查找 | [watch-visual-find-trd.md](03-product-reassessment/watch-visual-find-trd.md) | 在当前一集查找出镜人物与场景，可关闭画面结果。 |
| 片内智能搜索 | [watch-smart-find-trd.md](03-product-reassessment/watch-smart-find-trd.md) | 选择用默认聊天模型解释网络用语，并用释义查当前集。 |
| 观看回答交付 | [watch-answer-delivery-trd.md](03-product-reassessment/watch-answer-delivery-trd.md) | 修复：实时证据不提交视频卡、失败表述准确、回答长度与用户可见术语受控（LOOP-06 / C22 / C25）。 |
| 对话延迟创建 | [chat-lazy-conversation-trd.md](03-product-reassessment/chat-lazy-conversation-trd.md) | 修复：打开页面、新对话、删除补位不再创建空对话，首次发送时才创建；实现完成，待合并。 |
| Chat 正文流式与真实 FTT | [chat-streaming-trd.md](03-product-reassessment/chat-streaming-trd.md) | 承接课程 PRD：正文增量交付、调用来源、浏览器采证及非流式/缓冲反例；关联 #18 / #25。 |
| 聊天页前端性能 | [chat-frontend-performance-trd.md](03-product-reassessment/chat-frontend-performance-trd.md) | 连接状态与传输收尾、历史 Markdown 渲染隔离、滚动及 Kino 的同条件对照；对应 #126，当前执行状态见工作台 CHAT-PERF-01。 |
| 实时播放的 JEV 路由 | [chat-realtime-intent-routing-trd.md](03-product-reassessment/chat-realtime-intent-routing-trd.md) | 带 playback 的请求不再跳过 JEV；三条真实路由均 retrieve，但完整回放 1 条失败、2 条完成且时间锚定有缺口，不能据此关闭整体 Chat 延迟与质量。 |
| Chat 单点取帧与较早回应 | [chat-frame-target-and-first-response-trd.md](03-product-reassessment/chat-frame-target-and-first-response-trd.md) | JEV-only、按需工具、单点原帧和当前轮锚点；首确认、有据正文、TT及工具错误分别验收，见PR #178与对应报告。 |
| Chat 子 Agent 模型配置继承 | [chat-model-config-inheritance-trd.md](03-product-reassessment/chat-model-config-inheritance-trd.md) | 子 Agent 跟随当前 Supervisor 的模型来源、主备、effort、输出／超时／字符预算与动态容量；338 项测试和当前 Cloud 预检通过，关联 #171，尚未部署，延迟与质量待修复后回放。 |
| Chat 模型重试提示 | [设计](03-product-reassessment/chat-model-retry-status-trd.md) | 首次响应超时后的重试次数与恢复反馈。 |
| 消息级用户反馈 | [message-feedback-trd.md](03-product-reassessment/message-feedback-trd.md) | 对 terminal assistant 消息记录 👍/👎、原因与说明；消息列表/详情回显，失败回答可报告；独立反馈表与 PUT/DELETE 接口。 |
| Chat 工具与证据交付 | [agent-chat-delivery-contract.md](01-mvp/agent-chat-delivery-contract.md) | 交付合同与演进记录：Query / Evaluator、业务工具、证据核准及答案交付；Event 工具结合 Sub-Chunk TRD 阅读。 |
| 网页搜索供应商 | [deepseek-web-search-trd.md](03-product-reassessment/deepseek-web-search-trd.md) | 主 TRD：可选免 key DDGS / DeepSeek API、查询边界、错误处理与真实入口验证。 |
| 外部 Agent MCP 接入 | [mcp-access-trd.md](03-product-reassessment/mcp-access-trd.md) | 主 TRD：localhost 工具发现、Event 召回、版本化证据与媒体取用；外部 Agent 承担制作。 |
| 剪辑双召回 | [主设计与实现](03-product-reassessment/editing-skill-style-reference-trd.md) | [#50](https://github.com/owariband/Seekino/pull/50) 从剧本召回可剪表演和有原片依据的剪辑手法。模板库待跨片复用验收后决定。 |
| 云端公开系列 MCP | [cloud-public-mcp-trd.md](03-product-reassessment/cloud-public-mcp-trd.md) | 公网原生工具发现、公开素材检索与可直接下载的片段。 |
| 动画表情素材召回 | [E4 专项](03-product-reassessment/anime-material-recall-trd.md) | 动画表情提示词、整集对照与 MCP 全量素材浏览。 |
| 剧本双召回与原片取用 | [同一个 MCP 的整体验收](03-product-reassessment/mcp-edit-references-trd.md) | 从剧本找表演、查手法、取用两类原片，随 #50 向 dev 交付。 |
| 剪辑参考解析 | [代表片段与全片风格卡](03-product-reassessment/edit-reference-profile-trd.md) | 参考档案使用原片帧与独立手法索引。 |
| 剪辑参考模型观察 | [去除过度校验](03-product-reassessment/reference-model-judgment-trd.md) | [#139](https://github.com/owariband/Seekino/pull/139)：动作边界、风格锚点与 Refine 更新以原片来源为界，回放真实失败响应。 |
| 解析结果用途 | [正片与剪辑参考档案](03-product-reassessment/parse-result-profile-trd.md) | 冻结任务用途，限定正片检索与导出范围。 |
| 上传视频自动判型 | [解析前置路由](03-product-reassessment/parse-pre-hook-router-trd.md) | 普通上传在抽帧前判断剧情、课程或剪辑成片，并保存生效策略。 |
| 剪辑素材的运镜参考 | [描述、检索与回放](03-product-reassessment/clip-camera-reference-trd.md) | 解析来源镜头的取景和节奏，通过同一条发布事件取回可运行的二维镜头与参数。 |
| 剪辑 Agent 取用连续原片 | [按证据下载片段](03-product-reassessment/mcp-source-clips-trd.md) | 编辑自选原片起止毫秒；Cloud 单次最多一分钟。 |
| Agent Runtime | [agent-runtime-design.md](01-mvp/agent-runtime-design.md) | Runtime 结构与执行边界的设计记录，含旧 Session / 多 Agent 历史方案。 |
| ContextCanvas | [context-canvas-design.md](02-agent-harness/context-canvas-design.md) | 专项设计：Parse / Chat 共用上下文工作区、工具协议、读取与修改边界。 |
| 当前播放位置理解 | [realtime-parse-trd.md](02-agent-harness/realtime-parse-trd.md) | 专项 TRD：实时理解、临时解析与 Supervisor 接线；附执行流程图。 |
| Agent Loop 参考 | [agent-loop-references.md](01-mvp/agent-loop-references.md) | 源码与设计参考：循环出口、Output Node 及前端消费。 |
| Chat 模型窗口与压缩延迟 | [动态压缩触发与本地对照](03-product-reassessment/chat-model-context-compaction-trd.md) | 2026-11-13：冻结真实慢请求的模型边界，比较旧阈值与当前模型 context size 的 85%；关联 PR #144。 |
| 陪看与按需解析 | [agent_harness_refactor.md](02-agent-harness/agent_harness_refactor.md) | 候选产品与 Harness 讨论：当前内容解释、历史召回和按需解析。 |
| 上下文隔离修复 | [agent_harness_context修复.md](02-agent-harness/agent_harness_context修复.md) | 历史讨论与修复记录：上下文隔离、证据读取、草稿和工具输出约束。 |
| Harness 调教 | [agent-harness调教log.md](02-agent-harness/agent-harness调教log.md) | 历史故障与调教日志；后续实施记录统一写入 devlog。 |

## 用户、协作与运行形态

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 用户与租户 | [user-tenant-trd.md](02-agent-harness/user-tenant-trd.md) | 主 TRD：游客、用户、租户身份、资源归属与隔离边界。 |
| 首页明暗主题切换 | [theme-transition-trd.md](03-product-reassessment/theme-transition-trd.md) | 全站换色、首页封面亮度及减弱动态效果。 |
| Series 共享 | [series-sharing-trd.md](02-agent-harness/series-sharing-trd.md) | 专项 TRD：Series 共享、团队范围与访问合同。 |
| Docker 发布资源与 main 构建 | [docker-web-assets-trd.md](03-product-reassessment/docker-web-assets-trd.md) | PNG/SVG 软链接的构建输入、镜像验证和 CPU 源码提交对齐；关联云部署 PR #57。 |
| 游客观看问答的执行预算 | [guest-chat-turn-budget-trd.md](03-product-reassessment/guest-chat-turn-budget-trd.md) | 每 IP 的请求额度与单条回答的模型、工具调用分别核验。 |
| 云端无 SMTP 的游客启动 | [cloud-guest-without-smtp-trd.md](03-product-reassessment/cloud-guest-without-smtp-trd.md) | 邮件能力可选，游客身份仍保留签名、Redis、CSRF 与权限校验。 |
| Cloud 使用文档与推广入口 | [cloud-user-docs-trd.md](03-product-reassessment/cloud-user-docs-trd.md) | `/docs` 归站内用户文档，Swagger 迁到 `/api/docs`。 |
| 移动端文档与紧凑选集 | [mobile-docs-episodes-trd.md](03-product-reassessment/mobile-docs-episodes-trd.md) | 手机首屏文档图标、左图右文选集、导航CSS进出过渡与同条件验证；关联 #129。 |
| Apple 式视觉刷新 | [apple-style-refresh-trd.md](03-product-reassessment/apple-style-refresh-trd.md) | 字体改为 SF / 自托管 Inter，标签去等宽；中性色板的后续恢复见下一项。 |
| 青瓷配色、深色候选与 Hero 衔接 | [restore-celadon-palette-trd.md](03-product-reassessment/restore-celadon-palette-trd.md) | 保留恢复后的浅色，夜间使用已选候选；两页 Hero 与画布共用夜间颜色来源。 |
| SMTP 决定登录入口 | [smtp-login-availability-trd.md](03-product-reassessment/smtp-login-availability-trd.md) | 身份接口传递邮件能力；未配置时提前说明登录注册尚未开放，保留游客体验。 |
| Local / Cloud | [local-cloud-trd.md](02-agent-harness/local-cloud-trd.md) | 运行形态设计：身份、配置归属、本地接入和云端部署边界。 |
| macOS 原生桌面后端 | [macos-desktop-backend-trd.md](03-product-reassessment/macos-desktop-backend-trd.md) | 进程内 Python 与 FFmpeg、SQLite 任务和检索，以及原生界面打包的后端验收合同。 |
| macOS 原生桌面应用 | [macos-desktop-app-trd.md](03-product-reassessment/macos-desktop-app-trd.md) | 原生窗口、连续播放、安装与用户验收，对应 PR #184。 |
| 原生播放器观看问答 | [桌面观看问答](03-product-reassessment/desktop-watch-kino-trd.md) | Kino 在当前播放时间取帧，可配置独立的视觉模型。 |
| 桌面交互延迟 | [首页封面、拖动预览与启动](03-product-reassessment/desktop-interaction-latency-trd.md) | 桌面交互延迟基线、媒体校验与回归。 |
| 桌面 Kino 动作 | [拖动、停靠和问答气泡](03-product-reassessment/desktop-kino-motion-trd.md) | 观看入口与聊天动作、真实指针和像素对照。 |
| 桌面观看设置与模型连接 | [浮窗和统一连接编辑器](03-product-reassessment/desktop-provider-panel-settings-trd.md) | 浮窗与右栏的布局、自动淡化、按用途选择不同连接。 |
| 桌面首次导入 | [空资料库布局](03-product-reassessment/desktop-empty-library-layout.md) | 导入操作与 Kino 在宽窄窗口下的排列及验收。 |
| 桌面向量嵌入 | [API 与本机模型](03-product-reassessment/desktop-local-embedding-trd.md) | 自备 API、Qwen3 权重下载与进程内编码，以及已有资料库切换模型的限制。 |
| 桌面陪看与关闭窗口 | [浮窗占用与 macOS 关闭命令](03-product-reassessment/desktop-companion-window-close-trd.md) | 同帧测量空状态，验证 ⌘W 命中的窗口。 |
| 桌面与 Web 工作流 | [原生桌面交互接入](03-product-reassessment/desktop-web-workflows-trd.md) | 续看、片内查找、检索证据、问答和本地素材管理。 |
| 项目管理工作台 | [management-workbench-trd.md](03-product-reassessment/management-workbench-trd.md) | 单文件离线管理工作台：里程碑概览、课程闭环地图、验收门槛与四列看板，统一模块、需求、任务，关联 PR/TRD 和历史证据；2026-11-02 看板版本保留在同一 TRD。 |

## 模型接入、用量与训练

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| Gateway 模型记录 | [gateway-model-observability-trd.md](02-agent-harness/gateway-model-observability-trd.md) | 主 TRD：统一模型调用记录、观测平台、追踪与采集边界。 |
| Server Token 用量 | [model-token-usage.md](02-agent-harness/model-token-usage.md) | Server 账本合同：采集、持久化、SQL 聚合与公开用量接口。 |
| 本地 Agent 接入 | [codex-bridge-trd.md](02-agent-harness/codex-bridge-trd.md) | Bridge 设计与演进记录：Codex / Claude Code、ACP、Supervisor 和会话绑定。 |
| 云端 Pi Host | [pi-host-trd.md](02-agent-harness/pi-host-trd.md) | Host 专项方案：多用户进程、独立对话与协议；按记录日期阅读，运行接线以源码和 devlog 为准。 |
| 模型选型 | [模型调查.md](01-mvp/模型调查.md) | 模型能力、输入方式及历史对照调查；不是实时模型排行榜。 |
| Qwen 微调 | [Qwen调教.md](01-mvp/Qwen调教.md) | 可行性与实验方案：蒸馏、LoRA 及后续训练路线；不表示已完成训练。 |
| 角色 NPC | [character-npc-trd.md](02-agent-harness/character-npc-trd.md) | 原训练目录中的空白 TRD 占位；尚无需求或技术设计。 |

## 接口与字段合同

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 前端 API | [frontend-api.md](01-mvp/frontend-api.md) | 上传、解析、检索、任务等前后端接口合同。 |
| Agent API | [agent-api.md](01-mvp/agent-api.md) | Workspace / Conversation / Message、聊天事件与历史数据库升级约定。 |
| Series 背景信息 | [series-background-api.md](01-mvp/series-background-api.md) | 背景正文、参考图片、上传与 Worker 输入的接口流程。 |
| 公共字段命名 | [base-model-field-names.md](02-agent-harness/base-model-field-names.md) | BaseModel 审计字段、用户租户字段及命名迁移合同。 |

## 实验与历史参考

| Feature / 主题 | 文档 | 内容与定位 |
|---|---|---|
| 检索优化思路 | [RAG_perf_1.md](02-agent-harness/RAG_perf_1.md) | 分层召回、细粒度定位、重排与时间证据展开的候选分析。 |
| RAG 调教记录 | [RAGretrieve调教.md](02-agent-harness/RAGretrieve调教.md) | 三路召回、RRF、权重和动态策略的历史机制说明与调教记录。 |
| 视频理解模型实验 | [模型调教log.md](01-mvp/模型调教log.md) | 模型故障、抽帧降级、输入方式及候选路线的历史实验记录。 |
| 潜在问题与验收缺口 | [potential_problems.md](02-agent-harness/potential_problems.md) | VP2 历史观察与验收材料；当前待办状态由看板维护。 |

## 图表与附件

图表补充对应 TRD。历史图中的模块路径、阶段标记与固定数字保留原记录时点；设计约定按对应文档的最新修订阅读。

| 主题 | 文件 | 用途 |
|---|---|---|
| Parse 总流程 | [parse_big_graph.png](02-agent-harness/diagram/parse_big_graph.png)、[ChunkUnderstandingWorkflow.png](02-agent-harness/diagram/ChunkUnderstandingWorkflow.png) | 原始解析拓扑与单 Chunk 工作流。 |
| 实时理解 | [realtime_understanding_graph.svg](02-agent-harness/diagram/realtime_understanding_graph.svg) | 当前播放位置理解的设计流程图。 |
| Chunk 索引评审 | [es-chunk-index-review.excalidraw](02-agent-harness/diagram/es-chunk-index-review.excalidraw) | 与 Chunk 评审正文配套的可编辑场景。 |
| 检索阶段计划 | [源场景](02-agent-harness/diagram/es-development-plan-review.excalidraw)、[总图](02-agent-harness/diagram/es-development-plan-review.svg)、[P0–P3](02-agent-harness/diagram/es-development-plan-review-p0-p3.svg)、[P4–P7](02-agent-harness/diagram/es-development-plan-review-p4-p7.svg) | 检索开发阶段评审图。 |
| Cloud 架构 | [源场景](02-agent-harness/diagram/seekino-cloud-architecture.excalidraw)、[SVG](02-agent-harness/diagram/seekino-cloud-architecture.svg)、[PNG](02-agent-harness/diagram/seekino-cloud-architecture.png) | Local / Cloud 架构图。 |
| Cloud 部署 | [源场景](02-agent-harness/diagram/seekino-cloud-deployment.excalidraw)、[SVG](02-agent-harness/diagram/seekino-cloud-deployment.svg)、[PNG](02-agent-harness/diagram/seekino-cloud-deployment.png) | 云端部署图。 |
| 系统组件 | [交互图](01-mvp/diagram/seekino-system-components.html)、[规格](01-mvp/diagram/seekino-system-components.architecture.json) | 系统组件及依赖。 |
| 系统架构 | [交互图](01-mvp/diagrams/seekino-system-architecture.html)、[规格](01-mvp/diagrams/seekino-system-architecture.json) | 系统架构视图。 |
| M1 架构 | [交互图](01-mvp/diagrams/seekino-animation-m1.architecture.html)、[规格](01-mvp/diagrams/seekino-animation-m1.architecture.json) | 动画解析与检索 M1 架构。 |
| 索引流程 | [交互图](01-mvp/diagrams/seekino-indexing.sequence.html)、[规格](01-mvp/diagrams/seekino-indexing.sequence.json) | 索引时序。 |
| 中断恢复 | [交互图](01-mvp/diagrams/seekino-recovery.wide.sequence.html)、[规格](01-mvp/diagrams/seekino-recovery.wide.sequence.json) | 恢复时序。 |
| 检索流程 | [交互图](01-mvp/diagrams/seekino-search.compact.sequence.html)、[规格](01-mvp/diagrams/seekino-search.compact.sequence.json) | 检索时序。 |
| MDV 图片 | [.mdv-assets/](01-mvp/.mdv-assets/) | MDV 关联资源，随原文档保留。 |

## 维护约定

1. 新增技术设计放入对应发展阶段，在该阶段 README 记录提出日期、视角和背景，并在本页对应主题登记。正文持续修订时保留原归属，补充后续演进；文件名表达功能，避免新增泛称 `trd.md`。
2. 同一职责维护一份主设计；补充合同和历史方案明确链接主设计。设计被替代时保留来源，在文档开头及本索引说明后续入口。
3. 模块 README 维护模块使用方式，并链接这里的设计；不在模块内另建设计副本。本文档目录中的草案、日志和 MDV 原稿保留其原有性质。
4. 实施状态统一维护在看板，问题分析保留在 problems，实施过程与验证统一维护在 devlog。本索引不复制 TODO / PROGRESSING / DONE 或部署状态。
5. 新调研继续放 [research/](../research/)，UI 设计继续放 [ui-design/](../ui-design/)，原始实验与验收证据保留各自目录。迁移或改名时同步更新正文、图片、阶段图及模块入口中的链接。

<details>
<summary>2026-10-24 迁移前路径对照</summary>

原路径已移除。历史快照、图中文字和历史记录中的原路径可通过下表定位；快照清单与校验值保留原记录。

| 原路径 | 当前文档 |
|---|---|
| `agent/chat/design/实时parse_trd.md` | [realtime-parse-trd.md](02-agent-harness/realtime-parse-trd.md) |
| `agent/design/utils_context_canvas.md` | [context-canvas-design.md](02-agent-harness/context-canvas-design.md) |
| `agent/video_parse_v2/design/trd.md` | [video-parse-harness-trd.md](02-agent-harness/video-parse-harness-trd.md) |
| `agent/video_parse_v2/design/voiceprint-trd.md` | [voiceprint-trd.md](02-agent-harness/voiceprint-trd.md) |
| `engine/design/multimodel-retrieve-trd.md` | [multimodel-retrieve-trd.md](02-agent-harness/multimodel-retrieve-trd.md) |
| `engine/design/shot-composition-schema.md` | [shot-composition-schema.md](02-agent-harness/shot-composition-schema.md) |
| `engine/design/shot-tagging-experiment-brief.md` | [shot-tagging-experiment-brief.md](02-agent-harness/shot-tagging-experiment-brief.md) |
| `engine/design/多模态理解解析研究.md` | [多模态理解解析研究.md](02-agent-harness/多模态理解解析研究.md) |
| `engine/parsev2/design/trd.md` | [video-parse-engine-trd.md](02-agent-harness/video-parse-engine-trd.md) |
| `engine/parsev2/design/es-chunk-index-review.md` | [es-chunk-index-review.md](02-agent-harness/es-chunk-index-review.md) |
| `engine/parsev2/design/es-development-plan-review.md` | [es-development-plan-review.md](02-agent-harness/es-development-plan-review.md) |
| `engine/parsev2/design/oldvsnew_chat.md` | [oldvsnew_chat.md](02-agent-harness/oldvsnew_chat.md) |
| `server/design/local-cloud-trd.md` | [local-cloud-trd.md](02-agent-harness/local-cloud-trd.md) |
| `server/design/model-token-usage.md` | [model-token-usage.md](02-agent-harness/model-token-usage.md) |
| `server/design/series-sharing-trd.md` | [series-sharing-trd.md](02-agent-harness/series-sharing-trd.md) |
| `server/design/sub-chunk-trd.md` | [sub-chunk-trd.md](02-agent-harness/sub-chunk-trd.md) |
| `server/design/user-tenant-trd.md` | [user-tenant-trd.md](02-agent-harness/user-tenant-trd.md) |
| `gateway/design/trd.md` | [gateway-model-observability-trd.md](02-agent-harness/gateway-model-observability-trd.md) |
| `gateway/bridge/design/codex-bridge-trd.md` | [codex-bridge-trd.md](02-agent-harness/codex-bridge-trd.md) |
| `gateway/pi/design/pi-host-trd.md` | [pi-host-trd.md](02-agent-harness/pi-host-trd.md) |
| `docs/video-summarize-trd.md` | [video-summarize-trd.md](02-agent-harness/video-summarize-trd.md) |
| `docs/dev/seekino_trd.md` | [docs/dev/seekino-trd.md](../dev/seekino-trd.md)（当前实际位置，本次未移动） |
| `training/character_NPC/anon_trd.md` | [character-npc-trd.md](02-agent-harness/character-npc-trd.md) |

`agent/chat/design/realtime_understanding_graph.svg` 与 `engine/parsev2/design/` 的 5 个 Excalidraw / SVG 文件也已迁入本目录，文件名保持不变，见上方图表索引。

</details>

- [任务历史版本筛选](03-product-reassessment/task-history-filter-trd.md)：任务页区分最新与已被替代的解析版本。
