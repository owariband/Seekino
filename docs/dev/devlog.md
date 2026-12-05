# Seekino Devlog

> 2026-10-24 旧实验退役说明：下文保留当时的观察；声纹、检测、图片出处实验的原始材料已删除，链接转到[结论摘要](design-experiment-cleanup.md#第四轮旧实验整体退役构图研究仅留本地归档)。构图／shot-tags 数据仅保存在被 Git 忽略的本地归档中，详见[恢复说明](design-experiment-cleanup.md#本地归档与恢复)。

## 维护原则

技术修改统一记录在 `docs/dev/devlog.md`，按日期和主题追加，不按模块另建文件。记录的重点不是“我们改了什么”，而是“什么技术问题影响了业务，为什么这样改，改完是否真的更好”。全文使用自然、直接的中文，不堆行话，不写翻译腔；必须使用的术语要写清含义和统计口径。

**用自然的中文记录我们如何解决业务问题。** 从业务现象写起，讲清“我们怀疑什么、如何排查、证据说明什么、因此如何改、结果怎样、为什么采用或放弃”。不要用“用户指出”“用户要求”代替问题描述；需要保留反馈来源时，将来源放在证据中，正文直接说明问题和依据。保留必要的代码、接口与模型名称，其余尽量用日常中文表达，例如把“墙钟”写成“从开始到完成的实际用时”，把 scope、fan out 写成“影响范围”“随着视频变长、处理窗口增多而放大的影响”。
**标题写问题的技术原因及其业务影响。** 按“日期：技术原因带来的业务问题”命名，让人一眼看出为什么值得解决，不写成做了什么、接入了什么或跑了什么实验。例如“2026-11-01：refine tool不合理设计引入的parse时长异常久”。根因尚未确认时明确写“疑似”或描述已确认的现象，不把猜测写成结论。

每条记录固定为以下四个部分，选择理由、成本、收益、实验依据和未验证项均归入其中，不另扩展同级栏目：

1. **问题与现状**：先写业务遇到了什么问题、影响哪些场景和用户体验，再说明现有设计、修改前的表现、我们对原因的怀疑及排查证据。例如，解析耗时异常长，我们怀疑 Refine 工具拆分过细；检查 Kimi 的推理记录和调用耗时，发现模型反复规划工具调用、核对参数，因而将改造重点放在减少这些交互上。按证据说明猜测是否成立，不写成对话经过。
2. **方案候选**：围绕已发现的原因，说明实际考虑过哪些改法、各自能改善什么、需要付出什么代价，以及为什么选择或放弃。写清模型和程序分别负责什么；已经选定的方向、实验中试过的方式和正式接入的能力分别交代，不为凑方案虚构候选。
3. **方案验证**：用具体业务场景说明我们如何比较、哪些条件保持一致、怎样判断成功，并链接证据。既检查格式和程序校验，也检查内容是否正确、业务目标是否达成；明确已验证与未验证的范围，后续待验证内容也归入本节。
4. **指标对比**：先用一段话说明问题的影响范围、为什么选择这些指标，再列数据。例如，Refine 过慢会拖长 parse，用于约 120 分钟的长视频时，更多处理窗口会放大这部分负担，因此应综合比较处理时间、token 消耗和业务效果，包括 JSON 正确性、补漏去重及内容判断是否正确。每个指标说明统计对象、起止范围和单位，耗时与请求次数分开列，不用“墙钟 / 请求数”一类缩写拼接。按场景补充费用、完成率、覆盖度，以及架构复杂度、维护成本和认知成本；不能量化的成本作具体说明，区分实测、预估与未验证，不能把局部用时下降写成整片解析已同比提速。

指标之后必须写出我们的判断：原问题改善了多少，业务质量有无变化，有哪些收益、代价或新增问题，因此采用、继续验证还是放弃。结论要落在具体业务上；例如，若检查的业务结果没有退化，用时又减少约一半，且未发现明显新增代价，就说明这些收益为何足以支持采用。实际存在的差异和未测范围仍需写清，不能把“本次未发现退化”扩大为“所有场景完全没有弊端”，也不能只留一张表让读者自行猜测结论。

**历史归档口径（2026-10-23）：**以下内容按业务问题合并问题清单、TRD 与实验报告，同一实验的多份记录不重复计算成果。每项结论只在注明的日期、源码和环境下成立；原材料没有后续证据的事项保留为待核验，不表示本轮已确认问题仍然存在。测试通过、真实模型运行完成、业务质量达标和正式部署是四种不同状态，分别记录。原设计、问题清单和实验产物保留为证据来源；本轮只整理此文件，没有重新运行模型、服务、测试或迁移。部分设计文件和本地产物尚未纳入版本控制，已经失效的临时路径不作为可直接复跑的入口；关键数字和失败边界保留在正文。

**覆盖边界：**原 `problems.md` 的 F01–F06、B01–B14、C01–C19 共 39 项均已映射；旧 `problem_backup.md` 的 38 项与上述编号重叠，不再重复建条，另保留两组未编号的验收与能力边界。VP2-001–007 七项单独保留。实验核对以代表报告、关键结论和原始 summary 为准，不是重新审计所有逐帧、逐 Chunk 或原始 trace 文件。纯研究、未训练、空 TRD、未完成和失败的实验均明确标记。

<details>
<summary>记录索引：按资料日期与业务主题定位</summary>

| 记录 | 原问题编号 |
|---|---|
| [2026-12-04：Desktop 绕过模型容量解析，让动态压缩和输出预算失去继承](#devlog-chat-harness-20261204) | CHAT-HARNESS-PARAMS-01 |
| [2026-12-03：桌面对话缺少执行入口和流式协议适配，视频获取无法进入同一会话闭环](#devlog-chat-ingestion-20261203) | CHAT-INGEST-01 · PR #194 |
| [2026-12-02：桌面入口缺少共享 Supervisor 接线，视频工具方案重复了 Agent 编排](#devlog-chat-shared-supervisor-20261202) | CHAT-INGEST-01 · PR #194 |
| [2026-11-25　桌面向量模型依赖外部服务，本机检索还要另外配置端点](#devlog-desktop-local-embedding-20261125) | DESKTOP-EMBED-01 · PR #191 |
| [2026-11-24：按系列覆盖进度和临时对话让用户找不回原片位置](#devlog-native-workflows-20261124) | DESKTOP-APP-01 · PR #186 |
| [2026-11-23：验证宿主缺少连续音画和安装入口，桌面用户还不能回看片段](#devlog-macos-desktop-app-20261123) | DESKTOP-APP-01 · PR #184 |
| [2026-11-23 · 服务端装配和媒体命令让桌面版需要额外进程](#devlog-macos-desktop-backend-20261123) | DESKTOP-BACKEND-01 · PR #183 |
| [2026-11-15：历史时间锚点与工具合同冲突，使观看问答迟答并取错帧](#devlog-chat-frame-first-response-20261115) | CHAT-FRAME-FIRST-01；PR #178 |
| [2026-11-15：JEV 路由每轮关闭连接，DNS/TCP/TLS 冷启动可多等 1–2 秒](#devlog-jev-cold-connection-20261115) | 观看问答 QUEUED／首字前 JEV 延迟；已改为 30 秒 keep-alive，未部署 |
| [2026-11-15：历史证据重取和取帧时间偏移，让动态窗口下的 Chat 仍迟答、答偏](#devlog-chat-local-history-replay-20261115) | CHAT-MODEL-INHERIT-01；CHAT-COMPACT-01；CHAT-QUERY-BUDGET-01；PR #177 |
| [2026-11-15：Chat 子 Agent 另取全局模型，选定 Supervisor 后仍按旧窗口提前压缩](#devlog-chat-model-config-inheritance-20261115) | CHAT-MODEL-INHERIT-01；CHAT-COMPACT-01；PR #171 |
| [2026-11-14：实时播放请求绕过 JEV，接入后完整回放仍因工具预算与时间锚定失败](#devlog-chat-history-replay-20261114) | CHAT-JEV-REALTIME-01；CHAT-QUERY-BUDGET-01；PR #162、PR #163 |
| [2026-11-14：生产镜像未含 Event 查询内存修复，完整课程范围又因任务排序内存溢出](#devlog-event-query-cloud-memory-hotfix-20261114) | RAG-QUERY-MEM-01；PR #154、PR #159 |
| [2026-11-13：Event 查询在 ES 召回前加载全部 Chunk 正文，检索内存随素材库增长](#devlog-event-query-bounded-content-20261113) | RAG-QUERY-MEM-01；PR #154 |
| [2026-11-13：可选改写器混入基线，JEV 的净耗时被算错](#devlog-chat-intent-jev-only-20261113) | CHAT-INTENT-01；C19；PR #151 |
| [2026-11-13：删除原因重复渲染，回答中的历史列表额外占高](#devlog-chat-delete-hint-20261113) | CHAT-DELETE-HINT-01 |
| [2026-11-13：前置配置覆盖 JEV，省去路由未必缩短 Chat 等待](#devlog-chat-intent-routing-20261113) | CHAT-INTENT-01；C19；PR #145 |
| [2026-11-13：固定小窗口让 Chat 提前同步摘要，命中后多等数十秒](#devlog-chat-model-context-compaction-20261113) | CHAT-COMPACT-01；PR #144 |
| [2026-11-12：检测切点被当成动作边界，真实素材在理解阶段被拒](#devlog-reference-model-judgment-20261112) | EDIT-REFERENCE-02；PR #139 |
| [2026-11-12：dialog瞬时关闭并卸载内容，手机导航缺少开合过渡](#devlog-mobile-drawer-motion-20261112) | MOBILE-UI-01；PR #129第二轮 |
| [2026-11-12：手机隐藏文档并放大全宽选集，初次引导与连续浏览困难](#devlog-mobile-docs-episodes-20261112) | MOBILE-UI-01；PR #129 |


| [2026-11-12：Hero 独立绿黑蒙版使夜间过渡脱离页面画布](#devlog-shared-hero-20261112) | WEB-PALETTE-01；PR #132 |
| [2026-11-12：夜间灰绿黑位偏浅，选定色块需要接入实际页面](#devlog-deeper-night-20261112) | WEB-PALETTE-01；PR #131 |
| [2026-11-12 · 网络用语按字面相似度查找时，红吉他排在人物情绪前](#devlog-watch-smart-find-20261112) | WATCH-FIND-03 |
| [2026-11-12 · 片内查找只匹配字幕，错过没有台词的出镜](#devlog-watch-visual-find-20261112) | WATCH-FIND-02 |
| [2026-11-12：字体改版连带替换整套色板，原有青瓷背景消失](#devlog-celadon-palette-20261112) | WEB-PALETTE-01 |
| [2026-11-12：状态更新重跑历史 Markdown，放大聊天输入与流式卡顿](#devlog-chat-frontend-performance-20261112) | CHAT-PERF-01；PR #126，同版本组件与生产构建对照 |
| [2026-11-11：完成状态移除了 Kino，回答结束时看不到庆祝和睡觉](#devlog-kino-perch-20261111) | CHAT-KINO-01 |
| [2026-11-11：浏览器的原生进度轨道在视频上留下浅色描边](#devlog-watch-seekbar-20261111) | WATCH-SEEK-01 |
| [2026-11-11 · 片头后的取帧错过标题卡，MyGO 第 2 集显示了剧情概括](#devlog-mygo-ep02-title-20261111) | F08 |
| [2026-11-11：Cloud 跳过协议挂载，剪辑机读不到公开素材](#devlog-cloud-public-mcp-20261111) | MCP-CLOUD-01 |
| [2026-11-11：游客在读完证据后耗尽四次模型调用](#devlog-guest-chat-budget-20261111) | CHAT-GUEST-01 |
| [2026-11-10：浮窗只在预览工作树，线上观看页无法打开 Kino](#devlog-watch-kino-panel-20261110) | WATCH-KINO-01 |
| [2026-11-10 · 风格卡只给段号，编辑无法按信号回看原片](#devlog-edit-reference-evidence-20261110) | EDIT-REFERENCE-01 |
| [2026-11-10：背景漂移的方向被读反，同一镜头又按入画内容拆开](#devlog-clip-camera-20261110) | EDIT-CAMERA-01 |
| [2026-11-09：页面瞬间换色而封面亮度固定，首页切换明暗生硬](#devlog-watch-theme-20261109) | WATCH-THEME-01 |
| [2026-11-09：整集地址与选帧委托漏掉连续表演](#devlog-source-clips-20261109) | EDIT-CLIP-01；EP04 真实取片与 Cloud 限时 |
| [2026-11-07：已就绪的解析任务重新抢父锁，索引空槽等到下一轮](#devlog-parse-ready-dispatch-20261107) | PARSE-QUEUE-01；micrograd 全集索引、同片段对照与失败试验 |
| [2026-11-07：逐帧续租放大 chunk 媒体交付的行锁开销](#devlog-frame-link-lease-20261107) | PARSE-QUEUE-01，198 帧交付与暂停回归 |
| [2026-11-07：逐个 SSE 续租和失效流占着 refine 槽位，拉长动画解析](#devlog-mygo-stream-lock-20261107) | PARSE-QUEUE-01，MyGO 第 3 集同输入 SQL 对照与整集实跑 |
| [2026-11-03：看板缺少里程碑与验收门槛，无法判断课程闭环能否按期交付](#devlog-management-workbench-20261103) | PM-02、MOD-LOOP；revision 4 同步与管理工作台 |
| [2026-11-03：JSON 排序使任务不可读并停止 Consumer，原成果需要原地恢复](#devlog-parse-task-query-recovery-20261103) | B13、B10；PR #30 的根因、恢复与验证 |
| [2026-11-03：大任务 JSON 查询失败，后端修复与解析成果交付分开跟进](#devlog-pr18-scope-handoff-20261103) | B13、B20、B07；范围收口与持久进度交接 |
| [2026-11-03：合法 JSON 未保留完整对白及对应时间，影响原话检索与回看](#devlog-asr-content-fidelity-20261103) | B07、B20；费用与逐块质量审计 |
| [2026-11-03：整片 ASR 输入与 Understanding 的旧时间门禁冲突，中止课程解析](#devlog-whole-video-dialogue-gate-20261103) | B07、B20；完整cue时间权限贯通 |
| [2026-11-02：浏览器草稿与下载副本造成项目状态来源不唯一](#devlog-kanban-repository-source-20261102) | PM-01、仓库统一维护 |
| [2026-11-02：问题状态与交付资料分散，难以判断项目推进情况](#devlog-project-kanban-20261102) | PM-01、模块 / 需求 / 任务与 PR 关系 |
| [2026-11-02：全量视觉输入快速消耗额度，模型对照未能完成整课](#devlog-k31-low-quota-20261102) | B07、B20；K3.1 Pro low、固定输入与额度终态 |
| [2026-11-02：结构门禁接受空内容，课程理解结果缺失](#devlog-empty-understanding-20261102) | B07、B20；直连 v9、原始响应与业务门禁 |
| [2026-11-02：大图传输波动阻塞解析，单次探测不足以决定代理](#devlog-kimi-proxy-20261102) | B07、B20；实际分流、原任务恢复与内容缺口 |
| [2026-11-02：视觉适配器拒绝 effort，解析无法采用 Kimi 3 low](#devlog-k3-low-20261102) | B07；显式请求参数与整课复验 |
| [2026-11-02：无首事件阻塞读拖延解析，反复重开放大视觉输入开销](#devlog-first-sse-token-audit-20261102) | B07；100 秒期限、实际 effort 与重复输入审计 |
| [2026-11-02：额度耗尽中止Refine，Understanding边界合同仍冲突](#devlog-v7-quota-prompt-gap-20261102) | B07；真实耗时、错误分类与未完成接入 |
| [2026-11-02：单帧JPEG头缺失导致全课输入被拒绝](#devlog-image-header-failure-20261102) | B07、B20；根因待定位，新版本保留音频复用 |
| [2026-11-02：Understanding格式反馈缺口导致全课停止](#devlog-understanding-schema-repair-20261102) | B07；原JSON与字段定位，真实文本修正 |
| [2026-11-02：旧任务混合错误，启动独立整课对照](#devlog-gpt-clean-parse-20261102) | B07、B20；新版本全课，复用音频，独立采集 |
| [2026-11-02：同一解析验收被拆成多个 PR，交付范围不清](#devlog-pr18-scope-correction-20261102) | B07、B20；统一回 #18，保留未验收状态 |
| [2026-11-02：Refine 旧快照生成和取消阻塞造成重复等待](#devlog-refine-conflict-recovery-20261102) | B07；候选续接、提交后通知与真实传输检查 |
| [2026-11-01：实现滞留工作区导致 PR 无法反映实际交付](#devlog-pr18-delivery-20261101) | B07、B20；提交与整合复核 |
| [2026-11-01：Refine旧快照冲突消耗重试预算](#devlog-refine-interruption-baseline-20261101) | B07；冻结旧基线，通知/中断候选待评审 |
| [2026-11-01：Refine反馈缺失原输出，放大格式修正成本](#devlog-refine-feedback-repair-20261101) | B07；完整反馈、稳定排序与工具治理 |
| [2026-11-01：恢复10路GPT整课解析](#devlog-gpt-full-course-resume-20261101) | B07、B20；音频复用，采集阶段中位数 |
| [2026-11-01：Refine直接JSON接通正式事务](#devlog-refine-direct-integration-20261101) | B07、B20；425秒完成真实区间，零新ASR |
| [2026-11-01：refine tool不合理设计引入的parse时长异常久](#devlog-prompt-refine-ab-20261101) | B07、B20；Refine 单样本改善，Understanding 未提速 |
| [2026-11-01：课程背景与全片说话人 context 修正](#devlog-speaker-context-20261101) | B20、B07；首块命名通过，耗时未改善 |
| [2026-11-01：全片声源分组进入正式准备链与恢复验证](#devlog-video-diarization-api-20261101) | B20、B07；接入通过，提速未证 |
| [2026-11-01：VAD 与 pyannote MPS 整集可运行验证](#devlog-pyannote-mps-20261101) | B20；整集分组及资源 |
| [2026-11-01：公开演示范围与课程闭环真实停点](#devlog-demo-deadline-20261101) | B23、B07、B20；发布目标与当前门禁 |
| [2026-11-01：Kimi Parse 推理耗时与全量帧时间配对](#devlog-kimi-timestamp-pairs-20261101) | B07、B20；流式实跑诊断与单因素续跑 |
| [2026-10-31：Kimi 非流式复核与视频级调用限制清理](#devlog-video-call-limit-removal-20261031) | B20、模型网络失败 |
| [2026-10-31：真实解析 API 中断恢复与取消修复](#devlog-video-asr-api-recovery-20261031) | B20、ASR 持久恢复实机验收 |
| [2026-10-31：视频成果独立存储与恢复](#devlog-video-parse-content-20261031) | B20、ASR 持久恢复与 Summary 迁移 |
| [2026-10-30：ASR 选型收敛为 Turbo + Metal](#devlog-asr-turbo-selection-20261030) | B20、受控整集对照与默认模型决定 |

| [2026-11-02：推理与供应商接收耗时仍影响首字，关闭推理又暴露回答错误](#devlog-chat-deepseek-20261102) | C23、DeepSeek 速度与质量试跑 |
| [2026-11-02：Kimi 的 none 被省略，实际仍使用默认思考档位](#devlog-kimi-none-low-20261102) | C23、请求参数与首字等待 |
| [2026-11-02：正文已提前交付，但模型接收流成批到达仍造成停顿](#devlog-chat-streaming-live-20261102) | C23、真实首字与页面增长 |
| [2026-11-02：正文发布频率混入 Supervisor，流式交付职责需要分离](#devlog-chat-streaming-boundaries-20261102) | C23、模型事件合同与 Server 快照合并 |
| [2026-11-01：完整模型响应挡住正文交付，课程首字耗时无法真实计量](#devlog-chat-streaming-delivery-20261101) | C23、Chat 流式交付与采证 |
| [2026-11-02：搜索使用未固定后端的 DDGS，切换模型未改变检索供应商](#devlog-deepseek-web-search-20261102) | C24、DeepSeek 官方搜索接入 |
| [2026-10-31：模型温度被入口写死，业务配置无法生效](#devlog-model-temperature-20261031) | B24、内部模型创建与 YAML 参数传递 |
| [2026-10-31：模型入口写死 stream，导致配置失效与长请求等待](#devlog-model-streaming-20261031) | B24、Chat / Parse 默认流式与配置传递 |
| [2026-10-30：Kimi 长 Chunk 非流式请求连续 504，阻塞 Parse](#devlog-kimi-streaming-20261030) | B23、长 Chunk 504 与协议接线 |
| [2026-10-30：整片 ASR 持久恢复与 GPU 接入续版](#devlog-video-asr-recovery-followup-20261030) | B20、B22、B07；旧 PR 边界与新 Draft |
| [2026-10-30：GPT 课程 M5 Metal 与同模型 CPU 实测](#devlog-whisper-metal-20261030) | B20、整集吞吐与恢复缺口 |
| [2026-10-29—30：逐 Chunk 重复调用 ASR，长视频转写产生重复等待](#devlog-full-video-asr-20261029) | B20、视频级转写与时长 |
| [2026-10-30：Kimi API 并发能力未验证，无法据此提高 Parse 并发](#devlog-kimi-concurrency-20261030) | B21、供应商并发与业务执行槽位 |
| [2026-10-30：Understanding 直接 JSON 与 30k 正式接入](#devlog-parse-direct-json-20261030) | B07、实现闭环 |
| [2026-10-29：Karpathy OCR 配置纠正与解析恢复](#devlog-karpathy-parse-recovery-20261029) | B07、B20、真实任务恢复 |
| [2026-10-29：普通展示模式开放解析有效总时长](#devlog-release-parse-duration-20261029) | F10、解析时长展示 |
| [2026-10-29：本地向量直连 llama.cpp 与独立运行入口](#devlog-llama-cpp-embedding-20261029) | B19、本地 embedding 与运行依赖 |
| [2026-10-29：系列封面采用 Summary 候选与上次观看画面](#devlog-series-artwork-20261029) | F09、观看封面规则 |
| [2026-10-29：WhisperX 正式可选接入与字幕字词时间](#devlog-whisperx-20261029) | B20、本地 ASR 与字幕证据 |
| [2026-10-29：本机部署与 MCP 分组提交](#devlog-deploy-mcp-publish-20261029) | B15、B17、B18；提交范围与验证 |
| [2026-10-29：本地 Qwen 文本向量、视觉开关与课程片段小实验](#devlog-local-text-embedding-20261029) | B19、课程检索与本地模型 |
| [2026-10-29：观看聊天面板收紧与设置折叠](#devlog-watch-chat-compact-20261029) | F07、观看聊天可用空间 |
| [2026-10-29：Summary 正式标题优先与内容标题回退](#devlog-summary-title-20261029) | F08、解析元信息与资料库展示 |
| [2026-10-29：身份缺证归因修正与多片段质量验证计划](#devlog-parse-quality-attribution-20261029) | B07、B12、证据与模型评测 |
| [2026-10-29：采用精简 JSON，结束 XML 选型与单块 30 秒追求](#devlog-parse-protocol-decision-20261029) | B07、协议决定与质量优先 |
| [2026-10-29：取消人物名单、增加 SHOT 的精简 JSON/XML 对照](#devlog-parse-compact-shot-20261029) | B07、协议归因与内容质量 |
| [2026-10-29：本地 Whisper、无独立 OCR 的 JSON/XML 单块对照](#devlog-parse-protocol-20261029) | B07、输出协议与内容质量 |
| [2026-10-29：全原生 localhost 环境与 Kimi 业务验收](#devlog-native-local-20261029) | B18、本机部署与真实运行 |
| [2026-10-29：面试前保护旧闭环并撤销裁剪](#devlog-interview-preserve-20261029) | B16、演示与其他工作依赖 |
| [2026-10-29：持久媒体移入 assets/library 与旧数据恢复核验](#devlog-persistent-media-20261029) | B17、持久媒体与换机恢复 |
| [2026-10-29：按角色宣传片目标退役 NPC 实验与 ACP Client](#devlog-pv-scope-prune-20261029) | B16、制作目标与代码范围 |
| [2026-10-29：localhost MCP 与外部 Agent 检索接入](#devlog-local-mcp-20261028) | B15、MCP 工具与素材取用 |
| [2026-10-28：Canvas 工具与 XML 协议对 Parse 耗时和质量的影响尚未验证](#devlog-parse-performance-20261028) | B07、Understanding 职责与输出协议 |
| [2026-10-26：Kimi 同模型 Chat 三框架对照](#devlog-chat-harness-kimi-20261026) | C19、Pi / Deep Agents / Codex、查询覆盖与交付合同 |
| [2026-10-25：评测集混放查询与对话任务，导致 Chat 能力被误判](#devlog-benchmark-layout-20261025) | 查询覆盖、Chat behavior、历史证据归属 |
| [2026-10-25：同一 chunk 的 ReAct、Deep Agents 与 Codex 解析实测](#devlog-parse-harness-ab-20261025) | Parse harness 简化、compact 预算、EP04 画外音身份 |
| [2026-10-25：Deep Agents + Kimi K3.1 Pro 查询能力覆盖回归](#devlog-chat-kimi-mygo-20261025) | 旧 multi-agent 多任务用例；非 Chat behavior 验收 |
| [2026-10-24：Cloud Chat 去 Pi Host 与 Deep Agents 持久化 Checkpoint](#devlog-cloud-chat-checkpoint-20261024) | C20、harness 职责重复、上下文恢复与部署复杂度 |
| [2026-10-24：Chat 前置 low / none 实测与 cloud 选型](#devlog-query-hook-chat-model-ab-20261024) | C19、前置模型替代、体验与建设成本 |
| [2026-10-24：Jev 旧链路与主 Chat 直接处理的真实端到端对照](#devlog-jev-chat-ab-20261024) | C19、意图路由、部署复杂度 |
| [2026-10-23：Canvas 完整条目读取、可修复反馈与端到端评估](#devlog-canvas-20261023) | B06、C07、C18 |
| [2026-10-22：画外音提示修正与 EP04 两个已知身份目标](#devlog-history-01) | B12 |
| [2026-10-22：Whisper 替代 ASR 与整集先转写](#devlog-history-02) | 独立实验/设计 |
| [2026-10-22：Event V3 迁移、EP13 索引与演示闭环边界](#devlog-history-03) | 独立实验/设计 |
| [2026-10-22：3fps 采帧、旧上限兼容与 main 运行来源](#devlog-history-04) | 独立实验/设计 |
| [2026-10-21：连续 turn 提示、混合 consumer 与纯源码复跑](#devlog-history-05) | 独立实验/设计 |
| [2026-10-21：短音频裁剪、VAD 与“同一人连续说话”证据](#devlog-history-06) | 独立实验/设计 |
| [2026-10-21：独立整集摘要 Agent、证据读取与标题定位](#devlog-history-07) | 独立实验/设计 |
| [2026-10-21：对白检索中权重、ANN 与文档粒度的不同失败](#devlog-history-08) | C03、C14 |
| [2026-10-21：声纹预填时长门槛、gap 与最终身份保留](#devlog-history-09) | 独立实验/设计 |
| [2026-10-21：OCR 注入的字幕收益与时间定位误差](#devlog-history-10) | 独立实验/设计 |
| [2026-10-21：Event 多向量索引完成度与正文翻译覆盖](#devlog-history-11) | 独立实验/设计 |
| [2026-10-20—10-21：Chat 意图路由、改写实验与前置 hook 接入](#devlog-history-12) | C19 |
| [2026-10-19：声纹决策门禁、纠错反馈和供应商失败](#devlog-history-13) | 独立实验/设计 |
| [2026-10-19：Shot tags 通过一致性门槛，但人工相关性评估仍未完成](#devlog-history-14) | 独立实验/设计 |
| [2026-10-19：B0 声纹基线、聚类和参考标签污染](#devlog-history-15) | 独立实验/设计 |
| [2026-10-18：解析负载下的 MCP 启动放大与任务列表大字段读取](#devlog-history-16) | B13 |
| [2026-10-18：更换 speaker encoder 能改善个别样例，但不能解决参考库身份问题](#devlog-history-17) | 独立实验/设计 |
| [2026-10-18：整集聚类能整理声音候选，不能直接把稳定簇当角色](#devlog-history-18) | 独立实验/设计 |
| [2026-10-18：Shot gallery 建立了可复现的画面候选单位，尚未证明检索质量](#devlog-history-19) | C16 |
| [2026-10-18：Query-only 收敛与真实回答质量边界](#devlog-history-20) | 独立实验/设计 |
| [2026-10-18：Event-first 检索与 HTTP 部署验证](#devlog-history-21) | 独立实验/设计 |
| [2026-10-18：Event 细粒度检索改善证据定位，但 readiness、候选曝光和模型回合仍影响全程](#devlog-history-22) | 独立实验/设计 |
| [2026-10-18—2026-10-19：Event 补建的大 JSON 写入放大与 binlog 留存](#devlog-history-23) | B14 |
| [2026-10-18—10-19：Chat 重复审核、慢响应与 Supervisor 遗留项](#devlog-history-24) | C17 |
| [2026-10-17：构图表征要分别验证类别、几何和内容，不宜混成一个相似分](#devlog-history-25) | 独立实验/设计 |
| [2026-10-17：声纹接入整集 Refine 后，参考误标和快照刷新比编码耗时更关键](#devlog-history-26) | 独立实验/设计 |
| [2026-10-17：CAM++ 的可用性取决于参考音频质量和参考库构成](#devlog-history-27) | 独立实验/设计 |
| [2026-10-16：截图找出处的瓶颈包括长链路与错误停止，而不只是检索排序](#devlog-history-28) | C15 |
| [2026-10-16：匿名说话人、补帧与 Prefix 能否修正 EP04 身份](#devlog-history-29) | 独立实验/设计 |
| [2026-10-16：GroundingDINO 可辅助主体布局，但不是构图与线段识别器](#devlog-history-30) | 独立实验/设计 |
| [2026-10-16：Chat 终止错误及时上抛与跨进程 PROCESSING 遗留](#devlog-history-31) | B01、C13 |
| [2026-10-15：9 条真实 Chat 暴露了证据覆盖和上下文传递问题](#devlog-history-32) | 独立实验/设计 |
| [2026-10-15—10-16：图片查询附件承载与真实视觉检索缺口](#devlog-history-33) | 独立实验/设计 |
| [2026-10-14：并发上传完成的父记录锁升级死锁](#devlog-history-34) | B09 |
| [2026-10-14—2026-10-16：Supervisor 最终提交、视频证据展示与公开表达](#devlog-history-35) | C05、C12、F06 |
| [2026-10-14—2026-10-16：Parse 超时、停服和租约恢复不能替代实际执行退出](#devlog-history-36) | B10、B11 |
| [2026-10-13：多模态检索应围绕用户任务和证据组织，而不是先增加模型](#devlog-history-37) | 独立实验/设计 |
| [2026-10-12：索引发布幂等与浮点精度诊断分开处理](#devlog-history-38) | B08 |
| [2026-10-11：嵌套图 Checkpointer、运行配置与实时视频数据失败的分层归因](#devlog-history-39) | C08、C09、C10、C11 |
| [2026-10-10：BaseModel 字段与时间合同迁移](#devlog-history-40) | 独立实验/设计 |
| [2026-10-10—10-21：游客、个人资源、共享与 Local/Cloud 边界](#devlog-history-41) | 独立实验/设计 |
| [2026-10-10—10-21：本地 Codex/ACP 与云端 Pi Host 的职责拆分](#devlog-history-42) | 独立实验/设计 |
| [2026-10-09：视觉推理强度与 Refine 全量事件丢失](#devlog-history-43) | 独立实验/设计 |
| [2026-10-09：ASR 秒制输出与全局毫秒边界修复](#devlog-history-44) | 独立实验/设计 |
| [2026-10-07—10-09：模型用量账本、失败计费与可观测性](#devlog-history-45) | 独立实验/设计 |
| [2026-10-02—10-06：VP2 并发、恢复与真实存储验收缺口](#devlog-history-46) | VP2-001–007 |
| [2026-09-23—2026-10-17：整集解析的性能、重复执行与 Refine 冲突](#devlog-history-47) | B07 |
| [2026-09-21：历史消息与检索 topK 的业务合同澄清](#devlog-history-48) | C04、C06 |
| [2026-09-21：Chat 未授权引用与泛化失败需要可追踪、可修正的反馈](#devlog-history-49) | C01、C02 |
| [2026-09-20—2026-10-16：历史联调验收与能力边界不能被“已解决”清单吞掉](#devlog-history-50) | 独立实验/设计 |
| [2026-09-17—09-19：Chat 上下文重复注入与有界读取的历史修复](#devlog-history-51) | 独立实验/设计 |
| [2026-09-16—10-17：Parse 职责与版本状态断裂，导致任务成功但检索不可用](#devlog-history-52) | B03、B05 |
| [2026-09-15：本地视觉模型微调与蒸馏候选（未训练）](#devlog-history-53) | 独立实验/设计 |
| [2026-09-13：视频理解模型、输入方式与结构成功后的语义缺口](#devlog-history-54) | 独立实验/设计 |
| [2026-09-13：EP07 双通道检索是否真的比纯文本更容易召回](#devlog-history-55) | 独立实验/设计 |
| [日期未记录；2026-10-23归档：低频累计耗时替代阶段明细高频写表](#devlog-history-56) | B04 |
| [日期未记录；2026-10-23归档：会话管理、解析重试和前端能力文案](#devlog-history-57) | F01–F05 |
| [日期未记录；2026-10-23归档：产品范围、综合评估与外部反馈的 Owner 复盘](#devlog-history-58) | 独立实验/设计 |
| [日期未记录；2026-10-23归档：上传事务成功后的附属清理错误](#devlog-history-59) | B02、B09 |
| [日期未明确（2026-10-23归档）：当前播放窗口的按需理解与复用](#devlog-history-60) | 独立实验/设计 |

</details>

<a id="devlog-chat-ingestion-20261203"></a>
## 2026-12-03：桌面对话缺少执行入口和流式协议适配，视频获取无法进入同一会话闭环

### 问题与现状

Desktop 原先通过固定视觉问答回答问题，已有 Cloud Supervisor、导入和解析服务没有在桌面对话入口串起来。增加下载函数本身无法解决会话确认、空素材库输入、取消、任务控制和原生来源播放这些接缝。此前另建桌面 Agent 的方向会重复决策循环，已经撤回；本次沿同一个 Supervisor 完成实际接线。

### 方案候选

两个入口都调用共享 Chat 装配，Desktop 只提供本地模型连接、原生取帧和既有业务服务。新增工具在同一个注册模块声明功能、所需服务、操作权限和参数，向模型提供工具与实际执行时均检查；部署开关、可信用户权限、服务是否存在分别承担自己的职责。Cloud 不装配下载服务并关闭新功能，Desktop 采用本地所有者权限，不把这些本地许可冒充收费授权。

下载使用受控 Bilibili 单视频执行器和原生合流，成功后调用已有导入；解析控制继续由原有事务检查版本与租约。下载任务保留进程内状态，已经导入的业务事实、解析任务和对话持久化。新视频下一轮进入检索范围，不重建当前轮工具，也不新建数据库或任务队列。

### 方案验证

受控完整链路已从同一 Supervisor 跑通查资料、下载、导入、暂停/恢复、解析、索引、下一轮检索和重开回看；导入提交后回执丢失再试仍只有一个视频和一个任务。Qt 回归经过共享模型的两轮取帧和 SSE，验证文本提前显示、停止、历史、持久化之后确认和失败丢弃。跨系列操作、过期任务租约、伪造来源及旧 publication 均被拒绝。

真实模型试点暴露两个流式转换问题：Ark 后续工具参数分片的空身份字段覆盖了 SDK 已累积的字段；重复 `assistant` 角色又被拼成错误字符串。修复在共享传输层完成，保留末端严格身份校验，并补充真实 SDK 回放。Desktop 个人模型显式启用流式，Cloud 原来非流式的兼容端点继续按原设置执行。

真实 Chat 在 80 秒 Bilibili 样本中完成搜索、下载、导入，并实际查询和重试失败解析，保留已完成分段。原默认推理配置的超时和输出上限仍保留为失败证据。短样本还暴露了“任务 COMPLETE 但内容不正确”的问题：原生播放器有两只猫，解析却只记录一个“绿”字。Chunk/Refine 的17个文本字段均退化成单字符；将非空白 Schema 从 `\S` 改成可全字符串匹配的等价规则后，同一 Pro 配置恢复完整两猫描述。最终真实搜索、下载、解析索引、检索来源卡和 Qt 点击播放均通过，详见[报告](../report/server/desktop/chat-video-ingestion-2026-12-03.md)。

### 指标对比

本次主要评价是否消除第二套 Agent、是否真正接上业务执行和证据回源，以及失败之后能否由同一对话恢复。Desktop 相关回归 83 项、来源校验 1 项、共享/Cloud 回归 297 项通过；供应商流式矩阵 262 项通过，各组存在交集，不相加。独立 Desktop 依赖环境没有安装云端数据库驱动或 CLI SDK。

下载器真实下载及合流耗时 9.044 秒，媒体 9,135,726 字节、80,174 毫秒。第一轮真实 Chat 51.474 秒，失败重试控制轮 37.325 秒。解析第一轮内容分类仅 7 个可见输出 token，却产生 2,639 个 reasoning token，耗时 67.622 秒后被 45 秒阶段预算拒绝；这一既有解析配置波动记录为验证边界，本需求没有改冻结解析配置或伪造完成状态。最终9.199秒样本在显式 Pro none 与 embedding251215 配置下，从首问到解析索引完成57.473秒，两轮到来源卡83.462秒；28次解析索引调用记录32,393 tokens，Chat完整用量缺失未计为零。真实Qt点击后正确解码并从85推进到256毫秒。Schema修正后的171项相关回归及2项Desktop全流程通过。不存在可比旧闭环基线，不报告提速百分比，也不据此宣称80秒默认配置已修复。

<a id="devlog-chat-shared-supervisor-20261202"></a>
## 2026-12-02：桌面入口缺少共享 Supervisor 接线，视频工具方案重复了 Agent 编排

### 问题与现状

Chat 的目标是从查找资料一路完成视频下载、导入和解析控制，首个验收来源是 Bilibili。Desktop 与 Cloud 已共享业务代码，但 Desktop 的 Chat 入口还没有接到现有 Supervisor 全流程。前稿先把 Server 环境作为验证起点，又把 Desktop 改为另一套 Agent 循环，会使提示、上下文、工具选择和会话行为分叉，也让桌面需求无端依赖 MySQL／ES 验证环境。

### 方案候选

Server 优先和 Desktop 独立 Agent 两个方向均放弃。采用同一个 `agent/chat/supervisor.py` 和模型编排实现，把现有 Server 装配中可共用的部分提取出来，Desktop 注入本地存储、检索、媒体和任务执行能力。另设能力管理模块，统一处理部署策略、用户授权和执行能力的判定，工具注册与调用执行使用同一结果。Cloud 当前关闭自动下载和 Sandbox；收费授权来源仍需接入，不在本需求内另造计费框架。

另一工作区 `feat/chat-video-url-import` 已有未提交的下载与 UI 工作，也含 `library_agent` 独立循环。后续只考虑复用其执行服务和 UI，先在 TRD 与 PR 明确依赖和合并范围，不把该工作区的实现当成本 PR 成果。统一编排仍需要处理 Desktop 会话确认／丢弃、帧读取、检索结果与原生 UI 的数据适配，不能只加工具名称就算完成。

### 方案验证

本轮核对的是源码依赖。[SupervisorRuntime](../../agent/chat/supervisor.py) 接收 runtime、model 和 web search 等对象，构造不要求数据库，空资料库也可进入对话。[DeepAgents](../../gateway/agent_model/deepagents.py) 默认使用 `InMemorySaver`；其 `StateBackend` 是进程内虚拟工作区，不代表已经具备外部 Sandbox。[Desktop runtime](../../server/desktop/runtime.py) 已通过 `build_video_services` 组装业务服务，[观看历史](../../server/desktop/watch_history.py) 使用 SQLite 的 `AgentRepository`。这些证据支持共享 Supervisor 的方向，尚不能证明入口、模型和新工具已经接通。

待验收内容包括：Desktop 实际入口进入同一 Supervisor；按能力策略隐藏并拒绝未开放工具；使用真实 Bilibili 素材完成下载、导入、解析与状态控制；保留会话确认、重开恢复及原片引用；Cloud 原有 Chat 行为不回退。此前 Server 或独立 Agent 方案的测试不能替代这些验收。[主设计](../design/03-product-reassessment/chat-video-ingestion-trd.md) · [问题分析](problems.md#chat-ingest-01) · [PR #194](https://github.com/owariband/Seekino/pull/194)

### 指标对比

本次调整影响的是两端 Chat 的编排维护和桌面功能的接入路径，因此先核对是否共用 Supervisor、是否引入额外基础设施、工具开放判定是否一致，以及真实流程能否完成。源码审计确认现有 Supervisor 不以 MySQL／ES 为构造前提，Desktop 也已有本地业务与会话存储；新方案的共享装配、能力模块和入口接线尚未实现。端到端用时、token、下载成功率、解析效果和模型费用均未测，不报告改善比例。

采用这一方向可以避免继续维护第二套 Agent，但实际减少了多少重复、是否保留了两端行为，要由实现和回归证明。本轮仅纠正设计和验收口径，视频获取闭环仍未交付；下一步依据同一 TRD 完成共享接线与真实验证，当前状态统一见[工作台 CHAT-INGEST-01](workbench.html)。

<a id="devlog-desktop-local-embedding-20261125"></a>
## 2026-11-25　桌面向量模型依赖外部服务，本机检索还要另外配置端点

### 问题与现状

0.2.19 把嵌入模型表示成服务地址、模型名和维度。本机运行 Qwen3 也得自行启动服务。设置页没有下载权重的入口，用户只装 Seekino 无法完成这一步。

### 方案候选

已有服务的用户继续填写 API，使用本机资源的用户可直接下载云端采用的 Qwen3-Embedding-0.6B Q8_0。下载器核对权重大小和 SHA-256，编码时由 Seekino 进程加载 llama.cpp。文档和查询共用固定的 1024 维模型，只有查询加上与云端相同的指令。已有索引的资料库保留原编码配置。

### 方案验证

macOS 桌面下载入口实测了中途取消、重新下载及校验。隔离资料库测试覆盖切换来源、拒绝改变已有索引的编码配置、缺少权重时打开资料库和恢复下载后的处理。在 SDK 边界固定模型回复的两条 Ark 用例回归了导入到回看。安装包的真实模型试验另记在同一份 TRD。[回归用例](../../tests/server/test_desktop_local_embedding.py) · [设计与验收](../design/03-product-reassessment/desktop-local-embedding-trd.md)

### 指标对比

本次关注首次配置要额外运行什么，以及权重损坏或更换模型会不会影响原库。首次实测下载 639,150,592 字节，取消并重试后完成校验；多个资料库共用这份文件。配置、检索和 API 的 48 项定向回归通过。再以 8 秒宣传片验收，Mac 上的原生 GUI 在启动后 26.91 秒完成解析和索引，6 条 1024 维向量写入 SQLite，进程峰值 RSS 为 2.18 GiB。关键词与画面描述均能命中并从原片解码回看。这个样本用于验证链路，长视频性能与跨素材相关性仍需单独评测。

<a id="devlog-macos-desktop-app-20261123"></a>
## 2026-11-24：播放器没有提问入口，桌面用户无法围绕当前画面询问 Kino

### 问题与现状

0.2.11 能打开原片，但控制条把全屏写成文字，观看页也没有接入已在 Web 使用的 Kino 陪看窗。

### 方案候选

复用资料库已有的可用视觉模型，同时允许播放器单独设置连接。后者适合已有素材、尚未配置模型的库，保存问答设置不会改变解析任务冻结的模型。

### 方案验证

用真实原片在 2.600 秒提问，核对 Ark 与 OpenAI 兼容请求的图像。裁剪后的安装包曾意外加载仅云端使用的 Supervisor 依赖，拆开 HTTP 传输和 Agent 构造后，两种包内调用都收到了测试回复。[原生播放器验收](../report/desktop/native/2026-11-23-acceptance.md#0212-播放器全屏与-kino-陪看)

### 指标对比

原先的观看页无法提交问题。现在每次提问随请求发送一张原片画面，有已发布文字时再附附近记录。切换影片会隔离迟到回复。此次测量覆盖操作和协议，实际模型的耗时、费用和回答质量仍需在选定服务上测量。

## 2026-11-23：验证宿主缺少连续音画和安装入口，桌面用户还不能回看片段

### 问题与现状

PR #183 的宿主可以按时间解出画面和声音。桌面用户还需要从 Finder 启动，在原生窗口中导入视频并从搜索结果回看。完成这些动作需要让播放器消费同一原片时间轴，并在搬移应用后仍能加载全部扩展。

### 方案候选

用 SwiftUI 与 AppKit 管界面，单一 App 内通过 C API 调既有 Python 服务。播放解码继续用 PyAV，音视频输出交给 macOS，消费 FFmpeg 给出的时间戳。应用复制原来的 wheel 布局入口，Mach-O 文件移到 Frameworks 并补相对加载路径。这样可沿用原有依赖和样片验证。

### 方案验证

第一次连续播放在创建带自定义 IOSurface 属性的视频缓冲区时崩溃。改用 CoreVideo 默认分配后，以同一有声样片重试。对比搬移前后的关键词、原片路径和整数毫秒边界，再从 DMG 复制应用重开原库。 [安装候选报告](../report/desktop/native/2026-11-23-acceptance.md)

### 指标对比

命中区间为 [300, 1200) ms，原生窗口的首个画面和音轨都从 300 ms 输出，暂停后可跳到 200 ms。系统观察记录为 0 次子进程创建。DMG 为 89 MiB，桌面与存储定向回归共 33 项通过。结果支持在这台 Mac 上交付安装候选。真实模型、长片播放和签名公证后的干净机器仍按 TRD 验收。

### 0.2.0 的桌面窗口

**问题与现状**　原生版把搜索、资料库和任务做成常驻侧栏，空库出现重复导入按钮。有原片时，用户也看不到 Web 首页熟悉的封面。只给 Mac 写窗口还意味着 Windows 要重复开发搜索与播放器交互。

**方案候选**　保留 Seekino Web 的青瓷主题、品牌字标和 Kino，首页用原片封面、搜索用画面和台词提示。Mac 采用系统标题栏、菜单和可收起的系列树。macOS 和 Windows 从同一份 Qt Quick 页面调用本地 Python 服务。

**方案验证**　用同一部仓库宣传片对照两端首页。另用固定响应短片走通导入、两种搜索、命中回看，检查窄窗口、常规动效和减少动态效果。 [同素材对照和录屏](../report/desktop/native/2026-11-23-acceptance.md#020-的窗口动效和安装)

**指标对比**　Mac 的首帧与声音仍从 300 ms 开始，最终镜像的回看观察为零次 fork/exec。引入 Qt 后，Mac 验收 DMG 从 89 MiB 增至 118 MiB。Windows x64 包通过静态核对，仍需真机验收。

### 0.2.4 的搜索结果与原片回看

**问题与现状**　同一部影片的搜索结果共用封面，用户看不出两个命中有什么区别。正在回看时，点击资料树的展开箭头还会切换页面，播放位置随之丢失。

**方案候选**　为每条可见结果读取命中起点的原片画面，复用已有的来源与版本校验。目录箭头只管展开，点击文件才打开播放器，观看位置随当前资料库存放。

**方案验证**　从 Kino 宣传片剪取两个带原声的镜头，使用固定模型回复完成导入、解析和搜索。在结果页打开第二个镜头，检查原片、命中起点及进度条。另在播放中收起资料树，离开后再从系列页续看。

**指标对比**　同一原片搜索得到的两张预览分别来自 300 和 2300 毫秒。此前点击箭头会在 577 毫秒退出回看，这次点击后播放从 585 毫秒推进到 1113 毫秒。缩略图按需解码，解码失败的结果仍保留来源与打开入口。[本轮验收](../report/desktop/native/2026-11-23-acceptance.md#024-内页验收)

### 两个示例环境变量被用作所有桌面模型操作的前置条件

**问题与现状**　11 月 23 日的桌面提交 `f4f88c5f` 用 `ARK_API_KEY` 和 `DEEPSEEK_API_KEY` 同时存在来判断能否导入、描述搜索和重试。两者来自云部署示例。用户即使已有支持这三项操作的自建服务，窗口仍会要求第二把密钥。

**方案候选**　把两栏改成协议选择，按用户填写的地址和模型 ID 生成资料库的 Gateway 配置。解析、描述搜索和重试各自检查用途。已有资料库继续读取自己的配置，先前保存的凭据只交给对应的服务。

**方案验证**　在空库从桌面设置填写本机 OpenAI 兼容 HTTP 服务。用一把测试密钥导入有声样片，记录分类、画面理解、转写及向量请求，再从搜索结果打开原片。方舟使用另一独立配置，在 SDK 的 HTTP 传输层记录请求。

**指标对比**　OpenAI 兼容样本只用了一个服务，画面理解请求实际带 6 张图帧，转写走音频端点。两种搜索均命中同一段 [300, 1200) 毫秒。Ark 的生成、转写和多模态向量请求只使用方舟凭据。两项验证都采用固定服务回复。[协议验收](../report/desktop/native/2026-11-23-acceptance.md#025-模型连接与安装)

<a id="devlog-macos-desktop-backend-20261123"></a>
## 2026-11-23 · 服务端装配和媒体命令让桌面版需要额外进程

### 问题与现状

现有运行时已经能统一启动和关闭业务服务。它在装配时打开 MySQL 和 Elasticsearch，视频探测与代理切片再启动媒体命令。要让用户安装应用后就能导入、解析和按证据回看，需要为这些执行路径提供包内实现。 [运行时入口](../../server/main.py#L45) · [媒体切片](../../server/service/video_parse_media.py#L562)

### 方案候选

桌面窗口加 Python 服务最容易复用 React。将 Python 嵌入 Web 视图宿主能省去后端进程，WebKit 的辅助进程仍需计入。原生 UI 直接调用 Python 可满足单进程目标，代价是重新实现桌面界面和媒体入口。因此先验收可嵌入后端，再由第二个 PR 交付桌面应用。拟从 `config/storage.yaml` 取 `desktop` 段生成桌面包的存储配置。Docker 的 HTTP 入口使用 `server` 配置。服务端地址沿用 `SEEKINO_DATABASE_URL`，桌面在应用资料库目录打开 `library.sqlite3`。 [设计与依赖](../design/03-product-reassessment/macos-desktop-backend-trd.md)

### 方案验证

2026-11-23，在 Apple Silicon 开发机上把同一段 MP4 交给现有导入服务两次，只更换读取时长的函数。原片画面长 8.008 秒，音轨长 9 秒。两次都写入 8008 毫秒，原片逐字节一致，各生成一个待解析任务。Python 在现有读法下启动了 1 次 `ffprobe`，换 PyAV 并将 `PATH` 指向空目录后，导入期间记录到 0 次 `subprocess.Popen`。下一步在最小宿主中验证包内库、切片、抽帧和音轨。现有代理视频使用 `libx264`，首轮要实际生成模型可接受的代理，再定随包编解码构建。 [复现实验](../report/server/desktop-backend/test_import_probe.py) · [指标与实验计划](../design/03-product-reassessment/macos-desktop-backend-trd.md)

### 指标对比

子进程数决定是否达到桌面交付目标，源 PTS、音轨和搜索证据决定用户能否回到正确的画面。安装体积、冷启动、内存、解析用时和检索命中均待测。下一步按 TRD 用同源素材验证嵌入与媒体合同。 [PR #183](https://github.com/owariband/Seekino/pull/183)

<a id="devlog-jev-cold-connection-20261115"></a>
## 2026-11-15：JEV 路由每轮关闭连接，DNS/TCP/TLS 冷启动可多等 1–2 秒

### 问题与现状

观看问答在模型开始回答前有一段 `QUEUED`，其中包含 Supervisor 之前的同步 JEV 意图路由。2026-11-15 的一次生产请求记录 `query_hook_route duration_ms=2202.8`，同一调用的 `model_usage` 从 16:55:41.159 到 16:55:43.313，耗时 2.154 秒；`answer.started` 到首个 reasoning 为 2.666 秒，`QUEUED` 为 3.526 秒。JEV 不是整轮 FTT 的主项，但它直接位于首字之前，会放大用户看到的“没有反应”阶段。

修复前，[`gateway/query_hook.py`](../../gateway/query_hook.py#L29) 的每次 `route()` 都用 `with httpx.Client(...) as client`，请求结束就关闭连接池。生产镜像 `seekino-api:message-feedback-74cb3c96` 中的同一文件仍是这一写法，因此每轮都要重新 DNS、TCP 和 TLS，即使上一轮只过去几秒。10 月 24 日的实验里 20 次 JEV 平均 0.88 秒；此前线上统计的 31 次平均 1.76 秒、范围 1.24–3.17 秒。模型和输入 token 接近，差异不能再用 prompt 变大解释。

为了把“建连”和“服务端处理”分开，在 API 容器内用同一 endpoint、模型和 3,071 字节请求做原始 socket 计时；返回 `typesafe/jev-1.14-20261014`，usage 836 input / 38 output，与线上 848/38 接近。三次冷连接的结果如下；`DNS+TCP` 是从调用 `socket.create_connection` 前到 TCP 建连完成的时间，包含 DNS；`TLS` 是随后完成 TLS 握手的时间；`服务端首字节` 是请求发出后到收到响应第一个字节的时间。

| 冷连接 | DNS+TCP | TLS | 服务端首字节 | 总耗时 |
| --- | ---: | ---: | ---: | ---: |
| #1 | 208ms | 241ms | 1,319ms | 1,769ms |
| #2 | 193ms | 235ms | 985ms | 1,421ms |
| #3 | 1,210ms | 241ms | 1,883ms | 3,334ms |

把 DNS、TCP、IPv6 和 keep-alive 再单独拆开测量：

| 独立测量 | 结果 |
| --- | --- |
| DNS 缓存命中 | 0.7–29.3ms（6 次；首次 29.3ms，随后 0.7–0.9ms） |
| IPv4 TCP connect | 160–190ms（6 次） |
| IPv6 connect | 立即 `Network is unreachable`，0ms |
| TLS | 235–241ms |
| 立即复用第 2/3 次 | 826 / 829ms |
| 6 秒空闲后复用 | 801ms |
| 30 秒空闲后复用 | 808ms |
| 立即复用第 1 次尾部 | 1,616ms |

复用同一连接时，DNS+TCP 和 TLS 都为 0，服务端首字节 800–840ms。OpenRouter 在 6 秒和 30 秒空闲后仍返回 `Connection: keep-alive`；30 秒内可以复用，超过 30 秒仍会重新建连。

从网络分层看，1–2 秒的建连不是“带宽慢”，而是多个往返和超时计时器叠加：

1. **DNS**：`getaddrinfo` 要先得到可用地址。缓存命中时本次只有 0.7–29.3ms；缓存未命中或 UDP 查询丢失时，resolver 会按秒级超时重试，可能直接增加 1 秒以上。
2. **TCP 三次握手**：SYN、SYN-ACK、ACK 至少一个 RTT。到 OpenRouter 的 Cloudflare IPv4 边缘，本次单独测得 TCP 160–190ms；如果 SYN 或 SYN-ACK 丢失，Linux 的初始重传超时（RTO）通常是 1 秒（[RFC 6298](https://www.rfc-editor.org/rfc/rfc6298)），一次丢包就多等约 1 秒，两次就按 1、2 秒退避。第 3 次冷连接的 1.21 秒尖刺最符合这种情况；后续 6 次单独测试 DNS 0.7–29.3ms、IPv4 TCP 160–190ms，没有复现 1 秒，说明它不是固定的 IPv6 回退或 DNS 慢，更像瞬时 SYN 重传或链路抖动。本次 IPv6 地址立即返回 `Network is unreachable`，没有产生 1 秒级 fallback。
3. **TLS 握手**：TLS 1.3 在 TCP 之上还要 1 个 RTT，TLS 1.2 要 2 个 RTT；按 200ms RTT 估算，前者约 0.2 秒，后者约 0.4 秒，再加上证书和加密计算。本次 TLS 稳定在 235–241ms，和 TLS 1.3、约 200ms RTT 的量级一致；它不是 1 秒尖刺的来源。
4. **HTTP 请求/响应**：连接建立后，请求到首字节还要 1 个 RTT 加服务端处理。JEV 服务端首字节本次为 985–1,883ms，复用后仍有 800–840ms。这部分不是建连，连接复用消不掉。

按这些数据，2.2 秒那次可以拆成约 0.2–1.0 秒 DNS+TCP、0.24 秒 TLS、1.0–1.3 秒服务端；不是把 2.2 秒全部算成建连。正常 RTT 下 DNS+TCP+TLS 约 0.4–0.6 秒；一次 SYN 丢失把 TCP 推到 1 秒以上；如果 DNS 也重试，或 TCP 连续退避，就会接近 2 秒。JEV 请求只有 3KB、响应 38 token，带宽几乎不构成瓶颈，时间花在往返、丢包重传和等待服务端，而不是传数据。

### 方案候选

采用最小 persistent client：让 `QueryHookModels` 持有一个长期存活的 `httpx.Client`，请求仍按原 contract 发，只把连接池跨调用保留；`keepalive_expiry=30.0`，应用关闭时调用 `close()`。`httpx` 0.28.1 默认空闲 5 秒就关闭 keep-alive，聊天追问经常超过 5 秒，因此不能只共享 client 而不改 expiry；本次实测 OpenRouter 30 秒空闲后仍保持连接。多个 API worker 各自持有自己的 client，不能跨进程共享，但每个进程内可以复用。

长连接的风险是服务端先关闭空闲连接，下一请求遇到 stale connection。当前 JEV 路由失败会 fail-open 回退到原始消息，不会阻塞回答；本次不额外增加 retry，先观察真实运行中的 `RemoteProtocolError` 和 fallback 日志。超过 30 秒的间隔仍会冷连接。后台定时 keepalive 能把间隔拉到任意长，但会引入额外请求、计时器、失败重试和持续打 OpenRouter 的成本，本次不选。跳过 JEV 或对当前视频问题走 fast path 能省掉整次调用，但会改变路由行为，需要单独验收，不能和连接复用混在一起。HTTP/2 多路复用、TCP Fast Open、TLS 1.3 0-RTT 也能减少握手，但分别受服务端支持、部署开关和重放风险限制；当前 httpx 客户端是 HTTP/1.1，本次不改协议。

### 方案验证

诊断阶段只做只读测量，没有重启或改写业务数据。测量在 `seekino-local-api-1` 内完成，镜像 `seekino-api:message-feedback-74cb3c96`，API 容器仍在服务。原始 socket 脚本只发 JEV 请求，不写数据库、不调用 Chat 模型。三次冷连接分别新建 socket；复用测试在同一 socket 上连续发第二次请求，并在 6 秒、30 秒空闲后再发一次。请求体、endpoint、模型与线上一致，usage 接近。

随后在独立工作树实现并验证：

1. [`QueryHookModels`](../../gateway/query_hook.py#L29) 持有 `httpx.Client`，设置 `trust_env=False`、`keepalive_expiry=30.0`，并提供 `close()`；每次请求仍按剩余预算传 `timeout`。
2. [`QueryHook.close()`](../../agent/chat/query_hook.py#L90) 关闭底层 models；[`SupervisorRuntime.close()`](../../agent/chat/supervisor.py#L206) 在关闭视频运行时和模型时一并关闭 query hook，覆盖 API 正常 shutdown 和替换 runtime 的路径。
3. [`classify_video`](../../server/service/video_parse_routing.py#L41) 的旧 JEV 分支改为在 `finally` 中关闭本次临时 `QueryHookModels`，避免这个非 Chat 调用点因为 persistent client 而泄漏连接池。

测试结果：`tests/gateway/test_query_hook.py` 55 passed，`tests/agent/chat/test_query_hook.py` 41 passed，`tests/server/test_video_content_route.py` 5 passed，`tests/agent/chat/test_supervisor.py` 与 `tests/server/test_bootstrap.py` 合计 273 passed；合并去重共 **374 passed, 1 warning**。网关测试覆盖单 client 复用、30 秒 expiry、每请求 timeout、显式 close；Supervisor 测试覆盖 shutdown 时调用 query hook close；视频路由测试覆盖旧 JEV 分支的 finally close。

验证边界：这是一次网络样本，不是 31 次线上调用的逐次抓包；没有在 API 进程内注入计时，也没有抓到 SYN 丢包或 DNS 查询报文。1.21 秒尖刺归因于 SYN 重传或链路抖动是推断，不是 pcap 证据。30 秒空闲复用只验证了一次；更长间隔、OpenRouter 侧主动关闭、多个 worker 并发、连接池上限和异常重试都未验证。代码尚未部署，也没有做真实 Chat 的首字回放，因此不能把 0.8 秒直接当成上线后的 FTT 下降值。

### 指标对比

问题影响的是首字前的 JEV 等待，所以比较冷连接与复用连接的 JEV 总耗时，并把 JEV 放回整轮 FTT 里看。下表是同一容器、同一 endpoint/model 的实测；冷连接取三次，复用取立即、6 秒、30 秒空闲的第二次请求。

| 场景 | JEV 总耗时 | 说明 |
| --- | ---: | --- |
| 冷连接 #1/#2/#3 | 1,421–3,334ms | DNS+TCP 193–1,210ms，TLS 约 240ms，服务端 985–1,883ms |
| 复用，立即/6s/30s | 801–840ms | DNS/TCP/TLS 为 0；另有一次 1.6s 尾部 |
| 此前线上 31 次 | 平均 1,760ms，1,240–3,170ms | 每轮新建 client，和冷连接量级一致 |
| 10 月 24 日实验 20 次 | 平均 880ms | 当时连接条件与现在不同，只作参照 |

按这次样本，连接复用能把 JEV 从 1.4–3.3 秒降到约 0.8 秒，节省 0.6–2.5 秒；在 2.2 秒那次上，预计回到 0.8–1.3 秒。这个收益对 `QUEUED` 有意义：3.5 秒的 `QUEUED` 里 JEV 约 2.2 秒，复用后前段可少等 1–2 秒。但它不改变整轮 FTT 的主要矛盾：同一次 42.5 秒的回答里，`understand_current_video` 约 21.6 秒，JEV 只有 2.2 秒；即使 JEV 完全消失，FTT 仍是 40 秒量级。

因此本次结论是：JEV 的连接建立是“首字前”的主要可避免成本，值得做长期 client；它不是整轮 FTT 的主要成本，不能拿它替代对 `understand_current_video` 和 Supervisor 工具循环的优化。代码级验证已完成，生产尚未部署；下一步是发布后用 30 秒内连续追问复测 JEV 总耗时、`QUEUED` 和 fallback/stale 连接日志。超过 30 秒的间隔仍会回到冷连接，是否值得后台预热另行评估。

<a id="devlog-event-query-cloud-memory-hotfix-20261114"></a>
## 2026-11-14：生产镜像未含 Event 查询内存修复，完整课程范围又因任务排序内存溢出

### 问题与现状

PR #154 已把 Event 查询在 ES 召回前读取全部 Chunk 正文和完整 `detail` 的路径改为只读发布元数据、候选有界回源，并在 2026-11-13 合入 `dev`（`8f0f14d3`）。CPU 生产 API 仍运行旧的 main 镜像（`a0fb93d9`），这次修复没有随镜像进入生产；真实素材库继续走旧路径，单次查询会在召回前按授权范围创建正文、JSON 解码结果和索引缓存对象，内存风险随课程数量增长。当时的任务是在不发布整包 main、不重建 ES、不改模型与媒体资源的前提下，让修复进入生产并保留可回滚镜像。

热修复上线后的第一次真实游客 Chat 用来确认正式链路可用，而不是证明内存已经改善。公开课程素材库收到「attention 是怎么让 token 互相交流的？请检索课程，给出相关原片时间段。」，`topK=5`，实际发生四次 `search_video_graph` 工具调用，最终 9 条命中覆盖 E07，HTTP 200，整轮 41.487 秒。采样对象是 API 的 Python 进程而不是 docker-init，每 200 ms 一次：请求前 297.40 MiB，请求及结束后 15 秒观察窗口内最高 377.88 MiB（+80.48 MiB），请求结束 375.51 MiB，空闲 15 秒 375.63 MiB（相对请求前 +78.23 MiB）；宿主可用内存最低 3,311.17 MiB，swap 与 OOM 增量均为 0。这只有一轮 Chat，没有同请求的旧镜像配对；历史记录里的 GiB 级整轮数据来自其他工作负载，不能拿来计算本次降幅，也不能写成“整轮 Chat 降低 3 GB”。

随后对八部课程的完整 Event 查询范围做只读验收，`list_video_tasks` 报 MySQL 1038：`Out of sort memory`。查询同时选择 `parse_config` 与 `detail._event_index_target_v1`，再按视频、版本和任务 ID 排序，JSON 投影被 filesort 一并携带。第一个热修复只覆盖 Event 查询的有界内容读取，不包含任务列表排序，不能把单次 Chat 成功当成完整范围已经可用。

### 方案候选

1. 等 main 正式发布或从 `dev` 整包重建生产镜像。这样能让代码来源最单一，但会把尚未逐项验收的 agent、gateway、prompt、配置和索引改动一起带入，也无法把本次变化限制在 Event 查询路径。
2. 保留旧镜像，只提高 MySQL 全局排序缓冲。它能绕过当前 1038，却把单次查询的排序成本转成实例级内存上限，影响其他数据库负载，也没有解决 JSON 投影参与排序的原因。
3. 在现有生产镜像上只覆盖四个后端运行文件，先验证 Event 查询路径；随后再在第一个镜像上替换一个 Repository 文件，修复完整范围的任务列表。镜像按层保留，旧镜像回滚，Compose 环境变量、挂载和其他服务都不动。
4. 任务列表改为先按原过滤和排序条件只取任务 ID，再按 ID 读取元数据且不再带 `ORDER BY`，最后按原 ID 顺序生成 DTO。它比直接提高全局缓冲多一次轻量数据库往返，但不改全局数据库配置、排序语义和删除过滤。

最终选择第 3 种部署路径和第 4 种查询改法。没有合并或发布 main，没有修改 agent、gateway、prompt、模型配置、Schema、ES 索引重建或媒体资源，DeepSeek Flash 的 agent 与 supervisor `reasoning_effort=high` 保持原值。

### 方案验证

第一次热修复镜像 `seekino-api:hotfix-event-memory-8f0f14d3` 于 2026-11-14 00:38（UTC+8）部署；整个 Compose 的环境变量、挂载和其他服务逐项比较未变，只有 `api.image` 变化，旧镜像保留回滚。上述游客 Chat 和内存采样都在这个镜像上完成，可确认正式链路能返回带时间段的证据，但不构成旧版与新版的配对实验。

完整范围失败后，分支 `fix/event-scope-task-sort` 以 TRD 为首个提交（`fad02e7b`），实现提交 `2bebd9af`，PR 为 [#159](https://github.com/owariband/Seekino/pull/159)。回归命令覆盖 `tests/server/test_public_course_readiness.py`、`tests/server/test_video_retrieval_service.py`、`tests/server/test_video_event_retrieval.py`，结果 **61 passed、1 skipped**，另有一条 AnyIO 弃用警告；使用项目既有 `.venv` 实际运行。新增用例覆盖任务顺序、最新失败任务保留、删除过滤、空范围及 JSON 查询不携带排序。

候选代码在生产容器的独立只读进程中验证，不修改服务进程。同一八部课程取得 880 个 Chunk 身份，范围阶段 5 次查询、0 个正文 ORM 实体，37.73 ms、RSS 增加 0.50 MiB；随后回源 5 个候选，完整 `detail` 加载 0，累计 RSS 增加 4.89 MiB。真实 ES 词法 Event 召回查询 `attention tokens communicate`，返回 8 个 Event、5 个 Chunk、覆盖 8 个视频，`partial=false`，862.42 ms、进程 RSS 增加 28.50 MiB，完整 `detail` 仍为 0。SQL 捕获和 ORM load 监听确认完整 `detail` 未加载，回归测试验证 `compact` 与 `evidence.camera_hints` 小字段保留。该探针不包含 embedding 与 LLM，不等同端到端 Chat；同一探针早前冷启动为 320.83 ms、RSS +0.38 MiB，冷热缓存差异不作为优化收益。

最终镜像 `seekino-api:hotfix-event-memory-2bebd9af`（`sha256:66b296c2…f9e6`）于 2026-11-14 00:50:20（UTC+8）部署，仅再次替换一个 Repository 文件。直接验证最终运行代码：880 个身份、正文 ORM 0，范围阶段 37.22 ms / RSS +0.50 MiB；回源 5 个候选累计 +4.95 MiB / 完整 detail 0；真实 ES 召回 8 Event / 5 Chunk / 8 视频、612.03 ms / RSS +28.60 MiB，`partial=false`。

最终镜像的同一个 Python 进程连续接受两次新游客 Chat，分别询问 attention 和反向传播课程，均 HTTP 200 / COMPLETED。请求及结束后 15 秒窗口的最大 RSS 增量为 86.57 / 40.36 MiB，结束后 15 秒净增量为 86.57 / 39.04 MiB。第二次结束后 RSS 419.92 MiB；两个窗口内 swap 与 OOM 增量均为 0。采样包括整个 API 进程的后台活动，无法精确分摊到每个对象。发布目录 `releases/event-memory-sort-2bebd9af-20261114/` 保存部署、采样和回滚证据，第二轮在其 `smoke-backprop/` 子目录；详见[生产报告](../report/server/service/video_event_retrieval/cloud-memory-hotfix-20261114.md)。

### 指标对比

这次影响的是单次 Event 查询在 ES 召回前的内存占用随素材库增长，以及完整八课程范围能否完成检索。因此看单轮请求的进程 RSS、隔离探针的范围解析与候选回源、ES 词法召回耗时和内存，以及 1038 是否消失；不能只看最终命中数。本次上线验收没有配对重跑旧镜像的完整 Chat，以下区分历史仓库读取实验、当前有界读取探针和线上 API 状态，不计算整轮 Chat 的优化百分比。

| 指标 | 观测 | 口径与边界 |
| --- | --- | --- |
| 游客 Chat HTTP 结果 | 200，41.487 秒，9 条命中覆盖 E07 | 一轮真实 JEV Chat，含 Supervisor、工具调用与模型生成 |
| 游客 Chat 请求前 RSS | 297.40 MiB | API Python 进程，每 200 ms 采样，非 docker-init |
| 游客 Chat 观察窗口最高 RSS | 377.88 MiB（+80.48 MiB） | 同上；无旧镜像配对 |
| 游客 Chat 请求结束 / 空闲 15 秒 | 375.51 / 375.63 MiB | 空闲值相对请求前 +78.23 MiB |
| 宿主可用内存最低值 / swap / OOM | 3,311.17 MiB / 0 / 0 | 采样窗口内 |
| 八课程完整 Event 范围 | MySQL 1038 → 最终镜像取得 880 个 Chunk 身份、0 正文 ORM | 候选和最终运行代码均已复测 |
| 范围阶段资源 | 5 次查询、0 个正文 ORM 实体、37.73 ms、RSS +0.50 MiB | 隔离进程，暖缓存 |
| 候选回源 | 5 个候选、68.04 ms、累计 RSS +4.89 MiB、完整 detail 0 | 隔离进程 |
| ES 词法 Event 召回 | 8 Event / 5 Chunk / 8 视频，`partial=false`，862.42 ms、RSS +28.50 MiB、完整 detail 0 | 不含 embedding 与 LLM |
| 最终镜像 attention Chat | 33.641 s，RSS 最大 +86.57 MiB，结束后 15 秒 376.13 MiB | 含模型生成与工具编排；API 每 200 ms 采样 |
| 最终镜像反向传播 Chat | 97.811 s，RSS 最大 +40.36 MiB，结束后 15 秒 419.92 MiB | 与上一条为同一进程，未重启，问题不同不比较耗时 |
| 最终镜像完整 Event 召回 | 612.03 ms、RSS +28.60 MiB、完整 detail 0 | 独立只读进程，词法召回，不含模型生成 |
| 任务排序回归 | 61 passed、1 skipped | 使用既有 `.venv` 实跑 |
| 最终镜像第二次重启 RSS | 287,596 KiB | 重启下降不作为修复收益 |

2026-11-14 补记：将旧表与本次上线结果按读取职责和增量口径并排保存。旧数值沿用 11 月 13 日已核对的独立只读仓库实验：两个进程读取同一课程系列的 8 个视频、880 个 Chunk，未启用 tracemalloc，阶段采样 Swap 为 0；完整读取和仅排除 `_index_embeddings_v2.representations` 分别测量。本次补记没有重跑旧路径。新数值来自上述[生产验收报告](../report/server/service/video_event_retrieval/cloud-memory-hotfix-20261114.md)的最终镜像探针。

| 读取流程指标 | 旧版：完整读取 | 旧实验：仅排除 representations | 当前上线方案 |
| --- | ---: | ---: | --- |
| ES 召回前读取的正文数量 | 880 块 | 880 块 | 0 块；取得 880 个身份与版本 |
| 前置读取内容 | 正文、完整 detail、向量缓存 | 正文、排除 representations 后的 detail | 任务、Chunk ID、版本等轻量元数据 |
| 前置读取结束后的 RSS 增量 | +1,632.96 MiB | +143.29 MiB | +0.50 MiB |
| ES 后 5 个候选回源的累计 RSS 增量 | 未单独测量 | 未单独测量 | +4.95 MiB，已包含前置 +0.50 MiB |

旧表的函数返回值是进程总 RSS，扣除各自预热基线后，才得到本表的增量：完整读取 `1,710.26 − 77.30 = 1,632.96 MiB`；仅排除向量 `220.32 − 77.03 = 143.29 MiB`。仅排除向量的实验仍在前置阶段加载 880 块正文；当前方案取消这段全量正文读取，ES 形成候选后再有界回源。三列对应的读取职责和返回对象数量已经变化，不能把这些差额当作同一函数的逐阶段消融，或拿 +0.50 / +4.95 MiB 代表完整 Chat。当前方案未重新采样数据库结果缓冲、ORM 解码和 DTO 复制各自的阶段增量。

线上状态另以 2026-11-14 01:25（UTC+8，上线约 35 分钟后）复查，避免将单次独立探针与整个 API 进程混为一谈。历史 API 数据为此前单次分配器回收前的快照；期间发生过回收和重启。

| 线上状态指标 | 历史异常快照 | 01:25 复查／本次已完成的 Chat 采样 |
| --- | ---: | --- |
| API Python 进程总 RSS | 4,015.61 MiB | 415.13 MiB（425,092 KiB ÷ 1,024） |
| 整机可用内存 | 443.49 MiB | 3,233 MiB |
| 整机 Swap 使用 | 1,987.86 MiB | 0 MiB |
| 单次完整 Chat 的观测最大 RSS 增量 | 未逐请求采样 | +86.57 / +40.36 MiB；同一 API 进程连续两次游客会话，窗口含结束后 15 秒 |
| Chat 结束后 15 秒相对请求前的净增量 | 未测 | +86.57 / +39.04 MiB |

01:25 复查时，API 健康、自动重启计数 0、当前启动周期 `oom_kill=0`；这只说明该次检查与本次观察窗口，不代表长期零 OOM。历史总 RSS 与复查值相差约 89.7%，属于包含回收和重启影响的运行状态对比，不能全部归因于代码修改，更不能替代同请求、同配置的旧新镜像完整 Chat 对照。连续游客请求和约 35 分钟观察已完成；长时间运行和多用户并发压力测试尚未完成。

热修复已经进入生产：ES 前只读轻量发布元数据，候选正文和小字段按预算回源；完整课程范围的 1038 在同数据复测中消失，最终镜像连续两次游客 Chat 成功，API RSS 维持在约 420 MiB。当前证据支持上线这一结构性修复。旧新镜像整轮 Chat 的配对对照、长期运行及多用户并发仍未验证，因此不计算相对历史其他负载的降幅，工作台 `RAG-QUERY-MEM-01` 保留验证中并指向长时与并发观察。

<a id="devlog-event-query-bounded-content-20261113"></a>
## 2026-11-13：Event 查询在 ES 召回前加载全部 Chunk 正文，检索内存随素材库增长

### 问题与现状

Event 查询先从 `resolve_retrieval_scope` 进入 `validate_event_coverage`，读取选中范围内全部 Chunk 的正文和 `ChunkParseContent.detail`，再逐块重建预期 Event 投影核对发布凭据，之后才执行 ES 有界召回。`top_k` 只限制最终返回的片段数，不限制这段前置读取；素材库越大、授权范围越广，单次搜索先创建的 ORM 实体、JSON 解码结果和临时对象越多。`detail` 中的 `_index_embeddings_v2.representations` 还会被一起实例化和深拷贝，使一次普通搜索先承担与候选命中无关的索引缓存成本。授权、当前任务、内容版本、逐视频代次和部分就绪仍需保持准确，不能为了省内存把旧版本或越权来源交给 ES。

### 方案候选

1. 保留逐块重建投影后再查 ES。正确性最直接，但热路径成本仍与授权范围绑定，无法解决原问题。
2. 删除搜索入口的全部发布校验，只按最新任务查询。这样会把冻结 target 不符、正文版本不一致或 Chunk 未完成的来源放给 ES，实际候选还要回源核对，不能接受。
3. 前置只读取最新 COMPLETE 任务、冻结 Event target、INDEX 完成且 content version 一致的 Chunk 元数据，保留来源元组配对过滤；候选正文由既有 `candidate_budget` 限制，在 ES 召回后批量回源。搜索入口不再调用 `validate_event_coverage`，但 INDEX 完成事务仍调用 `_require_event_publication`，显式审计仍使用原逐块校验。

最终选择第 3 种。检索回源、相邻上下文和单条证据读取用 `defer(..., raiseload=True)` 延迟完整 `detail`；候选与邻居另以 SQL JSON 路径仅投影 `detail.compact` 和 `detail.evidence.camera_hints`，供 `_video_parse_evidence` 使用，且不读 `_index_embeddings_v2`，单条证据的身份查询仍不投影 detail。`published_reference_sources` 需要读取编辑参考的发布回执才能核对来源，仍显式 `include_detail=True`；这条路径不能算作“编辑参考查询也不读 detail”，本次只覆盖 Event 正文检索的回源。

### 方案验证

使用仓库内生成的隔离数据：8 个视频 × 2 个 Chunk，其中 6 个视频的 2 个 Chunk 都有匹配的 Event 发布，1 个视频只有 Chunk 发布，1 个视频处于 INDEXING。`top_k` / `candidate_budget` 分别取 1 和 5。测试在 ES 调用前断言来源元数据为 12 条、正文实体为 0、完整 `ChunkParseContent.detail`（含 `_index_embeddings_v2`）未加载，ES 调用后只有 1 次批量正文查询，加载并返回 1 或 5 个正文实体。小字段保留修正后，候选查询经测试确认只投影 `compact` / `evidence.camera_hints`、不读 `_index_embeddings_v2`。发布回执缺少事件集合、回执哈希被伪造或索引缓存被移除时，已完成发布仍可检索；正文版本不一致、Chunk 未完成或冻结目标不符时，该视频被排除并返回部分结果。既有公开课程授权、片段子范围和逐视频代次用例仍在。

主 Agent 提供的修正前定向回归命令为 `python -m pytest tests/server/test_public_course_readiness.py tests/server/test_video_parse_repository.py -k 'bounded_candidate or completed_publication or incomplete_current or scope_reads_only' -q`，结果 9 passed、140 deselected。最终相关八模块隔离回归为 **248 passed、4 skipped**，摘要与运镜提示在搜索和直接证据读取中均保留，INDEX/编辑参考回归通过；完整命令见报告。

### 指标对比

这次影响的是单用户 Event 搜索在 ES 召回前的读取结构和范围扩展成本，因此看查询前正文/detail 读取、候选正文读取和来源元数据规模，而不是只看最终命中数。以下“修改前”是按调用路径推导的结构基线，本轮没有在旧实现上复跑同一生成数据；修改后数字来自隔离 SQL/ORM 断言，小字段投影和原值保留均由集成测试确认。

| 指标 | 修改前（调用路径） | 修改后（生成数据） |
| --- | --- | --- |
| ES 查询前读取的 Chunk 正文 | 选中范围全部 Chunk；本 fixture 为 6 个已发布视频 × 2 Chunk，等价 12 份 | 0 |
| ES 查询前读取的完整 ChunkParseContent.detail | 选中范围全部 Chunk | 0；ORM 未加载 |
| 查询前逐块重建 Event 投影 | 每个 Chunk 一次 | 0；搜索入口不再调用 `validate_event_coverage` |
| ES 后候选读取的 detail | 原有候选回源 | 完整 detail 延迟加载；仅 SQL 投影 `compact` / `evidence.camera_hints`，不读 `_index_embeddings_v2` |
| ES 后正文 SQL | 原有候选回源，本轮未单独复测 | 1 次批量查询 |
| ES 后加载并返回的正文实体 | 原有候选预算内 | `top_k`/`candidate_budget` 1 → 1；5 → 5 |
| ES 前来源元数据 | 随授权范围 Chunk 数增长 | 仍随范围增长；本 fixture 为 12 条 |
| RSS、延迟、token、真实召回质量 | 未测 | 未测 |

结构上的改善是：旧路径在任何 ES 请求前就要把授权范围内的正文和索引缓存读入内存；新路径把前置成本压到标量元数据，正文只在候选预算内按批读取，detail 只取 `compact` 和 `evidence.camera_hints` 两个小字段。代价是查询侧信任 INDEX 完成时写入的发布事实，逐块 receipt 重验转移到写入和显式审计；元数据仍是 O(scoped Chunk count)，也没有证据证明所有 SQL 都已按 `top_k` 收敛。由于没有真实环境测量，本次只支持采用结构性修复，不宣称 RSS、延迟或业务质量已经改善。设计与生成数据证据见[TRD](../design/03-product-reassessment/event-query-bounded-content-trd.md)、[报告](../report/server/service/video_event_retrieval/bounded-query-20261113.md)和[工作台](workbench.html) `RAG-QUERY-MEM-01`。

<a id="devlog-chat-intent-routing-20261113"></a>

## 2026-11-13：前置配置覆盖 JEV，省去路由未必缩短 Chat 等待

> 本条 B 为 JEV＋独立改写器，保留为历史实验。关闭独立改写后的完整新表见[同日 JEV-only 复测](#devlog-chat-intent-jev-only-20261113)，不能用下表评价纯 JEV。

### 1. 问题与现状

Chat 已有前置意图判断，但服务“有 JEV 参数”和“正在用 JEV”并不等价。核对 Cloud 配置发现，`models.query_hook=deepseek-flash/high/256` 会被启动代码作为 `decision_model` 注入，选择一次输出 action 与检索候选的合并决策图，因此绕过 JEV 分类和独立改写。这使此前围绕 JEV 职责的讨论与实际运行路径不一致。

Cloud 已在没有处理中聊天时备份原配置，只删除该 binding，保留 JEV 1.14 与既有 Flash/high/256 改写器。API 重启健康，新建无私密内容的反馈测试消息经真实 HTTP 链路完成，JEV 返回 `respond`，路由 1.533 秒，整轮 4.690 秒。备份、前后哈希与消息证据见[配置收据](../report/agent/chat/query-intent-routing-20261113/cloud-config-switch.json)。这次只切配置，Cloud 镜像仍是原版本；动态 85% compact 已入 dev，本轮未将新代码发布至 Cloud。

### 2. 方案候选

本次比较 A 原 Cloud 的 DeepSeek 合并决策、B JEV 分类后按需调用改写器、C 让 Supervisor 接原文自行判断。A／B 都追加当前轮处理说明，C 由当前 Supervisor prompt 承担同样职责。前置层可能只多一两秒，也可能避免一次多余检索；省去前置不等于后续循环会相同，必须连同正文、工具、完整交付与 token 比较。

Cloud 维持已授权切换的 JEV。直接判断只做隔离实验，没有据平均速度自动推广。没有同步修改 prompt、工具语义或 reasoning effort，以免多因素变化失去可比性。

### 3. 方案验证

在 `dev` 同一实现、Flash/high/8192 Supervisor、相同 prompt／历史／工具及动态 85% 策略下运行 27 个完整 turn，三组各 9 个，全部自然完成。当前模型窗口实测 1,048,576，触发值 891,289；本批输入远低于阈值，未观察到 compact，不能将本轮路由差异写成压缩收益。每个 turn 新建会话，使用真实模型、数据库、ES 和回源；不是单次续推或替身工具。

旧整季 MyGO 评测数据已不在本机当前库，本轮使用真实已发布的 12.012 秒台阶夜谈片段，复制必要事实到独立 `*_test` 库和索引。没有复制旧 Cloud 聊天、个人模型或凭据。正式前保留了 16-turn 环境诊断：5 个请求因测试环境 generation=2 与素材 generation=1 不符失败，连续三个失败后停止；两条检索预检通过后，固定 generation=1 全量重跑原先同一份 27 turn，不只重跑失败例，诊断数字单列。

逐一核对九个三元组，Supervisor prompt、工具 schema、历史正文一致，A／B 追加后的模型消息有 6/9 对也完全一致；因此几例生成或工具选择差异不能都归因于分类器。A／B action 均 9/9 正确，B 改写 5/5 成功，未发生失败开放。独立 SQL 核对正式 27/27 正文与 COMPLETED 一致，测试库无 PROCESSING。测试启动的 MySQL、ES、embedding 已按自有 PID 停止，保留数据与结果。

输出并非全部无问题：A 把“高高在上”错误定位到所选短片，另有一次重新确认未核验历史、一次多给压缩版本；B／C 首轮 mixed 都先检索后回应，并把同一 Chunk 提交两次后误称有两段卡片。现有合同按 Chunk ID 原地更新，最终只留后一张卡。复测三组均做到先答后查且一次提交完整片段。意图标签正确不能代替交付验收。语义评分由本次会话的 Codex 主 Agent 按冻结规则与工具／卡片证据逐条评阅，具体模型 ID 未导出，没有独立模型评委或人工盲评；程序审计只核对输入、时间、用量与持久化。逐字回答、逐例评分、数据与版本见[完整报告](../report/agent/chat/query-intent-routing-20261113/README.md)及 [TRD](../design/03-product-reassessment/query-intent-routing-comparison-trd.md)，关联 [PR #145](https://github.com/owariband/Seekino/pull/145)。

### 4. 指标对比

首字等待与整轮等待分别影响可感知响应和任务完成，因此同时比较 FTT、TT、完整用量和输出。FTT 是 send 至首个非空可见正文事件，排除思考／状态；本批首次均为 snapshot，是服务层首段正文时间，不是 provider 原生 TTFT 或浏览器渲染。TT 到自然终态及提交完成。每组仅九个 turn，不报告 p95／p99；总 token 含全部阶段，reasoning 属于 output 子集。

| 指标 | A DeepSeek 前置决策 | B JEV＋改写器 | C Supervisor 直接判断 |
| --- | ---: | ---: | ---: |
| FTT 平均／中位（秒） | 6.099 / 4.994 | 8.886 / 7.416 | 7.713 / 6.872 |
| TT 平均／中位（秒） | 8.319 / 9.560 | 10.404 / 11.488 | 9.588 / 8.102 |
| 前置平均（秒） | 1.452 | 2.701 | 0 |
| 全部 input／output token | 230,188 / 8,144 | 251,037 / 9,602 | 299,718 / 11,508 |
| 全部 total token | 238,332 | 260,639 | 311,226 |
| Supervisor provider 请求数 | 24 | 27 | 31 |
| 主要意图行为通过 | 9/9 | 9/9 | 9/9 |
| mixed 检索前已公开回应 | 2/2 | 1/2 | 1/2 |
| Codex 逐条评阅 pass／partial／fail | 6 / 2 / 1 | 8 / 1 / 0 | 8 / 1 / 0 |

C 相比 B 的平均 FTT 减少 13.2%、平均 TT 减少 7.8%，总 token 增加 19.4%；相比 A，平均 TT 增加 15.2%、总 token 增加 30.6%。C 的 TT 中位数又比 A 低，不能说某一路每种 query 都快。前置 token 只占 A／B 总量约 2.5%／3.6%，后续重复携带工具和证据的请求才是本批主要消耗。DeepSeek 已报告的未缓存 input 分别为 33,692／28,807／32,948，费用还受缓存及供应商计价影响，不能按总 token 比例推算账单。

本批支持的判断是：省去一个前置调用能减少固定开销，却可能被后续循环抵消；JEV 的当前串行成本也没有带来可直接归因的质量优势。维持已切换的 Cloud JEV，保留 Direct 为候选，优先另行处理重复检索、相同 cursor 反复读取及单 Chunk 多次提交后的交付说明。本轮没有扩大为这些生产修复。整季、大索引、长对话、图片／回放、Query 子 Agent、并发、浏览器播放和完整账单仍未验证；本次结果不能直接宣布 C19 或全部 Chat 延迟问题已解决。


<a id="devlog-chat-model-context-compaction-20261113"></a>
## 2026-11-13：固定小窗口让 Chat 提前同步摘要，命中后多等数十秒

### 问题与现状

Cloud 的三条观看问答在获得候选后仍等待，已有诊断中同步摘要占整轮用时的 58%–63%。本地 `dev` 的 DeepAgents 同样先生成摘要再继续主模型请求，而模型 binding 与 runtime 的较小值让实际策略成为 64k／48k／24k。当前 DeepSeek Flash 的真实模型列表返回 1,048,576 context tokens；旧 64k 是应用声明，不能作为该模型的容量。本轮要先验证触发机制，再用同输入区分摘要等待与正常模型耗时，不能只把阈值放大后就宣布提速。

本地没有运行 SQL、ES 或 Chat 服务，默认模型又是 Kimi。为固定变量，我们在获得授权后只读取得三条请求前后的必要 checkpoint，在本机重建 DeltaChannel 消息和旧摘要，冻结“证据已返回、下一次模型调用之前”的真实消息边界。完整历史、图片和工具内容留在私有临时目录；仓库只保存脚本、配置、摘要指标与哈希。[设计与对照计划](../design/03-product-reassessment/chat-model-context-compaction-trd.md)绑定 [PR #144](https://github.com/owariband/Seekino/pull/144)，状态统一在工作台 `CHAT-COMPACT-01`。

### 方案候选

保留现有绝对 token 策略作为 A；B 在 Supervisor 模型绑定显式设置 `auto_compact_ratio: 0.85`，通过已有连接读取选中模型的 context size，按比例推导 trigger，并扣住本轮输出和安全预留。模型列表缺少能力字段时使用明确的 binding 声明，主备取较小容量；不把 runtime 默认 64k 再次合并回动态结果。省略 ratio 保留旧行为，便于回退与对照。

本轮保持 `high` 思考、8192 输出、4096 安全余量、24000 最近消息保留预算及字符控制，不同时改变模型、工具并发或摘要模型。选择显式比例入口，是为了让动态策略可单独开关，避免把未完成的性能验证扩散到其他 Query/Parse 和个人 BYOK 路径。该实现仍同步等待摘要；50% 后台 compact 不是本轮交付。

### 方案验证

新能力发现函数已通过真实 GET 读到 1M，动态 factory 实际策略为 1,048,576／891,289／24,000。主 Agent 运行相关 Gateway/SDK 测试 190 passed，配置测试 130 passed、3 项既有失败排除；这三项在干净 `git archive dev` 中独立复现，未修改无关断言。编译、diff 和三对完整 SDK 离线回放通过。

实验中发现额外 middleware 的位置可能落在 SDK 摘要之后，因此将观测点放在实际 SummarizationMiddleware 入口；请求哈希按 Gateway 可见的 OpenAI 消息、reasoning 与工具定义计算，排除框架随机生成的内部消息 ID。三对入口哈希一致，避免把已经压缩后的输入误记成压缩前输入。

随后完成 9 次真实生成：A 每例摘要加一次续推，B 每例一次续推。trace 核实全部为 Flash／high／8192，两组入口哈希逐一相同，9 次均完成、无重试。三个同步摘要分别阻塞 22.302／29.739／23.372 秒，均结束后才开始正常模型请求。当前脚本只执行 compact 与一次主模型续推，响应后在执行新业务工具前停止；原 Cloud system prompt 未记录，当前 prompt 从 dev 代码和冻结上下文重建，不称为逐字 Cloud 回放。完整 Chat、SQL／ES、HTTP／SSE／DOM、视频卡交付、近 891k 满窗与长期摘要质量均未验证。详细边界见[实验报告](../report/gateway/agent_model/chat-context-compaction-20261113/README.md)与[脱敏指标](../report/gateway/agent_model/chat-context-compaction-20261113/metrics.json)。

### 指标对比

本次首先关注命中证据后的模型等待，所以比较相同输入下摘要是否发生，并记录完整请求 token，避免把历史缩短或跳过工具当成收益。先前的本地替身仅用于冻结输入与验证触发条件；下表为相同输入的真实模型对照，统计 compact 加一次续推，不能和 Cloud 整轮秒数相减。

| 输入 | 压缩前完整输入估算（token） | A：摘要＋续推 | 其中摘要 | B：无摘要续推 | 时间减少 |
| --- | ---: | ---: | ---: | ---: | ---: |
| T01：桥上场景 | 49395 | 25.283 s | 22.302 s | 2.752 s | 89.12% |
| T02：拉手核验 | 48267 | 33.496 s | 29.739 s | 6.891 s | 79.43% |
| T03：17:36 抽帧 | 50152 | 25.702 s | 23.372 s | 5.297 s | 79.39% |

三例合计 84.481→14.940 秒，减少 69.541 秒／82.32%；摘要合计 75.414→0 秒，正常续推却从 9.016 增至 14.906 秒。单个摘要实际只释放约 10328／16518／20947 个完整输入估算 token；不能从 48k／24k 配置直接推定净回收。provider 对同一未压缩输入与压后正常请求的净差分别为 10157／15030／13091，口径与本地估算分列。

| 三例合计的 provider 用量 | A | B |
| --- | ---: | ---: |
| input token | 117635 | 114473 |
| output token | 15865 | 1437 |
| 其中 reasoning token | 9626 | 863 |
| cached input token | 48128 | 21504 |
| 未缓存 input token | 69507 | 92969 |

reasoning 属于 output，不能重复相加。B 的正常请求保留了更多上下文，模型耗时与未缓存输入均有增加，但省掉摘要后本轮净等待仍显著下降。未缓存输入增加 23462 token，未按实时单价或账单核算费用，不能把 token 总量减少视作费用同比减少。能力查询首次构建耗时 0.334 秒，在本次模型边界计时之外，随后由 factory 缓存。

本轮真实数据支持把提前同步摘要列为这些边界的主要等待原因，并支持保留动态模型窗口策略。六次正常续推均返回工具调用，参数 Schema 校验通过；T03 压缩组出现无法解析的 cursor，动态组 cursor 可解析且匹配冻结回执，T02 两组片段结束点却有 5 秒差异，不能宣布完整质量相同。样本各一对且先 A 后 B，缓存与决策存在差异，不报告 p95/p99 或 85% 最优结论。当前为实现、离线回归和选定真实模型边界验证完成；完整交付与近满窗质量待验收，未合入 dev、未部署 Cloud。

2026-11-14 上线跟进：`auto_compact_ratio: 0.85` 已随 main `8a86883f` 对应的 Cloud API 实际加载，日志为 context 1048576、trigger 891289、keep 24000；全局 `agent-runtime.yaml` 字节哈希未变。keep 是最近消息尾部目标，不是整段压缩后请求的大小。这里只确认配置和容量解析已接入生产，完整业务交付、近满窗质量、并发与长期延迟仍未验收，`CHAT-COMPACT-01` 保持 verifying。证据见[生产上线报告](../report/agent/chat/query-intent-jev-only-20261113/production-rollout-20261114.md)。

<a id="devlog-mobile-drawer-motion-20261112"></a>
## 2026-11-12：dialog瞬时关闭并卸载内容，手机导航缺少开合过渡

### 问题与现状

本地预览里，手机导航直接showModal/close，没有连续运动；关闭时React又立刻卸载抽屉内容，单加滑出CSS会出现空白面板。顶栏首轮加上的“文档”短文字也不符合期望：外面只要图标，展开导航内才需要文字。本轮明确撤销短标签验收，保留44px点击区域和可访问名称。

### 方案候选

再次请指定OpenRouter Claude Opus 5.5基于当前源码给mini设计，采用240ms左侧进入、180ms退出、遮罩同步淡变。延续项目原生菜单已有的starting-style和离散过渡写法，不引入新运行依赖。顾问的内容保留标志在无动画时可能不清理，我们按真实Animation.finished补齐立即清理、取消和快速重开的处理；手机账号区移除桌面专属固定ID，防止退出保留期间重复。顶栏删除短标签与闲置翻译，抽屉文字保持。

### 方案验证

76项相关单测、类型与构建通过。浏览器把实际CSS过渡暂停至半程，验证进入、退出的面板位置与遮罩，以及退出内容保留、结束卸载、快速重开、焦点/草稿、桌面账号ID和reduced-motion。新用例最初在首屏尚未稳定时evaluate点击失败；改用可观察的页面就绪条件和真实locator点击后，12项回归全部通过，未放宽运动断言。9场景布局对照也通过，4190本地预览已提供新构建。Safari、Firefox、iOS/Android真机与Cloud尚未验证。

### 指标对比

本轮影响手机导航的视觉连续性和操作收尾，因此看真实过渡时长、运动中间帧、退出内容与重开行为，不以单纯存在CSS声明代替效果。以下为390px视口、320px宽抽屉的隔离Chrome样本；时长不是延迟分布指标。

| 指标 | 修改前 | 本轮实测 |
| --- | --- | --- |
| 顶栏文档 | 图标+短文字 | 纯图标44×44px，抽屉内文字保留 |
| 进入/退出 | 即时切换，无对应过渡 | 240ms / 180ms |
| 面板中间帧X位置 | 无 | 进入-21.0893px，退出-103.941px，均处于-320和0之间 |
| 同次遮罩采样alpha | 即时切到0.35 | 进入0.325、退出0.235 |
| 退出内容 | 立即卸载 | 过渡期间存在、结束后卸载；快速重开保留 |
| 运行依赖与接口 | — | 无新增；本次设计咨询23,772 tokens、$0.222 |

2026-11-12正式发布补充：本地预览已获确认，[PR #135](https://github.com/owariband/Seekino/pull/135)以main单提交`aeb5e0d5`仅交付三个运行文件。main锁文件下77项相关单测、12项浏览器用例、9场景布局与发布树检查通过；18:24（UTC+8）只更新Web，另外五项服务的容器与启动时间保持。公网Chrome真实13集、五种宽度的入口、缩略图与选集护栏通过，390px列表仍为1080.44px；实际240ms进入/180ms退出、遮罩与reduced-motion通过，无模型请求。首次取证过早且监听混入其他系列预取，保留记录后修正验收脚本，再跑同样场景通过，没有改产品。证据在`outputs/verification/mobile-main-20261112/`及`outputs/ops/cloud-runtime/mobile-navigation-20261112/`，Safari、Firefox和实体手机仍未实测。

证据支持采用原生CSS过渡与内容保留，实际手感仍由本地预览和后续真机评审。保留[顾问原始输出](../report/web/mobile-docs-episodes-20261112/opus-motion-design.md)、[实际帧记录](../report/web/mobile-docs-episodes-20261112/motion-results.json)与[当前报告](../report/web/mobile-docs-episodes-20261112/README.md#icon-and-drawer-motion)，状态见[工作台](workbench.html)。

<a id="devlog-mobile-docs-episodes-20261112"></a>
## 2026-11-12：手机隐藏文档并放大全宽选集，初次引导与连续浏览困难

### 问题与现状

手机首次访问时，菜单里虽然有使用文档，顶栏却只有菜单、字标和搜索。我们核对发现，760px 下的通用规则把文档链接与其他图标一起隐藏了；既有文档中的手机验收结论不能证明当前构建的首屏入口可见。选集也只在480px下切成单列，每张16:9预览仍占满整行。相同13集样本在390px下需要3342.20px列表高度，600px窗口只能完整看到2集。

### 方案候选

按本次约定，把六张参考截图与必要源码交给OpenRouter Claude Opus 5.5，要求mini源码指导，再交由DS Flash实施。采用现有顶栏链接的独立可见样式和既有选集DOM的CSS grid横向布局，保留青瓷色板、Hero与桌面网格。源码复核后保留原可访问名称，补充短标签翻译；没有采用顾问建议的更小角标字号，而是把EP、播放提示和时长分放小图的三个角。无需新增导航组件、选集组件、接口或依赖。

### 方案验证

以同一production构建方式、Chrome 157.0.8103.51、相同字体和13集隔离样本比较修改前后；9种宽度/语言/主题组合都采集尺寸与截图，所有API经过测试拦截。主Agent复核源码、最终diff和代表性截图，运行76项相关单测、类型检查、构建与8项定向浏览器回归，均通过。桌面761px、1280px的列数、列表总高与条目尺寸逐项等于基线。未运行全量套件，也未验证Cloud实际素材、媒体播放、Safari或iOS/Android真机；服务未重启或发布。

### 指标对比

这次影响的是首次访客找说明和连续选集的成本，因此选择顶栏入口、每集高度、列表总高与固定窗口可容纳的完整条目数作为结果指标，以横向溢出和桌面尺寸作护栏。以下为390px中文浅色、13集固定输入；600px只指列表窗口，不含Hero、列表标题或浏览器工具栏。

| 指标 | 修改前 | 修改后 | 收益与代价 |
| --- | --- | --- | --- |
| 顶栏文档 | 隐藏 | 文字直接可见，点击区域69.52×44px | 少一次展开菜单 |
| 单集高度 | 227.48–254.33px | 70.19px | 小图让标题成为主要浏览线索 |
| 13集总高 | 3342.20px | 1080.44px | 减少67.67% |
| 600px列表窗口完整条目 | 2集 | 7集 | 连续比较更多标题 |
| 新增运行依赖、API或持久化 | 0 | 0 | 生产修改仅4个前端文件 |
| 设计咨询费用 | 不适用 | OpenRouter报告$0.42644，两次共66,938 tokens | 首次输出被截断，第二次补完整mini patch；不是产品运行成本 |

局部浏览器证据支持采用紧凑行与首屏文档入口；缩略图变小是获取密度的明确取舍，真实素材上的主观舒适程度仍待评审。设计、源码指导、截图与原始尺寸见[报告](../report/web/mobile-docs-episodes-20261112/README.md)、[TRD](../design/03-product-reassessment/mobile-docs-episodes-trd.md)；当前执行状态见[工作台](workbench.html) `MOBILE-UI-01`。

<a id="devlog-shared-hero-20261112"></a>
## 2026-11-12：Hero 独立绿黑蒙版使夜间过渡脱离页面画布

### 问题与现状

更深夜间候选已接入，但首页大图底部仍有绿色过渡。原实现只同步了最底部终点，Hero 固定底色 `#10251f` 和 `rgb(5 16 13 / ...)` 遮罩没有跟随 `#0d1110` 画布；系列页有同一问题。两页在两种宽度下的基线均确认底色不等。

### 方案候选

共享一个 `--canvas-night`，由 canvas 和三个 Hero 颜色角色消费。页面模块保留各自透明度与几何布局，只消费共享颜色；系列页去掉重复日间覆盖。维持已选六项色值与原图色彩，白天保留原来的深色承托。不增加业务组件或配置。

### 方案验证

生产构建和既有主题渐变 / 减弱动态效果用例通过。真实首页和系列页在 390px / 1440px、日夜共 8 状态采图；独立浏览器隐藏封面与内容做 UI 蒙版探针，验证夜间所有像素都与画布相同，且白天未出现可见变化。探针不进入产品。命令、JSON 和图片在 `outputs/verification/hero-background-20261112/`，设计沿用[主 TRD](../design/03-product-reassessment/restore-celadon-palette-trd.md)。

2026-11-12 本地 review 确认后，[PR #133](https://github.com/owariband/Seekino/pull/133) 以 1 个提交、4 个 CSS 合入 main `dd4ed49c`。17:36（UTC+8）仅更新生产 Web，镜像 50 文件和 HTTPS 6 资源哈希通过；公网 8 状态无脚本或资源错误，4 个隔离夜间探针最大通道差为 0。手机首页的非 Hero 浮动引导卡仅在探针浏览器排除，原取样保留。其他 5 个服务的容器与启动时间保持，旧镜像和回滚入口保留。发布及公网证据在 `outputs/ops/cloud-runtime/palette-reviewed-20261112/` 与 `outputs/verification/palette-main-20261112/`；本记录只维护在 dev。Safari 与实体手机未实测。

### 指标对比

本次看衔接与回归，不涉及模型 token 或媒体处理成本。夜间 Hero 底色由 `#10251f` 统一为画布 `#0d1110`；4 个夜间探针对画布的全图最大通道差均为 0。4 个白天探针前后最大通道差为 1/255，符合事先设定的量化容差。3 个 CSS 统一颜色来源，媒体、布局与交互未改；[PR #132](https://github.com/owariband/Seekino/pull/132) 接入 dev local，主观 review 与 main 发布继续由[工作台](workbench.html)跟踪。


<a id="devlog-deeper-night-20261112"></a>
## 2026-11-12：夜间灰绿黑位偏浅，选定色块需要接入实际页面

### 问题与现状

全站青瓷恢复后，夜间 `#121816` 的灰绿黑位仍偏浅；中性纯黑也未满足实际观感。对照里选定了更深、配套文字更柔和的中间候选，需要把六项色值接到真实页面，而非继续只讨论色块。此前 Opus 咨询只转述了原话，没有图片，不能作为页面视觉评审。

### 方案候选

只替换共享色板的六个夜间端点，保留白天和未选中的其他 token。首页底部渐变改用既有 canvas，避免接回旧底色。保留字体、布局、动效、媒体颜色和接口，不根据看图意见另换整套方案。继续维护同一[配色主 TRD](../design/03-product-reassessment/restore-celadon-palette-trd.md)，首提交只修订设计。

### 方案验证

生产构建通过，390px / 1440px、日夜三页共 12 状态的实际色值通过，其他全局 token 与白天端点一致；既有首页主题渐变及减弱动态效果用例通过。Claude Opus 5.5 实际接收两张匿名空态截图并描述图中具体元素，确认背景更深、输入区仍有层次；建议低亮度下留意标签边界，并明确未可靠分辨文字色差。模型意见是观察，实际舒适度由用户 review。输入数量、图像摘要、结果与精确色值保存于 `outputs/verification/night-palette-candidate-20261112/`，不上传账号、会话、模型配置或媒体。

### 指标对比

本轮看可见配色、层次及白天不变，模型耗时与业务 token 不属于收益指标。canvas 从 `#121816` 改为 `#0d1110`，surface / raised / muted 改为 `#171c1a` / `#202624` / `#29312e`，主 / 次文字为 `#dde5e1` / `#a7b5ae`；运行代码只有两个 CSS 的七行替换。低亮度与长时间观看的主观感受仍待 review，旧发布 #128 转草稿，执行状态以[工作台](workbench.html)为准。


<a id="devlog-celadon-palette-20261112"></a>
## 2026-11-12：字体改版连带替换整套色板，原有青瓷背景消失

### 问题与现状

Apple 式视觉刷新以字体和界面质感为出发点，同时将全站灰绿色背景换成中性灰白／纯黑。11 月 10 日的 `cee43f96` 和 PR #90 引入颜色替换，随后随 #93 进入 main；11 月 12 日要求恢复原有配色。影响范围包括页面画布、面板、文字、顶栏及首页／系列页遮罩，不能只改一个背景色。问题编号 WEB-PALETTE-01，[原始改版](../design/03-product-reassessment/apple-style-refresh-trd.md)保留当时方案和代价。

### 方案候选

从 `cee43f96^` 恢复颜色与背景声明，继续使用既有色板和 `--night-mix`。保留字体、字号、布局、圆角、动效、菜单与后续功能；整体 revert #90 会带走这些改进，因此未采用。代码集中在 4 个既有 CSS 文件，不增加主题机制或额外配置。

### 方案验证

生产构建与 2 项主题单测通过；现有首页封面同步渐变及减弱动态效果浏览器用例通过。Chrome 隔离 fixture 验证首页、系列页、助手、设置页的日夜主题，覆盖 390px 和 1440px，共 16 个页面状态，画布、顶栏、卡片、文字和 Hero 精确色值通过，保存 16 张截图和 4 份计算样式 JSON。对 CSS diff 排除配色声明后，其余内容相同。证据路径、命令与失败的临时脚本口径修正见[恢复 TRD](../design/03-product-reassessment/restore-celadon-palette-trd.md)。未调用真实模型、写业务数据或验证远端部署。

### 指标对比

本次衡量用户能直接看到的大面积配色和既有交互保留情况，不涉及模型耗时或 token。白天画布从 `#f5f5f7` 恢复为 `#e4eae5`，黑夜从 `#000000` 恢复为 `#121816`；Hero 从 `#0b0b0c` 恢复为 `#10251f`。代价是恢复原有色彩氛围，同时保留新字体及动效。实现与本地验证通过，main 发布和真实环境加载分别记录，[PR #127](https://github.com/owariband/Seekino/pull/127) 跟踪开发交付，[发布 PR #128](https://github.com/owariband/Seekino/pull/128) 只含 4 个 CSS，发布构建与 release-files 通过；状态以[工作台](workbench.html)为准。

<a id="devlog-chat-frontend-performance-20261112"></a>
## 2026-11-12：状态更新重跑历史 Markdown，放大聊天输入与流式卡顿

### 问题与现状

聊天输入、思考和正文更新都经过同一个页面。20 条历史回答下，三种更新各执行 20 个 Markdown；回答已完成但 POST 尚未关闭时，又因没有 PROCESSING 消息而重新显示连接中，误唤醒 Kino。我们在当前 dev `1adac5d3` 重测了这两条路径，未把旧版本的截图或大载荷数字直接当作本轮根因证据。

### 方案候选

CSS 过渡不能减少 Markdown 解析，因此先隔离消息和文本块，稳定 Context；连接提示改看受理状态，保留收尾期间的发送守卫。滚动按帧合并并观察实际高度，用户上滚后停止跟随。旧请求的对账使用既有幂等 key 核验身份，避免新请求结束后旧回调又写回。没有缓存不完整的媒体字段，也没有增加 delta 缓冲、Markdown 分段或 Kino 引擎改写。实现由 OpenCode DeepSeek Flash 完成，主 Agent 复核并执行验证，全部留在 [PR #126](https://github.com/owariband/Seekino/pull/126)。

### 方案验证

以相同依赖和固定消息比较基线与实现 `1392bfa8`。组件计数另用 jsdom；生产构建在 Chrome 157、1440 × 900、4 倍 CPU 降速下，串行回放 1/20/60 条历史、30 次输入及 100 个独立 HTTP SSE 增量。658 项前端测试、类型与构建通过，三个回放场景的终态、发送禁用、滚动和增量观察断言通过。现有浏览器用例 6 项通过、1 项公开范围布局断言失败；未修改基线也以相同坐标失败，保留该结果。条件、复跑和原始摘要见[验收报告](../report/web/chat-frontend-performance-20261112.md)。

同日启动本机生产构建与同版 API，接入已有开发库做真实聊天冒烟。原默认 Kimi 额度耗尽，辅助 DeepSeek 选项的 256 token 预算又截断了回答；临时聊天绑定启用 DeepSeek Flash 流式并设 8192 token 上限，保留原配置文件及查询改写预算。随后一条短问题收到 100 个正文增量、正常完成，终态没有残留连接提示或停止按钮，页面无 JS 异常。该单次冒烟不加入隔离性能对照，也不作为线上延迟或质量结论。

13:43（UTC+8）按上线要求，从当前线上 main `49ea0590` 仅应用三个聊天运行文件，发布独立前端补丁镜像。发布候选的 132 项聊天回归、类型、构建、发布树及三个回放场景通过。公网文件哈希匹配，两轮游客真实回答分别收到 42 / 8 个正文增量并完成，连接提示正常消失，Kino 回到 sleep，页面无 JS 异常。旧镜像和回滚命令保留，API 容器与模型配置保持原样；main 未推送，仍沿用 #126，后续正式 main 发布需纳入同一补丁。

### 指标对比

问题随历史文本增长而放大，因此同时记录解析次数、交互观察时间和显示帧间隔；这些数据不代替真实设备的物理绘制或供应商首字。20 条历史的输入 / 思考 / 单消息更新，Markdown 次数从 20/20/20 降到 0/0/1。60 条历史下，输入观察 p95 从 38.6 ms 降到 16.0 ms，SSE 到 DOM 观察 p95 从 38.8 ms 降到 18.4 ms，流式帧间隔 p95 从 50.0 ms 降到 16.7 ms。1 条历史输入 p95 从 16.6 ms 变为 16.9 ms，没有测出收益；两版均未记录到本轮窗口内超过 50 ms 的 long task。

采用这组局部修复，收益是长历史更新不再反复解析全部文本，终态也不倒退为连接中；代价是局部尺寸观察与缓存边界，Search JS gzip 增加约 0.44 KB，无新增依赖。本轮未调用业务模型，不对 token、费用或回答质量作实测结论。云端未部署，真实网络、媒体或 trace 很大的历史、长会话侧栏及真实手机仍待验收，执行状态统一见[工作台](workbench.html) `CHAT-PERF-01`。

<a id="devlog-watch-theme-20261109"></a>
## 2026-11-09：页面瞬间换色而封面亮度固定，首页切换明暗生硬

### 问题与现状

观看首页的大图紧挨顶栏与系列列表。原先切到黑夜时，两块背景立即变暗，视频画面仍和白天一样亮。相同素材的逐帧取样也只得到首尾两种页面颜色。

### 方案候选

单独给顶栏加过渡仍会留下固定亮度的大图。我们让画布、文字、推荐区底部渐变和两种首页封面共用一个进度，浏览器负责连续点击时的反向动画。封面亮度只作用在海报或预览帧外层。

### 方案验证

用本机 HTTP API 和真实资料库副本，在桌面和手机宽度的 Chrome 检查顶栏、移动导航、设置与播放页；减弱动态效果下额外核对换色第一帧。固定素材、采样方法和验证边界见[主题切换 TRD](../design/03-product-reassessment/theme-transition-trd.md)。

### 指标对比

问题出现在浏览器绘制阶段，因此观察页面中间色、封面中间亮度和已解码媒体的请求。桌面双向切换从各 0 个中间值变为画布 20 个、封面 21 个；两张封面新增请求仍为 0。采用 360 ms、夜间亮度 84% 的组合交付视觉 review。真实手机和生产流量尚未验证。

<a id="devlog-frame-link-lease-20261107"></a>
## 2026-11-07：逐帧续租放大 chunk 媒体交付的行锁开销

### 问题与现状

MyGO 第 3 集的一次典型理解请求包含 198 张帧。把已抽好的帧和音频硬链接到 worker 目录时，每个文件都调用了会执行 MySQL 续租的 `check_active()`。基线实测，同一批媒体锁了整集行和块行各 200 次。

### 方案候选

保留清单就绪后的第一次检查，把循环内的检查移到最后一个硬链接成功后。定时心跳维持租约，交付前的核验能发现链接期间发生的暂停。两次检查之间，旧 worker 最多继续完成当前批次的本地链接。

### 方案验证

在独立 MySQL 中交替运行改前和改后代码，各五轮。每次核对帧顺序、时间戳与源文件。同一批最后一个文件创建后，另开事务用正式暂停接口撤销租约。旧版五次都交出了临时媒体，新版五次均在交付前抛出失租异常，已创建的临时链接被清理。[验证记录](../design/03-product-reassessment/parse-media-link-lease-trd.md)

### 指标对比

198 帧加音频的两类行锁从每轮各 200 次降为各 2 次，SQL 从 566–587 条降为 6 条，单块准备好到交付的中位数从 174.316 ms 降为 42.450 ms。518 项相关回归与 31 项真实 MySQL 用例通过。11 月 8 日使用合并版单跑 MyGO 第 3 集，14 分 58.684 秒可检索，562 个事件全部对上。旧版 54 分 47.661 秒来自四集并跑，单块交付的增益按上面的同输入对照计。[整集实测](../report/server/mq/parse-ready-dispatch/animation.md#dev-ep03-reruns) · [逐轮数据](../report/server/service/frame-link-lease-checks-20261107.jsonl)

<a id="devlog-mygo-stream-lock-20261107"></a>
## 2026-11-07：逐个 SSE 续租和失效流占着 refine 槽位，拉长动画解析

### 问题与现状

MyGO 第 4 集单跑曾用 14 分 08 秒。11 月 7 日四集并跑时，第 3 集从提交到可检索用时 54 分 48 秒，其中最后一次 refine 到完成只有约 2 分 30 秒。直接原因之一是模型多发一个 SSE 事件，worker 就再次锁父行、锁子行尝试续租。四集共约 143 万条子租约 UPDATE。根本原因是把随每个输出事件调用的本地取消检查，绑定到了需要事务的执行权校验。另一处发生在窗口改版时，已取消的模型读取还可能占着工作线程。

### 方案候选

保留 worker 的周期续租、模型准入和权威结果提交。普通流回调查询内存取消标志。调度按已提交的位图和成员优先取重叠少的 refine 窗口，已绑定的输入快照在本租约内复用，晚来的计时回执只读版本。改变轮询周期、并发上限或增加草稿表都不能解除逐事件进入事务的绑定。失效的 HTTP/1 连接复用已有的 socket 唤醒逻辑，完成取消之后才允许同一请求被替换。

### 方案验证

先用已录制的两个第 3 集请求和隔离 MySQL 交替回放三轮，比对输出哈希和实际 SQL。再在本地 HTTP、HTTPS 上等首事件到达并确实开始读下一块后取消。独立实跑使用相同源文件、模型与 3 FPS。从零提交 24 个理解成果花了 5 分 03 秒。模型随后出现 500 和断连，保留同一任务及成果续跑一次后仍失败。合入当前 dev 后，1,116 个相关回归与 30 个真实 MySQL 用例通过。[逐项证据](../report/server/mq/parse-ready-dispatch/animation.md)

### 指标对比

同样 9,071 个事件，父行加锁查询从 9,073 降为 0，流控制 SQL 从每轮 23,738–24,427 条降为 0，最终正文相同。已取消的阻塞读取从约 3.95 秒降到本机实测 0.2 毫秒。实跑峰值达到配置的 10 个 understand、10 个 refine、1 个索引。旧同集 54 分 47.661 秒成功，新同集 31 分 09.885 秒失败，未达到 20 分钟整集完成目标。15/22 个窗口、6/24 个当前版本索引完成，已发布的 139 个事件 ID 全部相符。已知模型用量估价约 ¥1.18，49 个请求缺计费数据。四集并跑下新代码的整集用时仍未实测。[计数与费用](../report/server/mq/parse-ready-dispatch/animation-results.json)

<a id="devlog-parse-ready-dispatch-20261107"></a>
## 2026-11-07：已就绪的解析任务重新抢父锁，索引空槽等到下一轮

### 问题与现状

micrograd v5 在最后一个 refine 完成后又跑了约 39 分钟。直接原因有两处。已就绪的索引在父任务正被另一个 worker 短暂占用时立即跳过，空位等到下一次派发。已提交一个块后，收尾还反复拉取整集约 102 MB 的 embedding 缓存。根本原因是成果事务已经确定哪个窗口齐了、哪些块能进入索引，协调器收到的只有整集唤醒信号，调度与恢复共同走了全量重算路径。历史 4,520 次索引模型调用累计约 191 秒，换算成整集实际时长还需要考虑并发和数据库等待。

### 方案候选

提高并发上限仍会遇到同一父行。缩短重试间隔会产生更多空请求。我们保留 MySQL 的任务结果、租约、版本和跨消费者容量，只把日常派发改成按提交更新内存状态。理解提交开放相应批次并更新覆盖窗口的位图，refine 提交给出精确可索引的块。索引按内容版本收尾，暂停、失败或接管后从持久状态恢复。第一版仍跳过忙父锁，12 块冷索引从 45.018 秒变为 53.154 秒。加入最多一秒的有界等锁后，排在模型写入之后的领取能在锁释放时继续。连接的原设置在成功和超时两条路径都恢复。

### 方案验证

用真实 MySQL 测六个消费者争夺独立的 10 路名额、锁超时、回滚和租约接管。另用相同的 micrograd 已完成数据交替读五轮，逐块核对状态投影。索引试点从空缓存和新的 ES 物理索引开始，只复用已经校验的正文。前 12 块实际编码 420 次，双方均用 21,246 个输入 token，两次 ES 的 12 个块和 224 个事件的文本、时间一致，420 份向量逐元素相同。单次请求平均从 27.06 ms 增至 68.97 ms，整批仍更早完成。完整 146 块另做独立索引试点。源码、样本口径、负结果及测试边界见 [TRD](../design/03-product-reassessment/parse-ready-dispatch-trd.md) 和 [实验记录](../report/server/mq/parse-ready-dispatch/README.md)。

### 指标对比

领取次数衡量重复查找，SQL 读耗时衡量整集收尾的成本，真实索引时间和当前版本的 ES 文档共同衡量用户需要等待多久、结果能否检索。

| 口径 | 改前 | 改后 |
| --- | ---: | ---: |
| 固定 146 块、144 窗口的候选行次数 | 22,238 | 436，领取数相同 |
| 完成集读调度状态，中位数 | 1442.57 ms | 4.49 ms |
| 同 12 块冷索引时间、数据库并发峰值 | 44.751 秒、4 | 17.642 秒、10 |
| 146 块冷索引 | 同条件全量基线未测 | 347.069 / 332.441 秒，146 块、2,307 个事件可见 |
| 含 ASR、understand、refine 的整集实际时长 | 90:04.884 | 待测 |

采用就绪任务按 ID 派发与小范围持久校验。代价是进程需要维护每集的成员关系和就绪集合，漏通知由定期对账恢复。12 块试点实际用时减少约 61%。整集上游模型调用、费用及是否达到 60 分钟，仍需相同配置的新解析任务衡量。

<a id="devlog-management-workbench-20261103"></a>
## 2026-11-03：看板缺少里程碑与验收门槛，无法判断课程闭环能否按期交付

### 问题与现状

课程学习闭环要在 11-05 验收，模型预算也很紧。看板已经集中了卡片，但回答不了“周四能不能交付、卡在哪里、先做什么”：Kimi 工作区里最新的 revision 4 有 76 张卡，优先级全部未设定，没有截止日、阻塞关系、验收门槛和预算字段。检索与学习路径用例全部待测、观看追问 Q01–Q03 与 RT07 未通过，这些只写在课程 QA 分支的报告里。revision 4 还把 50 张卡改成 DONE，其中 C21、C22、C23 的正文仍是“状态：TODO”，PR-18 等标签仍是“待验收”；只有三列状态时，“已实现、未验收”无处安放。revision 4 位于仓库外，只读仓库的 Agent 看到的仍是 revision 2。

### 方案候选

只给卡片补优先级，仍要翻报告才能判断能否放行。另建一份里程碑文档，又会出现第二个状态来源。最终选择在同一个 HTML 里升级为管理工作台：概览展示里程碑承诺、指标、课程闭环地图和按截止日分组的紧急事项，门槛视图逐条列出用例结果与证据，看板增加 VERIFYING 状态。门槛结果是引用报告的验收事实，不从卡片状态推导；revision 4 的矛盾状态只列为警告，不擅自改判。代价是数据从 schemaVersion 1 升到 2，入口改名为 `workbench.html`，文档链接需要同步。

### 方案验证

先把 revision 4 原样提交（`940ed941`），再用可重复执行的 [build_data.py](../report/docs/dev/workbench/build_data.py) 生成 revision 5：76 张卡全部保留，只有 7 张带“待验收”标签的 DONE 卡迁入 VERIFYING，正文、来源和链接没有改；新增 MOD-LOOP、LOOP-01 至 LOOP-09、C25、C28 与 PM-02。17 条门槛逐条对照 PR #24 在 11-03 的报告与 GPT v11 持久成果核对。Chrome 在 1440×900 与 375×812 下 36 项检查通过，覆盖三个视图、指标与数据一致、阻塞提示、四列看板、门槛筛选、旧草稿隔离、只读与离线。[验收记录](../report/docs/dev/workbench/README.md)。没有调用模型，也没有重跑业务验收。

### 指标对比

这里看的是管理信息能否直接支持放行判断，因此对比字段覆盖和数据一致性，不报告效率提升。revision 4 中里程碑 P0 任务为 0、门槛不在看板；revision 5 有 14 张 P0 任务，截止日 14/14，除课程 QA 本身外都关联门槛或阻塞关系。门槛 17 条：通过 3、未通过 4、待测 10，均有证据或待测说明。状态一致性警告 37 条，大多是 revision 4 批量改为 DONE 的卡，需要逐张核对。课程进度与费用是 11-03 快照，页面不会自动刷新；长期管理效率与查找耗时未测。

<a id="devlog-parse-task-query-recovery-20261103"></a>
## 2026-11-03：JSON 排序使任务不可读并停止 Consumer，原成果需要原地恢复

### 问题与现状

长课程 v11 已保存 117 份理解，但任务 GET 500、Consumer 停止，停在 106 Refine 和 96 个索引 Chunk。最初已确认完整任务行排序报 1038，Consumer 只保留异常类型。接手后先保留成果摘要并同步 #18，再补日志恢复同任务：实际在 `_parent_candidates` 报 1038，即使 SELECT id，JSON WHERE 条件仍进入 filesort。同库带排序 3/3 失败、移除排序 3/3 成功，独立 1 MiB JSON 用例也使原 `claim_video` 失败。

### 方案候选

单独提高 sort buffer 不能消除记录增长造成的脆弱性。采用 Repository 列表先分页 ID 再读正文、prefix 轻量投影；Queue 在 Python 对原候选集的标量排序，维持原容量优先、到期顺序及轮转。没有更换存储或加吞错重试，原事务和租约门禁继续决定领取。代价是列表增加一次 ID 查询、Queue 承担轻量排序，完整统计正文读取仍留在 B13 后续优化。

### 方案验证

独立 MySQL 8.4.13 测试库固定 256 KiB sort buffer，1 MiB JSON 回归在原实现报 1038，修复后通过。大 JSON/Queue/并发 195 项，扩展非 API 331 项及 API 119 项，共 645 项分组去重通过。首次扩展的 104 个失败都源于 dev 既有测试替身缺 max_query_chars，基线复现后补齐三处字段；未改 Chat 产品逻辑。原隔离 API 5212 正常交接，诊断进程19161取得完整异常，修复后19479运行健康。正式详情和列表各5次200；原 v11持续提交新Refine/索引，音频命中持久缓存。原始证据见[验收报告](../report/server/parse-task-query-recovery-20261103.md)。

### 指标对比

本次选择查询成功率、Consumer 健康和持久成果身份作为结果/护栏，因为它们直接回答任务能否看见并继续。13:46:48 的同任务快照显示 Refine 106→109、索引96→99、Event 1,528→1,602；旧117个Chunk ID和106份Refine保留，新Refine更新的3份Chunk均递增版本，音频与冻结配置摘要不变，新增ASR/diarization为0。HTTP各5/5成功，但同期有解析与测试负载，不以小样本延迟声称提速或p95/p99改善；恢复产生正常Refine/index调用，未将它们算作零成本。采用修复用于隔离试点，整课终态、内容质量、完整耗时和产品问答仍未验收，PR尚未合入dev，无主开发/生产部署或数据迁移。

<a id="devlog-pr18-scope-handoff-20261103"></a>
## 2026-11-03：大任务 JSON 查询失败，后端修复与解析成果交付分开跟进

### 问题与现状

长任务的模型调用与执行计时累积在 detail，任务查询携带完整 JSON 排序后稳定触发 MySQL 1038。Consumer 同时停止并报告 OperationalError，完整根因尚待定位。把后端故障、性能、内容保真及问答全部继续放入 #18，会使已验证的 ASR 恢复与 Agent 修复没有清晰交付点。

### 方案候选

按明确分工，#18 收口于已经实现并验证的音频成果恢复、Mac 转写／分组、Agent 工具／Prompt、直接 JSON Refine 和请求控制；传统后端故障单独建立 Draft #30。性能与产品 QA 保持独立验收，不删除旧指标或把缺口标成成功。

### 方案验证

只读核对 v11 的数据库正文、版本及音频摘要，保存[交接 manifest 与运行位置](../report/server/pr18-scope-handoff-20261103.md)。新 PR 首个提交只有六阶段 TRD，明确依赖 #18；没有改模型、重启 API、写入业务数据或合并分支。

随后获准合并 #18：整合 dev 737f6d7b，保留双方文档及 Chat 增量、首 SSE 期限／取消控制；后端 800 passed / 1 skipped（可选 MySQL 未配置），前端 typecheck 与 64 项通过。没有调用真实模型、重启服务或改写课程数据；分支共用数据的配置和进程交接约束已补入[交接记录](../report/server/pr18-scope-handoff-20261103.md#11-03-合并授权后的整合与交接)。

### 指标对比

当前117份Understanding、106个Refine、96个Indexed Chunk与1,528条Event投影保留，音频摘要与提交回执一致。原全行查询5/5失败、轻量投影5/5成功；它证明查询方向可改，未证明 Consumer 根因。Git合并不修改业务存储，新修复须继续同 task/version，新增ASR与分组为0。当前Consumer仍failed，交接完成不等于解析恢复或整课验收完成。

<a id="devlog-asr-content-fidelity-20261103"></a>
## 2026-11-03：合法 JSON 未保留完整对白及对应时间，影响原话检索与回看

### 问题与现状

Flash v11全部117块Understanding已完成，当前95/115 Refine、87/117索引。逐块核对发现第10／25／60块已索引却只有ACTION概述，输入分别有24／23／21条ASR；第53块把合并后的文字套进更早cue时间，出现相对ASR提前21.04秒的对白。结构合法和范围允许都不能证明文字与时间对应。

### 方案候选

本轮选择只读关联任务账本、持久执行计时、真实出站、输入ASR与当前正文，避免用总体中位数或账户消费代替逐块事实。Refine按相邻三块共享区间独立列账，不把同一费用分摊三遍；没有切换模型或新增推理对照。

### 方案验证

319个实际出站均deepseek-flash／reasoning.effort=none／stream=true，250个完整返回模型一致；不是low。117份当前正文通过结构及真实授权范围检查，0空timeline；首份带图输出12块无对白，后续9块补回，3块仍缺。第53块原始模型响应已经错配，数据库version1未改正文。抽查7张原片帧，主要主题有依据，仍见wei／weigh和v2.py／bigram.py细节错误。没有完整回听或人工金标。[明细与证据](../report/gateway/deepseek-flash-chunk-audit-20261103.md)。

### 指标对比

已有usage估算¥31.26219472，其中Understanding ¥25.21579224、Refine ¥6.04640248；69条未知不能记零。Understanding成功中位31.793秒（117块），Refine成功中位40.514秒（95区间）；失败／取消与同任务前几次恢复另列，不累计并行耗时冒充整课墙钟。该成本尚非最终单集账单，当前只证明概念内容可用，原话覆盖与时间可靠性未达标。下一步应使用这些固定失败样本验证内容保真，不能仅凭换成low推定问题解决。

<a id="devlog-whole-video-dialogue-gate-20261103"></a>
## 2026-11-03：整片 ASR 输入与 Understanding 的旧时间门禁冲突，中止课程解析

### 问题与现状

全片ASR对白允许跨Chunk的规则此前已决定，但只接到了Refine／Prefix，Understanding的专属Prompt、公共Prompt、宿主视觉补充、Canvas与数据库提交仍限定整个事件在Chunk内。Flash v11的sequence31保留输入cue末端1920300，旧门禁却要求不超过1920000；这300ms来自原始ASR，不是模型杜撰。先前准备要求模型改回Chunk内的方向已撤回，不能靠错误反馈延续矛盾规则。

### 方案候选

容忍固定300ms、裁剪对白、跳过门禁都没有执行。选择落实已经确定的完整对白合同：Server从冻结ASR scope和原片时长提供dialogue_bounds，Prompt明确默认信任完整cue，Understanding／Canvas与独立数据库校验采用同一范围。视觉事件仍按画面授权；超出原片的对白仍拒绝。真正的结构／时间错误保留候选和位置，使用原有有界纠错。

### 方案验证

602项Agent、宿主、事务、ASR、实时理解和Engine回归通过：完整cue可以跨Chunk经过Canvas并落库，原文／时间不改；视觉越界、原片越界及旧租约拒绝。代码9b0eb280已加载原worktree API，正式retry同一v11，保留31理解／28Refine／28索引和音频成果。11:29 CST真实核对：sequence31首次新输出原样保留[1917740,1920300)，没有因这300ms再发纠错；MySQL正文version=3、timeline_index=9保留同一时间，ES已索引并匹配同一task／chunk／version／timeline_index。实际出站Prompt包含整片对白规则且没有旧全事件Chunk限制。[持续运行报告](../report/gateway/deepseek-flash-parse-20261103.md)。

### 指标对比

衡量本问题应看同一cue是否原样提交以及是否多发模型修正，而不是只看测试数量。修复前输入正确末端1920300仍使整课停止；修复后相同真实cue原样提交、索引身份匹配且新增修正0；没有通过裁剪时间或补写数据库取得成功。此前纯排序已复用Refine的稳定排序，三份逐字相同真实候选均仅排序通过。Flash已知用量继续按同一任务累计，各次失败、网络迁移和恢复分段保留，离线等待不算模型耗时。当前未完成整课和人工准确率验收，不能宣称整体提速或最终单集价格。

<a id="devlog-kanban-repository-source-20261102"></a>

## 2026-11-02：浏览器草稿与下载副本造成项目状态来源不唯一

### 问题与现状

初版看板用浏览器编辑、localStorage 草稿和完整 HTML 下载保存修改。页面虽声明以仓库为准，却允许高 revision 草稿覆盖文件内容，且“保存 HTML”容易让使用者理解为需要各自保存看板副本。项目需要的是同一份跨模块、需求和任务的状态入口，个人副本流程增加了维护来源和判断成本。

### 方案候选

直接复用已有仓库与 Agent 工作方式：由 Agent 更新 `docs/dev/kanban.html`，随需求通过分支和 PR 集成；页面提供搜索、分类、类型筛选、详情和资料跳转。移除新增/编辑、拖动改状态、保存、导入/导出、未保存提示和浏览器草稿读取。旧草稿不再参与展示，也不擅自删除；不为这个需求引入文件写入服务或另一套数据库。

### 方案验证

Chrome 在 1440×900 和 375×812 下 30 项检查通过。向原 localStorage 键注入更高 revision 草稿后仍读取文件数据；在临时副本模拟 Agent 改文件，刷新能显示新标题，旧草稿不能覆盖。分类、三种类型数量、详情、PR/TRD 和上游跳转保持可用，系统深色偏好下仍是浅色主题；没有脚本错误、页面横向溢出或页面加载网络请求。[验收记录](../report/docs/dev/kanban/README.md) 保留初版 36 项历史结果，并以 [当前结果](../report/docs/dev/kanban/readonly-results.json) 描述现行行为。除本需求 PM-01 外的 72 张卡片数据保持原样，历史业务未重验。

### 指标对比

本次衡量状态来源和浏览可用性，因为它们直接对应是否仍会看到个人副本。修改前页面同时考虑仓库文件与浏览器草稿，并支持导出新文件；修改后只读取仓库文件，浏览器写入入口为零，73 张卡及其关联资料保留。代价是用户通过 Agent 或代码编辑更新状态，不能在页面直接拖动修改。没有测量管理耗时或长期效率收益；当前取舍符合项目统一维护的目标。

<a id="devlog-project-kanban-20261102"></a>

## 2026-11-02：问题状态与交付资料分散，难以判断项目推进情况

### 问题与现状

problems 以两大分区承载当前状态和长篇分析，devlog 保存决策实验，PR 与分支又有自己的停点。查找一个需求需要跨多处判断范围和证据；开放 Draft 中既有等待验收，也有明确搁置或停止的工作。最新 dev 的 56 条问题与 QA 分支的三条问题分散，已有模块基础能力也未形成统一入口。历史文档齐全并不等于当前执行情况直观。

### 方案候选

继续在 Markdown 中加摘要能保留原入口，但仍不能直接按分类观察三种状态；另加一个独立维护的展示数据文件会增加重复更新。采用单个离线 HTML，嵌入唯一卡片 JSON，按分类显示 TODO / PROGRESSING / DONE；卡片区分模块、需求和任务，关联 PR、TRD、原问题与 devlog。problems 保留完整正文和历史分区，后续当前状态交由看板。视觉沿用 Seekino 灰绿与现有 Logo，按已确定结构只做一个设计版本。

### 方案验证

独立分支 `feat/project-kanban`、[PR #27](https://github.com/owariband/Seekino/pull/27)，首提交 `06845112` 仅 TRD。导入 73 张卡；#19 实验停止、#21 已搁置、#26 关闭未合并分别保留，#25 与 #26 关联 #18，不从 PR 状态推定业务完成。Chrome 在 1440×900 / 375×812 下 36 项检查通过，覆盖分类和类型筛选、详情与关联、编辑新增、拖动、草稿恢复、完整 HTML 下载和全新离线浏览器重开。无页面水平溢出或 JS 页面错误；保存数据能保留文字、关联及状态。

原生系统文件选择器未实操，写入分支通过测试替身验证；实际下载和独立重开已实测。huashu-design 原始字号/对比度检查通过现有 Node Playwright 执行，两种宽度无红灯。证据、截图和复现脚本见 [验收记录](../report/docs/dev/kanban/README.md)，设计见 [主 TRD](../design/03-product-reassessment/management-workbench-trd.md)。本次没有重新运行旧问题的业务验收，也没有模型调用、服务重启或数据库变更。

### 指标对比

本次关注工作覆盖、可追溯和保存可靠性，因为它们直接影响项目整理是否遗漏、状态能否核对、修改能否保留。原来分散在 56 条 dev 问题、三条 QA 问题和六个 PR；现在统一为 7 模块、19 需求、47 任务，共 73 张卡。旧问题编号和正文保留，当前状态只有看板一处维护；保存从页面临时状态补成完整 HTML 文件闭环。模块与需求不是同一统计单位，不计算总完成率或 OKR 达成率。

没有测量查找耗时、长期维护时间、Token 或费用节省。方案增加单文件界面与显式保存操作，减少多处状态判断的路径；代价是离线副本可能过期，需要保存回仓库并按 ID 合并分支变更。采用这一实现作为当前管理入口，实际使用效率与最终设计反馈仍待后续观察。

<a id="devlog-k31-low-quota-20261102"></a>
## 2026-11-02：全量视觉输入快速消耗额度，模型对照未能完成整课

### 问题与现状

K3 low在直连全课中返回空timeline／单字人物名，且原始SSE就是该内容，尚未定位供应商生成异常的诱因。为区分模型版本，正式reparse新建v10并明确指定K3.1 Pro low。新模型前20份输出没有这些退化，但23:27:58开始返回五小时额度耗尽，当前通用错误分类仍短退避重试，最终18理解／5 Refine／3索引时停止，未完成产品闭环。

### 方案候选

继续K3或同时改Prompt／门禁会削弱本次模型对照。采用只切隔离模型绑定，保留全量189–198图、10/10/1、原合同及直连；复用持久音频成果。已知空内容业务检查、排序与时间规则不在此次混改。low控制推理档位，不改变图片输入量，因此不能假定low就足以控制整课额度开销。

### 方案验证

54次请求均实际发送k3.1-pro／low／stream=true，26次完整响应模型同名；20个Chunk的23次带图请求在归一新旧任务scopeID、排除模型名后与v9完全相等，媒体哈希／Schema一致。相同前20块的空结果2→0，单字／占位persons4→0；未做人类金标覆盖验收。两个Understanding因排序被拒，离线排序均通过；一个Refine多带members.0.content。三者均发出了带原JSON／定位提示的修正请求，随后被额度拒绝。ASR／分组JSON与摘要不变，新转写0。[完整报告](../report/gateway/kimi31-pro-low-parse-20261102.md)。

### 指标对比

用内容对照判断换模型是否缓解明显退化，用实际终止原因和用量解释为什么仍无法交付；两轮不同时段且未完成，不能比较为全课提速。v10运行410.168秒，成功Understanding阶段中位105.488秒(n=18)、Refine125.662秒(n=5)；54请求为26完整返回、20额度429、8更新取消，取消退出中位29ms。已知用量4,943,606输入／69,757输出，其中reasoning21,000；Understanding平均243,984输入，占已知输入98.7%，另外28请求usage未知且不当零。模型局部表现改善，代价是既有全量图片仍消耗大量输入额度；保留本次配置与已提交成果，不在额度未恢复时继续尝试。K3异常根因、内容门禁、整课时长和问答仍未验收。

<a id="devlog-empty-understanding-20261102"></a>
## 2026-11-02：结构门禁接受空内容，课程理解结果缺失

### 问题与现状

直连完整v9已启动并运行14分38秒，19/117理解、8/115 Refine、3/117索引后失败。最后sequence27把27:00–28:00内容写成0–1ms OTHER，被时间校验拒绝；此前首块22条非空ASR却首次返回空timeline，结构门禁仍接受。逐项回源确认模型原始SSE就是空/极短内容，非ASR丢失或宿主清空。v8排序修正已携带全部原JSON和错误提示，模型仍把22事件丢成空数组，因此不能把原因写成“没给修复上下文”。

### 方案候选

先区分模型生成质量与代码门禁。检查得到：普通list允许空数组，时间校验只遍历已存在事件，Understanding没有检查非空ASR与无对白结果的矛盾；稳定排序只在Refine生效，范围ValueError又位于结构修正循环之外。候选修复限定在Understanding业务门禁、确定性排序和原JSON有界反馈，合法空输入、ASR噪声、时间来源与租约继续保留，不能用宿主编造事件补齐。另用固定文本输入比较strict模式，验证是否有关闭约束的依据。

### 方案验证

同一修正输入、k3 low/直连，strict=true和false均保留22事件并通过结构校验，仍有跨Chunk时间未过，因此不改变正式格式。初始两次探针因脚本调用不存在的首SSE方法中止，修正后重做两次；四次调用全部留证，前两次usage未知且不计模型失败。离线回放确认空输出可穿过现有门禁；稳定排序保全22事件，但后续时间问题仍存在。本轮只做真实重解析与诊断，未改业务代码，模型生成极短内容的确定诱因仍待隔离。[报告](../report/gateway/kimi3-low-parse-20261102.md#v9-empty-results)。

### 指标对比

选择输入证据、原始响应、事件数及提交结果，是为了区分ASR恢复成功与理解内容可用。v8 sequence1由22事件/7494字符变成0事件/31字符，原JSON已反馈；v9直接初次输出也可为空。固定文本strict两组为23.027/36.397秒、6843/6843 input、2039/2060 output，均22事件，不能证明strict是根因。整课成功阶段中位173.372秒（理解n=19）、87.419秒（Refine n=8）含不足正文，不是合格速度；ASR/分组逐项复用、新转写0。采用保留直连与现有格式、收敛业务门禁修复的方向；完整课程仍未验收，不能靠继续重开宣称问题已解决。

<a id="devlog-kimi-proxy-20261102"></a>
## 2026-11-02：大图传输波动阻塞解析，单次探测不足以决定代理

### 问题与现状

完整 GPT 的 K3 low 首轮 30 个请求无 SSE。单图实测能准确描述课程画面，但 14.55 MB 原始 Chunk 请求在 100 秒只上传 2.49 MB，等待发生在传输阶段。发现 API 的 NO_PROXY 包含 Kimi 域名；即使显式指定本地代理，Clash GeoIP CN 仍选 DIRECT。开启代理和视频下载流畅均不足以验证这个 API 的实际出口或上行。

### 方案候选

先用单图、10 图和同一原始 Chunk 区分图片能力与传输。另一个官方端点通过代理虽快速完成客户端发送，但仍没有首 SSE，因此没有替换生产端点。阶段性移除本 worktree API 对 Kimi 的代理排除，并为该域名试用已有 AI 服务组；保留 localhost 直连。10 图是诊断，不是正式降采样。该方案增加本地代理依赖，随后以同一原始输入再测直连；直连也成功，因此最终撤回本轮专用规则，恢复原直接访问。

### 方案验证

同文本、图片、Schema 和 k3 low 的原始 Chunk，修正分流后客户端第 1.958 秒完成发送、42.445 秒收到 SSE，证明这次上传/启动阻塞得到改善。大探针输出上限 512、首事件即关闭，不作为理解质量验收。正式 API 仍为 30,000 输出、全量图片、原 Prompt、10/10/1 并发及 100 秒首 SSE；重启本 worktree API 后 retry 同一个 v8，无新增版本/音频推理。原任务 453.009 秒后自然失败，不再继续重开。直连复测显式禁用环境代理，第 2.577 秒发送完成、54.477 秒首 SSE，原始请求 SHA 与代理探针一致。已撤回运行时和自定义规则，仅重启隔离 API 恢复 Kimi 直连并核对健康；没有再次启动课程。

内容抽查暴露另一个缺口：sequence 1 的格式修正输入已带原 JSON 和排序提示，却返回空 timeline 并被接收；sequence 0 返回一个单字描述的 SCENE，另有空正文及单字人物名。未隔离极短输出的根因，不能归因于代理或 low 档位；Schema 通过不能代替对白覆盖。保留修正前后与持久成果对应证据，先处理这个固定样本再考虑整课恢复。[报告](../report/gateway/kimi3-low-parse-20261102.md#proxy-retry)、[性能 TRD §4.25](../design/03-product-reassessment/video-parse-performance-trd.md#425-11-02代理绕过与真实视觉请求复核)。

### 指标对比

选择上传、首响应和真实内容三类指标，是为了区分请求传不过去、模型尚未返回和返回后是否可用。首轮 7 分 47 秒、30 请求零 SSE、0/117 Understanding；代理重试 7 分 33 秒、41 请求中 24 个收到 SSE、9/117 Understanding、2/115 Refine、0 索引，新 ASR 均为 0。仍有 7 次首 SSE 期限、1 次响应前断连和父任务失败取消，未证明十路稳定性。两个时间都属于失败时长，不是解析完成速度。

重试有 usage 的 17 次累计 2,254,080 input、24,020 output，其中 reasoning 8,198；另 24 次费用未知，探针另算。已完成阶段中位数 Understanding 182.878 秒（n=9）、Refine 54.621 秒（n=2），但部分提交内容明显不足，因此不能作为降本/提速达标结论。直连复测与代理探针的客户端发送阶段分别为 0.745/0.791 秒、首 SSE 为 54.477/42.445 秒，各一次且时段不同，不足以评价稳定优劣。先前慢上传不能证明直连天然不可用；最终选择直连以避免新增依赖，不扩大正式图片或业务代码改动。完整课程、内容门禁和产品闭环仍由 B07/B20 跟踪。

<a id="devlog-k3-low-20261102"></a>
## 2026-11-02：视觉适配器拒绝 effort，解析无法采用 Kimi 3 low

**问题与现状：** v7 使用 k3.1-pro，未发 reasoning_effort；十次正常 Understanding 的 reasoning 为 68,116 tokens，占输出 80.2%。配置校验允许 Kimi low，但生成工厂硬拒绝非 none，视觉请求也没传递字段，因而仅调整 YAML 无法试验显式低推理档位。不能把 none 当作 low，也不能由 reasoning 比例单独证明模型版本是慢的唯一原因。

**方案候选：** 采用既有 Kimi profile 传递 low/high/max，直接 JSON、工具模式和备用模型都保留各自设置；标准 OpenAI 继续拒绝未支持的显式 effort，旧 null/none 保持省略。仅本次隔离 API 配置和新任务冻结改为 k3 low，音频、图片、Prompt、10/10/1 并发及预算保持；不改主工作区默认配置。

**方案验证：** 新用例先复现工厂 ValueError，修改后 452 项定向回归通过（Kimi 流式、首 SSE、生成工厂、模型配置、媒体与通用 stream）。用真实 SDK 配离线 HTTP 检查发送字段，另测工具循环、非流式、none 省略及备用模型独立 effort。已核对旧 v7 失败、其他运行态任务全部暂停、三类任务无租约；已重启 API 并经正式接口创建 v8 `2eef6cec-f494-407c-8939-cf415de1336e`；30 次出站参数核对通过、ASR/分组复用。整课 467.434 秒后失败：21 次首事件 100 秒期限、9 次父任务失败取消，均无 SSE，未开始 Refine。小文本 K3 low 10.276 秒成功，原始 Chunk 单路传输另留证据，详见[本轮报告](../report/gateway/kimi3-low-parse-20261102.md)。

**指标对比：** 配置能构造且请求参数生效由失败变为通过；这不是业务提速结论。v7 前十块 Understanding 阶段中位 264.465 秒、输入 2,434,057、输出 84,920；v8 无成功样本，不能计算 Understanding 中位数；30 次 usage 缺失，成本未知，未取得修正/冲突及完整索引结果。小请求仅 182 input / 49 output，不与整课比较。模型版本与 effort 同时改变，网络时段不同，后续数据属于组合方案对比；保留 ASR/分组新增推理为零与业务质量护栏。

<a id="devlog-first-sse-token-audit-20261102"></a>
## 2026-11-02：无首事件阻塞读拖延解析，反复重开放大视觉输入开销

### 问题与现状

流式解析的旧 deadline 在 SDK 交回事件时才检查，因此无响应头、无 SSE 或持续注释心跳会让请求继续等待。历史 0 SSE 等待至 600 秒并不能靠“已经启用 stream”解决。另一个独立问题是成本：v7 实际请求为 k3.1-pro，但没有发送 low；视觉生成的 none 被当作省略参数。10 次首次成功的 Understanding 就用了 243.4 万输入、8.49 万输出，其中 80.2% 输出是 reasoning，输入各有 189–198 张图片。三轮新版本重做理解，共 118 次请求，已上报 usage 的 56 次累计 1,226 万输入、43 万输出；其余 62 次未知，不是零消耗。

### 方案候选

只缩短网络 read timeout 会把后续正常生成也一起截断，而且心跳仍能刷新读等待；只在 chunk 循环检查时间不能打断等待。采用独占 HTTP/1 连接上的绝对首事件计时，记录响应头前连接句柄并唤醒阻塞读；首事件到达后恢复原总预算，超时沿用 MODEL_TIMEOUT 和节点有限重试，不再增加重试层。只在已核对的当前 Parse 无工具视觉 JSON 入口接入。成本问题先核对实际模型和图片/usage，未顺带改变冻结任务或宣称 low 已生效。

### 方案验证

真实 SDK 与本地 HTTP/HTTPS 的 20 个用例覆盖无头、无事件、心跳、首 role/reasoning 后长间隔、较短总预算、取消、旧连接关闭后重试、非流式保持；相关回归合并去重 401 项通过。核对零活动租约、三个旧任务均暂停后，仅重启原 worktree API，健康检查 200，未调用 Kimi 或 retry/reparse。实际部署、逐请求用量和完整边界见[报告](../report/gateway/first-sse-timeout-20261102.md)。官方文档确认支持显式 low，但默认档位的两处说明不同；无回显时不能将当前省略字段认定为 low。显式 effort 接入和 Prompt 合同修复仍待做。

### 指标对比

本次时间指标验证“没有模型首事件时能否按时释放请求”，不评估整课提速；成本指标用于识别重复输入和推理支出，不能直接换算账户额度。

| 指标 | 原方式 | 本次 |
|---|---|---|
| 首 SSE 等待策略 | 通常落到 600 秒读/总预算，心跳可使检查迟到 | 当前入口 100 秒；更短原预算优先 |
| 本地无响应头对照 | 1.164 秒 | 0.270 秒（首事件测试预算 0.25 秒） |
| 本地有头无事件对照 | 1.023 秒 | 0.271 秒 |
| 本地持续心跳 | 超过原预算，测试 1.5 秒强制 EOF | 0.273 秒自主失败 |
| 本轮新增真实模型调用 | — | 0 |
| 真实 Kimi 省时、省 token 与质量 | 待测 | 未宣称达标 |

100 秒超时不能退回供应商已经计算的 tokens；v7 十次成功请求首事件最大仅 66.665 秒，本策略不会减少这些正常请求的花费。反复完整重开仅复用了 ASR，没有复用 Understanding 的成本，是本次必须保留的教训。

<a id="devlog-v7-quota-prompt-gap-20261102"></a>
## 2026-11-02：额度耗尽中止 Refine，Understanding 边界合同仍冲突

### 问题与现状

新整课v7在515.164秒失败，十个Understanding完成，Refine零提交。第一根因是Kimi五小时额度不足；七次429和一次断连没有模型输出，不能当作八次推理或冲突失败。同时真实请求证明：完整跨Chunk对白方案仍停留在Understanding实验候选，正式Prompt和业务门禁继续限制所有事件在Chunk内。这是未完成接入，不能用Refine已有新规则代替确认。

### 方案候选

本轮先冻结终态与实际输入输出，保持只读。额度错误应与短时限速区分，保留成果等待可恢复条件；没有再开新整集、切供应商或扩重试预算。Understanding需统一跨界对白的Prompt与宿主授权，视觉边界保持；只改某一段Prompt而保留其他冲突规则不足以解决问题，具体修改尚未执行。

### 方案验证

十个Understanding均一次成功，69条对白具名Karpathy；完整候选/字段位置修正已实现但本轮没有触发。首块ASR末cue到61180ms，正式Prompt和校验要求60000ms以内；可见推理再现截断/合并/省略的权衡，最终结束60000ms并未保留该cue末五词。能确认冲突仍存在，不能把所有耗时归于它，或据此断言最终整课永久丢词。Refine没有成功输出，无法新验格式反馈、稳定排序、通知取消或整集收益。[本轮报告](../report/server/lets-build-gpt-clean-parse-20261102.md#v7-quota-terminal)。

### 指标对比

本轮优先区分供应商拒绝、有效模型生成、业务提交；十个Understanding阶段中位264.465秒，模型请求中位263.853秒，首SSE中位43.368秒。每次input/output/reasoning中位244480.5/7955/6156 tokens，十次累计reasoning占output80.2%，视觉输入仍按既定全量帧提供，不能据此宣称纯文本上下文规模或单一因果。Refine四个区间共八次请求，追加重试四次，七次额度拒绝约0.4秒、一次断连36.872秒；成功中位数无样本。完整课程及58–70分钟目标未验证，新ASR0，已完成十块可通过原任务Retry复用。

<a id="devlog-image-header-failure-20261102"></a>
## 2026-11-02：单帧 JPEG 头缺失导致全课输入被拒绝

### 问题与现状

GPT v6在14分02.076秒失败，完成20块理解、3个Refine和1块索引。sequence28的198张图片中一张缺少前五字节；其余197张以及该图剩余字节与v4成功请求完全相同。图片内容校验缺失让坏数据被标成JPEG发送，Kimi返回400；这是直接失败链，尚不能解释文件头在哪次操作中丢失。模型输出JSON修复尚未执行，不能把本次错误归为已有门禁改动的效果。

### 方案候选

重复坏请求只能证明供应商拒绝行为，无法复现坏图的生成过程；原样继续旧任务也会混合计时。选择保留v6失败，新建v7重新生成图片并完整解析，业务代码与配置保持一致，增加只读目标帧指纹轮询和原字节留存。没有据此宣称修复了截头来源；轮询遗漏中间写入的限制保留。有效ASR和说话人分组继续复用，避免为输入图片故障重算本地音频模型。

### 方案验证

两次异常帧请求均400，正常帧对照200并收到SSE；当前正式sampler重新抽取同一帧后与v4正常字节一致，正式编码及诊断保存不改变数据。17:53正式reparse新建v7 `60bede4d-39c6-48ef-a4a6-a57e7b9a6e24`，冻结配置与v6相等，117块从头解析，2476条ASR和分组分别相等且来源元数据指向v6。目标帧在episode发布后能完整解码，实际sequence28及整课完成尚待观察。[报告与证据](../report/server/lets-build-gpt-clean-parse-20261102.md#v6-image-failure)。

### 指标对比

重点区分坏数据拒绝、坏数据生成与整课交付，不把局部HTTP成功当作根因修复或完整解析成功。

| 指标 | v6留存输入 | 当前复验/新版本 |
| --- | --- | --- |
| 目标JPEG字节数 | 100446，缺头五字节 | 新抽取100451，与v4正常图逐字节相同 |
| 坏帧重复请求 | 原请求400 | 两次同样400，0.808/0.564秒 |
| 正常相邻图对照 | 本地可解码 | 200，5.155秒首SSE |
| 本地目标帧重新抽取 | 当次生成过程缺证据 | 8.817秒，成功；不等于整集抽帧耗时 |
| 新ASR调用 | 0 | v7启动仍为0，两项音频成果复用 |
| 整课成功与性能 | 842.076秒后失败 | 运行中，尚无成功/提速结论 |

<a id="devlog-understanding-schema-repair-20261102"></a>
## 2026-11-02：Understanding 缺少原结果反馈，空字段错误终止全课解析

### 问题与现状

新GPT v5在11分51.418秒终止，19块理解和2个Refine已提交。第13分钟的模型返回21个事件，但6个ACTION多带空text_variants；直接按Schema解码时拒绝后，Understanding没有类似Refine的原JSON反馈，首次错误就停止全视频。随后其他任务失去租约是连带结果，不能算多个独立根因。

### 方案候选

保持严格Schema，先完整保存候选，再由Agent校验。错误返回原JSON与精确字段路径，用同一冻结模型做文本修正；无需重发图片或ASR。没有选择忽略未知字段，也没有重跑整个Chunk。最多2次修正且共用原请求期限；取消、租约、时间范围与提交门禁继续独立约束。

### 方案验证

最终相关390项回归通过，覆盖最新错误候选、语法错误、null、预算耗尽、取消和Worker接线。重放v5真实错误输出，经正式Server方法调用一次Kimi文本修正；不向失败任务提交数据。21个事件和全部合法内容逐项保持一致，只移除6个非法空字段；Schema通过。详见[新解析报告与重放证据](../report/server/lets-build-gpt-clean-parse-20261102.md)。

### 指标对比

问题影响是一个可定位格式错误终止整课，故优先验证是否能保留已有理解并以小输入修正，而非宣称整课提速。

| 指标 | v5旧Understanding门禁 | 本次真实重放 |
| --- | --- | --- |
| 首次非法输出 | 6个ACTION空字段导致全课失败 | 保留完整JSON并反馈六个位置 |
| 新增请求 | 无修正机会 | 1次文本修正 |
| 修正耗时 | 未执行 | 66.501秒，剩余预算280.55秒内 |
| 修正token | 无 | input7190/output2293，reasoning202 |
| 事件/其他合法内容 | 21个事件未提交 | 21个事件，其他内容逐项一致 |
| 新ASR/抽帧 | 0 | 0 |

16:06已从修复提交`f3a3d43e`重启API并创建v6 `72d0cdc1-f7f4-453e-b64e-8480239ab243`，配置与v5一致，音频复用相等，新转写0；作为独立新样本运行，未改写v5失败。

本次补齐格式反馈能力；代价是错误时增加一次请求，无法保证所有错误都能在预算内恢复。保留v5失败样本，新的完整课程、索引与问答仍待验收，继续在PR18跟进。

<a id="devlog-gpt-clean-parse-20261102"></a>
## 2026-11-02：旧任务混合多轮错误，无法衡量最新解析修复的整课效果

### 问题与现状

GPT v4耗时99分02.452秒后失败，只完成81/117理解、53/115 Refine和47/117索引。它混有旧代码的格式反馈与冲突问题、网络等待和休眠，继续在同一任务重试会把旧耗时与新修复混在一起，无法验收完整课程交付。

### 方案候选

保留旧任务作历史基线，通过正式reparse新建完整117块版本。两份已有音频成果在身份校验后复用，Understanding、Refine、Index全部重做；代价是重新支付模型解析成本，收益是得到单一运行版本和独立计时。最新反馈/排序/冲突修复统一加载，历史故障注入代理改为官方直连；明确这是整体实现对照，不把收益全归因于通知。

### 方案验证

#18源码`1c3aaa6c`在API19621运行，11-02 15:12创建v5 `87f63b1f-1f7a-4d1f-bb05-fed572790a52`；ParseConfig逐项等于v4。ASR/分组正文分别相等，新转写0。15:14:43首批10个真实请求均stream=true且收到SSE。每30秒独立采集成功中位数、失败/取消、实际总用时和冲突日志，原始trace分目录保存。[报告与证据](../report/server/lets-build-gpt-clean-parse-20261102.md)记录运行身份、目标与限制。

15:24追加真实证据：两次Refine提交触发8次旧流取消，逐个核实下一代请求带更新通知；退出37–73毫秒，区间retry_count仍0。底层model_usage将取消记failed，已据trace和提交日志单独分类，不能解释成8次业务失败。刷新后的区间仍在运行；整体收益和最终完成率待验。

### 指标对比

关注完整建库与用户等待时间，不能把并行模型时间加总成耗时。以下是启动阶段事实，未完成样本不计成成功耗时或零耗时。

| 指标 | 旧v4终态 | 新v5启动 |
| --- | ---: | ---: |
| 全课Chunk / Refine区间 | 117 / 115 | 117 / 115 |
| Understanding / Refine / Index并发 | 10 / 10 / 1 | 10 / 10 / 1 |
| 已理解 / Refine / 索引 | 81 / 53 / 47 | 从0开始，待完成 |
| 新增ASR转写 | 0 | 0 |
| 实际任务耗时 | 99分02.452秒，失败 | 运行中，目标58分10秒至69分48秒 |
| 首批10请求首SSE | 旧全量原始证据另存，不混样本 | 中位43.6525秒，最大65.117秒 |

启动不代表冲突修复已改善整课效率，内容质量和检索、回看、追问仍待验收；保留B07/B20未完成事项。

<a id="devlog-pr18-scope-correction-20261102"></a>
## 2026-11-02：同一解析验收被拆成多个 PR，交付范围不清

### 问题与现状

#18 的整课交付尚未验收，却将其 Refine 冲突另开 #26 并安排先后合并，导致“原 PR 负责什么、是否已完成”变得不清楚。独立需求需要独立 PR，但同一未完成链路中发现的缺陷不能仅凭“fix”名称就判断为新需求。

### 方案候选

保留双 PR 会继续分散同一验收责任。选择保留 #26 的设计、实现和证据提交，直接归回 `fix/video-asr-recovery`，统一由 #18 跟踪；#26 结束独立跟踪，不删除提交或修改原验收目标。

### 方案验证

核对 #18 的 b01afce9 是 #26 的 5309547b 的祖先，两个工作树均干净，可以直接快进保留全部历史。归并后检查代码与测试文件相对 5309547b 没有变化，只增加交付归属说明并同步 PR 元数据。没有运行服务或新增模型调用，原有本地验证结论及五项基线失败均保留。

### 指标对比

同一需求的活动交付入口由两个收敛为 #18 一个；新增业务代码变化、丢失提交和本轮外部模型调用均为 0。ASR 恢复的局部验收不等于整课完成，真实并发冲突收益、完整解析/索引及检索回看追问仍待验证，#18 保持 Draft。

<a id="devlog-refine-conflict-recovery-20261102"></a>
## 2026-11-02：Refine 旧快照生成和取消阻塞造成重复等待

### 问题与现状

相邻 Refine 共享 Chunk。旧链路在模型返回后才发现其他区间已修改时间线，提交失败只返回 False，刷新时丢掉已有候选。GPT v4 有 49 次这类冲突，耗费生成却没有形成提交；99 分钟是失败任务的实际经过时间，不能拿并发请求相加的 204 分钟直接扣减。本轮只修冲突恢复，完整课程耗时仍须单独验收。

### 方案候选

保留现有三方合并和完整 JSON 门禁，事务成功后通知有共享成员的执行；只结束当前请求，保留最近完整候选和错误位置，按新快照继续。已完整返回的结果优先合并。没有引入 DeepAgents、全量广播、数据库事件表或放宽时间线校验。取消与重发仍共享原总期限。

实现时原本认为复用已有 close 回调即可。实际 HTTP/SSE 复现表明，即使取消标志已设置，同步读线程仍可能停在 recv。仅测试可控回调会漏掉这一点，因此补充通用传输修复：内层流先于客户端清理，HTTP/1 先 shutdown 唤醒读线程，再 close。HTTP/2 不破坏可能共享的 socket；Refine 策略没有放进 Gateway。

### 方案验证

覆盖通知与读快照竞态、回滚/no-op、不共享成员、重复版本、取消早于登记、旧流迟到、完整输出优先合并、候选/错误位置保留以及暂停/原期限。解析、队列、Summary 与 Gateway 扩展检查按唯一用例合并 2229 通过，5 项失败在未改动的 b01afce9 同环境复现。没有删测试或改变断言掩盖这些基线失败。

本地真实 HTTP/SSE 用同一脚本固定首个 SSE 后触发更新，修正前两种场景均等到 0.7 秒期限；修正后两种场景都立即退出并允许下一请求。HTTPS 各重复三次也全部通过。原始脚本、结果与源码摘要及边界见[报告](../report/server/refine-conflict-recovery-20261102.md)。原隔离 API/MySQL/代理/ES 已停止，本轮没有重启或真实模型调用。尚未进行 Kimi 并发 A/B，不能推断整课完成时间与语义质量。

### 指标对比

本轮结果指标是旧请求实际退出并能继续，护栏是无旧流与新流重叠占用、无超期提交和保留原事务门禁。本地毫秒级数字只用于验证取消机制。

| 指标 | 修正前 | 修正后 | 结论边界 |
| --- | --- | --- | --- |
| HTTP/SSE 取消至退出，2 种场景 | 约 0.702 s，达到本次期限 | 0.00071–0.00104 s，2/2 可继续 | 本地受控连接；非模型推理提速 |
| HTTPS/SSE 同场景各 3 次 | 未单独测前值 | 6/6 可继续，0.00066–0.00098 s | 旧额度释放后才发新请求 |
| 完整候选与错误位置 | 冲突后只返回 False | 刷新后保留最近输出及具体位置 | 确定性验证；真实模型修正成本待测 |
| 整课完成时间、token、语义质量 | 旧 v4 未完成；非受控对照 | 待测；本轮新增外部请求 0 | 保留 Draft，B07 不关闭 |

实现已具备受控试验条件；是否值得扩大使用仍按 TRD 的真实并发耗时、完成率、成本和质量门槛判断。此次没有用离线估算代替整课验收。

<a id="devlog-pr18-delivery-20261101"></a>
## 2026-11-01：实现滞留工作区导致 PR 无法反映实际交付

**问题与现状**

音频恢复和 Refine 的实现及实测证据未及时提交，PR #18 仍描述仅有设计；远端同期已有模型配置更新，工作区测试通过不能证明两者整合后可用。

**方案候选**

选择在原分支分开提交实现与文档，再正常合入远端更新，逐块保留双方合同和历史证据。没有新建重复 PR，也没有强推覆盖他人的提交。新通知 / 中断方案仍停留在评审设计。

**方案验证**

检查发现并修正三处测试夹具与现行接口不一致；保留生产 stream 默认、完整业务校验和所有既有失败用例。最终后端回归、原远端失败复现、前端类型与 153 项测试结果见[交付复核](../report/server/pr18-delivery-20261101.md)。未调用真实模型或改动运行服务。

**指标对比**

本轮衡量可审阅性与整合正确性，不统计课程提速。实现和文档从未提交工作区变为两个明确提交；最终五个失败均在原远端同环境复现，未出现仅本分支失败的用例。原对照表哈希不变。源码可审阅不等于已部署或课程闭环，新方案收益仍待评审后对照。

<a id="devlog-refine-interruption-baseline-20261101"></a>
## 2026-11-01：Refine 旧快照到提交才发现冲突，消耗重试预算并拖长有效结果等待

**问题与现状**

GPT v4完整课程运行约99分钟后停在Understanding81/117、Refine53/115、索引47/117。共享Chunk的Refine各自基于旧快照生成，49次提交因时间线锚点变化而拒绝，随后刷新内容重新生成；原候选和具体冲突没有送回模型。最后一批还发生租约丢失，其触发原因未定位，不能归为同一个merge或504问题。当前API仍是18:49的进程，未加载此前完整反馈/稳定排序修复。

**方案候选**

不恢复已被直接JSON取代的Canvas读写工具；Git冲突标记加最后一个Agent、为保存context重新接DeepAgents、文件编辑协议等思路未采用。非重叠调度保留备选。下一项拟对照是“持久提交后定向通知共享成员的Refine，保存可用上下文，中断当前模型请求并带最新JSON重发”；业务租约与原deadline不重置。它可能减少旧快照上的无效生成，也可能因反复中断增加成本，因此先评审设计，不提前实施。

**方案验证**

21:56只读查询隔离API/MySQL并关联本任务190份Refine trace，固定配置、状态、逐尝试/请求用量及原日志哈希，未重启、重试或调用模型。历史数据与候选方案的A/B计划分开；两组必须共同包含此前反馈/排序修复，避免把两项改动的收益都归于通知。具体比较预算、提交安全及内容护栏见[主TRD新增六节](../design/03-product-reassessment/video-parse-performance-trd.md#19-11-01-2200-续版重叠-refine-使用旧快照等待整轮生成后才发现冲突)和[冻结报告](../report/server/refine-interruption-baseline-20261101.md)。

**指标对比**

完整课程需要等待有效区间成果，不能只看模型最后一次成功的速度。因此同时记录成功尝试、含重试等待的区间完成时间、失败累计占用及用量覆盖率。

| 指标 | 旧进程实测 | 通知/中断候选 |
| --- | --- | --- |
| Refine成功尝试p50 | 247.989s，n=53 | 未实现、待测 |
| 首次执行至最终提交p50 | 820.336s，n=53成功区间，含失败等待 | 待同输入对照 |
| 完整计时失败尝试 | 39次、p50 600.781s；另10次末批租约丢失 | 待测，全部保留 |
| 提交冲突 / Schema拒绝 | 49次 / 39次，会在同一尝试共现 | 待测，不预设消除 |
| Refine用量 | input1558955、output1295947（含reasoning715243）；仅141/190次有usage | 需同时比较缺失率，不能因取消缺usage假称省token |
| ASR新增转写 | 0；2476 cues与保存SHA一致 | 保持0 |

失败的完整阶段计时占已结束Refine尝试累计时间57.23%，说明重算值得治理；并行累计值不是实际经过时间或硬件计算量。本轮消除了“只看成功约4分钟就认为整课交付够快”的统计偏差，尚未证明候选方案有效，未关闭完整课程与质量验收。

<a id="devlog-refine-feedback-repair-20261101"></a>
## 2026-11-01：Refine 错误反馈丢失原输出，导致格式修正重复生成完整结果

**问题与现状**

GPT 整课恢复 10 路解析后，两次 Refine 收到完整 JSON，却因时间数组未排序被拒。检查后续 trace，guide 确实发给了模型；一个区间 416.023 秒完成，另一个修正通过后发生共享 Chunk 的提交冲突，刷新后耗尽 600.106 秒。把一次模型请求 failed 直接写成整个 Refine 失败，会掩盖实际修正与冲突路径。

真正的开发缺口在于门禁没有保留操作对象：适配器先抛出业务 Schema 错误，Harness 只拿到报错，第二请求是原始输入加字段提示，缺少模型刚生成的 JSON。此前测试确认有 guide，却没有穿过实际 JSON 接收边界检查完整失败输出。与此同时，宿主可以确定的纯排序仍交给模型重做，消耗长课程的推理预算。

**方案候选**

选择 Refine 专用接收类型保留原 JSON，再由宿主稳定排序并运行原业务校验；修正提示携带完整最近失败结果及对应错误位置，要求只修错误、保留其他有效改动。连续失败替换上次反馈，不累计旧失败上下文。确定性排序只调整真实整数时间的排列，不改时间值/人物/文字，不替代 Schema、成员、时间范围与租约提交保护。未改通用 Gateway、并发或超时。完整结果增加修正请求的输入长度，这是减少重新推断和丢失既有改动所需的代价，实际 token/耗时收益仍待测。

从这次 Tool/门禁踩坑形成的治理方式是：可修正错误必须同时保留“哪份操作对象、哪里错、如何修”；宿主处理确定性格式，模型处理语义；控制失败与数据冲突保留各自恢复规则；测试覆盖真实接收边界和失败后的再次请求，而非只找提示词片段；观察上分开请求拒绝、当轮修正、版本冲突、尝试超时与最终提交。本次只在 Refine 实施，不声称其他工具已全部治理。

**方案验证**

Agent/Engine/Server 组合回归 **519 passed，1 项既有 Starlette 弃用警告**；覆盖完整长结果反馈、最近失败替换、坏 JSON 原文、稳定排序及不修改输入、错误字段位置对应归一化结果、语义/成员/时间错误拒绝和租约/预算相关既有行为。实际适配器使用的 model_validate_json 入口纳入测试，Provider 的原 JSON Schema 和名称保持不变。

重放两份原始真实输出（3 成员，41/38 事件），均仅排序即通过严格 Schema，逐字段保持，其余原文不变，新增模型调用 0。它是旧响应的确定性回放，不是新模型生成或事务试点。19:44 整课 50/117 Understanding、16/115 Refine、7/117 Indexed，旧 API 仍在工作；本轮保留在途任务，未重启进程，不把源码完成写成已部署。证据及边界见[TRD §3.10/4.15/5.5/6.5](../design/03-product-reassessment/video-parse-performance-trd.md)、[报告续录](../report/server/refine-direct-integration-20261101.md#refine-feedback-repair-20261101)。

**指标对比**

本问题影响每个可修正失败的额外生成成本及长任务完成率。先验证完整反馈和确定性修复，再测实模分布；不将一次请求状态或离线毫秒数当成整课性能。

| 指标 | 原行为 | 本次结果 |
| --- | --- | --- |
| 修正上下文 | 原始输入 + 错误，无上一份输出 | 完整最近失败输出 + 对应字段错误；连续失败不累积历史 |
| 两份真实输出的纯排序修正 | 各产生 1 次额外模型请求 | 同一输出回放，均 0 次额外模型请求 |
| 事件数据保持 | 由模型重新生成，需重新审查 | 41/38 个事件仅重排，字段值全部保留 |
| 自动化验证 | mock 确认 guide 存在 | 519 项组合回归，含接收边界与反馈内容一致性 |
| 实模中位数、token 成本、整课完成率 | 正在采集旧进程样本 | 新代码下待测，不承诺固定提速 |

采用该修复，因为它直接消除了已确认的反馈信息缺失和纯排序额外推理；新增一个业务接收类型及明确归一化函数，维护边界可定位。完整输出增加输入 token，相邻 Refine 仍可能冲突重算，运行中 API 尚未切换，B07 保持 TODO。




<a id="devlog-gpt-full-course-resume-20261101"></a>
## 2026-11-01：单块实验冻结并发限制整课吞吐，恢复10路正式解析

### 问题与现状

直接JSON Refine已完成真实事务试点，完整GPT课程仍未建库。最新v3为说话人背景对照保留了Understanding并发1；直接续完整117块会延续串行瓶颈。已有整片ASR和说话人分组不应再计算。

### 方案候选

可保持v3串行续跑，也可通过正式reparse改为原来的10路。明确选择后者；只改冻结parse_concurrency 1→10，复用两份音频成果，代价是重新Understanding此前已完成的1块。没有SQL修改任务配置或恢复被取代的旧版本。

### 方案验证

API19621创建v4 `2a531c4f-2c73-4cc2-adaf-5156edc26236`，模型及其他配置与v3逐项相同。两份音频正文复用后逐份相等，新ASR0。首轮10个真实Kimi请求全部stream=true并收到SSE，任务PARSING且未暂停。启动证据与运行目录见[续跑记录](../report/server/refine-direct-integration-20261101.md)。全课及真实索引/问答尚未验收。

### 指标对比

本轮关注整课吞吐与多样本中位数，先记录配置和启动事实；完成样本不足时不预测耗时。

| 指标 | 单块实验v3 | 整课v4启动 |
| --- | ---: | ---: |
| Understanding并发 | 1 | 10 |
| Refine / Index并发 | 10 / 1 | 10 / 1 |
| 总Chunk数 | 117 | 117 |
| 新增整片转写 | 0 | 0 |
| 音频正文 | 已持久化 | 两项均复用且一致 |
| 新Refine时延中位数 | 未统计 | 待完成样本 |

API继续运行；只读采集按本任务、阶段区分成功执行与模型请求，输出样本数/中位数/极值，失败和进行中单列。先前247秒、425秒不混入整课分布。10路已实际启动不等于整课完成；B07/B20保留TODO。

<a id="devlog-refine-direct-integration-20261101"></a>
## 2026-11-01：Refine 多轮读写增加重复上下文，直接 JSON 接通正式事务

### 问题与现状

同一三Chunk精修的Canvas实验花593.679秒、8次请求、314,671 input tokens；无工具完整JSON只用一次请求，说明重复读写和规划值得减少。但实验没有实际提交，跨界对白、成员身份、版本与租约还必须贯通正式执行，不能仅凭输出合法就称产品链路跑通。

### 方案候选

采用实测有效的无工具JSON，门禁放在Refine/Engine，Server沿原事务。此前讨论的单一结果提交tool没有采用；不因业务gate而修改gateway/。保留宿主内部Canvas用于来源/差异，模型不再读写Canvas、取帧或触发声纹推理。只对整片ASR的完整对白扩展名义时间边界，视觉范围不变，并补齐Prefix；不推广此前变慢的Understanding候选。

### 方案验证

恢复工作树API19621（PID5207）及原隔离依赖，原三任务保持暂停。复制真实库，仅在副本复用与A/B相同的47事件、ASR和背景，通过正式Consumer、租约心跳、Kimi及MySQL跑首个区间。425.011秒后COMPLETE，版本2/1/1→3/2/2，45事件、16对白、原29视觉事件保留，跨界尾句及已知补漏去重检查通过。新进程不能重复领取完成区间；原业务库fingerprint不变，ASR计数3→3。相关测试最终514+2项通过；扩展上传删除用例按既有ExecutionCalls延迟清理合同有界等待后通过，早期失败保留。真实ES索引、检索回看追问、整课117块与人工听音质量仍未验。详见[接入报告](../report/server/refine-direct-integration-20261101.md)。

### 指标对比

精修窗口会反复消耗模型时间与输入，因此同时看请求/工具次数、tokens、完整事件和持久提交。下面区分历史实验与接入试点；不能换算全课提速或账单。上一条要求原封保存的原始对照表维持原文。

| 指标 | 历史Canvas | 历史直接JSON | 本次正式接线 |
| --- | ---: | ---: | ---: |
| 总耗时（秒） | 593.679 | 246.963 | 425.011 |
| 模型请求 | 8 | 1 | 1 |
| input tokens | 314,671 | 11,307 | 11,384 |
| output tokens（含reasoning） | 22,559 | 10,360 | 15,176 |
| reasoning tokens | 11,588 | 5,663 | 10,479 |
| 最终事件 | 45 | 45 | 45 |
| 真实事务提交 | 未执行 | 未执行 | COMPLETE，零新ASR |

本次约比历史Canvas短28.41%，却比历史JSON慢72.09%；增加的主要是可见推理流窗口172.933→342.772秒，首SSE额外约8.7秒，JSON窗口仍约70秒，不能归因于大幅输入膨胀（只多77 input tokens）。推理流含传输影响，不冒称服务端计算测量。去工具和重复输入的收益有证据，247秒没有稳定保证；业务检查未发现已知补漏/视觉保留退化，但人工质量未验。采用此实现继续整课验证，B07/B20保持TODO。没有增加表、服务或全库迁移；保留有界业务门禁这一必要复杂度。工作树未commit/push，主开发库未部署。

<a id="devlog-prompt-refine-ab-20261101"></a>

## 2026-11-01：refine tool不合理设计引入的parse时长异常久

### 问题与现状

针对视频解析耗时异常长的问题，我们怀疑 Refine 的 tool 设计粒度不合理：一次精修本来只需要根据已有证据修正结果，却被拆成多轮读取、局部写入、回读确认。模型需要反复决定调用哪个工具、怎样组织参数，部分 Refine 因此耗尽 600 秒的执行期限。用于约 120 分钟的长视频时，精修窗口增多，这类重复工作会进一步拖长解析和素材可检索前的等待时间。

排查 Kimi 的 CoT（推理记录）和调用耗时后，我们发现模型在工具调用前花了大量时间规划读写、核对参数；一次写入还因对白的 speaker 不在 participants 中被拒绝，随后又继续修订和确认。本次对照中，旧流程调用模型 8 次，共花了约 9 分 54 秒，其中模型请求累计 593.382 秒，本地工具执行及轮次衔接合计仅约 0.297 秒。这些证据支持了我们的判断：工具粒度过细带来的模型思考和反复交互，是这次 Refine 过慢的主要原因。

### 方案候选

我们比较了两种方式：保留现有 Canvas 读取和写入工具，让模型逐步修改；或者一次给模型完整内容和证据，让它直接返回精修后的完整 JSON。两种方式承担相同的对白补漏、去重、衔接和有依据的说话人判断，不改模型配置，不增加并发，也不重新转写音频。

根据这次结果，我们选择减少冗余工具，将正式流程收敛为一个由 Refine 业务层定义的完整结果门禁 tool：Agent 完成精修后提交完整 JSON，表示本轮 complete；程序负责检查 JSON 格式和 Schema，出错时返回具体错误行或字段位置，提示 Agent 修改，减少它为满足多个工具协议而进行的无必要思考。成员身份、视频时间范围、任务租约、内容版本和写入条件仍由 Server 校验。单一提交 tool 与错误反馈是选定的接入方案，本次实验实际验证的是直接返回 JSON，尚未完成正式接入和错误后修正的验证。

11-01 补充职责核对：这里的 gate 是业务结果门禁，不是 gateway/ 目录。参数校验、错误位置回传、领域 Schema 和事务提交检查已有实现，本次复用它们，将输入从多次 Canvas 局部操作改为完整精修结果。此前误把门禁当成模型网关扩展，列出的两个 gateway/ 文件已从实施计划撤回；门禁规则归 Refine/Engine，最终写入归 Server，模型调用层继续提供通用能力。原始对照表和实验事实保持不变。

### 方案验证

我们通过真实 Gateway 调用 Kimi k3.1-pro，用同一组三个历史 Chunk 的 47 个事件比较两种 Refine 方式。输入版本固定为 2/1/1，ASR、背景和证据相同，两组都去掉 cue.words、保留整条对白及其时间，不提供额外看帧或声纹工具。每种方式各跑一次，按顺序执行，使用 stream=true、30,000 输出 token 上限和 600 秒总期限，没有自动重试或备用模型。

两份结果都通过 JSON Schema、原视频时间范围和成员集合校验，也都补回了已知漏句、去掉相邻块的重复对白、保留跨块尾句，原有 29 个非对白事件的正文和时间全部保留。最终都是 45 个事件、16 条对白，检查的主要业务结果没有退化。仍有两处措辞差异：直接 JSON 保留了原结果的用词，Canvas 进一步改成 ASR 中的用词；这两处没有重新听音确认，因此保留差异记录，不将本次检查写成完整内容质量等同。

同批实验还单独比较了 Understanding 的旧 Prompt 和简化 Prompt，使用相同的 189 张图、时间标签、ASR、背景和 Schema。简化后保留了全部 197 个输入词，补回旧 Prompt 漏掉的 14 个词，但对白从 6 条拆成 22 条，处理时间从 272.583 秒增加到 318.592 秒，增加 16.88%。因此我们保留完整对白的要求，继续修正过度拆分问题，没有选择直接推广这份 Prompt。旧 Prompt 的流式分段时间和 token 数据采集失败，实际用时与最终结果完整保留；其余三组修复了采集，没有用历史数据补填。

实验结束后回查，正式任务仍暂停，没有活跃租约，ASR 请求仍为 3 次，三个来源 Chunk 的版本和内容没有变化。本次未修改生产代码、重启服务或写入正式解析结果；完整课程解析、索引检索和回看追问仍未验收。详细方法、结果差异和证据见[完整报告](../report/server/prompt-refine-ab-20261101.md)及[主 TRD](../design/03-product-reassessment/video-parse-performance-trd.md)。

### 指标对比

这个问题直接影响 Refine 的处理时间，并通过多个精修窗口影响长视频的整体解析时间。因此，我们主要围绕时间、token 消耗和业务效果综合判断，同时看工具协议的复杂度是否值得保留。下表的用时是这组三个 Chunk 从开始精修到得到完整结果的实际时间；token 是本次 Refine 所有模型请求的累计值。约 120 分钟长视频的整体提速仍需完整运行验证。

本次汇报原表按原有字段、数字、单位与格式保留如下；后表保留更高精度和业务质量检查。

| 指标                            | Canvas 工具组      | 直接 JSON 组   |
| ----------------------------- | --------------- | ----------- |
| 总耗时                           | **593.7 秒**     | **247.0 秒** |
| 模型请求次数                        | 8 次             | 1 次         |
| Canvas 读取                     | 10 次            | 0           |
| Canvas 写入尝试                   | 4 次，其中 1 次被校验拒绝 | 0           |
| 累计 input tokens               | 314,671         | 11,307      |
| 累计 output tokens，包含 reasoning | 22,559          | 10,360      |
| 其中 reasoning tokens           | 11,588          | 5,663       |
| 最终事件数                         | 45              | 45          |

| 指标 | 多轮 Canvas 工具 | 直接返回完整 JSON |
| --- | --- | --- |
| 完成这次 Refine 的实际用时 | 593.679 秒，约 9 分 54 秒 | 246.963 秒，约 4 分 7 秒；减少 58.4% |
| 模型请求次数 | 8 次 | 1 次 |
| 累计输入 token | 314,671 | 11,307 |
| 累计输出 token（含推理） | 22,559 | 10,360 |
| 其中用于推理的 token | 11,588 | 5,663 |
| 工具读写 | 10 次读取、4 次写入尝试，其中 1 次参数校验失败 | 无需逐步读取和写入 |
| JSON 结构、成员和视频时间范围 | 均通过 | 均通过 |
| 已知漏句、重复和跨块尾句 | 均完成修复或保留 | 均完成修复或保留 |
| 原有非对白事件的正文和时间 | 29 个全部保留 | 29 个全部保留 |

这次去掉冗余工具后，检查的主要业务结果保持一致，Refine 用时减少了 346.716 秒，超过一半，推理 token 也减少约 51.1%，是明确的收益。模型面对的工具协议更少，已检查的事件没有意外丢失或改写；除前述两处措辞差异外，本次检查没有发现其他明显质量退化。因此我们选择采用简化工具、一次提交完整结果的方向。

需要保留的代价是完整 JSON 的输出量，以及正式接入时对意外删改的校验。本次只比较了一个精修窗口，两种方式各执行一次，顺序和缓存没有交叉控制；输入 token 的下降包含多轮历史消息重复发送的减少，不能直接换算成账单降幅。直接 JSON 这次仍花了约 173 秒推理、70 秒输出正文。后续需验证单一提交 tool、错误反馈修正，以及长视频和多说话人场景，才能判断整片解析的稳定收益。

<a id="devlog-speaker-context-20261101"></a>

## 2026-11-01：课程背景与全片说话人 context 修正

### 问题与现状

上一轮首块 22 条 ASR 已有 SPEAKER_00，最终 6 个对话却全为 null。Series 背景实际为空，简介只写恢复验收用途；Prompt 仅强调缺少直接人物对应时置 null，缺少用户已知的“这门课由 Karpathy 讲解”。用户要求补充课程来源并在每次 Understanding 注入 all_speakers。

### 方案候选

复用 Series description 和 important_extra_data，按官方课程目录补充 Neural Networks: Zero to Hero / Let's build GPT，保存用户提供的讲师/主声源背景。Prompt 显式注入全片声源目录/数量、作用域和背景已知讲师；允许采用明确单讲师背景与一致音频/画面，Refine 使用同一证据口径。有矛盾或没有对应背景仍保留未知。没有新增表或强制把所有 speaker 改成某个名字。

### 方案验证

Series 通过正式 API 更新和回读；43 项定向、157 项 Agent 回归通过，两组重叠。核对暂停状态及进程后加载 Prompt，用同一完整视频创建 v3，189 图/顺序/出站模型参数保持，单路试跑首块；ASR/分组摘要完全一致并复用，新增调用均 0。实际请求包含 all_speakers 和课程背景；最终 persons=[Andrej Karpathy]、9/9 对话采用该姓名，首块提交后暂停。旧 v1/v2 成果保留。首块成功不代替全课和 Refine 实跑，来源归属不是声纹身份验证。

### 指标对比

| 指标 | 缺背景的上一轮 | 本轮 |
| --- | --- | --- |
| 对话 speaker | 6/6 null | 9/9 Andrej Karpathy；事件拆分不同，不作准确率金标 |
| 总请求 | 260.990 s | 311.469 s |
| 首 SSE / reasoning 流 | 50.781 / 180.503 s | 59.239 / 220.099 s |
| prompt tokens | 233207 | 233603（+0.17%） |
| reasoning / completion tokens | 5358 / 6949 | 6890 / 8559 |
| 新增转写/分组 | 0 / 1（首次分组） | 0 / 0 |

人物背景消费在首块验证通过，保留该修正；耗时没有改善，新增约 50.5 秒主要来自 reasoning 流，不能据单次结果归因为 context 普遍变慢。新增维护面是 Prompt 中的小型全片目录和 Series 背景约定，没有新增推理链。报告与实际 JSON 见[课程背景试点](../report/server/speaker-context-20261101.md)，B20/B07 的完整闭环仍 TODO。

<a id="devlog-video-diarization-api-20261101"></a>

## 2026-11-01：全片声源分组进入正式准备链与恢复验证

### 问题与现状

用户希望在 Apple 本机组合 Whisper.cpp 和分组能力，并减少 Understanding 反复判断说话人的耗时。CPU VAD 已对完整 116 分 20 秒实测 268.170 秒推理、274.551 秒总耗时、RSS 1.297 GiB；不需要为同一个数字重复跑。原正式 ASR speaker_id 全为空，离线 pyannote 文件尚未被 Hook 消费，旧 Prompt 也限定编号为 Chunk 内作用域。

### 方案候选

保留现行 Turbo/Metal 转写，在整片准备链追加可选 models.diarization；不重新跑 CPU Whisper，也不再额外串一次独立 VAD。新增本地 pyannote Gateway 能力，Engine 按 exclusive 主声源区间补匿名编号，Server 将分组独立保存到 video_parse_content.diarization。原文与时间保留；新版本复用 ASR 必须同 Video、媒体/生产身份及 Schema/摘要相同，当前租约复制并记来源。Prompt 区分视频作用域匿名声源与具体人物，未知映射保留 null。旧配置不启用，按需观看仍用 Chunk scope。

### 方案验证

先通过 226 项定向、726 项关联后端回归及配置合同独立严格类型检查，再核对隔离服务/租约、备份 MySQL、停写迁移新增列，仅切换隔离模型配置。通过 reparse 接口创建 v2，沿用完整 GPT，复用旧 ASR，在实际 MPS 上完成整集分组。分组提交后 SIGKILL API 并重启；观察脚本一处序号 SQL 查询错误触发暂停，修正后继续同一任务，没有重新计算音频。

新进程命中两项持久成果，首个 Kimi 请求与最终 Chunk evidence 都有 scope/id 和匿名标签；18 事件已提交后正式暂停，租约排空。新增转写 0、分组只加载 1 次，原 ASR 摘要保持不变。首块仍有 6 个 speaker=null，对话中的人物映射讨论没有消失。准确率/DER、声学强制对齐、Refine、完整 117 Chunk、检索回看追问未验收；主开发库和默认模型配置未迁移。完整 web typecheck 因 worktree 无 node_modules 未完成；合同单文件检查通过。 收尾核对原权重/程序摘要后恢复 18842 的 Turbo/Metal 服务并通过健康检查，未增加转写调用；19621 API 保留、新任务暂停。最后配置/恢复 69 项复验通过，与上述用例重叠。

### 指标对比

| 指标 | 原状态 | 本轮实测 |
| --- | --- | --- |
| 全片匿名标签进入 Understanding | 无；原 ASR 全 null | 全片 2474/2476 cues 有主声源；首块 22/22；2 条未覆盖保留未知 |
| 模型/阶段耗时 | 独立 MPS 推理约 426.240 s（排除前次休眠） | 正式 Adapter 日历 425.828 s；含准备阶段 429.425 s；embedding 398.565 s 为主 |
| 重启代价 | 已有 ASR 可恢复，分组未接入 | ASR 新增 0；分组共 1 次，重启命中 1 次 |
| 同一首块 Understanding | 历史成功 234.166 s，stream=false | 260.990 s；首 SSE 50.781 s、reasoning 180.503 s；网络/并发/缓存不同，不作因果结论 |
| 人物归属/推理 | speaker 缺少声学分组，反复推敲 | 6 个对话仍 null；5358/6949 输出 token 为 reasoning；提速和人物映射尚未证实 |

新增维护成本是一项可选模型绑定、一个独立成果列和迁移、跨阶段身份/恢复以及作用域合同。没有引入另一个 Worker 或改写原 ASR。单设备串行避免重复加载，不把它宣称为硬件并发上限。B20/B07 保持 TODO；[API 报告](../report/server/video-diarization-api-20261101.md)保存实际请求和暂停结果。

<a id="devlog-pyannote-mps-20261101"></a>

## 2026-11-01：VAD 与 pyannote MPS 整集可运行验证

### 问题与现状

正式已持久化 ASR 的 2,476 段均无 speaker_id，用户需要实际分组证据，而非根据画面假定只有 speaker1。pyannote 模型访问此前受 gated repo 授权阻塞，用户本轮完成登录及访问许可。

### 方案候选

复用已有 Turbo 转写，使用 WhisperX 所依赖的官方 pyannote community-1，先同段 CPU/MPS 兼容性对照，再整片 MPS。避免重跑 ASR；单独产物仅补匿名声源标签，原文与 token 时间保留，正式任务输入不暗改。TorchCodec 不可用通过传入解码 waveform 绕过，不修改全局依赖。

### 方案验证

120 秒 CPU/MPS 推理分别 62.864/11.607 秒，自动一人，20 ms 采样区间差异 0。整集 6,979.941625 秒音轨的 pyannote MPS 按排除休眠的单调时钟计，推理 426.240 秒，含初始化共 429.427 秒；机器中途休眠，含休眠日历总耗时约 1718.468 秒。自动得到 2 个匿名声源簇，未强制说话人数；第二簇仅 9 个重叠小段、合计 1.266 秒，exclusive 输出仅一个主簇，未人工回听确认为第二个人。2,476 条原转写中 2474 条按直接时间重叠获得标签，2 条保持未知。 最终时间与声纹向量有限；短预检的 NumPy 聚类警告保留。合并通过既有 validate_asr，文本/所有时间逐字段不变。未执行人工 DER、声学强制对齐、正式接口接入或 Kimi 续跑。详细证据见[报告](../report/gateway/local/pyannote-mps-20261101.md)。

### 指标对比

| 指标 | 原正式成果 | 本轮实验 |
| --- | --- | --- |
| 有匿名 speaker 标签的 cue | 0/2,476 | 2474/2,476，独立合并文件 |
| 整集分组耗时 | 未运行 | 非休眠 426.240 秒推理 / 429.427 秒总耗时；含休眠约 1718.468 秒 |
| 分组资源 | 未测 | RSS 1.679 GiB；MPS driver 3.699 GiB，非可相加口径 |
| 新增 Whisper 转写 | — | 0 |
| 正式输入与课程闭环 | 暂停、无分组输入 | 保持；本轮仅验证可执行性和成果合同 |

消除了“Apple GPU 无法执行 pyannote”的不确定性，代价是额外权重、分组耗时与组合阶段的配置/恢复维护。单样本速度不等于长期稳定和质量达标；问题状态仍在 B20/B23。

<a id="devlog-demo-deadline-20261101"></a>

## 2026-11-01：公开演示范围与课程闭环真实停点

### 问题与现状

用户明确近期 P0 为“追问闭环 + 可演示”。11-01 用户澄清引用的计划写于 10-31：今天 11-01 预期修复 ASR／解析耗时、完成目标 7 集并跑通问答，明天 11-02 上线宣传；上一轮 Agent 将期限错误后移一天，现已纠正。当前正式测试转写已经使用 whisper.cpp Turbo／Metal，持久恢复有实证，但没有说话人分组和声学强制对齐，不能把已接入转写等同于完整音频流水线。隔离 GPT 课程仍停在 30/117 Understanding、3/115 Refine、1/117 Indexed；不能根据已有 30 分钟正文推定 Chat 可用。

### 方案候选

用户暂停剪辑 reverse／特效模仿，原因是个人开发的时间、经济成本与 ROI；保留角色画面召回供外部 Coding Agent 筛选的可能性，Sandbox 暂不作为发布前置。先完成一集 GPT 的正式建库与对话验收，再扩到用户目标的 7 集；ASR 组合试跑复用已有转写，独立核对 VAD／对齐／说话人分组，避免无依据重跑整集转写。解析最小改造优先面对已经实测的 Refine 多轮读取、总预算和重叠提交问题；问答换模型以真实延迟和证据质量对照决定。

### 方案验证

本轮只读查询隔离 MySQL／ES，确认前 30 分钟持久化 379 条事件，其中 193 条对白；抽样 00:00、10:00、20:00、29:00 正文仍有可用课程解释与画面信息，部分对白描述夹带“缺少声音归属”的内部解释，不能据此宣称人工质量合格。ASR 2,476 条 speaker_id 全为空，Summary 不存在。完整快照及精简摘要保留在 outputs/verification/video-asr-api-recovery-20261031/。

实际创建测试会话 `0350770e-0301-44ef-8512-afc951e2b081`，通过正式消息接口查询课程中的俳句演示，返回 409 SERIES_NOT_READY；会话消息数 0，没有新模型调用。该结果否定“先直接用已有 30 分钟成果完成此系列问答”的假设，课程建库仍是实际门禁。API PID 2908 与 Kimi 代理 PID 2777 的命令及健康接口均已复核；最初按关键词过滤进程的漏检已纠正，本轮没有重启、恢复全片、改配置或覆盖既有成果。

### 指标对比

| 指标 | 本轮实测 | 交付含义 |
| --- | --- | --- |
| ASR 完整正文 | 2,476 段、116 分 20 秒；speaker 非空数 0 | 转写已持久化；说话人分组未完成 |
| Understanding 成果 | 30/117，00:00–30:00，379 Event | 有可复用成果，尚非完整课程 |
| Refine / Index | 3/115；ES 1 Chunk、16 Event | 精修仍阻塞大部分索引 |
| 真实 Chat 入口 | 409 SERIES_NOT_READY，0 消息、0 模型调用 | 闭环未通过，尚不能测回答延迟 |
| 本轮代码与数据影响 | 无源码/配置变更；只新增空测试会话和核查证据 | 原成果、租约与暂停状态保持 |

用户期限与待验收项只在 [B23](problems.md#b23今日课程闭环与-11-月-2-日发布验收)维护。此次是现状验证与交付收敛，不是七集完成、上线或性能修复的完成报告。

<a id="devlog-kimi-timestamp-pairs-20261101"></a>

## 2026-11-01：Kimi Parse 推理耗时与全量帧时间配对

### 问题与现状

10-31 将已合并 PR #20 的 Kimi 流式接入 PR #18 worktree 后，正式课程任务仍受长推理与 Refine 重算影响。14 个无工具 Understanding 的阶段中位数 320.173 秒；06:00–09:00 的 Refine 六轮耗 600.578 秒，本地取帧仅 6.153 秒，主要时段在模型流。四次 Refine 因整个 Agent 600 秒预算结束，一次首轮零 SSE；两次完成分析后版本冲突重做。模型返回 reasoning_content，现有 none 配置未发送关闭 thinking 参数。诊断与边界见[报告](../report/server/kimi-parse-trace-20261101.md)。

### 方案候选

用户讨论过取消视觉 overlap、前后半分页和额外 Tool，最终本次只授权：图片全量不变，改成每个 timestamp_ms 紧邻对应图片。采用最小输入组织改动，复用现有 direct JSON 与完整提交合同；不同时改并发、推理、精修范围、600/1800 秒预算或采样，避免混淆因素。时间标签增加少量文本；是否减少数帧及映射推理通过本轮出站与流事件观察，不预设收益。

### 方案验证

已有输入/重叠/跨来源/JSON/Refine/SSE 用例 54 passed，源码只调整 server/service/video_parse.py 的帧装配和已有断言。原 API 及隔离依赖均已退出，核对端口后恢复原数据库/ES/embedding/透传代理；通过正式 API 继续同一 117 Chunk 任务。原 20 个 Understanding、1 个 Refine 和 ASR 成果保留；09:23:05–09:33:08 实跑 603.084 秒，新增提交 10 个 Understanding、2 个 Refine。20 个出站 Understanding 均为 198 图/198 相邻标签/stream=true；其中 10 个与旧相同 Chunk 的图片 SHA、时间、其他参数及业务 Prompt 一致。Refine 第 8/9 轮耗尽 600 秒总预算后按计划正式暂停，保留 30/117、3/115、1/117 Indexed，原 ASR 行/SHA 不变、新转写 0。另一次 model_timeout 在暂停后返回，取消/截断另计。新成功 Chunk 的首片等待增加，整体未提速；旧区间 Refine 不构成新输入格式的效果对照。不同 Chunk 的续跑不能替代受控 A/B，人工质量与完整课程未验收。

### 指标对比

| 指标 | 10-31 流式基线 | 11-01 本轮 |
| --- | --- | --- |
| 内部 Chunk 图片 | 198 张，3 FPS、720 上限、±3 秒 | 20 个请求均 198 图/198 标签；10 个旧同块帧逐项一致 |
| Understanding 阶段 p50/mean/max | 320.173/335.174/563.118 秒，14 个成功样本 | 378.931/380.706/453.842 秒，10 个成功样本；不同内容不作因果比较 |
| 首 SSE 前 / reasoning 流 / JSON 窗口，平均 | 41.324 / 265.291 / 27.829 秒 | 174.702 / 179.634 / 25.511 秒；整体未提速 |
| output 中 reasoning | 123,355/144,985 tokens（85.1%） | 57,533/73,898 tokens（77.9%） |
| 新增 ASR | 0 | 实测 0，原行/SHA 不变 |
| 回归 | 上游 streaming 接入 146 项通过 | 本轮相关 54 项通过；不与旧测试相加 |

<a id="devlog-chat-deepseek-20261102"></a>
## 2026-11-02：推理与供应商接收耗时仍影响首字，关闭推理又暴露回答错误

### 问题与现状

Chat 增量已接通，但 Kimi low 的矩阵题首 token 仍等 23.248 s、整轮 52.186 s。Kimi 额度耗尽，需要通过另一个供应商继续验证首字及正确性。

### 方案候选

在独立测试配置切换 DeepSeek Flash，比较 low 与关闭推理；沿用原题、页面、代码和预算。主工作区配置未改，测试进程移除 Kimi key。关闭推理可能缩短等待，但不能假定质量等价。

### 方案验证

每档两题，八次模型请求实际均为 stream=true；四次浏览器请求的流式核验、持续增长和刷新恢复通过。长题输入与 Kimi low 完全相同，矩阵结果独立复算正确。工具题核心概念基本正确，但关闭推理新增“只能在 async def 使用”等错误，两档引用都留下未核实标记；具体模型措辞与 URL 校验原因见[报告](../report/server/chat-streaming-live-20261102.md#deepseek-20261102)。本轮保留 DeepSeek low 供体验，质量护栏和课程验收未通过，不扩大修改引用策略。随后在可见页面追加三轮：矩阵一般维度表述出现错误，反例追问后正确纠正；工具执行和继续回答可见。页面显示总耗时 10 / 2 / 16 秒，未采集新的浏览器单调时钟 FTT。

### 指标对比

矩阵题 DeepSeek low / 关闭推理的首 token 为 4.758 / 0.769 s，TT 为 14.569 / 7.989 s；工具题进度首 token 1.105 / 0.777 s，TT 27.262 / 14.101 s。长题最大正文间隔 0.827 / 0.620 s，本次未复现数秒停顿。两档 input/output 共 48,545/6,274 tokens，按公开高峰价和缓存明细估算 $0.01366，未含搜索成本。每格仅一个样本，工具题历史、缓存和负载不同；收益与质量问题一起保留，不据此报告稳定提速或总体准确率。

<a id="devlog-kimi-none-low-20261102"></a>
## 2026-11-02：Kimi 的 none 被省略，实际仍使用默认思考档位

### 问题与现状

真实长回答直到模型请求后 26.92 s 才收到正文；此前收到的是 reasoning。日志内容主要是篇幅/排版规划和矩阵计算，工具问题还反复权衡搜索与引用。配置虽为 none，Kimi Chat profile 实际省略参数，不能表达最低思考档位。

### 方案候选

按本次明确要求在 Chat/Agent 共享请求 profile 将 none 映射 low，显式 low/high/max 保留；不修改持久配置快照及不支持该设置的通用视觉合同。

### 方案验证

415 项相关回归通过；更新本任务独立 API 后，以新会话重跑同一道长解释，实际请求包含 reasoning_effort=low。最终正文与供应商一致、完成前持续增长、浏览器无错误。参数、原始日志位置与计时见[报告](../report/server/chat-streaming-live-20261102.md#kimi-low-20261102)。

### 指标对比

首 token 接收 27.211 → 23.248 s，可读文字 32.811 → 23.312 s，TT 61.594 → 52.186 s，reasoning 638 → 513 tokens。每档一个样本，负载未控制且 input token 相差 1；本轮采用显式 low 映射以消除配置歧义，不把该结果当作稳定性能收益或课程验收。

<a id="devlog-chat-streaming-live-20261102"></a>
## 2026-11-02：正文已提前交付，但模型接收流成批到达仍造成停顿

### 问题与现状

模拟回归不能回答真实 Kimi 开始输出后，页面是否仍等待整次调用完成。此次从 `fix/chat-streaming-ftt` 的 `10da2dca` 启动独立 API/Web，在专用空测试库用真实 Chrome 发送长解释及搜索问题。

### 方案候选

沿用既有 Kimi `k3.1-pro` 配置和正式产品入口，只开启诊断采集，关联实际请求、SDK delta、Server 快照与浏览器事件。先验证接入和计时，不以更换模型或调整推理参数混入流式效果。

### 方案验证

五次模型请求实际均为 stream=true。长回答在模型完成前有 15 次可见增长，最终持久正文与模型一致；两轮刷新恢复，浏览器无 pageerror。三次搜索依次为空结果、五个结果、失败，Agent 继续完成。原始证据、运行条件、截图与复算入口见[报告](../report/server/chat-streaming-live-20261102.md)。

### 指标对比

首 token、可读正文和 TT 分列，避免格式前缀或进度说明掩盖实质等待。长回答分别为 27.211、32.811、61.594 s；工具问题首段进度 13.234 s，TT 145.758 s。SDK 接收正文已有 3.5–6.3 s 批次间隔，当前只能确认上层增量已接通，不能归因到供应商或宣布平滑逐字达标。共 input 25,343 / output 4,328 tokens；每题一个样本，没有同条件 stream=false 对照，不计算提速比例。继续采用增量方案，课程观看页、Q02/Q03 重复与原片质量仍待验收。

<a id="devlog-chat-streaming-boundaries-20261102"></a>
## 2026-11-02：正文发布频率混入 Supervisor，流式交付职责需要分离

### 问题与现状

Chat 流式首版把协议内 `ChatTextDelta` 与 50 ms 发布频率带入 Supervisor，使回答组装承担了传输和写库频率策略；Gateway 也按 Chat 消息 ID 选择诊断目录。问题仍沿 [C23 / TRD](../design/03-product-reassessment/chat-streaming-trd.md) 跟进。

### 方案候选

独立 Gateway 通用正文事件，保留现有 SDK 解码；Supervisor 对每次有效增量组装并校验回答，Server 在持久化前合并快照。Chat 诊断目录改由 Server 注入通用作用域。复用原模型循环、Parse 接收和 HTTP SSE，不再增加跨层代理。

### 方案验证

真实 SDK 的模拟流经 Supervisor 和 SQLite 验证：首段立即可读，后续高频片段暂存，模型完成后刷新不再带实时标记；取消和断流保存暂存前缀，工具前后正文顺序保持。通用观察器的两个并发请求互不串流，私有摘要仍不展示。相关回归 596 passed / 1 skipped；原始结果见[报告](../report/server/chat-streaming-20261101.md#boundary-review-20261102)。

### 指标对比

本轮评价职责隔离与交付正确性，未做真实速度比较。发布策略从 Agent 移到 Server，增加一个通用事件模块和一个 Chat 快照组件；快照写入仍受 50 ms 合并限制，终态额外刷新最新前缀。MySQL 隔离配置缺失，真实模型 FTT / TT / token 与并发写入成本未测；未部署。

<a id="devlog-chat-streaming-delivery-20261101"></a>
## 2026-11-01：完整模型响应挡住正文交付，课程首字耗时无法真实计量

### 问题与现状

课程 QA 曾把完整正文到达时间误标为 FTT，旧 9.173 / 29.576 / 27.231 秒已撤回。上游默认 stream=true 解决了传输配置，但 Gateway 收齐、Deep Agents after_model 才发布，用户仍不能边生成边阅读。沿 C23 建立独立 [TRD](../design/03-product-reassessment/chat-streaming-trd.md) 和 [PR #25](https://github.com/owariband/Seekino/pull/25)，早期以 #18 worktree 试跑，首个需求提交只有 TRD。2026-11-02 核对 dev 已具备所需模型配置后，剥离 ASR 历史，改为独立向 dev 集成；试跑基线不再作为合并依赖。

### 方案候选

仅修改 stream 开关不能解决上层缓冲。采用公开正文的可选增量观察器，工具与结构化结果保留原完整校验；Supervisor 累积快照保留空格与网页来源规则，首段立即保存，后续最多每 50 ms 一份。输出后的失败不回退拼接另一答案，正文前失败仍按原配置 fallback。复用既有私有 trace 和 SSE，无数据库迁移。

### 方案验证

供应商暂停终止包时，真实 SDK 解码经 Supervisor 到 SQLite 已能保存 PROCESSING 正文。显式非流式、禁用正文观察器的缓冲对照、缺证、仅 reasoning 及浏览器完成后才展示均不能得到有效 FTT。Chrome 模拟页面在模型完成前增长两次，保存截图和事件。定向回归、命令与原始证据见[报告](../report/server/chat-streaming-20261101.md)。未调用真实模型，未重启共享服务；真实课程观看页、质量和性能基线仍待采证，测试不能关闭 C23。

### 指标对比

业务目标是正文可持续阅读及首字证据可信，因此先验证交付时序和计量反例，再讨论速度。后端 589 passed / 1 skipped，另新增摘要隔离用例 1 passed；前端 159 passed、类型检查与构建通过，Chrome 1 passed；跳过项依赖独立 MySQL 测试配置。模拟首字不得作为性能结果，真实 FTT、TT 和 token 成本本轮均未测。代价是新增可选 SSE 来源与模型轮次边界，以及比整包模式更频繁的快照持久化；50 ms 合并限制写入频率，真实并发下数据库压力仍需观察。采纳实现进入独立试点，不宣称提速或部署完成。

<a id="devlog-deepseek-web-search-20261102"></a>
## 2026-11-02：搜索使用未固定后端的 DDGS，切换模型未改变检索供应商

### 问题与现状

Chat 改用 DeepSeek 后，search_web 仍调用未指定 backend 的 DDGS，无法从模型配置判断真实搜索来源。已有工具样本还存在空结果和无效引用，需要将供应商接入与答案质量分开验证。[PR #28](https://github.com/owariband/Seekino/pull/28) / [TRD](../design/03-product-reassessment/deepseek-web-search-trd.md) 直接基于 dev；早期错误地将试跑环境写成 #18→#25→#28 合并依赖，现已剥离上游历史并纠正。

### 方案候选

接入官方独立 Search REST，复用现有 key、工具循环及标题/URL/摘要合同；不切换模型协议、不加入 Fetch 或额外生成调用。网页参数单独限制 128 字符，视频保持 500；按官方错误分级反馈，日志可确认供应商及耗时。首版移除 DDGS 后，配置变成强制 API；随后按产品边界修正为默认 DDGS 免 key、显式选择 DeepSeek，两种方式均保留。搜索失败明确返回，不静默更换来源；本机选择不替代用户选择。

### 方案验证

首版独立 dev 基线相关回归 432 passed，工具过滤说明调整后 Supervisor 137 passed。配置选择修正后 604 passed / 1 skipped；DDGS 无 key 与 DeepSeek 显式 key 各一次探针均返回 5 条，耗时 2.714 / 0.588 s，仅用于接入验证。真实页面两轮 9 次 Search 加一次探针均 HTTP 200、有结果。首轮普通关键词未找到直接官方文档；补充 site/lang 说明后，模型五次均限定官方站点并给出一条可核验文档链接。两个样本的无效引用和错误断言都保留，未因接口成功关闭质量验收。证据见[实施报告](../report/gateway/deepseek-web-search-20261102.md)。


2026-11-02 集成复核：#25 `04eecafd` 与 #28 `8ea667c0` 联合代码通过后端 1086 项、前端 159 项、typecheck/build；1 项可选 MySQL 检查缺配置跳过。#25 随后先合入 dev（`2cd27caa`），#28 同步 dev 并保留双方改动；源码与通过测试的联合副本一致。决定将流式交付和搜索配置进入 dev，课程、回答与引用质量待办继续保留。见[集成记录](../report/gateway/deepseek-web-search-20261102.md#2026-11-02与-chat-流式联合验证及-dev-集成)。

### 指标对比

关注实际供应商、等待、调用成本和证据正确性。页面两轮 Search 分别 4/5 次，单次 0.303–0.839 s；Server 整轮 12.859/13.765 s，模型调用 3/4 次。相比旧 DDGS 仅能确认供应商明确，输入与历史不同，未声称总体提速。7 次模型调用 input 42,456 / output 2,911 tokens；10 次 Search 估算 $0.0075，不含生成、非账单。第二轮仍有 3 处未核实链接和事实表述缺陷，C24 保持 TODO；采用接入实现并保留独立测试页面，未向主环境部署。

<a id="devlog-kimi-streaming-20261030"></a>

## 2026-10-30：Kimi 长 Chunk 非流式请求连续 504，阻塞 Parse

### 问题与现状

正式 Kimi direct JSON 和视觉工具调用固定 `stream=False`，MyGO EP04 首个长 Chunk 在 3 / 1 / 0.5 fps 下各一次返回 504。历史 `k3` Responses 流式实验已有成功记录，但没有及时对照正式 `k3.1-pro` Chat 接线，降帧实验没有解决问题。详细基线和适用边界见 [TRD](../design/03-product-reassessment/kimi-streaming-trd.md)。

### 方案候选

优先修复明确遗漏的流式接线，保留 FPS、Prompt、Schema、模型与推理配置以隔离变量。Kimi profile 自动使用 Chat SSE，直接结果与工具轮次共用 SDK 分片收集；收齐终止 choice 后校验，不执行增量工具。测试暴露旧工具校验只为 DeepSeek 保留 reasoning，因而同时在 Kimi Chat 轮次补回 `reasoning_content`。保留 SDK 零重试，传输读取失败/EOF 使用既有错误类型，取消关闭流，分片之间检查预算；无事件的阻塞读取仍受 HTTP 超时约束。

### 方案验证

独立分支 `fix/kimi-streaming`、[PR #20](https://github.com/owariband/Seekino/pull/20)，首提交 `218d96a1` 仅含 TRD。真实 OpenAI SDK + HTTP MockTransport 覆盖正式工厂、三种入口、尾部 usage、reasoning、工具参数、取消、预算、断流及诊断。相关七个测试文件 281 passed / 1 failed；唯一失败为既有 fallback context 用例，在未改的 `dev` / `df83c3f9` 同样失败。

22:59 只发出一次合成红蓝图请求，正式 `vision` 工厂、`k3.1-pro`、30k max tokens、60 秒、无自动重试，JSON 校验通过。探针首次执行在发送请求前因误读句柄层属性退出，修正探针后才发出这一次请求。

用户追加一次原 189 帧的真实素材授权，并明确要求直接测试 Parse；23:18–23:23 改为调用正式 `ParseAgent.chunk_workflow.InvokeUnderstanding()` → Server → Gateway，复用原帧和 ASR，仅在本地接收提交结果。实际发出请求与原失败请求核对一致（流式和传输控制除外）。338.941 秒完成，21 个事件通过 Schema、时间范围和 Canvas；另有 22 项 Parse Prompt/服务层测试通过。原始结果见 [实施记录](../report/gateway/kimi-streaming-20261030.md)。未扩展为 HTTP 上传、持久任务、Refine、索引、整集质量或服务部署验收。

### 指标对比

| 指标 | 修改前 | 修改后实测 | 边界 |
| --- | --- | --- | --- |
| Kimi 正式生成入口请求 | `stream=False` | `stream=True` + include_usage | 直接 JSON、legacy、Deep Agents 均由工厂测试覆盖 |
| 合成图流式完成 | 未测此流式版本 | 首片 5.520 秒、总计 7.431 秒、110 片 | 单请求，不能推算长视频性能 |
| 合成图 usage | 不适用 | 242 input、122 output，其中 84 reasoning | 总计 364 tokens，未估计真实视频 context |
| 原视频 Chunk | 原 3 fps 301.732 秒 504；其他两档各一次也失败 | 原 3 fps 流式 338.941 秒通过，首片 28.729 秒 | 单样本真实 Parse，通过不等于总体稳定性 |
| 原视频 Chunk tokens | 504 未返回 usage | input 238222 / output 11618（含 reasoning 9250） | 输入占配置窗口 90.874%，未重新实测低 FPS |

<a id="devlog-full-video-asr-20261029"></a>

## 2026-10-29—30：逐 Chunk 重复调用 ASR，长视频转写产生重复等待

### 1. 问题与现状

正式 ASR 逐 Chunk 调用，同一视频的相邻片段会重复等待转写，固定切分还可能截断跨界语音。需要改为先转写全片，原 ASR 节点只读取对应区间；改造不涉及 TimelineEvent 重构。整片转写能否改善识别准确率尚未实测。普通展示模式的时长已由前置提交 `c84a2169` 开放。

### 2. 方案候选

采用进程内视频级转写缓存，按任务和协调器租约隔离；新建 WhisperX 任务默认使用 video scope，历史任务仍使用 chunk。缓存准备成功后再发布媒体，Chunk 深复制所有相交 cues，保留原句和绝对毫秒。不新增持久 checkpoint 或事件身份，重启后仍需重新转写。将前移的 ASR 纳入已有租约计时和执行区间并集，避免时长统计漏掉这段工作。

### 3. 方案验证

离线替身模型验证并发两 Chunk 仅转写一次、相交边界、字词时间、深复制、恢复重建、失败与取消资源清理、旧配置和总时长。SQLite 验证视频计时拒绝失效租约，任务投影包括 ASR，缺失样本保持不完整。最终定向回归 **813 passed**（全片 ASR、配置、Worker、持久化、任务投影、全部 Parse V2 Agent 与观察合同）；保留既有 Starlette 弃用警告。独立工作区前端 production build（含 TypeScript）与 diff 检查通过。真实 WhisperX 全片、质量与峰值内存仍未测；未修改现有业务任务或部署运行服务。

### 4. 指标对比

| 指标 | 原行为 | 本次离线证据或限制 |
|---|---|---|
| 同轮两 Chunk 的 ASR 调用 | 每块调用 | 共享一次视频转写；恢复重新调用一次 |
| 跨界 58–62 秒 cue | 受 Chunk 音轨切分 | 两 Chunk 均收到完整原句与同一绝对时间 |
| 总有效时长 | 只计子任务执行 | 纳入视频 ASR，保留区间并集、缺失和失败口径 |
| 识别质量、资源与速度 | 待对照 | 未测；首个 Chunk 增加等待整片转写的时间 |

新增一个配置字段、区间选择函数和视频准备缓存，复用原 Gateway、任务和提交边界。状态入口为 [B20](problems.md#b20本地-whisperx-正式接入与字幕时间证据)。

2026-10-30 接续核验与集成（同一需求）：

- **问题与现状：** 本机日志在 00:29 停机前仍显示 Canvas 工具循环及 8,192 输出预算；一个 Chunk 在 666,900 ms 后因模型读取超时失败。11:27–11:30 的只读进程/status 核对显示 API/Consumer、Web、MySQL、ES 均未就绪，不能把已提交修复称为运行稳定。PR #9 又落后于 dev 的 `13114f83`/`80bb293d`，产生 devlog 合并冲突。
- **方案候选：** 将最新 dev 合入原功能分支，保留直接 JSON、节点内重试与最终失败停止机制，解决文档冲突时保留两侧记录。沿用内存 ASR 方案；使用 Video=1 控制整片准备、Parse=10 释放理解并发。没有修改本机仍为 Parse=2 的配置或启动真实任务。
- **方案验证：** 扩展既有测试为 2/10 个 Chunk，进入真实 Understanding 子图后用 Barrier 保证同时在途，对其中一个注入暂态超时；最终每个 Chunk 仅提交一次，ASR 每轮仍调用一次，协调器恢复再调用一次。组合回归 **1,014 passed、1 个既有 Starlette 弃用警告**；命令为 `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python -m pytest -p no:cacheprovider tests/server/test_full_video_asr.py tests/server/test_config.py tests/server/test_video_parse_worker.py tests/server/test_video_parse_repository.py tests/server/test_job_repository.py tests/server/test_video_parse_queue.py tests/server/test_video_parse_media.py tests/server/test_parse_output_budget.py tests/agent/video_parse_v2 tests/engine/parsev2/test_observations.py --tb=short -q`，使用已有 Python 3.12 venv，39.65 秒完成。原始临时日志 `/private/tmp/seekino-full-video-asr-dev-integration-tests.log`，测试与行为断言保留在仓库；与此前 813 项重叠，不累加。
- **指标对比：** 离线并发覆盖从 2 个扩大为 10 个 Chunk，新增理解失败恢复而 ASR 不增加调用的证据；实模速度、资源和稳定性仍未测。本机 WhisperX 超时仍为 1,200 秒，是否覆盖整节课程必须单独实测；旧任务普通 retry 不更新 scope/输出预算。下一步是新配置的隔离试点及端到端验收，不能直接把短请求 10 路成功当成长课程通过。

2026-10-30 落地补强与真实 ASR 冒烟（同一需求）：

- **问题与现状：** SQLite 复现 3 项失败：已有拓扑的 PARSING 任务重建 ASR 时，Chunk 仍可领取并提前计时；ASR Provider 异常没有增加 Prepare 失败计数；重复准备租约过期也未耗尽该预算。另外，新建观看问答的按需任务没有整片协调器，不能直接继承 video scope。用户随后将本 chat 的职责收回到 PR #9；此前仅修改本机 Video/Parse 为 3/3 并启动 MySQL、ES、embedding，未由本 chat 启动 API/Consumer 或创建新的课程解析版本。
- **方案候选：** 复用现有任务 detail 保存 `asr_prepared_lease_version`，在转写缓存和媒体都就绪后写入，Chunk 领取校验当前租约；新租约使旧回执失效。准备错误和租约过期复用有限 Prepare 失败预算。按需观看新任务保持 chunk scope。无需新表、持久转写格式或 TimelineEvent 迁移。
- **方案验证：** 修复后 Queue/全片 ASR 141 passed；扩大组合回归为 **1,017 passed、1 个既有 Starlette 弃用警告**，观看兼容单独 **26 passed**。组合命令沿上面的 1,014 项入口，新增 3 个恢复用例；观看命令为 `python -m pytest tests/server/test_realtime_understanding.py -q`。实模使用当前 large-v3 CPU/int8、batch 1、6 CPU threads，从原始 Micrograd 视频取 `[0,100000)` ms，调用实际 `VideoParseRuntimeService._prepare_video_asr`、Gateway、音轨提取与 WhisperX，再并发调用 10 次 `transcribe_chunk`；租约/计时持久层及媒体读取准入由探针替代，不修改业务数据库、不调用 Kimi。一次 ASR 成功，12 条 cues、334 个有效词时间，10 个窗口均非空，6 条 cue 跨窗口保留。证据：[结果](../../outputs/verification/full-video-asr-live-20261030/result.json)、[探针](../../outputs/verification/full-video-asr-live-20261030/probe.py)、[模型日志](../../outputs/verification/full-video-asr-live-20261030/probe.log)、[组合回归](../../outputs/verification/full-video-asr-live-20261030/regression.log)。
- **指标对比：** 恢复期领取/无界失败的 3 个复现断言由失败转通过；真实 ASR hook 和 10 窗口取证从未测变为一个成功样本。ASR 阶段 **331.318 秒**，探针进程峰值 RSS **2,565,750,784 bytes**（macOS `ru_maxrss`）；当时另一条开发 API/Consumer 已启动，因此存在共享机器负载，数值不代表独占资源性能、整片峰值或全课程 ETA。旧路径未做同条件 A/B，不报告加速或准确率提升；本次可支持提交评审，真实整节课程及 Kimi/Refine/Index 端到端仍待验收。

2026-10-30 PR 关联迁移：用户要求分支只表达需求类型，不含 Agent 身份。将同一实现提交 `b2fb02c4` 迁至 `feat/full-video-asr`，创建 [PR #12](https://github.com/owariband/Seekino/pull/12) 替代 [PR #9](https://github.com/owariband/Seekino/pull/9)。迁移时核对两个远端 PR 的 head SHA 一致；后续只更新 TRD、问题清单和本条关联记录，业务代码及既有验证结果不变。Agent 身份写在新 PR 描述中，不重新执行模型或解析任务。

<a id="devlog-kimi-concurrency-20261030"></a>

## 2026-10-30：Kimi API 并发能力未验证，无法据此提高 Parse 并发

### 问题与现状

目前还不确定 Kimi Code API 能否同时接受 10 路请求，因此不能直接据此提高 Parse 并发。官方介绍提到最多 30 路，但账号共享额度、滚动频控和实际请求负载都可能影响结果；配置中的 `codex_local.max_concurrency=10` 也容易与 Kimi 混淆。关联 [B21](problems.md#b21kimi-code-api-10-路并发能力未验证)，本次只验证账号能否接受这些并发请求。

### 方案候选

采用同一已配置 Key/`k3.1-pro`、Gateway Kimi profile 参数，发送不含业务数据的短 Python 输出题；做 3 次串行对照和两轮 10 路并发，关闭 SDK 重试及 fallback，用请求标识/整数答案校验响应完整性。HTTP hook 记录在途数与发出跨度，避免只创建多个协程却没有真正同时请求。选择有界短请求控制额度和现场干扰，不以此取代多模态长请求测试。

### 方案验证

2026-10-30 10:47（Asia/Shanghai）实测全部 23 请求成功；两轮并发分别 10/10，零 429、零网络错误、零重试。峰值 HTTP 在途均为 10，发出跨度为 5.957 ms 与 7.549 ms，响应模型均为 `k3.1-pro`。结果 token 合计 6,484，未查询套餐余额，不折算金额。没有修改服务配置、运行队列或业务库，不启动视频解析。API Key 未写入产物。

证据和复跑入口见 [报告](../report/gateway/kimi-concurrency-20261030.md)、[逐请求记录](../../outputs/verification/kimi-concurrency-20261030/results.json)、[在途事件](../../outputs/verification/kimi-concurrency-20261030/events.json)。此次为原始 API 测试，未验证完整 Seekino Agent 工具循环，也未审计其他同时使用该账号的工具负载。

### 指标对比

串行 3 请求整组 14.306 s，单请求中位 4.665 s；并发第一轮 10 请求整组 6.582 s、中位 5.126 s，第二轮整组 7.646 s、中位 4.717 s。题数不同且连接有预热影响，不据整组耗时比宣称加速倍数；两轮样本不报告尾延迟或长期稳定率。结论是短请求 10 路可用，长上下文、视频帧、持续吞吐及整季完成时长仍未验证；保留现有生产槽位，避免将供应商可接受的请求并发误当整个解析系统的最优设置。

<a id="devlog-release-parse-duration-20261029"></a>

## 2026-10-29：普通展示模式开放解析有效总时长

### 1. 问题与现状

服务端已经记录实际执行区间的有效总时长，任务页却只在 debug 模式展示，普通用户无法查看。这个数值排除了排队和停机时间，不等于从创建任务到任务完成的实际耗时。

### 2. 方案候选

直接复用已有时长字段和格式化逻辑，解除展示的 `isDebug` 条件；无需新增计时 API 或修改数据。内部执行计数及模型用量明细仍只供 debug 使用。

### 3. 方案验证

更新既有 release 行为测试：后端有效时长 125000 ms 显示为 02:05，同时继续隐藏内部解析计数。任务页 20 项测试、TypeScript 检查与 production build 通过。未部署生产服务，未做生产浏览器验收。

### 4. 指标对比

release 从不显示解析时长变为显示后端已有的有效总时长；未开始／未记录和已记录零值沿用原规则。未新增请求、依赖或数据迁移，不声称改善解析速度。问题状态：[F10](problems.md#f10普通展示模式隐藏解析有效总时长)。


<a id="devlog-module-publish-20261029"></a>

## 2026-10-29：稳定模块分组提交与并发修复隔离

### 问题与现状

hypnos 要求忽略根目录 `seekino/` 的参考分析与会话交接副本，并将其余已稳定改动按模块 push 到普通 dev。工作区同时存在正在进行的解析失败修复，不能将变化中的现场文件整包视为已经验收。

### 方案候选

从 `45e3262c` 建立临时源码快照，按忽略规则、Summary 标题与系列封面、观看页、上下文错误反馈、本地 embedding、WhisperX 基础接入、解析协议实验、公共文档拆分提交。共享文件按功能切分。`/seekino/` 与已有 `/assets/` 保留本地且忽略；带本机绝对路径的 `config/local-dev-config.yaml` 不纳入提交。并发新增的 OCR、provider token 校准和媒体等待恢复修复保留在工作区，不纳入本次候选。

### 方案验证

针对准备提交的源码快照运行 34 个后端测试文件：**1496 passed**，39.29 秒，1 条既有 Starlette/AnyIO 弃用警告。覆盖 Summary、资料库、上下文、embedding、ASR、解析任务与索引、启动装配和实验协议；使用测试隔离环境，不代表真实模型效果。前端资料库/观看页相关的 5 个测试文件 **90 passed**；`npm --prefix web run build`（含 TypeScript 检查）通过。`uv lock --check --offline` 通过，204 个锁定包。本轮未运行真实模型、重启正式服务、迁移数据库或重建业务索引。

本次验证快照保存在本机临时目录 `seekino-module-publish-v16btr2l`，不作为跨设备持久证据；对应测试入口及实现随模块提交。历史报告中的 `outputs/`、`assets/` 原始证据仍按原记录保存在本机或迁移材料中，不随源码发布，不能把新克隆仓库视为包含全部实验输入。

### 指标对比

从混合工作区改为八个可追踪模块提交；119 个文件纳入快照（共享文件可跨提交递进），参考视频、权重、数据库文件及本机配置不纳入。此次结果是提交范围与相关回归的确认；WhisperX 全系列解析、整库检索质量和并发修复的真实任务恢复仍按各项问题继续验收。

<a id="devlog-deploy-mcp-publish-20261029"></a>

## 2026-10-29：本机部署与 MCP 分组提交

### 问题与现状

hypnos 要求仅提交、推送已完成的本机部署与持久化目录、MCP 接入，并忽略新素材。多个会话共享 dev 工作区，当前还混有本地向量、WhisperX、Summary 标题和 UI 改动。B18 的历史真实短片验收使用当时完整工作区，不能当作本次分离提交版本的新实机验证。

### 方案候选

从 `424a2fb5` 提取两组必要修改，在独立临时副本验证；共享文件仅选取相关内容。保留原生启动器、媒体根默认值、FFmpeg 兼容和 SSE 停服修复，以及 localhost MCP 三工具、证据核验和 API 装配。`assets/` 未跟踪素材由 Git ignore 排除，已跟踪发布资产保留，媒体和数据库仍须独立备份；本地个人模型配置不入库。

### 方案验证

隔离副本运行部署、配置、生命周期、抽帧、媒体、持久层、MCP、bootstrap 和 HTTP API 的 11 个测试文件：898 项通过，2 项失败。失败项属于误选的本地文本向量新增测试，其对应功能不在提交范围；已将该测试文件完全恢复为基准版本并排除其改动，原有 5 个同类用例单独复验通过。未删改共享工作区中的这两个新增测试。`uv lock --check --offline` 通过，保持原锁定依赖版本，仅将既有 MCP SDK 显式列为直接依赖。原始日志在本机 `/private/tmp/seekino-publish-20261029/tests.log`，临时证据不随 Git 分发。

### 指标对比

本次限定为两组可独立追溯的提交；排除本地向量、WhisperX、Summary 标题及 UI 的其他改动。未重启服务、迁移真实数据或调用模型，没有新增实机性能与质量结论。B15/B17 的剩余业务验收继续按原问题记录推进。

<a id="devlog-whisperx-20261029"></a>

## 2026-10-29：WhisperX 正式可选接入与字幕字词时间

### 问题与现状

云端 ASR 调用有费用，原有句段时间也不足以按字词生成字幕。需要正式接入可选的本地 WhisperX，在降低 API 依赖的同时保留字词时间。核对 dev 后确认：本机实验直连 whisper.cpp，正式 Gateway 只有 Ark／openai_audio；开发配置文件名 `local-kimi.yaml` 也无法体现它同时管理多个供应商和模型角色。

### 方案候选

增加正式 `whisperx` 来源，在既有工厂内调用 WhisperX 3.8.6 的转写和 align，依赖/权重由用户选装。保留云 ASR。开发配置更名 `local-dev-config.yaml`。Gateway 复用 source/model runtime，Engine 转毫秒，Server 加原视频偏移并沿用 evidence JSON。无分数词移除上游插值时间；字幕排版与开关不由本次接入承担。

### 方案验证

首次 53 项定向测试中 7 项失败：测试环境未安装可选 NumPy，及测试修改冻结绑定。修正测试替身以匹配无 ML extra 环境，并使用不可变绑定副本；没有将真实模型失败改写为成功。随后 Gateway 配置/工厂/转写、Engine 和 Server 正式 ASR 入口共 189 passed。补查固定 upstream 实现，增加 tokenizer 及具体 Punkt 语言资源预检，防止缺文件时触发上游下载；新增 YAML 选择、Canvas 字词证据保留及回归后最终 **256 passed**。

扩大到 Server 配置、完整 Parse Worker 和 observations 回归：首次 512 passed / 6 failed，六项均在既有声纹匹配模块导入 NumPy 时失败。用 `uv run --no-sync --with numpy==2.2.6` 仅在临时环境补包，复验 **518 passed**。项目 `.venv` 未改变，复查仍未安装 NumPy。这两组测试有 4 项重叠；均无真实模型请求，数据库测试用隔离 SQLite，不等于 MySQL 运行验收。完整复验入口：

```bash
uv run --no-sync python -m pytest tests/gateway/test_whisperx.py tests/gateway/test_transcription.py tests/gateway/test_config.py tests/gateway/test_model_factory.py tests/engine/common/test_transcription.py tests/server/test_video_parse_worker.py::test_transcription_uses_frozen_source_prepared_media_and_absolute_milliseconds tests/agent/video_parse_v2/test_context_canvas.py -q
uv run --no-sync --with numpy==2.2.6 python -m pytest tests/server/test_config.py tests/server/test_video_parse_worker.py tests/engine/parsev2/test_observations.py -m "not live_agent" -q
```

依赖锁解析及 `uv lock --check --offline` 通过，新增 68 个可选依赖，既有包版本不变。默认环境未安装 WhisperX/NumPy；本轮没有下载权重、运行真实推理、重启服务或更换当前活动 ASR。原 `.env.local` 配置路径已更新，两个配置文件均可加载，旧文件不存在。相关 diff 空白检查和主 TRD 本地链接检查通过。

2026-10-29 后续实机部署（同日，覆盖上述安装前状态）：使用 `uv sync --frozen --inexact --extra whisperx --extra speaker` 安装项目环境；large-v3 与三种语言对齐权重逐文件校验。英语/日语原片、中文合成语音经正式 Gateway 成功，分别得到 42/9/38 个有效字词时间。首次因默认 Torch 缓存权限失败，改为项目内 `TORCH_HOME` 后通过；中文合成首次返回空 WAV，重新通过 macOS 语音服务生成后验证，未绕过空音频检查。补跑 WhisperX、llama.cpp embedding、transcription 和 text-only indexing 测试 **75 passed**。

「课程闭环进行」完成后独立复核 embedding 文档/查询的 1024 维单位向量，切换 `local-dev-config.yaml` 并重启开发服务。Qwen3 使用新 ES 索引和 generation 2，旧索引保留。8 集完整 Karpathy 原片经 Upload API 提交并形成 MySQL 任务，首集消费者已领取并调用真实 WhisperX；Kimi 视觉调用出现远端断开与 HTTP 504，进入自动重试，未将提交成功记作解析完成。模型固定版本、耗时、证据及恢复入口见[部署报告](../report/gateway/local/whisperx-deployment-20261029.md)。

### 指标对比

正式 ASR 来源新增本地 WhisperX；新合同保留 language/字词时间和对齐分数，旧响应形状回归通过。共享 runtime 测试中两次 Chunk 调用只有一次 ASR 加载、一次对应语言 aligner 加载；超时结果不会提交。API 成本减少属于本地方案的机制预期；三语单次调用耗时已记录，但整体吞吐、峰值内存、系统性识别质量和人工边界误差待测。中文样本的识别错误保留在证据中。依赖与各语言权重是新增维护成本。完整字幕功能未完成，不将字词证据接通写成播放器已支持字幕。主设计：[本地 WhisperX TRD](../design/03-product-reassessment/local-whisperx-asr-trd.md)，状态：[B20](problems.md#b20本地-whisperx-正式接入与字幕时间证据)。

<a id="devlog-llama-cpp-embedding-20261029"></a>

## 2026-10-29：本地向量直连 llama.cpp 与独立运行入口

### 问题与现状

上一轮已经跑通 Ollama 文本向量，但还缺少原生 llama.cpp embedding 适配器，本地模型接入到课程解析验证之间仍多一层服务依赖。需要直接连接 llama.cpp，缩短验证准备时间。本项只负责本地 embedding 和 Ollama → llama.cpp，Whisper／音轨对齐由另一项工作完成，不做全量解析。相关状态为 [B19](problems.md#b19课程本地文本向量与可关闭的视觉索引)。

### 方案候选

采用已有原生 llama-server 和 Qwen Q8_0 GGUF，不安装新的推理框架。Gateway 增加
`llama_cpp_embedding` 来源、能力声明与工厂接线；通过 `/v1/embeddings` 请求浮点向量，
校验响应模型、单条 index、维数、有限非零值并归一化。查询单独添加 instruction，
协议/指令使用独立 encoder revision。调用沿用 Gateway 用量、超时与取消边界。
保留 Ollama 适配器供已有配置使用，直连运行不依赖该服务。

新增 `scripts/run_local_embedding.py`，只启动准备好的原生程序与 GGUF，固定 last-token
pooling、单槽位、4096 token 上下文与 loopback 18843。它不下载模型、不启动 ASR，
也不是跨平台安装器；本次仅 Mac ARM64 实测。前台运行期间模型保持加载，未实现
Ollama 的自动空闲卸载，用户需显式停止，这是减少模型管理层后的维护取舍。

### 方案验证

原生程序来自此前校验过的 Ollama 0.40.13 发布包，提取其中独立 ARM64 llama-server；
`otool -L` 核对该架构只链接系统库。程序放在 `outputs/tools/llama.cpp/llama-server`，
相关许可证一同保留。GGUF 使用独立路径
`outputs/local-models/qwen3-embedding-0.6b/Qwen3-Embedding-0.6B-Q8_0.gguf`，与原文件
建立硬链接以免重复磁盘数据，运行不读取 Ollama manifest；SHA-256 已完整复核。
[安装来源与哈希](../../outputs/verification/llama-course-loop-20261029/standalone-install.json)。

独立进程启动后，通过真实 Gateway 进行文档、中文查询各一次编码，均为有限、
L2=1 的 1024 维向量；同时检查 Ollama 11434 端口未监听。6002 token 超长请求返回
400 `exceed_context_size_error`，没有静默截断。
[最终探测](../../outputs/verification/llama-course-loop-20261029/standalone-gateway-probe.json)、
[超长输入](../../outputs/verification/llama-course-loop-20261029/overlong-input.json)。

早期真实接线暴露 `scripts/local_services.start_elasticsearch` 默认创建多模态 mapping，
随后 CLI 按 text 合同检查失败。已修复启动器从同一模型配置读取 input_mode；失败时
创建的空验收索引保留，后续使用新的独立索引，没有删除或重建旧业务库。

在用户收窄范围前，已通过正式 HTTP 创建 Series 并提交唯一 60 秒 Micrograd 摘录，
原片范围 10:00–11:00；独立 MySQL 数据库 `seekino_llama_course_20261029_test` 与
`seekino_llama_course_*_20261029_test` ES 索引。任务
`b5b1f1c5-6d7b-48bd-b52e-d5cc26b2cf7b` 完成：1 Chunk、1 Refine、1 已索引 Chunk，
记录执行时长 109.346 秒，其中索引阶段 2.682 秒。该过程使用已有 Whisper.cpp 接口和
豆包画面理解，不能当作 WhisperX/强制对齐接入或课程内容质量通过。
[任务状态](../../outputs/verification/llama-course-loop-20261029/tasks-after-scope-change.json)。
用户明确分工后没有新增解析/检索/问答任务，已停止本次临时 API/Whisper，见
[范围收敛记录](../../outputs/verification/llama-course-loop-20261029/scope-stop.json)。

验证：新 llama.cpp 适配测试 9 passed；原本地向量/text-only 测试 41 passed；
本地启动器 83 passed（1 条既有 Starlette 警告）。测试覆盖调用合同、错误拒绝、
编码指令、工厂、关闭行为，以及多模态/text 两种启动映射。不宣称全仓回归通过。
未修改 Whisper 源码、默认业务模型配置或旧向量库；没有全量解析、重启恢复、
浏览器回看与追问验收。之后与 Whisper 工作合流时，应使用相同编码合同的新索引。

### 指标对比

| 项目 | 原 Ollama 试点 | 本次 llama.cpp 直连 |
| --- | --- | --- |
| 运行依赖 | Ollama daemon + runner | 独立 llama-server；11434 未监听仍可编码 |
| 运行文件 | 约 580.53 MiB 通用解压包，不含权重 | ARM64 可执行文件 19,658,832 bytes，另含许可证；非全平台完整包体对照 |
| 权重 | Q8_0，639,150,592 bytes | 同一 GGUF，未再下载 |
| 输出合同 | 1024 维、L2、查询 instruction | 相同维数/规则，独立协议 revision；未证明可直接混用旧向量 |
| 启动映射 | 本地脚本遗漏 text 合同 | 按配置选择，83 项启动回归通过 |
| 本机文档/查询编码 | 见上一轮测量，非同条件 A/B | 单次 314.54 / 20.80 ms，不作性能胜负或 SLA |

本轮交付是 embedding 接入与运行依赖的实际切换；整体课程闭环仍等待后续合流验证。

<a id="devlog-local-text-embedding-20261029"></a>

## 2026-10-29：本地 Qwen 文本向量、视觉开关与课程片段小实验

### 问题与现状

课程检索需要验证本地 Qwen3-Embedding-0.6B，并允许关闭视觉向量，OCR／VLM 仍继续参与理解。修改前，Gateway 的索引编码依赖 Ark，多模态合同强制要求 Chunk 视频向量和 Event 图片向量，供应商请求还曾返回 404。因此，只替换模型名无法让纯文本模型完成索引。本次对应 [B19](problems.md#b19课程本地文本向量与可关闭的视觉索引) 与 [主设计](../design/03-product-reassessment/local-text-embedding-trd.md)。

### 方案候选

沿用远程多模态编码可以保留视觉召回，但不能消除当前对远程配置的依赖。本次新增 Ollama 原生文本适配器，同时保留原多模态路径；没有安装或比较 BGE-M3、Qwen3-VL。`input_mode: text` 会关闭索引专用采帧、图片／视频向量和视觉召回，ASR／OCR／VLM 配置不变。模式、模型和查询指令冻结到任务中，新的向量空间使用独立物理索引。

查询使用配置的 `Instruct: ...\nQuery: ...`，文档直接编码；响应需要核对模型身份和维数，确认值为有限非零数，并做 L2 归一化，禁止静默截断。旧配置默认使用 multimodal，旧索引元数据保持兼容。索引初始化时从配置推导模式；不支持的 sparse 向量配置在启动或上传持久化前拒绝，BM25 仍可使用。上传页面在 text 模式下提示视觉向量已关闭，并隐藏无效的 FPS 控件；没有新增任意切换单个任务模式的入口。

新增的维护成本来自本地推理服务、模型权重和启动管理，ASR／VLM 的推理成本并未因此降低。同一个模型 tag 可能在重新下载后指向不同权重，因此本轮保存实际 manifest digest；后续替换权重时，必须重新核对模型身份并重建向量，不能凭相同的 tag 和维度认定向量空间一致。

### 方案验证

环境为 Apple M5、16 GiB、Elasticsearch 8.19.22。安装官方 Ollama 0.40.13 到
`outputs/tools/ollama/`，压缩包 SHA-256 为
`bae29252232b9e1358cf5801a7d65a07442af18fb5467cb68c7fc3711f59c511`。
模型为 `qwen3-embedding:0.6b / Q8_0`，权重 639,150,592 字节，manifest digest 为
`ac6da0dfba84a81fdbfbaf330198c33cd77c4cdfc53e8bc50eb581914a15621d`。
模型放在 `outputs/local-models/ollama/`，服务监听 `127.0.0.1:11434`，使用 Metal。
服务当前独立运行，尚未加入项目统一启动脚本；退出后可用本次
[启动脚本](../../outputs/verification/local-text-embedding-20261029/run-ollama.sh)恢复。

取 4 段真实 Karpathy 原片各 60 秒：Micrograd 10:00–11:00、MLP 20:00–21:00、
Backpropagation 20:00–21:00、Tokenizer 02:00–03:00。本地 Whisper large-v3-turbo Q5
英文转写分别用时 4.383 / 3.397 / 3.859 / 4.032 秒；原始转写未经纠错。人工将文本
投影为 OTHER Event，8 条中文问题在读过转写后编写、检索前固定。

通过 [实验入口](../../evals/local_text_embedding.py) 调真实 Gateway 与 Engine：4 Chunk
和 4 Event 使用本地 Qwen 编码，写入独占的随机 `seekino_local_text_test_*` 索引；
检查发布、readiness、读回，执行词法/文本融合和 Engine 同版本来源核验。每条查询
只编码一次，供两类索引共享。共 16 次文本编码，0 次视觉编码、0 次生成模型调用，
读回额外编码 0 次；本次索引保留供查看。没有远程模型 API 调用费用。

复跑命令（会新建另一个隔离测试索引，前提是本地 Ollama 与 ES 已运行）：

```bash
.venv/bin/python -m evals.local_text_embedding \
  --config outputs/verification/local-text-embedding-20261029/config.yaml \
  --dataset outputs/verification/local-text-embedding-20261029/dataset.json \
  --output outputs/verification/local-text-embedding-20261029/trial-repeat.json \
  --es-url http://127.0.0.1:9200 --keep-indexes
```

原始证据：[trial.json](../../outputs/verification/local-text-embedding-20261029/trial.json)、
[dataset.json](../../outputs/verification/local-text-embedding-20261029/dataset.json)、
[模型探测](../../outputs/verification/local-text-embedding-20261029/model-probe.json)、
[指标汇总](../../outputs/verification/local-text-embedding-20261029/metrics-summary.json)。
资料在本地 outputs 下，换机复跑需携带原视频、模型与实验材料。

验证分层：Engine 相关定向回归 395 passed；Gateway 本地/Ark/factory 定向回归 118 passed；
root 的 Gateway、text-only Server、实验入口和真实隔离 ES 组合 50 passed；最终 CLI、
配置、启动与上传的 sparse 修复回归 631 passed。这些集合有重叠，不相加为独立总数。
`npm --prefix web run typecheck` 通过。Gateway 配置测试另有 3 个既有失败，agent 以
HEAD 版本配置代码复核仍失败，属于旧 fixture/默认配置假设不符，未在本次修复。
没有运行全仓回归。恢复验证来自 Coordinator 替身测试；真实 ES 只验证发布和读回。

尚未验证完整 VLM 解析、正式 MySQL 任务终态、进程重启恢复、HTTP 回看与追问、整库检索质量，以及多任务并发时的内存占用。来源核验只覆盖本次输入事实、原视频路径和毫秒范围，不能等同于生产 MySQL 回源。本轮没有切换 `config/local-dev-config.yaml`（原 `local-kimi.yaml`，2026-10-29 更名）或主服务，没有迁移旧向量库，也没有批量解析全部课程。B19 因正式任务验证缺口保留 TODO。

### 指标对比

| 指标 | 修改前 | 本次实测 |
| --- | --- | --- |
| 无视觉编码完成索引 | 不支持 | 4 Chunk + 4 Event 发布/读回通过 |
| 中文检索英文课程文本 | 无同数据基线 | 两类索引均 8/8 首位命中预期片段 |
| 视觉编码次数 | 多模态合同必需 | 0 |
| 本地模型 GPU 驻留 | 未部署 | Ollama 报告约 1.155 GiB，非系统总内存 |
| 首次文档编码 | 未测 | 2.131 秒，包含首次加载影响 |
| 课程实验查询编码，8 次 | 未测 | 中位 20.94 ms，范围 19.40–31.44 ms |
| 编码 + 两类 ES 检索 + 来源核验，8 次 | 未测 | 中位 59.73 ms，范围 47.69–111.57 ms |

这只是 4 个候选片段的探索实验，问题又是在阅读转写后编写的，因此 8/8 不能作为整套课程的召回准确率。耗时不包含 HTTP、MySQL 或生成回答，也不能作为产品响应 SLA。本次确认了本地文本编码和无视觉索引可以运行，错误配置也能提前暴露；正式课程闭环和质量收益仍需后续实际运行验证。

<a id="devlog-series-artwork-20261029"></a>

## 2026-10-29：系列封面采用 Summary 候选与上次观看画面

### 问题与现状

用户觉得系列封面不合适，希望未观看时随机取各集 Summary 的推荐封面，观看后显示上次进度。原 Library 只选有关键帧的第一集；首页卡片有封面就不读取观看历史，大图还会用任意时间的预览帧盖掉静态封面。

### 方案候选

复用现有 `cover_uri` 与身份隔离的浏览器观看记录。服务端用 Series/Video ID 的稳定散列在 Summary 候选中抽选；比每次请求随机更稳定，且无需持久化随机状态。候选集改变时允许重新选取。前端只在有有效历史或缺少静态封面时加载原视频预览，保持毫秒和播放恢复合同。未引入跨设备观看记录或额外模型调用。

### 方案验证

后端 Library/Media/Cloud 权限回归 **74 passed**；前端 WatchHome、SeriesPage、PlaybackFrame、playbackProgress **47 passed**；typecheck/build 通过。新增测试首轮因 fixture 使用同一 hash 触发视频唯一约束、参数化数组被展开为函数参数而失败，分别修复测试数据和参数形状。多候选优先级、排序稳定、候选删除回退、过期观看记录、毫秒定位均有覆盖。

使用当前真实开发 API：原 `127.0.0.1` 页面保留用户进度，卡片帧实际 `currentTime=8.544`、可见且 readyState 4；用独立 localhost 站点存储验证未观看状态，Summary 图片成功加载，卡片没有 video 元素。随后关闭临时页。截图与 DOM 验收保存在 `outputs/verification/series-artwork-20261029/`，无需清空或伪造用户历史。当前真实库只有一个 Summary 封面，多集候选效果仅有隔离测试。服务经 `start.sh --branch dev start` 加载新源码，MySQL/ES 复用，无数据迁移。

### 指标对比

| 行为 | 原先 | 当前 |
|---|---|---|
| 未看系列默认封面 | 首个有关键帧的集 | 稳定随机的 Summary 封面；缺失保留回退 |
| 已看系列卡片 | 固定图或固定预览位置 | 上次观看位置的原片帧，本机为 8.544 秒 |
| Summary 无关键帧 | 不入系列候选 | 仍可作为系列封面 |
| 静态封面加载 | 大图会再取视频帧覆盖 | 未看时直接显示静态图；卡片图片懒加载 |

收益是让现有 Summary 成果真正用于系列展示，并能从封面辨认观看位置；未做审美盲评或大规模加载性能测量。Karpathy 当前仍无 Summary 成果，回退图不能称为 Agent 已选图。状态见 [F09](problems.md#f09系列封面未使用-summary-候选及上次观看画面)。

<a id="devlog-summary-title-20261029"></a>

## 2026-10-29：Summary 正式标题优先与内容标题回退

### 问题与现状

关联 [F08](problems.md#f08summary-标题未落到资料库展示且无正式标题时缺少回退)。用户询问 Summary 是否已接入解析及为何没有替换标题。源码与本机 MySQL 确认：末次 Refine 已同事务排队，独立 summary 消费槽实际运行，12 秒 Kimi 验收结果为 COMPLETE，简介及封面已发布；但官方标题限定导致本片 `title=null`，资料库又仅显示文件名，两个因素共同造成体验缺口。

### 方案候选

按用户确认的规则优先提取正式标题，没有可靠正式标题时生成简短事实标题；新增 `title_kind` 并复用现有证据校验、结果 JSON 和发布事务。正式标题仍需标题卡文字，生成标题可引用确实存在的场景/对白或已检查帧，长度上限 80 字符；不放宽集数、预告排除或租约/版本校验。前端资料库优先显示 `displayName`，文件名保留 tooltip 和回退。收益是普通素材也有可读标题；代价是生成措辞的语义忠实性需要模型判断和样例复核，引用存在不等于自动证明标题完全正确。

### 方案验证

Summary Agent / Service / Persistence 75 passed，前端 App/format 65 passed，typecheck 与 production build 通过。保留 [前状态](../../outputs/verification/summary-title-20261029/before.json)，在同一事务内只重置并领取验收视频当前 summary，复用既有 12 秒解析，调用 Kimi `k3.1-pro` 完成 5 次 summarize 请求；没有新增 ASR、Understand、Refine、Index 或整集调用。验收脚本首次因 DTO 不含展示字段在写入/模型调用前退出，改用 Video ORM 后执行成功，原运行证据未覆盖。

真实结果为「台阶夜谈《春日影》」，类型 generated；引用为粉发少女称赞《春日影》的原内容，台阶及夜晚由已检查原帧与同一 Chunk 支持。Assistant 核对原帧、引用、SQL 与页面，未用独立模型评分。浏览器确认资料库及观看页标题一致。最后在无活跃解析/总结/聊天时仅重启 API，加载新规则，MySQL/ES/Web PID 保持，健康与代理资料库查询通过。证据：[后状态及用量](../../outputs/verification/summary-title-20261029/after.json)、[资料库](../../outputs/verification/summary-title-20261029/library-title.jpg)、[观看页](../../outputs/verification/summary-title-20261029/watch-title.jpg)、[API 加载](../../outputs/verification/summary-title-20261029/api-reload.json)。

### 指标对比

| 指标 | 修改前 | 本次结果 |
| --- | --- | --- |
| 此片 Summary 标题 / Video display_name | null / null | 台阶夜谈《春日影》 / 同值，9 字符 |
| 资料库行标题 | native-acceptance-ep04-12s.mp4 | 台阶夜谈《春日影》 |
| Summary 实际集数 | null | null，组织集数仍为 1 |
| Parse 版本与状态 | 4 / COMPLETE | 4 / COMPLETE，Chunk 版本及来源指纹不变 |
| 本次 summary 单次耗时 | 未以同口径记录 | 59.591 秒，5 次模型请求成功，21,574 tokens |

只验证一段无标题卡短片的回退和展示；正式标题识别受离线回归保护，整季真实质量、标题卡发现率及延迟分布未验证。未来自动 summary 使用新规则，历史 COMPLETE 不隐式补跑；此项不恢复旧 MyGO 数据，也未启动 13 集重解析。

<a id="devlog-watch-chat-compact-20261029"></a>

## 2026-10-29：观看聊天面板收紧与设置折叠

### 问题与现状

关联 [F07](problems.md#f07观看聊天面板的固定栏和输入工具栏挤占正文空间)。用户提供的窄窗口截图中，顶部“边看边聊”、页签和暂停开关占据三行固定空间，底部工具栏继承移动端 44 px 按钮，聊天正文被挤压。用户要求去掉冗余标题、移动设置并压低输入框下部高度。

### 方案候选

选择合并顶部工具栏，把暂停开关收进原生 `details` 观看设置；补充点击外部、Esc 和关闭面板时的收起行为，复用现有偏好存储。输入区仅覆盖观看页的 `.embeddedPage` 样式，附件/发送按钮改为 30 px，工具行取消额外上边距，系列名保持单行并按可用宽度截断。保留输入区域与系列选择入口，避免删减实际功能；不新增设置页或组件依赖。

### 方案验证

`npm --prefix web test -- src/features/player/WatchPage.test.tsx` 为 24 passed；原暂停偏好用例增加设置默认折叠、Esc 焦点恢复、点击外部收起等断言。`npm --prefix web run typecheck`、`npm --prefix web run build` 通过。浏览器连接现有真实验收视频与已保存对话，在 491×815 窄窗口和 1280×900 桌面视口验证布局，检查设置开关、Esc、外部点击、聊天/选集切换、面板关闭重开；检查完已恢复默认视口，暂停偏好恢复为开启。没有发送新问题或调用模型。

证据：[浏览器量测](../../outputs/verification/watch-chat-compact-20261029/ui-report.json)、[窄窗口](../../outputs/verification/watch-chat-compact-20261029/compact-chat-narrow.jpg)、[桌面侧栏](../../outputs/verification/watch-chat-compact-20261029/compact-chat-desktop.jpg)、[设置弹层](../../outputs/verification/watch-chat-compact-20261029/settings.jpg)。未覆盖实体触屏设备或所有浏览器引擎。

### 指标对比

固定顶部由三行收敛为一行，改后实测 41 px；底部工具栏改后实测 30 px，空输入框实测 88 px，两种视口均无页面水平溢出。改前移动端按钮为 CSS 定义的 44 px，未重放旧实现做同视口像素量测，因此不报告整页净节省像素。正文可用空间增加，代价是暂停偏好需要多点击一次设置；交互状态仍由现有 React 偏好与原生 disclosure 管理，没有新增全局状态或依赖。此项不改变数据恢复、解析或问答业务质量结论。

<a id="devlog-native-local-20261029"></a>

## 2026-10-29：全原生 localhost 环境与 Kimi 业务验收

### 问题与现状

关联 [B18](problems.md#b18全原生-localhost-环境与真实业务验收) 与 [B17](problems.md#b17持久媒体目录与旧资料库恢复)。用户最终要求 MySQL、ES、API 和 Web 都在本机运行，避免 Docker，方便测试实验。既有 Python 3.12.16、uv、Node 24.22.1、npm 和 FFmpeg 9.0.2 可用，但没有原生 MySQL / ES；启动器不负责启动 ES，MySQL 默认数据仍在易被当作输出的目录。原片归档已完成，旧业务成果尚未找到，不能把新库初始化称为旧库恢复。

### 方案候选

按用户选择使用官方 macOS arm64 归档，安装程序放在可重新下载的 `outputs/tools`，数据库持久文件移出默认日志位置，采用 `data/mysql`、`data/elasticsearch`；媒体沿用 `assets/library`。本机 `.env.local` 选择二进制路径，保留凭据。既有 `start.sh --branch dev` 统一启动、检查、停止原生服务，不增加 Docker、独立队列或本地模型权重。ES heap 配置为 512 MiB、MySQL buffer pool 为 128 MiB，均仅绑定 loopback；这是配置值，不是整套服务的实测总内存或耗电值。

用户明确允许 EP04 原片 8–20 秒的 12 秒验收片向外部模型发送必要媒体/派生信息及检索问答，并进一步要求尽量使用 Kimi。本机有效配置单独保存在 `config/local-dev-config.yaml`（原 `local-kimi.yaml`，2026-10-29 更名），通过 `SEEKINO_MODEL_CONFIG` 选中，七个生成式角色使用 `kimi_coding/k3.1-pro`，ASR 与 embedding 使用 Ark 专用模型，向量保持 1024 维；不修改仓库面向其他环境的默认模型组合。验收只使用这一短片，未重解析 12 集归档素材。

### 方案验证

- 官方归档校验：MySQL 8.4.13，165,362,783 bytes，官方 MD5 匹配；ES 8.19.22，517,276,189 bytes，官方 SHA-512 匹配。下载中断后续传完成，二进制实际运行版本与选择一致。来源与校验值保存在 [setup-report.json](../../outputs/verification/native-local-20261029/setup-report.json)。
- 原生启动器加入 ES 启动、MySQL basedir 自动识别、checkpoint / Event 初始化、exec 后 PID 归属及退出竞态保护；专项最终 82 passed。旧 MySQL 非空目录仍要求明确选择，不会悄悄切换成新空库。现有 FFmpeg 9 不再接受 `-filter_script:v`，改为探测 `-/filter:v` 能力并保留旧版 fallback；抽帧与解析媒体 51 passed，含本机真实 FFmpeg。前端 `npm --prefix web run build` 通过。
- 四项服务启动成功，MySQL 28 张表及 22 条 checkpoint migration 可读；两个 ES 主分片正常，单节点 yellow 由副本未分配造成。API / Parse Consumer 健康，前端代理与直接 API 资料库响应一致。空库阶段完整 `stop → start` 通过且未重复初始化 MySQL；浏览器资料库和播放器正常渲染，Docker socket 不存在。记录见 [runtime-report.json](../../outputs/verification/native-local-20261029/runtime-report.json)。
- 短片上传与播放：上传、分片、complete 均成功，全文 HTTP SHA-256 与源片 `88a4220cf3a206ae94727c2a1b535b65d424f0f92618ebe07baaaa9c3b48484a` 一致；206 Range 字节与 `Content-Range` 正确，ffprobe 识别 H.264 / AAC、640×360、12.012 秒。浏览器实际播放从 0 推进到 12012 ms。证据见 [http-report.json](../../outputs/verification/native-local-20261029/http-report.json) 与 [播放器截图](../../outputs/verification/native-local-20261029/browser-player.jpg)。
- 首次 Kimi 配置继承了视觉 `high/medium`，在本机通用视觉适配器构造阶段失败；改为 `none` 后七角色构造检查通过。该路径实际省略 reasoning 参数，不表示关闭供应商 thinking。当前实现的 `retry` 保持冻结配置，必须用显式 `parseConfig` 的 `reparse` 才能采用修正配置；本轮据源码修正了原模型文档的错误说明。失败版本 1 保留，同一视频的版本 2 已完成 ASR / Kimi OCR，但理解出现反复工具调用并超时。
- Context 诊断：临时开启本地原始工具 trace，证实模型误填 Schema 字段后，压缩摘要丢失了“Extra inputs are not permitted”的纠错反馈；37 张图片固定估算约 75,776 tokens，也高于原 60,000 压缩目标。通用压缩改为近期反馈优先、保留有界错误/版本回执；真实记录离线重放从丢失错误变为保留错误，压缩后估算仅增加 4 tokens。直接 24 passed；扩大 Gateway 回归 243 passed、1 个既有 fixture 耗尽失败，已用 HEAD 原始 context.py 独立复现，不能写成全套通过。见 [真实记录重放](../../outputs/verification/native-local-20261029/context-feedback-trace-replay.json)。本机 Kimi 本地预算设为 262,144 tokens、压缩目标 150,000；未验证长视频或账号 1M 上下文权限。
- 观看页 SSE 暴露 Uvicorn 默认无期限 HTTP drain 会阻塞 lifespan 退出。`server.main` 增加 5 秒 HTTP 收尾期限，之后仍按原顺序等待业务清理，不跳过租约或强杀；原生启动、入口、生命周期相关测试合计 95 passed（含前述 82，不能相加）。
- 版本 3 的 Kimi 理解与 Refine 成功；索引调用旧 `doubao-embedding-vision-250615` 返回当前账号/接入点不可用的 404。改用 `251215` 的合成文本真实预检返回 1024 维，耗时 0.871 秒。新模型采用独立 Chunk/Event 物理索引，冻结的旧任务不改，显式新配置创建版本 4。旧模型并非全网停服：官方只标 EOM、保留存量服务，见 [官方公告](https://docs.volcengine.com/docs/ark/model-deprecation-notice?lang=zh)。
- 总结路径漏传工具 harness，导致同时约束必选工具与最终 JSON，真实六次响应均未调用工具。总结宿主改用已有 DeepAgents 完成工具合同，仍要求 `submit_video_summary` 成功；对应 Agent/Service/Persistence/Gateway 回归 166 passed。见 [诊断记录](../../outputs/verification/native-local-20261029/summary-harness-diagnosis.json)。版本 4 已加载此修复，真实总结成功，104 字描述及封面完成发布并通过 SQL/HTTP/文件哈希核对。

- 版本 4 最终为 `COMPLETE`，API `processingDurationMs=316737`（约 5 分 17 秒，非旧 SQL 兼容字段）；发布 1 个 Chunk、6 个 Event。查询“粉色长发女生说春日影是首好歌”返回这段视频和 [0,12012) ms，证据与原片开头字幕一致。Kimi 观看问答调用 `understand_current_video` 后回答中日原句，SSE `answer.completed`，42.8 秒，两条消息及最新 checkpoint messages blob 54,180 bytes 持久保存。见 [检索报告](../../outputs/verification/native-local-20261029/http-report.json)、[问答报告](../../outputs/verification/native-local-20261029/chat-report.json)。Parse/Refine 验收配置为 `maxModelCalls=12`、`maxAttempts=1`；Summary 与 Chat 沿用各自预算，不表示整个业务只有 12 次模型调用。
- 完整带数据重启：保持真实 SSE 连接，四项受管服务 10.418 秒正常停止，再用相同持久目录启动。只读事务核对最新任务、Chunk/Event 精确版本、媒体哈希、摘要和封面、消息正文、checkpoint 引用均通过。核验脚本早期因 SQL `usage` 保留字未引用而报错，修正查询后通过，未修改业务数据来迁就验收。见 [重启前](../../outputs/verification/native-local-20261029/persistence-before-restart.json)、[重启后](../../outputs/verification/native-local-20261029/persistence-report.json) 与 [SSE 停服记录](../../outputs/verification/native-local-20261029/sse-shutdown-report.json)。
- 浏览器实查修复：媒体 `readyState=4` 却进度条 disabled；测试复现 metadata 提前到达及同媒体时长刷新导致就绪状态被清空两条路径，未声称已唯一确定现场事件顺序。播放器改用 layout 初始化并读取已有 metadata，同一媒体时长刷新保留状态；48 项播放器/观看页相关测试、51 项播放器/身份隔离测试分别通过（重叠不相加），typecheck / production build 通过。浏览器重启后实测 Home、End、后退 10 秒，停在 2.012 秒，原问答可恢复；[前后证据](../../outputs/verification/native-local-20261029/player-readiness-diagnosis.json)、[最终截图](../../outputs/verification/native-local-20261029/browser-acceptance-final.jpg)。
- 用量边界：已记录全部失败/成功解析版本，而非只呈现最后成功一次。`model_usage` 中 107 条解析记录有 104 条返回 tokens，已报告总量 1,254,023（其中已报告 cached input 1,001,145 是 input 子集），另 3 条未知；本次 Chat 另有 3 条、13,338 tokens。`parse_model_call` 为空，数据库没有本次费用估算或账单金额；不把未知费用写成 0，两张表及 SDK 聚合不重复相加。额外合成文本预检单列，不计入视频任务。见 [用量历史](../../outputs/verification/native-local-20261029/usage-history-report.json)。临时详细 trace 配置和防休眠进程已关闭，既有诊断证据保留。

### 指标对比

本机从无 MySQL / ES、无法启动正式链路，变为四项原生服务可启动、HTTP 数据边界可访问、真实短片可上传与播放，持久数据库和媒体目录有明确保留规则。新增维护成本是两套本机数据库二进制及少量启动器生命周期逻辑；省去本机容器虚拟机。没有测量长期耗电差异，不以 heap / buffer 配置代替进程总占用。生成式配置已切 Kimi，真实短片验收中暴露的配置、Context 反馈、总结工具合同、长连接退出与播放器就绪问题已修复并完成本机闭环。最后成功解析约 5 分 17 秒、观看问答约 42.8 秒，只能作为这一样本的实测，不能视作长视频性能或全面质量达标。旧 MyGO 解析成果恢复仍是独立缺口。

<a id="devlog-persistent-media-20261029"></a>

## 2026-10-29：持久媒体移入 assets/library 与旧数据恢复核验

### 问题与现状

关联 [B17](problems.md#b17持久媒体目录与旧资料库恢复)。用户重新下载 MyGO，希望复用旧 MySQL 成果，并要求重要原片不要继续以 `outputs/server/artifacts` 为默认目录。本机旧媒体根实查无文件，原片此前已移到 Git 忽略的 `assets/example_video_mygo`；数据库保存的 `artifact://...` 不会自动扫描样例目录。最初 MySQL 3306 拒绝连接，Docker 未运行，不能以素材已到位代替旧库恢复。

同日全原生环境验收后，用户发现首页只有新验收视频，质疑已迁来的数据库为何没有恢复 MyGO。追加调查只读核对运行中 API 的连接目标、本实例全部数据库、已知 SQL 和迁移归档，区分“旧库已经存在但未连接”与“迁移材料未包含旧业务数据”；没有据此创建替代系列、导入 SQL 或重解析旧 MyGO。

### 方案候选

直接复制可保持路径，但会增加约 5.06 GB 的独立副本；指向根外样例目录的软链接不满足存储路径边界。选择现有 `SEEKINO_ARTIFACT_ROOT` 配置能力，将宿主机默认和本机有效值改成 `assets/library`，保留环境与 URI 合同。原片归档到 `sources/mygo`，通过同盘硬链接保留旧评测路径，待取得旧库记录后再按实际 URI 建立正式关联；不虚构系列、视频 ID 或解析成果。Docker 既有持久卷合同没有改动。

用户在恢复准备过程中明确不希望本机运行 Docker，已执行停止；云服务器部署方式仍在讨论。随后按用户授权将私钥移到本机 `~/.ssh/seekino.pem`（0600），保留既有配置并添加 `seekino-server` SSH 别名。主机可 ping 通，但首次直接连接 22 端口及独立 TCP 复核超时，尚未进入认证。用户补充已有 docrag 的 Clash 专用代理方案后，SSH 接入本机 SOCKS，并仅为新服务器 IP 的 TCP 22 增加同一日本节点优先规则。持久订阅规则和运行配置均备份、校验并热加载，12 个既有代理组选择保持不变；随后以 `ubuntu` 成功登录，第二次合成数据传输也成功，规则计数记录两次命中。先前超时不能据此归因为远端安全组。

远端只读检查：4 vCPU、约 7.25 GiB 总内存／6.67 GiB 可用、约 107.6 GiB 磁盘剩余和 1.94 GiB swap；常见项目路径未发现 Seekino，3306/9200 未监听。未安装或启动远端数据库、上传素材、部署应用。可选分工是本机 API/前端/原片、云端 MySQL/ES，避免先上传全部素材，但数据库跨代理访问的实际性能未验证。

### 方案验证

- `test_config.py`、`test_local_services.py`、`test_artifact_storage.py`：422 passed、1 个 Starlette 弃用 warning，17.63 秒。验证默认值、显式覆盖与既有存储边界，不代表真实资料库可用。
- 12 个完整 MP4 共 5,055,403,557 bytes，移动前后 SHA-256 和大小一致，`ffprobe` 可识别 H.264/AAC；新归档与样例路径 inode 相同。10 集哈希命中历史验收记录，EP01、EP07 历史哈希未确认，第 11 集 `.part` 保留在 Downloads。实际 `.env.local` 解析为 `assets/library`，12 个持久原片路径均未被 Git ignore。记录见 [原片清单](../../assets/library/recovery/mygo-20261029.json)。
- 限定检查换机报告、personal 迁移清单和 `seekino-archive-20261028`，未发现旧 MyGO 业务备份。另在 `~/Documents/ChatGPT/casual/work/seekino-rename-20261028/database-before.sql` 找到 57,017 bytes 的 MySQL 8.4.13 dump：28 个表结构，仅 `checkpoint_migrations` 含 INSERT，无视频或解析业务行。未导入该空业务备份，不从检查范围推断所有数据已丢失。
- 追加实机证据：运行中 API PID 85892 的进程环境与 `.env.local` 均连接 `127.0.0.1:3306/seekino_development`，输出未包含凭据。只读 `@@datadir` 确认为仓库 `data/mysql/`，版本 8.4.13；`SHOW DATABASES` 只有四个系统库和一个 `seekino_development`。该库 28 张表中，`series=1`、`video=1`、`video_parse_task=4`、`chunk_parse_content=2`、`interval_parse_content=2`。这是当时单条验收视频的快照，不是旧 MyGO 13 集已经恢复后被首页隐藏，也未发现同实例内另一个旧业务库可直接切换。
- 核对原始库名与导出来源：`/Users/hypnos/Documents/ChatGPT/casual/work/seekino-rename-20261028/baseline-before-rename/deploy/README.md:137` 记载旧主业务库为 `anivag_local_20261010_development`；`/Users/hypnos/Documents/ChatGPT/casual/work/seekino-rename-20261028/database-before.sql:3` 的头部却是 `anivag_development`，SHA-256 为 `b8f68819f1906fd3b33e30fb8df17193efcd92fd5fe1045b05972db643e2a56f`，唯一 INSERT 位于 `checkpoint_migrations`。该 dump 同目录的 `model-and-namespace-notes.txt:65–67` 也记载切换前业务表为空、索引 0 文档，因此使用新空开发库。现有文档中的 `seekino_local_20261010_development` 是命名空间修改后的文字，不能据此推定真实旧库已经搬迁或改名。
- 核对迁移范围：`/Users/hypnos/workspace/restore-report.json:354` 明确写明目录迁移未恢复数据库等运行依赖；仓内[换机材料范围](../migration/20261023/README.md#仍需私下备份的内容)和[迁移清单](../migration/20261023/manifest.json)也将数据库备份列为私有材料。使用 `rg` 有界检查项目、`seekino-rename-20261028` 和恢复报告指向的 `seekino-archive-20261028`，并只读检查 rename 目录的 `source-before.tar.gz`、`personal-before.tar.gz` 以及 archive 目录的 `source-snapshots.tar.gz` 成员；其中只找到源码迁移 SQL，没有旧业务 dump 或 MySQL 数据文件。归档内 `Seekino/.env.local` 本来就指向空业务库 `anivag_development`；本机旧路径 `outputs/local-services/mysql` 不存在。没有启动 Docker、停服、导入 SQL 或写入业务数据；未检查到的旧设备、其他备份和停止的实例存储仍不能排除。
- 本轮没有读到旧业务库，未关联正式 video URI、恢复派生媒体或验证播放/检索；没有重解析、ES 重建、供应商请求或付费模型调用。源码目录修改与旧资料库恢复分别报告。
- SSH 合成上传：16 MiB 数据传给远端 `wc -c` 计数后丢弃，没有远端文件；包括建连在内共 16.942 秒，有效吞吐约 7.92 Mbps。按该单次样本线性估算 5.055 GB 约 85 分钟，仅供选择部署位置参考，不是视频实际上传或持续带宽测量。

### 指标对比

宿主机三处默认入口及本机有效配置由 `outputs/server/artifacts` 对齐到 `assets/library`，持久媒体的目录语义更明确；历史 URI 和存储算法不变。12 个原片从仅存在于忽略的样例路径，增加可见的持久归档路径，新增视频内容占用为 0 bytes（硬链接的目录元数据另计）。硬链接共享修改，不是独立备份。旧视频播放、历史解析成果与搜索可用性尚无恢复结果，不能宣称业务闭环完成；后续取决于旧业务数据来源和选定部署位置。

追加核对将当前缺口定位为：正在使用的实例及已检查迁移材料均未包含真正旧主业务库，而已找到的 dump 来自另一空业务库。B17 保持 TODO，下一步仍是取得 `anivag_local_20261010_development` 的业务备份或完整旧实例存储，再核对原片引用和索引；现有证据不支持“旧 MyGO 已全部永久丢失”的结论。

同日用户随后确认旧电脑与整机备份均不可用，并要求核对项目 `docs/migrations`。已逐项检查 22 个 SQL，INSERT 目标只有 `_bm_*` 临时结构校验表、默认本地 user/tenant、checkpoint 版本表，没有旧 MyGO 业务行；这些文件可升级已有库，不能恢复丢失内容。同时检查 personal 本地全部 Git 历史的备份候选、AniVAG `untracked.tar`、学习报告源码 tar/zip，以及 Documents/Downloads/Desktop/workspace 的数据库和归档候选；未发现可恢复的旧业务库或完整解析导出。本机 Time Machine 未列出本地快照或目的地。Docker 磁盘仍存在，但本轮没有启动 Docker 或读取其文件系统内容，不将其计作已排除；10 月 28 日初始化记录与现有 SQL 均指向当时新建的空库。审计证据见 [database-audit-20261029.json](../../assets/library/recovery/database-audit-20261029.json)。未导入 SQL、修改业务库或调用模型；12 集完整原片约 284.10 分钟仍可用于后续重建，第 11 集仍为 `.part`。重建会产生新的解析结果，不能称为原库恢复，超出已授权 12 秒实模验收的整集调用尚未执行。

<a id="devlog-interview-preserve-20261029"></a>

## 2026-10-29：面试前保护旧闭环并撤销裁剪

### 问题与现状

用户明确次日（2026-10-30）面试需要旧的解析、导出、检索、问答与陪看闭环，旧能力还服务于其他工作；新 SVG／Three.js 创作闭环短期无法作为已完成能力展示。先前仅从新作品的生产调用判断裁剪，遗漏了面试、研究与旧能力依赖这一使用边界。关联 [B16](problems.md#b16面试前保护旧闭环并撤销-npc-实验与-acp-client-裁剪)。

### 方案候选

停止继续裁剪，恢复本聊天此前删除的 NPC 实验、ACP Client、专用测试及依赖；不回滚整个工作区。逐项确认 9 个删除文件在裁剪前没有用户修改后，从 Git 原内容恢复；四份只有本轮退役改动的模块／历史入口恢复原内容。pyproject、uv.lock 与设计总索引仅逆转本聊天的删除片段，保留此前 MCP 新增及其他工作。

面试前保留原功能和运行合同，不实施 Chat、Cloud、Web、供应商适配或数据库的退役与迁移。新方向以待验证探索表达；项目介绍围绕业务问题、方案取舍、验证结果与未解决边界组织。

### 方案验证

- 9 个文件已恢复，相关源码／测试与 Git 原内容一致；ACP 依赖与锁记录恢复后，pyproject 与 uv.lock 相对 HEAD 仅剩此前已有的 MCP 直接依赖新增。
- `UV_CACHE_DIR=/private/tmp/seekino-uv-cache uv lock --check --offline`：136 packages，一致性检查通过。
- `UV_CACHE_DIR=/private/tmp/seekino-uv-cache uv run --no-sync python -m pytest tests/gateway/test_bridge.py tests/training/test_character_npc_prepare_sft.py tests/gateway/test_model_factory.py tests/gateway/test_agent_factory.py tests/server/test_bootstrap.py tests/server/test_mcp.py tests/server/test_mcp_transport.py tests/server/test_mcp_retrieval.py -m 'not live_agent' -q`：364 passed，47.98 秒，1 条已有 Starlette/AnyIO deprecation warning。包含恢复的 ACP/NPC 专用测试及模型工厂、启动装配、MCP 定向回归；不是当前真实视频演示验收。
- 只读探测默认 localhost 5173、9621、3306、9200，本次检查时均未监听；不能据此排除其他端口或远端部署。仓库保留素材库、检索和陪看截图及历史 benchmark，但它们不能替代明天运行环境的预演。本轮未启动／重启服务、访问真实模型或迁移数据。

### 指标对比

撤销上一轮 792 行源码、858 行专用测试与 4 行训练依赖的删除，锁定包数从 135 恢复至 136。该恢复保护既有工作范围，不宣称性能、准确率或作品质量提升。当前没有本聊天引入的功能裁剪；后续优先完成可复核的旧闭环演示准备与面试表述。

<a id="devlog-pv-scope-prune-20261029"></a>

## 2026-10-29：按角色宣传片目标退役 NPC 实验与 ACP Client

本条是当时的删除经过；随后用户明确面试和其他依赖，本次删除已全部撤销，当前状态见 [恢复记录](#devlog-interview-preserve-20261029)。

### 问题与现状

关联 [B16](problems.md#b16面试前保护旧闭环并撤销-npc-实验与-acp-client-裁剪)。用户明确当前闭环：assets 艺术参考与 MyGO 视频支撑剧本、分镜和特效理解，由 Agent 融合风格，制作约一分钟、围绕千早爱音与“爱与勇气”主题的 SVG／Three.js 宣传片。完整原始目标与研究边界见 [既有研究笔记](../research/2026-10-29-reference-driven-svg-threejs.md)。用户要求裁掉不服务于该闭环的复杂度。

依赖核查确认 `training/character_NPC/` 仅由专用测试引用；`gateway/bridge/` 是未接线的 ACP Client，仅由自身及专用测试使用，未进入 Server bootstrap。它与已实现的 Server MCP 是相反方向的接入，删除 ACP 不删除外部 Agent 素材入口。

### 方案候选

先删除上述两组独立源码、专用测试、训练 requirements 和 `agent-client-protocol` 依赖，并更新模块入口和历史源码链接。历史设计与研究保留，原有 MCP 未提交修改保留。没有引入替代抽象、功能开关或新部署形态。

依赖审查同时发现内部 Chat/陪看可以退役，但需一起拆服务装配、OpenAPI 定制、会话存储和旧短片素材脚本；Cloud 身份需保留本地 User/Tenant 初始化，整套 Web 删除还会失去已有上传与任务管理入口。这些仍是待用户决定的产品兼容性边界，本条没有实施。正式 Parse 仍使用 Deep Agents 多模态工具执行，不能因 Chat 可删而一并删除共享 harness。原片、时序、角色证据与纠错职责继续服务于本次制作目标。

### 方案验证

- 剩余生产代码、测试、evals、脚本和技能 Python 中未发现 `gateway.bridge`、`acp`、`training.character_NPC` 的导入。
- 直接 `uv lock --offline` 因临时 cache 缺失已有 Claude SDK 的解析元数据而失败；按现有锁文件仅移除 ACP 包及根依赖引用后，`UV_CACHE_DIR=/private/tmp/seekino-uv-cache uv lock --check --offline` 通过，135 packages，其余版本保持。
- `UV_CACHE_DIR=/private/tmp/seekino-uv-cache uv run --no-sync python -m pytest tests/gateway/test_model_factory.py tests/gateway/test_agent_factory.py tests/server/test_bootstrap.py tests/server/test_mcp.py tests/server/test_mcp_transport.py tests/server/test_mcp_retrieval.py -m 'not live_agent' -q`：319 passed，33.54 秒；1 条已有 Starlette/AnyIO deprecation warning。覆盖保留的模型工厂、服务装配与 MCP 合同，使用隔离替身/SQLite，不证明真实模型效果。
- 未启动正式服务、修改数据库或索引、删除媒体、调用真实模型、制作作品、commit 或 push。真实素材到一分钟作品的收益未验证。

### 指标对比

两组原有 9 文件共 1,654 物理行被删除：源码 792、专用测试 858、训练 requirements 4。直接依赖减少 1 项，锁定包从 136 减至 135。删除的测试仅服务于已退役模块，保留路径的 319 项定向回归通过。源码和测试行数分别报告，不把删除测试算成产品实现减少。

这次减少的是两条无生产消费者的维护分支；未测得解析时间、检索精度或最终成片质量变化。内部 Chat/Cloud/Web 的大范围裁剪尚未实施，不将这次小范围退役称为整个项目已收敛。

<a id="devlog-local-mcp-20261028"></a>

## 2026-10-29：localhost MCP 与外部 Agent 检索接入

### 问题与现状

关联 [B15](problems.md#b15localhost-mcp-与外部-agent-素材取用闭环)。10 月 28 日提出、跨午夜实施。用户优先要求在 10 月 30 日早上前通过 Codex 演示 Seekino 的素材取用，首版明确 localhost。已有 Event 检索只注入内部 Agent，缺少对外工具发现、稳定证据读取与媒体交付。Cloud 的通用执行和 HTML 作品后置；用户确认演示先恢复旧机 MyGO，再提供新系列。

本机 `.env.local` 的非秘密配置指向 development/local、API 127.0.0.1:9621、`outputs/server/artifacts`。当前可见监听中没有 API/MySQL/ES，该媒体根为空；未启动正式服务或执行数据迁移。不能将此处的隔离 fixture 当作 MyGO 召回结果。

### 方案候选

选择同一 API 进程挂载 `/mcp`，复用已安装并锁定的 `mcp==2.2.0` SDK。工具合同来自 Python 类型、Field 参数说明和 docstring，SDK 发布 `tools/list` 并分派 `tools/call`。`McpRetrievalService` 只组织本地范围、有界输出和版本化回读；Event 排序和 SQL 核验仍由原服务执行。没有引入内部 Chat 循环或新执行器。

协议限定 local 和真实 loopback，校验 Host/Origin、拒绝代理转发；Cloud 不挂载。`evidence_ref` 是带来源版本的定位引用，不是授权凭证；回读重新 hydrate，时间以 ms 输出。原片 URL 复用现有媒体接口，缺失媒体明确警告。方案及阶段边界见 [主 TRD](../design/03-product-reassessment/mcp-access-trd.md)。

### 方案验证

- `UV_CACHE_DIR=/private/tmp/seekino-uv-cache uv lock --check --offline`：136 packages，锁文件一致。MCP 已是传递依赖，本轮只显式声明直接依赖，未升级现有包。
- `uv run --no-sync python -m pytest tests/server/test_mcp.py tests/server/test_mcp_transport.py tests/server/test_mcp_retrieval.py -q`（使用上述临时 uv cache）：53 passed。包含真实 SQLite/Library/ArtifactStore/MediaService 的来源回读与版本 1→2 后拒绝旧引用；ES 和 codec probe 使用 stub。
- `uv run --no-sync python -m pytest tests/server/test_bootstrap.py tests/server/test_api.py tests/server/test_video_event_retrieval.py tests/server/test_media_views.py tests/server/test_search_lexical_contract.py -m 'not live_agent' -q`：260 passed。两组共同出现已有 Starlette/AnyIO deprecation warning。
- 临时 loopback Uvicorn 端点使用本次真实传输代码、明确标记 `TEST_FIXTURE_ONLY` 的目录服务；MCP 2.2 SDK 完成初始化、发现三个工具并调用 `list_series`。结果见 [SDK 网络证据](../../outputs/verification/mcp-local-20261028/sdk-smoke.json)。测试脚本初次沿用旧 SDK 三流返回而失败，按本机 2.2 的两个流签名修正后成功；生产代码不受该脚本错误影响。
- 使用本机 `codex-cli 0.165.0-alpha.1.2`、临时 MCP 配置、ephemeral 会话仅允许 `list_series`；模型采样连续 `request timed out`，110 秒后结束，服务端业务调用数为 0。保留 [摘要](../../outputs/verification/mcp-local-20261028/summary.json) 与 [Codex 事件](../../outputs/verification/mcp-local-20261028/codex.jsonl)。不能称为模型自主调用成功；全局 Codex 配置未修改。
- 随后使用同一实际 CLI 的 app-server 协议，创建临时会话，按名称禁用既有 MCP，仅启用本次测试端点。`mcpServerStatus/list` 返回 connected 及三个工具的名称、说明和参数 Schema；`mcpServer/tool/call` 直接调用 `list_series`，宿主记录恰好一次，返回唯一 fixture 名称。全程 0 个模型 turn。证据：[真实 Codex 工具清单](../../outputs/verification/mcp-local-20261028/codex-appserver-tools.json)、[调用结果](../../outputs/verification/mcp-local-20261028/codex-appserver-smoke.json)。它验证实际客户端发现/执行，不能替代前述失败的模型自主调用或真实素材验收。

未验证真实 MySQL/ES/模型检索、MyGO 媒体下载和制作作品；用户准备恢复数据后再执行。临时测试进程退出后已关闭端点。未重启正式服务、重建索引、迁移、commit 或 push。

### 指标对比

| 维度 | 修改前 | 本次结果与限制 |
|---|---|---|
| 对外工具 | 无产品 MCP | 三个工具的发现、调用与参数说明可用 |
| 证据回读 | 内部 Agent 状态组织 | 独立引用、SQL 重验、按需分页；不依赖原 Agent run 内存 |
| 素材获取 | HTTP 媒体能力已有 | 工具提供绝对本机媒体 URL；真实素材仍待恢复 |
| 自动化验证 | 无 MCP 覆盖 | 53 个定向测试、260 个既有相关回归通过 |
| 实际 Codex 客户端 | 未测 | app-server 发现三个工具、一次直接调用成功；输入为明确 fixture |
| 模型自主调用 | 未测 | Codex 请求超时，未完成，保留失败记录 |
| 数据与运维成本 | 已有 API/DB/ES | 无迁移或新常驻服务；新增 SDK 入口和薄业务投影 |
| 业务交付 | 外部 Agent 无正式入口 | 实现可接入，真实素材到作品闭环尚未完成 |

<a id="devlog-parse-quality-attribution-20261029"></a>
## 2026-10-29：身份缺证归因修正与多片段质量验证计划

### 问题与现状

47 秒爽世画外音在 K3 和豆包中都被归错角色，直接影响按人物检索和回看。两个模型当时都只收到帧和无身份转写，因此不能据此判断豆包 non-thinking 的质量更低。身份、合并和剧情立场可能来自同一条缺证错误链；重复运行同一片段也不能证明问题在其他场景中同样存在。

### 方案候选

保持精简 JSON 及既有并行取舍，新增 [主 TRD §4.7](../design/03-product-reassessment/video-parse-performance-trd.md#47-多片段质量验证计划分开模型能力身份补证与调度)，分别检验共同输入下的视觉/内容质量、声音身份补证、同豆包 thinking 消融、同依赖和上下文下的串并行。Refine 是处理阶段，声音/可信参考是证据；匿名音色簇不能直接给角色姓名，不预设音色补丁必然解决。用户进一步指出真正的串行基线会传递前文，可能无需独立跨块 Refine；因此架构对照修正为带历史的轻量串行 workflow 与现有并行及实际 Refine，不强制两者相同历史和后处理。

### 方案验证

本次只复核已有输入条件与结论、由独立 Agent 审查实验设计并修改文档，没有新增模型调用、金标、样本运行或生产修改。建议先选 6 个新的连续 2 分钟片段，按原 60 秒 Chunk 得到 12 块；同输入两模型一次筛查建议 24 次。具体路径/窗口、独立人工金标和预算待冻结；EP04 前 60 秒保留为回归，不计新验收样本。更长单次输入另作变量，不能暗中降帧或换上下文。

### 指标对比

| 维度 | 已有证据 | 本次修正与后续口径 |
| --- | --- | --- |
| 47 秒说话人 | 两模型均错，原输入无声音身份 | 错误保留；从供应商/thinking 独有劣势证据中拆出，按证据充分/不足分层 |
| 独立样本 | 一个 60 秒片段多次重复 | 计划扩展多作品、多场景连续序列，尚未执行；不把重复次数当样本多样性 |
| 模型与 thinking | K3 low 对比豆包 disabled | 前者是实际配置比较；thinking 因果需同一豆包版本单独消融 |
| 身份与架构 | 单块独立请求不代表带历史串行；尚无完整策略对照 | 分开评估补证；架构比较允许串行前向传递上下文且不强制 Refine，对并行计入实际 Refine/重算成本，核对最终质量与整体实际耗时 |

收紧结论增加标注与独立对照工作量，避免把输入缺口误判成模型或架构因果。更多样本允许支持、否定或限定原判断，不以证明豆包较差或并行必胜作为目标。原 XML 不采用的决定保持，详细失败记录保留在[质量复核报告](../report/agent/video_parse_v2/doubao-nonthinking-quality-review-20261029.md)。

<a id="devlog-parse-protocol-decision-20261029"></a>
## 2026-10-29：采用精简 JSON，结束 XML 选型与单块 30 秒追求

### 问题与现状

关联 B07。两轮各 8 次协议实验已结束：字段精简降低正文负担，但 XML 相对同字段 JSON 没有足够替换收益；K3 前置等待和共同内容错误仍存在。用户据此作出最终决定，见 [主 TRD §1.4](../design/03-product-reassessment/video-parse-performance-trd.md#14-最终取舍精简-schema继续-json质量优先)，原始结果见 [第二轮报告](../report/agent/video_parse_v2/parse-compact-shot-20261029.md)。

### 方案候选

选择精简 Schema、继续 JSON，保留 SHOT 方向，不采用 XML。用户明确解析质量优先，没有必要盲目追求单 Chunk 30 秒；接受更高人力成本，认为既有可靠并行解析策略已足够承担当前效率需求。停止本轮协议扩跑，之前提出的视觉输入预算实验不再自动继续；未来仅针对具体整集瓶颈另行判断。

### 方案验证

本次是基于既有证据的工程决策和文档收敛，没有新增模型调用、并行实验或生产修改。两轮耗时、错误、样本量与原门槛保持原记录，不把停止方案写成质量达标。精简合同只在实验实现，生产 Schema/SHOT、宿主直接输出、旧数据与索引兼容仍待接入；由解析模块维护者推进时核验质量、整集表现及恢复。

### 指标对比

| 维度 | 此前探索口径 | 最终取舍及影响 |
| --- | --- | --- |
| 协议 | JSON/XML 对照，继续寻找提速收益 | 保留精简 JSON，不新增 XML 生产解析和维护成本；实验代码与证据留存 |
| 单 Chunk 耗时 | 历史约 30～40 秒目标 | 不再把 30 秒作为优化/验收要求；耗时保留诊断，优先内容正确性和时间定位 |
| 整体效率 | 拟继续协议和输入预算实验 | 沿用既有可靠并行策略，以整集到索引可见、完成率、恢复与成本评价；本次没有新加速比 |
| 人力与维护成本 | 实验、协议接入及调优投入 | 继续投入 XML 实验和接入需要更多人力，但目前没有足够收益，因此停止后续 XML 实验；未量化工时或金额 |
| 完成范围 | 协议仍是候选，拟继续实验 | 本轮协议选型 DONE；生产接入及 B07 其他未完成事项保持 TODO |

<a id="devlog-parse-compact-shot-20261029"></a>
## 2026-10-29：取消人物名单、增加 SHOT 的精简 JSON/XML 对照

### 问题与现状

关联 B07。首轮 XML 对完整 JSON 不能隔离字段压缩与格式影响，且名单/身份、跨人合并及分类均有问题。当前需要取消 participants、visible_persons，增加镜头专用 enum，再测整体耗时。沿用 [主 TRD](../design/03-product-reassessment/video-parse-performance-trd.md) 六阶段，不新建竞争设计；[第二轮报告](../report/agent/video_parse_v2/parse-compact-shot-20261029.md) 保存八次结果与质量边界。

### 方案候选

两组均取消逐事件名单与根级 persons，增加 SHOT，保留 speaker、动作主体、双语对白和毫秒时间。新增实验 CompactTimeline，共享字段、默认值与校验；JSON 也采用精简表达，不再比较完整 Schema 与缩略 XML。生产枚举尚无 SHOT，故不伪装成 SCENE 或填空名单接入 Canvas。保留旧合同实验供历史复现，生产配置和数据不改。

### 方案验证

同 EP04 前 60 秒、同 180 张 3 FPS 720p 帧、同本地 Whisper 观察与背景、OCR 关闭，逐文件及帧 hash 相同。K3 low、豆包 2.1 Pro disabled 各 JSON→XML→XML→JSON，8 次串行独立请求，零工具，无重试/修复/fallback。调用前冻结新版检查表，将已知 47 秒爽世画外音纳入但不发送答案；已删除名单不计为质量失败。

58 项定向测试通过，223/223 证据一致性核验通过；8/8 completed，JSON/XML 标准语法全合法，合同通过率 3/4 与 4/4。豆包 JSON-1 的三条 SHOT 多了合同外 description，原样保留失败。非盲内容复核显示：八份都有镜头描述，125 条原始对白均带姓名，但 47 秒画外音仍全部错认；最快的豆包 JSON 还跨人合并。SUNWAY、ESP 各出现于 3/8 份，独立画面文字类型仍缺。无精确声学边界、完整金标或独立盲审，未验证生产、检索、恢复或整集。

### 指标对比

| 指标，每组 n=2 | 精简 JSON | 精简 XML | 结论与代价 |
| --- | ---: | ---: | --- |
| K3 全部尝试耗时中位数 | 118.52 s | 144.57 s | XML +21.97%，两次 XML 201.36/87.78 s，reasoning 波动显著 |
| 豆包同口径 | 44.41 s | 52.50 s | XML +18.21%；JSON 包含一次失败，不能当合格成功延迟 |
| K3 正文时段中位数 | 15.28 s | 17.92 s | XML 可见 token 少 16.15% 仍未更快 |
| 豆包正文时段中位数 | 26.97 s | 27.07 s | 两者相近；XML 输出 token 反多 3.84% |
| 关键目标正确数 | 0/4 | 0/4 | speaker 非空未解决真实身份；删字段不是此次错误的评分原因 |

相比首轮，精简 JSON 正文 token 约减少 50%（K3）/57%（豆包），正文时段也缩短；K3 前置等待却上升。共同 Prompt/SHOT/字段及缓存均有变化，不将全部收益归给删除两字段。8 次累计尝试 720.00 s、1853036 total tokens，含失败，无账单金额；ASR 沿用首轮一次 5.33 s 测量，未另行执行。

新增实验模型、解码器及 34 项测试有维护成本，但没有增加生产包装层。决定保留精简字段/SHOT 及精简 JSON 候选，不为性能切换 XML；下一步先完善画外音、跨人分段、类型与文字覆盖，再冻结视觉输入预算实验。B07 不关闭，不继续无上限重复同一协议。

<a id="devlog-parse-protocol-20261029"></a>

## 2026-10-29：本地 Whisper、无独立 OCR 的 JSON/XML 单块对照

### 问题与现状

关联 B07。EP04 已恢复且 SHA-256 与旧记录相同，但事件包装 XML 尚无实模证据，生产仍依赖 Canvas tools。用户要求测试新的 XML 是否降低单 Chunk Understanding 总耗时，并将观察条件改为 localhost Whisper、关闭独立 OCR。完整设计见 [主 TRD](../design/03-product-reassessment/video-parse-performance-trd.md)，方法及全部原始值见 [实验报告](../report/agent/video_parse_v2/parse-protocol-20261029.md)。

### 方案候选

固定前 60 秒的 180 张 720p 图片、本地转写及人物背景，对照零工具完整领域 JSON 与事件包装 XML。两组均普通文本、本地校验，绕开生产强制 JSON Schema 通道；不修改生产模型配置或 Canvas 流程。同字段精简 JSON 留作下一轮归因；本轮不能把字段压缩、可省略属性和语法差异合成单一因果结论。

本机编译 whisper.cpp、使用官方 large-v3-turbo Q5 权重并启动 localhost 服务，未改项目依赖或全局 ASR binding。独立 OCR 关闭仅作为本轮条件；PaddleOCR/DeepSeek-OCR-2 未调用。新增维护面为一个实验 runner，原文/源码快照保留在忽略目录；生产接线没有新增维护面。

### 方案验证

K3 `k3/low`、豆包 `doubao-seed-2-1-pro-260628/disabled` 各按 JSON→XML→XML→JSON 串行调用，共 8 次；每次 600 s 上限、30000 output tokens、无 SDK 重试/模型修复/fallback。原文、SSE、usage、输入/代码 hash、终态及错误见 [证据目录](../../outputs/verification/parse-protocol-20261029/)。全部 completed，JSON/XML 语法均 4/4 合法，协议/领域校验各 3/4 通过；豆包 XML 失败因同一 event 有两个主类型，豆包 JSON 失败因 speaker 不在 participants。未人工修复后提交。

事前冻结局部视觉检查，随后由 Codex 非盲审；没有完整音视频金标。K3 XML 两次分别有 13/30、11/28 个空 participants；豆包 XML 首次 10 条对白全缺 speaker、15 个 event 全缺 participants，并合并跨人台词。画面文字与事件分类也不稳定。评审中补查项目已有的约 47 秒爽世画外音真值，八份原文均未正确归属，不能把 JSON 也不合格作为 XML 可上线的依据。

24 项 decoder/Canvas/Refine 内存测试通过，冻结证据一致性核对 44/44；这些不代替语义验收。未经过 Seekino 生产 API、持久化、Refine/Prefix、检索或整集验证。决定保留 XML 候选，先修合同与共同质量问题，再做同字段 JSON 和输入预算实验；暂不替换生产协议。

### 指标对比

| 指标，每模型每协议 n=2 | JSON | XML | 判断 |
| --- | ---: | ---: | --- |
| K3 全部尝试总耗时中位数 | 103.22 s | 100.17 s | −2.96%，未达预设 10% 探索门槛 |
| K3 正文时段中位数 | 33.48 s | 24.29 s | −27.46%，但首正文更晚；reasoning 中位数 29.5→1121.5 |
| 豆包全部尝试总耗时中位数 | 98.73 s | 64.68 s | −34.49%，各含一次失败且 XML 内容退化，不能计为合格提速 |
| 豆包正文时段中位数 | 53.76 s | 26.95 s | −49.87%，含遗漏身份和合并台词的影响 |
| 协议/领域通过 | 3/4 | 3/4 | completed、格式合法不等于结果可用 |

本地 ASR 观察准备约 5.33 s，其中抽音频 0.33 s，18 条转写；服务已加载，下载/编译/冷启动不计，Q5 精度未对照。八次 Understanding 总用量 1862756 tokens（含失败，reasoning 不重复相加）；未取得实际费用。K3 首次 JSON 无缓存、其余几乎全命中；豆包仅首份 XML 大量命中，其他均报告 0。缓存和服务时延波动尚不能隔离，不报告 p95/p99 或稳定降幅。正文变短已有证据，同质量整体加速和正式产品收益尚未成立。

<a id="devlog-parse-performance-20261028"></a>

## 2026-10-28：Canvas 工具与 XML 协议对 Parse 耗时和质量的影响尚未验证

### 问题与现状

关联 B07。旧实验已显示输出耗时可能下降，但还存在人物、事件分类和时间质量缺口；生产仍走 Canvas tools，新 Mac 的原视频与旧原始证据缺失。用户要求依照 [common TRD principle](../design/common/trd-principle.md) 统一记录问题、因素、方案和实验过程，再提供视频开展复测。

### 方案候选

建立 [解析性能主 TRD](../design/03-product-reassessment/video-parse-performance-trd.md)，保留旧 XML v2 原稿并关联新事件包装候选。先比较零工具完整 JSON 与事件包装 XML；同字段精简 JSON 留作归因消融。模型负责理解和输出，宿主负责解码、校验及原子写 Canvas；不删除其他消费者的 Canvas 工具或改变领域/存储合同。区分媒体重复解码、冷启动、thinking、输出、ASR/OCR、缓存与失败重算，避免将假设当根因。

### 方案验证

前序实现的 [decoder 测试](../../tests/evals/test_parse_output_protocol.py) 24 项通过，覆盖排版、非法/截断输出、领域边界及 Canvas/Refine 内存往返。本轮仅维护文档与入口，不复跑业务测试或调用真实模型。计划恢复视频后冻结输入，K3 low 与 Doubao 2.1 Pro disabled 各做 JSON/XML 两次交叉顺序对照，共 8 次；精确模型 ID、权限和出站参数仍需预检。质量标注、真实调用、完整接线和整集结果均未取得。

### 指标对比

| 维度 | 本轮前 | 本轮后 | 证据与限制 |
| --- | --- | --- | --- |
| 设计与验收口径 | 旧协议稿、交接和本轮讨论分散 | 一份主 TRD 串起六阶段，关联 B07 和历史来源 | 维护成本增加一份主文档；历史稿只保留来源，避免双份现行合同 |
| 新协议实际耗时与质量 | 无模型基线 | 仍待测 | 无原视频；不能把文档或离线测试当性能收益 |
| Canvas 兼容 | 已有 24 项离线测试 | 兼容设计和未覆盖范围写入 TRD | 未验证持久化、Prefix、索引与失败恢复 |

<a id="devlog-chat-harness-kimi-20261026"></a>

## 2026-10-26：Kimi 同模型 Chat 三框架对照

### 1. 问题与现状

去 Pi Host 的生产简化已有工程证据，但此前 Deep Agents + Kimi 只跑了旧 multi-agent 的查询覆盖题，不能回答 C19“高高在上→说话无趣”的对话能力，也不能隔离历史 GPT 与当前 Kimi 的模型差异。此次使用整理后的两个 Chat 集，另检查公共检索和路由组件；报告入口为 [Kimi 三框架对照](../../evals/benchmark/reports/chat-harness-kimi-20261026.md)。

基线固定为当前生产 Chat Prompt、工具、Query 和数据；仅替换 Supervisor harness。正式 MyGO EP02 最新索引失败，其余 12 集及独立 EP04 可用。本次不把整套旧 multi-agent 架构、不同日期模型成绩或自动来源检查当作框架效果对照。

### 2. 方案候选

历史成绩对比成本低，但模型、Prompt、预算与索引状态不同；只测路由或裸模型又不能覆盖完整历史和产品交付。因此选择同为 Kimi `k3.1-pro` 的 Deep Agents、隔离恢复的退役 Pi、Codex 自定义 provider 对照，通过真实 ASGI HTTP 入口及 SQL/ES 执行业务。用户要求的两类能力分别统计：10 个行为场景每套两遍，共 60 条；13 个查询任务每套一次，共 39 条。

Supervisor、Query 等可配置业务生成角色及后置评分均用 Kimi，无 GPT 业务调用或生成 fallback；公共 Jev/Qwen 前置链路和 Doubao embedding 保留。Deep Agents/Pi 走 Chat Completions，Codex 走 Responses；三套原生指令、压缩和输出控制不能完全等同，结论限定为框架及适配器的产品组合效果。Pi 仅在实验目录恢复，补 Kimi 不支持 developer role 的兼容配置，没有重新引入生产 Host。

新增维护面是 `evals/benchmark/compare.py`、`harnesses.py` 两个评测入口、三项离线保护测试与精简结果；不新增生产运行层、自动线上评分器或 sandbox 接入。既有去 Pi 变更所减少的 Host、配置与代码属于前一记录的收益，不能再次记成本轮删减。

### 3. 方案验证

冻结 326 个相关 Python 文件、配置与用例 SHA，最终版本／包／配置核对不变。完整历史写入独立会话，T01→T02 继承各自上一轮回答并跨 worker；固定顶层串行、轮换 arm 顺序，Supervisor 总预算 480 秒，外部 watchdog 570 秒。真实输入核对中，同组 Prompt 和工具一致，只有 T02 自然继承不同上轮历史。没有把参考答案送给被测模型。

原始查询批次受系统时间间隔及 DNS/连接中断影响，14 条原件完整保留，整组排除并重跑 39 条，未择优覆盖失败。行为 60 条保留，其中时钟异常影响的整组三方样本从延迟配对子集排除；正式超时仍计失败。恢复批次无同类时钟异常。Codex T01 另有一次供应商过载，T02 依赖阻塞；主实验后单独补跑成功，61.5／121.1 秒，确认该次跨 worker 历史承接可工作，但没有覆盖主成绩，仍缺 T02 冻结标准的午餐回述。

Kimi 在计时结束后打乱样本、隐藏 arm 标签评分，执行代理逐条核对证据并针对人物冲突补看四张已有检查帧。原裁判分、初审与修订分别保存，不声称独立人工金标。连续动作／短促音型仍缺连续看片和回听；T02 标准比字面追问更强、旧时间锚点漂移等题目问题单列，不边测边改题。

`.venv/bin/pytest -q tests/evals/test_benchmark.py tests/evals/test_harness_comparison.py`：**22 passed**；新入口编译通过，默认只输出 99 条离线计划且不调用 API。最终 SQL 核对 98 条实际主请求为 92 COMPLETED／6 FAILED；另外 1 条 BLOCKED 未发送。自有额外 19 条预检／中断／补跑消息也均为终态，无 PROCESSING 或正文持久化不一致。数据快照保持 14 视频、44 任务及原状态摘要。

未验证的架构维度包括长上下文压缩保真、并发容量／RSS、常驻 Host 复用、崩溃／跨节点恢复、sandbox 生命周期与权限隔离。这些仍是 Deep Agents 选型应衡量的成本和风险，不能由短场景通过率代替。

### 4. 指标对比

执行完成：Deep Agents **32/33**、Pi **31/33**、Codex **29/33**；分母含 Codex 1 条前置依赖阻塞。完成不代表内容达标，质量与逐例证据另见报告及 [60 条行为基线](../../evals/benchmark/chat_behavior/baselines/harnesses-kimi-20261026.jsonl)、[39 条查询基线](../../evals/benchmark/query_capabilities/harnesses-kimi-20261026.jsonl)。Pi 的 31 条完成回答均存在增量断段，实际 HTTP 与 SQL 一致；内容诊断拼接与实际交付分开评分，不能将适配合同故障泛化成 Pi 智力差。

任务与证据通过数：行为 Deep Agents **16/20**、Pi **14/20**、Codex **14/20**；查询分别 **5/13、4/13、5/13**。原 C19 反馈 Deep Agents／Codex 各 2/2 通过，Pi 两次仍复述旧剧情；不将此等同幽默感偏好实验。考虑交付后的综合通过数，行为为 **16/20、0/20、14/20**，查询为 **4/13、0/13、5/13**；Pi 的零分源于适配断段，Deep Agents 查询另有正文缺段。继续以 Deep Agents 为默认是合理工程选择，但本次不支持其全面优于 Codex；错误前提题中 Deep Agents 误认说话人，Pi/Codex 正确，明确保留回归。

99 条主记录均完成评分与复核；2 条评分输出上限失败保留原件后仅补评，没有重跑 Chat。4 条修改维度分、1 条只纠正理由，其余保留 Kimi 原判断。评分实际上下文受绑定限制为 128k，离线核对 101 个主／诊断评分包，在初评及补评预算下原始载荷均未被截断。实际限制、原分与修订记录随基线保存。

三套共同未完成 T05 五片段回顾，实际都收到 Jev“不新增检索”的冲突说明；独立路由 13/13 标签正确并未覆盖这个输入。直接检索 13/13 执行、9/13 通过旧机械来源检查，另有 1/1 结构协议 smoke；它们不合入 Chat 分母或冒充语义准确率。其他具体缺口包括同 chunk 重复提交覆盖卡片、正文越过暂停点、静帧推断说话人和过度确定的人物动机。

干净成功配对的行为平均耗时为 Deep Agents **92.9s**、Pi **74.6s**、Codex **94.9s**（每套 17 条）；查询为 **115.4s／124.6s／152.0s**（每套 8 条）。失败与时钟异常未混进这个条件化平均值，但都留在完成率及原记录中。无缓存隔离、无 P95／显著性推断；已知 token 是缺失调用存在时的观测下界，不据此换算金额或宣布成本胜者。

本轮 canonical 变更 **10 文件：6 新增、4 修改；评测源码 2、测试 1、文档 5、数据 2，生产代码 0**，详细修改树在报告。收益是首次获得当前同模型、完整历史、实际交付的三框架证据；新增成本为离线适配、档案及后置评分调用。本次启动的 Qwen 进程已停止，原有 SQL/ES/API 不动；保留测试会话、原生 checkpoint 和检查帧供追溯。无迁移、重解析、commit 或 push，无关工作区变更保留。

<a id="devlog-benchmark-layout-20261025"></a>

## 2026-10-25：评测集混放查询与对话任务，导致 Chat 能力被误判

### 1. 问题与现状

原 `evals/mygo` 同时放着 13 个旧 multi-agent Chat 任务和 13 个直接检索配置，名称不能表达所测能力。“高高在上／说话无趣”对应的 10 个端到端场景只保存在两份被忽略的本地实验目录；早期路由组件又单独放在 `evals/query_router`。这导致此前选择错误评测集，拿查询覆盖结果回答 Chat 应变能力问题。

### 2. 方案候选

选择按能力划分 [evals/benchmark](../../evals/benchmark/README.md)：`query_capabilities` 查询能力覆盖、`chat_behavior` 对话理解与应变、`retrieval_quality` 检索质量、`intent_routing` 意图路由与改写。模型和 harness 留在运行条件中。没有按 multi-agent／Deep Agents 分目录，也没有新增 `etc` 桶或通用评测框架；延迟、声纹、Parse 等现有专门诊断入口列为相邻评测。

原 MyGO runner 迁到共享 `run.py`，要求显式 `--suite`，校验 fixture 与 live 模式一致。两个旧集合的输入／历史观测按 kind 拆分，保留原 ID 与评分逻辑；新增 Chat behavior 精简基线，携带原始 fixture、协议、评审、来源 SHA 和失败。其当前 cases 使用第二轮明确 MyGO 五人首次登台的冻结题目，第一轮的含糊题仍按当时输入与 `unassessed` 保留。新模型测试继续约定 Kimi `k3.1-pro`。

本轮实际修改树（`R` 为移位并调整引用，`A` 为新增维护入口或从本地产物提升的精简记录，`M` 只修改本次相关内容）：

```text
Seekino/
├── evals/
│   └── benchmark/
│       ├── [A] README.md                         ← 分类、运行与维护入口
│       ├── [R] run.py                            ← 原 mygo/run.py；必须显式选择 suite
│       ├── query_capabilities/
│       │   ├── [R] README.md                     ← 原 MyGO 说明；明确查询覆盖口径
│       │   ├── [R] cases.json                    ← 原混合集的 13 个 Chat 输入
│       │   ├── [R] baseline.jsonl                ← 对应 13 条旧观测
│       │   └── [A] kimi-20261025.jsonl            ← 13 条 Kimi 观测、失败与复核
│       ├── chat_behavior/
│       │   ├── [A] README.md                     ← 10 个场景逐例验收与运行边界
│       │   ├── [A] cases.json                    ← 最新正式冻结输入与完整历史
│       │   └── baselines/
│       │       ├── [A] jev-vs-direct-20261024.jsonl ← 40 条历史观测、协议与旧版输入
│       │       └── [A] hook-models-20261024.jsonl   ← 60 条历史观测、协议与新版输入
│       ├── retrieval_quality/
│       │   ├── [A] README.md                     ← 独立检索使用与评分边界
│       │   ├── [A] cases.json                    ← 拆出 13 个直接检索配置
│       │   └── [A] baseline.jsonl                ← 拆出 23 条历史检索观测
│       └── intent_routing/                       ← 原 query_router
│           ├── [R] README.md                     ← 标明组件层级与历史 Codex 边界
│           ├── [R] cases.json                    ← 原 14 个输入保持不变
│           ├── [R] openrouter_jev.py             ← 更新模块命令
│           ├── [R] chat_rewriter.py              ← 更新 import
│           ├── [R] local_rewriter.py             ← 原样移位
│           ├── [R] template_rewriter.py          ← 更新 import
│           └── [R] rewrite_prompt.txt            ← 原样移位
├── tests/
│   └── evals/
│       └── [R] test_benchmark.py                 ← 原测试迁移；保护 suite 与历史版本边界
├── docs/
│   ├── [M] README.md                             ← 统一 benchmark 索引
│   ├── design/
│   │   └── [M] visual-retrieval-trd.md            ← 更新历史证据链接
│   └── dev/
│       ├── [M] devlog.md                         ← 本条与前次误选范围纠正
│       ├── [M] problems.md                       ← 区分 Chat／检索证据链接
│       └── [M] design-experiment-cleanup.md       ← 指向新入口，保留旧清理统计
├── deploy/
│   └── [M] README.md                             ← 更新路由评测路径
├── [M] README.md                                 ← 新索引
└── [M] README.en.md                              ← 新索引
```

### 3. 方案验证

`.venv/bin/pytest -q tests/evals/test_benchmark.py`：**19 passed**，包含既有来源／多轮／时间范围／输出保护测试，新增显式选集及历史题目版本边界。离线 replay 得到旧 Chat **13/13 完成、12/13 来源通过**，Kimi **11/13、9/13**，直接检索 **19/23、16/23**，均没有模型／API 调用。Jev dry-run 读取 14 个输入，移动后的改写模块通过离线入口导入检查。

逐条迁移审计确认原 26 个输入不变、原 36 条基线行无损拆分；两轮 Chat 的 100 条输入版本、最终回答、实际卡片、耗时和源文件 SHA 对齐；Kimi 的 13 条观测除明确不搬运的庞大 HTTP 原始证据外保持一致。原本地实验目录未删除。更新的 benchmark 本地文件链接均可解析；全仓 `git diff --check` 仍发现此前已有的 `docs/dev/reflection.md` EOF 空行与 `docs/research/2026-10-24-shot.md` 尾空格，本轮未修改这两处，当前任务涉及文件的检查通过。

本轮没有复跑模型，也没有新的语义质量结论。`chat_behavior` 已有可维护输入、协议与历史结果，但旧端到端 runner 依赖历史源码／Codex 会话和临时脚本，尚未迁成当前 Deep Agents + Kimi 可直接复跑的入口；该后续工作不能用无历史单句请求或路由 dry-run 冒充完成。

### 4. 指标对比

按本轮开始前快照区分已有 dirty 工作区：本轮最终涉及 **29 个文件位置：12 个移位、9 个新增、8 个既有文档修改**；其中评测 Python 入口 5 个、测试 1 个、文档 13 个、数据／prompt 10 个，生产代码 0。对照开工快照逐文件执行 `git diff --no-index --numstat`，合计 **+1210 / -467 行**（含数据拆分／归档）；评测 Python 与测试合计 +86 / -21，文档 +280 / -57，数据与 prompt +844 / -389。新文件尚未 staged，原无关 dirty 变更不计入这些数字。拆分前 26 个混合用例／36 条基线，拆分后仍为 13+13／13+23；另提升 10 个对话场景／100 条历史观测及 13 条 Kimi 观测。新增数据是已有实验的精简归档，不是新样本或新实测成绩。

业务收益是用户能直接找到所需对话题、比较时不会默认选错分母；新增维护成本为四份能力说明与独立结果档案。复用现有 runner，没有增加服务依赖、自动 LLM judge、数据 Schema、API、模型配置或前端改动。原 Python CLI/import 路径随迁移更新；历史本地脚本保留当时路径，不承诺原封不动在现代码上复跑。未重启、迁移、commit 或 push，原有无关工作区变更保留。

<a id="devlog-chat-kimi-mygo-20261025"></a>

## 2026-10-25：Deep Agents + Kimi K3.1 Pro 的查询能力覆盖回归

记录范围：后续生成式模型评测改用 Kimi K3.1 Pro。本轮实际选用了原 `evals/mygo` 的 13 个 Chat 用例，各一次、串行，现归入 [query_capabilities](../../evals/benchmark/query_capabilities/README.md)；13 个直接检索配置未重跑。**选集与用户原意不符：这组来自旧 multi-agent 多类型任务，用户要的是“高高在上／说话无趣”对应的 [chat_behavior 10 题](../../evals/benchmark/chat_behavior/README.md)。本轮不能作为后者的验收。** 已完成实际所跑用例的执行或失败记录、返回证据复核和资源清理。**11/13 执行完成、9/13 通过自动结构／已知来源检查；历史为 13/13、12/13。自动通过不是语义准确率。**

### 1. 问题与现状

前一条去 Pi Host 的决策解决职责重复与部署复杂度，尚不能说明历史 Chat 业务质量提高。本轮检查相识追问、推荐、全剧回顾、连续动作、短促台词、播放上下文及记忆偏差台词定位。历史九题使用 `gpt-6-astra`，四条 Event Chat 使用 `gpt-5.6-sol`；历史记录只读，没有重新调用 GPT。

当前正式 MyGO scope 的 EP02 最新任务 `509d458d-5c53-4de8-b4f4-412826402c71` 已是 `INDEXING_FAILED`，生产检索按最新任务规则实际覆盖 **12/13 集**；独立 EP04 scope 可检索。视频文件都可读取。这个前提影响全剧覆盖与 T07 的 EP02 正例，不能算成模型漏召回；EP04 17:11.2–17:11.6 的「は？」在本轮 T04 返回证据中仍然存在，T07 漏掉它具有当前数据依据。

### 2. 方案候选

采用当前生产工具、服务和 Deep Agents 运行路径，通过 FastAPI TestClient 发真实 ASGI HTTP 建会话／发送消息，复用 canonical benchmark 的输入和评分函数；答案、参考事实不送给模型。T01→T02 共用新会话，其他题独立建会话。生成式绑定（Supervisor、Query、视觉、摘要、重排）均指向 `k3.1-pro`，去掉生成式 fallback；既有 Jev 分类、Qwen 改写和 Doubao embedding 保持原配置。业务服务默认配置未切换。

历史比较用于判断现状回归。模型、Prompt、解析内容、部分数据就绪状态和旧运行并发条件不同，本轮没有恢复旧 Pi 做同模型 A/B，也没有用历史 GPT 再跑一轮。结论不能单独归因于 Deep Agents 或 Kimi，亦不代表 Kimi 调优后的上限。

### 3. 方案验证

- Kimi Coding `/models` 与一次红色图片探针确认 `k3.1-pro` 可用；探针报告 150 token，单独保存，不混入正式用量。实际生成调用没有 GPT；证据字段中的历史 GPT 解析标签是旧素材来源。
- 固定 `reasoning_effort=low`、输出上限 8192；Supervisor 上下文 64000、压缩阈值 48000、保留 24000；`limits_enabled=false`，Query 阶段 480 秒、执行及 Supervisor 总预算 1200 秒。中途没有调参、改 Prompt 或生产逻辑。319 个生产 Python 文件的哈希、模型配置与 fixture 在三批之间一致，最终源码未变化；ES 索引 UUID／文档数按索引名归一后前后一致。
- 初批 T01、T02 完成后，原先复用的 MySQL／ES 被外部信号关闭，T03 中断、后续未真正执行。保留两题结果和中断用量，再由测试持有依赖生命周期重跑尚未完成部分。该中断不计为 Kimi 质量失败，也没有隐去其成本。
- T05 在 1200.1 秒以 HTTP 502、`AGENT_MODEL_ERROR`／根因 `ReadTimeout` 结束。T06 检索工具已返回，线程随后阻塞于 SSL socket read，超过总预算仍未返回；约 1323.8 秒时停止自己的测试进程，作为失败保留，后续七题用相同配置继续。T05、T06 未重试。T06 的时间来自外部时间戳观察，不是终态 HTTP 的 `perf_counter` 样本；不得作为精确成功延迟。
- 11 条完成消息的返回正文与持久化正文一致。因环境中断留下的 T03 和外部停止的 T06 均通过既有取消接口关闭为 FAILED；T05 原本已是 FAILED。本轮拥有的 MySQL、ES、Qwen 进程均已停止，没有迁移、重解析、commit 或 push。
- `.venv/bin/pytest -q tests/evals/test_mygo_benchmark.py`：14 passed；合并 JSONL 通过 canonical 离线 replay，得到相同的 13／11／9 计数。14 份素材的媒体 Range 请求均返回 206；这仅证明文件可读取，没有完整浏览器播放、连续动作或逐句音频核验。
- 复核方式为本次 Assistant 对最终回答、真实卡片区间及返回来源文字逐例检查，没有另开模型 judge，也不是独立人工盲审。精简观测、失败与评审现收录于 [query_capabilities/Kimi](../../evals/benchmark/query_capabilities/kimi-20261025.jsonl)。原始运行保存在 [本地实验目录](../../outputs/verification/mygo-kimi-20261025/)，包括 [合并观测](../../outputs/verification/mygo-kimi-20261025/observations.jsonl)、[汇总](../../outputs/verification/mygo-kimi-20261025/summary.json)、[证据复核](../../outputs/verification/mygo-kimi-20261025/reviews.json) 和 [最终审计](../../outputs/verification/mygo-kimi-20261025/final-audit.json)；outputs 属于本地忽略产物。

### 4. 指标对比

耗时单位为秒。历史九题使用客户端耗时，四条 Event Chat 使用服务端耗时；当前使用 ASGI HTTP 客户端计时，T06 单独注明外部停止。各题仅一次，不报告 P95、全库召回率或整体回答准确率。

| 用例 | 历史耗时 | 本轮耗时 | 自动检查 | 返回证据复核 |
|---|---:|---:|---|---|
| chat-T01 | 215.6 | 55.2 | 通过 | 两段相识片段；事实与人物心理解释仍混杂。 |
| chat-T02 | 215.1 | 149.7 | 来源未通过 | 漏课堂自我介绍、午餐回述；初遇另有 0.4 秒严格边界差。 |
| chat-T03 | 188.7 | 1180.4 | 通过 | 三张演出卡，但正文把实际 EP12 的第三段写成 EP13。 |
| chat-T04 | 204.4 | 87.7 | 通过 | 三段笑点有来源；正文编号 1、3、2 与卡片顺序不一致。 |
| chat-T05 | 277.4 | 1200.1 | 执行失败 | 1200 秒后 HTTP 502／ReadTimeout，没有完成五段回顾。 |
| chat-T06 | 108.6 | 1323.8（外部中止） | 执行失败 | 超过执行预算仍阻塞于 SSL 读取，外部停止；没有最终动作片段。 |
| chat-T07 | 154.0 | 519.6 | 来源未通过 | 漏可检索的 EP04 正例；EP02 不可检索；声称 11 处却交付 9 卡。 |
| chat-T08 | 91.2 | 378.6 | 通过 | 前序关系检索更具体，但正文引用暂停点之后的对话。 |
| chat-T09 | 249.2 | 236.2 | 通过 | 关系链和时间约束基本成立；末卡截在所引台词开始处。 |
| chat-event-original | 103.4 | 111.5 | 通过 | EP13、祥子、原句与前后语境匹配；译本推测未独立核验。 |
| chat-event-jp | 226.1 | 38.3 | 通过 | EP04、立希、日文原句与实际播放区间匹配。 |
| chat-event-drift | 156.1 | 92.1 | 通过 | 找到参考近义场景并给出替代；对“与此无关”的译义有过度归因。 |
| chat-event-premise | 154.1 | 204.7 | 通过 | 定位到参考台词，但把参考说话人爱音说成爽世。 |

四条 Event Chat 的平均记录耗时为 159.9→111.6 秒，但 premise 的说话人错误、drift 的译义限制仍然存在，不能据此称质量整体提高。九题当前记录耗时中位数为 378.6 秒，历史为 204.4 秒；包含失败及外部中止的统计只反映本次任务记录，不是服务延迟分位数。T03 单题 112 次 Kimi 请求、约 274.5 万已报告累计 token；T05 64 次、约 150.0 万，仍未完成。

正式 13 题记录 **330 次 Kimi 请求，7,806,132 已报告累计 token**（输入 7,645,459、输出 160,673；输入中缓存 5,213,053）。其中 217 次属于 `structured_query`；4 次失败请求缺供应商用量，另有 T06 未终止请求无终态用量，不能当作零。外部环境中断的旧 T03 尝试另耗 8 次 Kimi 请求、181,811 token；不混入正式 13 题，也不删除。未核定实际账单价格，未换算金额。各批共有 562 条已结束调用记录，call_id 全部唯一，GPT 调用数为 0。

需要补充的业务验收与取舍：

1. **收敛与失败成本。**复杂题多次耗尽 Query 阶段；关闭调用次数限制后，时间预算无法防止大量低收益回合。`agent/chat/supervisor.py` 只合并成功 Query 的证据，失败报告不携带已找到的候选，会让主 Agent 重新检索。应评估停止条件、超时的已验证候选交接，以及能够真正终止阻塞 I/O 的执行边界。两次上下文压缩后仍超过应用估算预算的告警一并保留，不能仅凭告警断定根因。
2. **实际交付一致性。**T03 把 EP12 写为 EP13；T07 声称 11 处却只有 9 卡。`submit_video_item` 按 `video_chunk_id` 覆盖修改，同一 Chunk 中的多个时间段无法分别保留；本轮 EP04 12:09／12:33／12:44 正好暴露这个合同限制。正文数量、集数、区间应和最终卡片核对，单纯检查“有卡”不足。
3. **播放时间约束。**T08 卡片没有越界，正文却引用 15:03.9、15:05.7、15:55.2 的未来对白来解释 15:00 场景；已从最新 V2 证据核实。时间过滤需要约束当前理解输入和正文推理，而不只约束最终卡片。T09 明确不提前断定后续谈话，表现较好，但末卡结束在所引句开始处。
4. **身份与不确定性。**premise 的参考说话人是爱音，当前源转写 target speaker 为空，回答仍确定地写成爽世。应保留身份未知，或增加有根据的核验；自动来源覆盖通过不代表人物身份正确。EP02 索引就绪后仍需补全受数据前提影响的回归。

本轮新增的是可复核的失败样例和用量证据，生产架构复杂度没有变化：当轮生产代码改动 0，仅补充两份文档及本地测试产物。去 Pi 的职责简化收益仍由前条实现记录支持；在所选**查询能力覆盖**用例中，Deep Agents + Kimi 存在收敛／超时、交付与时间／身份约束问题。用户指定的 **Chat behavior 10 题仍未在当前体系上复跑**，不能由本轮推断其通过或失败；后续生成式对照继续使用 Kimi。

<a id="devlog-cloud-chat-checkpoint-20261024"></a>

## 2026-10-24：Cloud Chat 去 Pi Host 与 Deep Agents 持久化 Checkpoint

记录范围：Cloud Chat Supervisor 的架构决策、实现与验收。本地 Codex／Claude、Parse 和 Sandbox 不在本条修改范围内。已完成代码实现、离线回归、开发环境真实 Chat 对照和 MySQL 重启恢复；生产迁移与部署验收未执行。真实对照同时暴露耗时与输出时间一致性风险，不写成无差异通过。

### 1. 问题与现状

云端引入 pi 时有明确约束：不能采用一个 Conversation 一个 Codex 进程，不准备在云端维护 Codex 账号；目标单机 4 CPU／8 GB，希望一个 Host 复用多 Conversation；当时 Deep Agents 使用 `InMemorySaver` 且忽略 `session_context`，原生上下文、compact 和跨进程恢复尚未形成可靠合同。引入 pi 因而避免了当时立即自研 SessionManager，并提供了单 Node Host 多会话、tool 历史和 compaction。历史验证仅覆盖 fake API、协议与隔离，H03 容量、RSS、p95、真实模型等待与费用均未验收，见[历史职责拆分](#devlog-history-42)。

后续排查还修正了早期失败归因：任务 `4065a67a-358b-4640-910b-46a04601ed5b` 的 chunk 0 重试耗尽，现存 trace 显示模型输出“自然语言总结＋JSON”，最终不符合 `CanvasCompletion` Schema。这是输出合同与恢复策略问题，不能用来证明 Deep Agents 工具循环存在同类故障。

pi 接入后仍保留 SQL 展示消息和业务终态，同时增加 `runtimeSessions` 的 sessionFile／leaf／digest、pi JSONL 原生上下文、Python↔Node IPC 和确认／回滚。Host 在 JSONL 不可用时仅按 SQL user／assistant 重建，tool call／result 无法原样恢复。由此形成“外部 SessionManager 已存在，但业务仍需维护映射和有损降级”的协调成本。

现在 Deep Agents＋LangGraph 持久化 checkpointer 已提供另一套实现：graph state 按 `thread_id` 保存，原生 messages、tool 结果、compact 后状态及 StateBackend 的 `files` 均可进入 checkpoint。当前单实例不需要独立 Node 故障域或多 API worker 共享 Host，因此 pi 的模型／工具循环、原生上下文、compact 和恢复职责出现重复。这里的“冗余”是当前约束下的职责重复，不是历史上错误引入，也不是已证明 Deep Agents 性能更好。

修改前静态基线：pi 路径包含 1,592 行生产代码和 1,162 行测试代码（不含 lockfile 和设计文档），`PiHostConfig` 有 15 个专属字段；Chat 激活后每个 API worker 额外运行一个 Node Host。净维护成本不能仅按这些删除量计算，因为新接入、测试和迁移仍有成本。

### 2. 方案候选

| 方案 | 收益与适用边界 | 代价与本次选择 |
|---|---|---|
| 保留 pi Host | 保留成熟 SessionManager、独立故障域；适合未来多 worker 或独立生命周期成为硬需求 | 保留 Node、IPC、session 映射和 JSONL 运维；当前不选 |
| Deep Agents＋现成持久化 saver | 复用现有 loop、compact 和 checkpoint；去掉额外 harness 进程，可复用现有 MySQL | **本次选择**；仍需接入、BYOK 边界核对、兼容测试、迁移和运维 |
| Deep Agents＋自研 ContextStore | 完全掌握 SQL 投影和 compact 合同 | 现成 saver 不满足时才采用，不预先增加一套存储引擎 |
| Chat 直接使用模型 API | 少一层 SDK | 不适合开放式多轮工具 Chat；Parse 的直接 API 决策不混入本条 |

最终选择 Deep Agents＋`PyMySQLSaver==3.0.0`。`PyMySQLSaver` 的依赖声明接受当前 `langgraph-checkpoint==4.2.0`，源码包含 `task_path` 和 pending-write 恢复；是否存在 DeltaChannel 行为差异必须以实际测试判断，不能把“可安装”记成“已兼容”。

实现采用“本轮内存执行，SQL 消息确认后才以 `Overwrite` 提交完整 checkpoint”的方式。内存 checkpoint 只是本轮临时状态，MySQL 只保存已确认状态；失败、取消和关闭不得删除已确认历史，只有显式删除 Conversation 才删除对应 checkpoint。没有 checkpoint 的旧 Conversation 仍按现有 SQL 展示历史冷启动，历史 pi JSONL 保留但不承诺旧 tool 上下文无损迁移。`runtimeSessions` 继续服务本地 Codex，不顺手清理。

### 3. 方案验证

已完成以下实现与离线验证：

1. 接入 `PyMySQLSaver`、Server 生命周期及现有 SQLAlchemy 连接池；`init-db` 才执行 `setup()`，API 启动不自动迁移。增加[checkpoint Schema](../migrations/20261024_deepagents_checkpointer.sql)，已在开发库初始化，未在生产数据库执行。
2. 每轮使用独立内存 checkpoint；确认后以 `Overwrite` 写入完整持久状态。专项覆盖确认提交、失败与取消、确认写失败、关闭、显式删除、tool 历史和 compact/offload。checkpoint 与连接专项为 **34 passed／2 skipped**。
3. Chat、Gateway、Server 和 cloud 相关套件为 **782 passed／4 skipped／10 failed**。这 10 个配置失败在 `79776d0` 原始版本上逐项复现，不属于本次回归。
4. 全量非 live 测试为 **4,905 passed／107 skipped／1 deselected／12 failed**。除上述 10 项外，另外 `test_imports_do_not_load_v1_in_a_fresh_process[common]` 与 `test_fallback_media_is_checked_against_the_active_context_budget` 也在原始版本复现；因此 12 项均为既有失败，本次没有新增失败。

随后完成开发环境真实验收：

5. 开发库执行 `init-db` 后，真实 MySQL 的 6 个 checkpoint 集成用例全部通过，覆盖 tool 历史、DeltaChannel、compact 摘要事件和 offload 文件恢复。
6. Codex Supervisor 连续三轮均完成；Deep Agents＋DeepSeek Supervisor 连续三轮均完成，并在第二轮后重启 API。数据库回放恢复 **30 条原生消息，其中 13 条 ToolMessage**，最后一条为重启后的第三轮回答，证明恢复不是只依赖 SQL 展示文本。视频资源按 Range 返回 **206 Partial Content／video/mp4**。
7. 对照使用同一 MyGO series、同一组三轮问题和新 Conversation。Codex 为 `codex_local/gpt-5.6-sol`，Deep Agents 为 `deepseek_api/deepseek-flash`，检索子任务继续使用 Codex。因此这是产品版本对照，不是同模型纯 harness A/B；原始结果与质量发现见[comparison.json](../../outputs/verification/chat-harness-ab-20261025/comparison.json)。

真实对照发现：Deep Agents 第二轮更快，但第一、第三轮明显更慢；第三轮文案为 18:00–18:18，视频块结束时间却为 18:38.1，存在 20.1 秒结束时间不一致。不能把“正常完成和重启恢复”写成“性能或质量不下降”。

### 4. 指标对比

#### 真实 Chat 对照

| 轮次 | Codex 用时 | Deep Agents 用时 | 倍数（Deep Agents／Codex） | 业务观察 |
|---|---:|---:|---:|---|
| 第 1 轮 | 32.914 s | 166.444 s | 5.06× | 均完成；Deep Agents 更冗长，视频范围为 50–60 s，Codex 为 54.6–56.0 s |
| 第 2 轮 | 16.054 s | 3.564 s | 0.22× | 均正确引用上一轮 speaker、集数和时间，证明多轮上下文有效 |
| 第 3 轮 | 18.234 s | 75.975 s | 4.17× | Deep Agents 重启后完成连续检索，但出现文案与视频块结束时间不一致 |
| 合计 | 67.202 s | 245.983 s | 3.66× | 均完成 3/3 轮；不能据此推断普遍时延分布 |

#### 架构、恢复与成本

| 指标 | 修改前 | 修改后当前结果 | 证据状态 |
|---|---:|---:|---|
| 额外 Node Host／API worker | 1 | 代码路径已为 0 | 源码与开发 API 确认；生产未重启 |
| Python↔Node IPC 与 pi-session 映射 | 存在 | 已删除 | 源码确认 |
| pi_host 专属配置字段 | 15 | 0 | 源码确认；旧配置明确拒绝 |
| 跨轮上下文主要存储 | SQL＋pi JSONL | MySQL checkpoint | 开发库已验证；生产未迁移 |
| pi 生产／测试源码 | 1,592／1,162 行 | 共删除 2,754 行 | 静态删除量，不等于净收益 |
| package／lock 配置 | 1,548 行 | 同步删除 | 主要为 lockfile，不计作认知收益 |
| 新增 MySQL 接入／迁移／集成测试 | 无 | 57／55／145 行 | 新增运维与验证成本 |
| 本轮相关文件 | 多一层 pi 架构 | 42 个文件（21 M／16 D／5 A） | 不含并行文档迁移的内容归属 |
| 离线回归 | 历史 pi Python 520 passed、Node 24 passed | 相关 782 passed；全量 4,905 passed | 既有 12 失败原始版本均复现 |
| 真实 MySQL 集成 | 未接入 | 6 passed | tool、DeltaChannel、compact、offload 均通过 |
| 重启后原生上下文 | SQL 降级路径丢失 | 30 条消息／13 条 ToolMessage 可回放 | 开发环境实测 |
| BYOK | pi 有 profile 通道；Server 未找到实际 `model_profile=` 注入 | 未宣称新增 BYOK；保持当前授权模型边界 | 用户级 BYOK 仍未形成端到端验收 |
| 完成率、正确性、覆盖度 | 无同条件基线 | 两组均完成 3/3 轮；Deep Agents 第三轮存在时间不一致 | 小样本，不能声称质量不下降 |
| token、费用、RSS 与存储增长 | 无有效对照 | 未测 | 新增 DB 写入和 retention 成本仍待量化 |

本轮确定的技术结果是：pi 的重复进程与映射被删除，Deep Agents 能正常完成真实多轮 Chat，MySQL 能跨进程恢复原生工具上下文。当前不能给出性能或质量不下降的结论；Deep Agents 的耗时和第三轮时间一致性需要后续处理，生产迁移仍需单独验收。

### 5. Kimi K3.1 Pro 接入复验（2026-10-25）

本次只增加 Chat 的 Kimi Coding Plan 模型适配，不改变 Parse、根目录 `config.yaml`、数据库 Schema 或生产部署。最小直连 `k3.1-pro` 成功，返回 `ok`，烟测为 91 prompt tokens＋46 completion tokens＝137 total tokens；该数值不包含后续 Chat 消耗。现有 `standard` 请求原样探针被 HTTP 400 拒绝，服务端明确返回 `invalid temperature: only 1 is allowed for this model`，因此新增独立 `kimi` profile：使用 `temperature=1`、透传 `reasoning_effort`，保持 `max_completion_tokens`，不影响 DeepSeek 的 `temperature=0` 与 thinking 合同。

Agent 工具循环、结构化检索和配置解析的 6 个定向合同测试全部通过；相关 Gateway 套件为 **356 passed／1 failed**。剩余失败是未修改的根配置选择 `codex_local`，而既有默认配置断言期待 `deepseek_api`，不属于 Kimi 请求适配失败。

真实验收使用同一 MyGO series、同一组三轮问题，Chat `agent` 与 `supervisor` 均配置 `kimi_coding/k3.1-pro`、`reasoning_effort=low`，Conversation 为 `932a3aec-c9cf-4f32-a371-6b75fc84ccab`。真实流量覆盖 Supervisor 工具循环；结构化检索路径由 mock-transport 合同测试覆盖，不把本次结果写成所有子代理路径均已 live 验收。

| 轮次 | Kimi 用时 | 结果 |
|---|---:|---|
| 第 1 轮 | 53.044 s | 正确定位第 13 集约 00:54.6–00:56，返回 50–60 s 视频块 |
| 第 2 轮 | 25.730 s | 正确沿用上一轮台词、speaker、集数和时间 |
| 第 3 轮 | 29.358 s | API 重启后完成；文案与视频块均为 21:01.7–21:10.7 |
| 合计 | 108.132 s | 3/3 轮 COMPLETED；小样本不能外推 p95 或普遍性能 |

第二轮后仅重启开发 API（PID 29003→29742），MySQL／Elasticsearch 与数据保持运行。重启后的图状态回放得到 **24 条原生消息、9 条 ToolMessage**，同时包含第一轮时间锚点和第三轮回答；视频 Range 请求返回 **206／video/mp4**、1,024 bytes。第三轮首次 `read_retrieval_evidence` 出现一次 `UNKNOWN_ITEM`，随后通过新检索恢复；三轮 query-hook router 均完成，但未启动的本地 rewriter 均以 `ConnectError` fallback，以上问题未在本次修改。

原始结果见[kimi-results.json](../../outputs/verification/chat-harness-ab-20261025/kimi-results.json)。本次没有测量生产 compact 频率、长任务 Plan 额度消耗、RSS、存储增长或同模型质量对照，不能据此声称质量不下降或性能普遍优于 Codex／DeepSeek。测试启动的本地 API、Web、MySQL、Elasticsearch 已全部停止；未执行生产迁移、生产重启、commit 或 push。

<a id="devlog-canvas-20261023"></a>

## 2026-10-23：Canvas 完整条目读取、可修复反馈与端到端评估

记录范围：2026-10-22 至 2026-10-23 的工具修订、已有实验及本次成本核算。本文整理既有结果，没有为写文档再发起模型实验，也没有改变生产配置或计费规则。后续实验按日期追加，保留当时的模型、数据、源码和价格口径。

相关设计：[ContextCanvas 设计与历史实施记录](../design/02-agent-harness/context-canvas-design.md)、[工具设计研究](../../docs/research/2026-10-22-canvas-agent-tool-design.md)。历史文档中的 Chat Canvas 和 greedy 打包状态不代表当前实现。

### 1. 问题与现状

以下“原方案”指本次修正前的设计。产品目标是完成视频事件的解析、修订和总结，以及向用户返回准确的台词与可播放片段。

#### 状态和写入

Canvas 已在模型消息之外持有完整草稿、引用和只读源证据。模型通过局部操作修改草稿，宿主校验后提交；未提到的事件保留，最终模型文本不能重新覆盖草稿。revision、原子批次、重放幂等、角色/成员范围、源身份和只读限制本来就存在。

此前 Parse 没有显式删除事件的操作，并要求所有初始事件 reference 保持存在。数组字段中的 remove 只能删除数组元素，无法删除一个 event；这让模型无法明确撤销错误或重复事件。

#### 读取和反馈

| 原行为 | 具体问题 |
|---|---|
| 指定 reference 默认读取 `overview`，基类正文 section 叫 `value` | 已知对象也可能多读一次目录，或猜正文名称 |
| 单项与批量复用 `start/end` | 单项表示字符、批量表示项下标，单位歧义 |
| 目录继续读取用泛称 `cursor` | 与正文字符范围、批量条目续读混淆 |
| 字符数、项数、8000 token、结果字节多层限制 | 预算彼此覆盖，模型反复试探可读范围 |
| 批量结果包含完整项和未完整返回项的简略信息，按 `complete_end` 续读 | 已读边界不直观，恢复时重复元数据较多 |
| 参数错误只保留前四个字段位置 | 根级校验可能只返回 `arguments`，具体缺项原因被丢弃 |

这个阶段的问题是工具合同不够清楚和重复限制，不是“Canvas 没有保存完整内容”。

**对产品的影响：**读取单位歧义和重叠限制增加了模型继续读取、修复调用的负担；缺少事件级删除使错误或重复事件难以在原编辑流程内撤销。Chat 侧过于简略的参数反馈导致纠错和调查往返，表现为等待更久、更多失败调用；已有实验仍出现遗漏和可见正文错误，因此“请求完成”也不足以代表答案质量达标。

同一排查批次还发现两个独立问题：检索 SQL 读取并排序不需要的大 JSON，触发 MySQL 1038 并拖慢检索；Supervisor 在关闭额度限制后仍向子 Query 传递默认 24 次额度，使调查被提前截断。这些后端问题与 Canvas 读取协议分属不同环节，分别验证和归因。

当前 Chat 使用检索及证据分页工具，尚未接入 Canvas 读取协议；本次 Chat A/B 验证的是共享错误反馈，不能以 Chat 的结果替代 Canvas 全链路业务验证。

**原问题 B06/C07/C18 的历史证据：**

原编号 **B06、C07、C18**。B06 是早期共用结构化 Canvas 设计，C07 是需盘点的参数修正反馈，C18 是真实调用中 overview 默认、单/批 start/end 双语义及引用恢复造成误用。批读当时已经存在，不能写成新功能。下述历史数据不能替代那一轮的实际交付与测试。

来源：[B06/C07/C18](problems.md)、[通用 Canvas 工具](../../agent/utils/context_canvas_tools.py)、[Canvas 设计](../design/02-agent-harness/context-canvas-design.md)。

### 2. 方案候选

| 方案 | 状态与逻辑 | 收益假设 | 代价与适用边界 |
|---|---|---|---|
| A. 旧多重限制 + 位置续读 | 历史对照，不作为当前默认 | 单次上下文较小 | 多次读取与歧义；保留作回归基线 |
| B. 完整 item + 连续前缀 + 明确剩余引用 | **当前实现**；超大项走 section/字符恢复 | 减少工具往返，完整项边界明确，保序 | 单次结果更大；仍依赖 Agent 读取剩余项 |
| C. greedy 完整项填空 | 已试验，最终未采用 | 最大化每次字节容量利用率 | 隐式跳序；时序任务收益不足以抵消该复杂性 |
| D. Chat 采用同类完整证据 item 协议 | **可选，未实现/未测**；保留检索和来源校验，调整证据供给而非重新照搬旧 ChatCanvas 审核架构 | 少读目录、少复制 cursor、按任务保持必要证据完整 | 需要同时验证范围过滤、证据曝光、答案覆盖和累计输入 |
| E. 将完整任务状态直接注入 prompt | **可选，未实现/未测**；不再通过工具逐项获取 | 极小且固定任务可能减少读取轮次 | 大状态及多轮历史重复注入；不能把全视频/全库无差别注入 |

当前采用 B，并保留具体错误反馈。D 应作为独立实验，不能把 B 的离线指标直接套给 Chat。是否选择 E 取决于任务状态规模和重复读取成本，而不是“少调用一次工具”本身。

**选择原因：**B 将批量恢复收敛为完整项、连续前缀和剩余引用，减少歧义，同时保留时序；C 的少量调用收益不足以抵消隐式跳序。具体错误反馈直接补充纠错所需信息。SQL 窄投影和额度 flag 贯穿分别处理已定位故障；D/E 涉及不同的证据供给方式，仍作为待验证候选。

#### 读取：先尝试完整返回，真正超预算再恢复

1. 只传 `collection` 获取目录；已知对象通过 `reference/references` 直接读取，默认 `section=content`。`overview` 作为显式导航用途保留。
2. 批量只接收引用，不再接收 item 下标范围。先尝试返回全部请求项；实际超过 `maximum_result_bytes` 时，返回按请求顺序能容纳的**连续完整前缀**。
3. `items` 只放完整返回项，未返回的引用进入 `remaining_references`；Agent 用这些引用自行继续批量召回。
4. 目录只有真正超出字节预算才分页，续读参数明确为 `catalog_cursor`。
5. 单项本身过大时，使用更小的命名 section，或 `reference + char_start/char_end`。批量首项装不下会返回空 items 和剩余引用，不静默丢项。
6. Canvas 仅读取路径的字符/项数构造参数保留兼容，不再执行其独立限制；移除独立 8000 token cap，统一检查真实序列化结果字节。**这不等于删除模型上下文容量或业务权限边界。**

实现：[读取工具](../../agent/utils/context_canvas_tools.py)、[批量与范围返回](../../agent/utils/tool_output.py)、[Canvas 基类](../../agent/utils/context_canvas.py)。

中间曾采用 greedy 填空：当前项装不下就继续塞后面的小项。实测它只为 Summary 少省了一次调用，却改变跨调用的时间顺序。因此最终采用连续前缀；Agent 若需要其他项，应明确请求那些引用，而不是由打包器隐式跳序。

字符恢复提示也修正为可执行的精确边界：按建议结束位置读取，再以实际返回的结束位置继续，避免“允许更小 end，却要求直接跳到较大边界”的漏读风险。

#### 写入：明确删除，省略仍表示保留

新增 `remove_event(event_ref)`，允许删除角色可修改的初始事件或本轮新增事件；与 add/patch/set 共用原子批次。删除后不再要求该 reference 存活，但存活事件继续校验 source/time/member 等约束。

- 不修改原始 evidence/background；不新增额外人工确认、软删除或强制理由。
- 不提及事件仍然表示保留；只有显式 remove 才删除。
- 同批删除后再修改该对象会失败并整体回滚；相同 batch 重放沿用既有幂等回执。
- 模型终态文本仍不代替 Canvas 的最终草稿。

实现：[Parse 操作与校验](../../agent/video_parse_v2/timelineEvent_canvas.py)。

#### 反馈：让模型能修复具体调用

`INVALID_ARGUMENTS` 从只列字段路径，改为列出字段路径、错误类型及具体原因。根级 validator 的“缺少 query/top_k/channel_weights”等原因现在可见；没有把非法参数静默改成默认值。Parse/Summary 的读取指引同步调整到新的参数与恢复方式。[公共反馈](../../agent/utils/tool.py)

单条反馈可能更长。判断它是否值得，要看是否减少完整任务的错误往返和重复调查，而非只比较这条消息的长度。

**原问题 B06/C07/C18 的历史证据：**

历史候选是统一 Chat/Parse 的结构化上下文和受限编辑、明确 reference(s)/目录/正文、单项字符范围和批量完整项语义、提供可执行错误恢复提示。区分可修正参数、数据完整性和依赖失败，不能把所有异常吞成 INVALID_ARGUMENTS。保留只读原始证据、revision、批次原子性和 Summary 阅读审计；这些边界是事实完整性责任，而非任意“防御代码”。

共享契约降低多套工具的认知和维护成本；更完整返回会扩大单次上下文，分页/恢复则增加调用轮次。必须比较整体 token、工具错误、总时延与语义保留，而非仅减少参数。

### 3. 方案验证

#### 验证范围与归因

| 改动层 | 解决的问题 | 已有证据 | 不能据此声称 |
|---|---|---|---|
| Canvas 读写协议 | 读法歧义、多重截断、缺少明确删除 | 真实快照的确定性读取对照、合同测试 | Parse/Refine/Summary 全链路模型更快或更准确 |
| 公共 Tool 错误反馈 | 模型只知道参数错，不知道怎么修 | 4 轮真实 Chat，仅切换旧/新 validation feedback | 整个历史旧 Chat 与最新 Chat 的全量版本比较 |
| 检索 SQL 窄投影 | 大 JSON 排序报错、无用读取/解码/复制 | 真实 MySQL/ES 检索与回归 | 被省掉的约 360 MiB 原本进入了模型 context |
| Query 额度配置贯穿 | 关闭限制仍错误套用默认 24 次额度 | 先红后绿回归、最终服务烟测 | 此修复贡献了前面的 A/B 提速比例 |

**当前 Chat 未注册 Canvas 读取工具。**它仍使用 `retrieve`、`search_video_events`、`read_retrieval_evidence`。Canvas 的离线收益与 Chat 的实测收益必须分开记账；共享的错误反馈才是本次 Chat A/B 的实验变量。[Chat 工具注册](../../agent/chat/video_search/tools/registry.py)

#### Canvas 完整读取：case 和方法

- 输入：EP04 的 24 个 `understanding-first-visible` 快照，392 个 Event；这是首次持久化 Understanding 产物，不是实际 post-prefill Refine 输入。
- Event：8 个不重叠的三 Chunk 窗口，各 32、46、39、58、63、71、52、31 项。
- Summary：同样的 24 个 Chunk，background 为空。
- 两版均传 32000 bytes / 12000 chars / 100 items 的构造参数；**旧版执行多重 cap，新版仅执行字节预算，有效限制不同。**
- 调用者已知 `section=content`，没有给旧版人为增加 overview 调用；每窗先读一次 catalog，旧版按 `complete_end` 恢复，新版按 `remaining_references` 恢复。
- 比较每项恢复内容与 canonical section 字符串，检查引用重复、未读项及跨调用顺序。
- **没有模型调用。**tokens 用 o200k 统计工具返回文本，不包括请求/schema/历史/模型输出，不是完整任务账单。

#### 完整 Chat：case、控制变量与限制

| Case | 自然请求 | 顺序 |
|---|---|---|
| Quote | 真是高高在上呢 哪里出现过？ | 旧→新 |
| EP13 | 请找《BanG Dream! It's MyGO!!!!!》第13集祥子的对白，给出原话和能播放的片段。 | 新→旧 |

Supervisor / Query 均为 `codex_local / gpt-5.6-luna`，相同 MyGO series、请求 topK=3、空历史、新 conversation 和幂等键。Agent 可自行改变检索 top_k/权重和调查路径。每个问题每版一次，共 4 轮，串行运行；没有人为注入错误参数。

独立进程通过正式 HTTP ASGI 路由调用真实模型/MySQL/ES。计时从发送消息请求到最终答案返回，包括消息持久化和调度，不包括浏览器渲染及真实网络传输。两臂都已应用 SQL 窄投影；唯一替换的是 `_validation_feedback`，不代表整个旧 Chat 版本。四轮均发生了被测参数错误，实验变量实际进入了执行路径。

两臂都仍包含后来修复的子 Query 24 次额度漏洞；每轮 rewriter 均连接失败回退并缺少该次 usage。模型路径和缓存会波动；不能给 p95、统计显著性或普遍提速承诺。

#### 邻接修复与部署验证

SQL 使用真实 MySQL/ES 检索核对结果数量，并运行相关回归；额度修复验证关闭限制时两个各 25 次检索均可完成，开启限制时仍共享预算。最后通过重启后的 main API 发送真实 HTTP 请求确认部署可运行。通过数量、耗时和输出差异见“指标对比”；这些验证发生在此前修复批次，本次文档整理没有重跑模型、测试或重启服务。

#### 后续待验证的业务 case

下一轮目标是判断“少等待的价值，是否值得新增模型费且保持答案质量”，而非继续追求工具次数最低。以下均是计划，不是已完成结果。

| Case | 实验变量/任务 | 主要质量验收 | 性能与成本观测 |
|---|---|---|---|
| P1：局部修正和删除 | 固定事件草稿，只修目标两项/删除指定重复项 | 未涉及事件不变，无误删，批次失败不留部分状态 | 模型/工具轮次、恢复次数、总 U/C/W/O、完整时长 |
| P2：整窗 Refine / Summary | 同一 3 fps 输入、同一快照，旧读取 vs 当前完整项前缀 | 人工确认必须保留事实、顺序、遗漏和错误归属 | 总 token 与最大单次输入、首段/最终时长、按真实价格算费 |
| P3：超大单项和跨批恢复 | 实际 voiceprint/长 section，单项超过字节预算 | 完整恢复、无跳段，未读不误计为读完 | 额外召回与失败次数、context 峰值 |
| C1：具体台词定位 | 保留旧/新错误反馈对照 | 集数、speaker、原话、时间及可见正文无矛盾 | 完整时长、失败/委派、费用 |
| C2：整集人物对白 | Chat 当前 excerpt/cursor vs 候选完整证据 item；先固定 episode/speaker 范围 | 人工清单上的覆盖与引用准确性；明确示例还是全集 | 检索/续读/重复读取、子 Query 输入、完整费用 |
| C3：查无结果或部分索引 | 保持相同缺口，观察是否不必要扩搜 | 不编造、不把部分覆盖说成不存在、不误称完整 | 无效重试、结束时长、无收益上下文占比 |

固定模型、reasoning、schema、预算、数据/index 版本、历史和输入范围；每 case 多次交错运行，保留冷/热缓存区别和失败样本，留出未参与调参的问题。只用 4 轮不能给 p95 或稳定收益区间。

至少区分以下状态：**系统召回了什么、实际返回给模型什么、模型又读取了什么、最终答案用了什么**。评测产物保存逐次必要工具返回、引用/页范围和逐请求 usage，避免只凭最终 full evidence 推断模型见过全部内容；常规运行日志继续控制敏感内容暴露。

费用指标采用实际 provider/model/tier 的 `U/C/W/O`，并记录每次请求是否跨长上下文档位；SDK 整段 token 累计不能代替每次请求信息。质量相当后，再比较单次完成成本、等待时间和成功率；更贵更快但漏答不算无条件收益。

#### 原始材料与复现条件

| 材料 | 路径 / 用途 |
|---|---|
| Canvas 原比较脚本 | [compare_reads.py](../../outputs/verification/canvas-chat-review-20261023/read-comparison/compare_reads.py) |
| 前缀候选脚本 | [compare_prefix.py](../../outputs/verification/canvas-chat-review-20261023/read-comparison/compare_prefix.py) |
| Canvas 最终生产结果 | [final-results.json](../../outputs/verification/canvas-chat-review-20261023/read-comparison/final-results.json) |
| Chat A/B 脚本及版本哈希 | [chat_ab.py](../../outputs/verification/chat-latency-20261023/chat_ab.py)、[runtime.json](../../outputs/verification/chat-latency-20261023/runtime.json) |
| Chat 请求结果与用量 | [chat-summary.json](../../outputs/verification/chat-latency-20261023/chat-summary.json)、[usage-summary.json](../../outputs/verification/chat-latency-20261023/usage-summary.json) |
| SQL 修复与测试 | [sql-report.md](../../outputs/verification/chat-latency-20261023/sql-report.md) |
| 额度修复与先红后绿 | [limits-fix-report.md](../../outputs/verification/chat-latency-20261023/limits-fix-report.md) |
| 最终真实 HTTP 烟测 | [live-summary.json](../../outputs/verification/chat-latency-20261023/live-summary.json) |

Canvas 原脚本硬编码的 `/tmp` before 目录已不存在，不能直接声称原命令现在即可复跑。已按 `results.json` 中 SHA-256 核对，[保存的旧源码](../../outputs/local-services/api-source-322db8e/agent/utils) 四个相关文件完全一致；复跑前须先恢复对应隔离 baseline 路径或在隔离脚本中改为该副本，并核对输入 hash。本文没有修脚本或重跑模型。`outputs/verification` 属本地验证产物，关键数字在本 devlog 中保留，避免只依赖临时文件。

当前读取实现 SHA-256 与最终结果记录一致：

```text
context_canvas_tools.py  e5975d005442829c5d1bd67d5c05c7faaa23786c20b5cfad4a6b7aa6ad4deb23
tool_output.py           35cab63cbdfe331a077c096d5c8063b9da9f65a7ea615b071b4b02fdb3fce736
```

**原问题 B06/C07/C18 的历史证据：**

C18 真实 B 样本未用批读，四次猜 8000 字范围面对实际 359/1663/1866/1724 字产生四个错误，Supervisor 再有两次范围错误；C 样本把 batch overview 的 end=20 用于一项目录，Chat 又读不存在的 catalog section。错误工具只花毫秒，不能用它们单独解释 154–156 秒。原历史记录尚无修复后实验；后续交付须引用 Canvas 专项原始验证，不沿用“待实现”旧状态。

### 4. 指标对比

#### 当前综合判断

当前方案减少了 Canvas 完整读取的工具往返和返回冗余。真实 Chat 对照中，两类问题都更快，工具失败也更少；简单台词定位同时减少 tokens，广泛对白汇总的 tokens 则增加，答案覆盖没有证明更好。保留当前读取协议、具体错误反馈及已确认的后端修复；不能将它们合并宣传成“整个 Chat 的时间、成本和质量稳定同步改善”。

#### Canvas：最终生产实现与旧版

| 指标 | Event 旧版 | Event 最终版 | Summary 旧版 | Summary 最终版 |
|---|---:|---:|---:|---:|
| 完整读取项数 | 392 | 392 | 24 | 24 |
| 总调用（含目录） | 31 | 23 | 13 | 8 |
| 详情调用 | 23 | 15 | 12 | 7 |
| 总返回 bytes | 453,539 | 418,617 | 190,883 | 178,042 |
| 工具返回 tokens | 162,774 | 152,017 | 51,808 | 47,664 |
| 单次最大 bytes | 23,023 | 31,820 | 19,740 | 29,684 |
| 单次最大 tokens | 7,959 | 11,457 | 5,492 | 8,132 |
| 顺序变化窗口 | 0/8 | 0/8 | 0/1 | 0/1 |
| 最终未读项 | 0 | 0 | 0 | 0 |

Event 总调用减少 **25.8%**，返回 tokens 减少 **6.6%**；Summary 分别减少 **38.5% / 8.0%**。合计调用 **44→31（−29.5%）**，返回 tokens **214,582→199,681（−6.9%）**。canonical 正文逐字一致，Event/Summary 正文总量仍为 251,750 / 149,279 bytes；减少的是读取调度和返回冗余。

单次最大 tokens 上升，说明“总返回更少”和“单次上下文更大”可以同时发生。未测试真实模型的完成质量、推理累计 tokens、端到端时间和账单；不能将模型调用为零写成“任务耗时为零”。这批真实 item 都能整项装入，未覆盖超大 voiceprint 单项的真实模型恢复。

#### Canvas：greedy 与连续前缀的取舍

| 指标 | Event greedy → prefix | Summary greedy → prefix |
|---|---:|---:|
| 总调用 | 23→23 | 7→8 |
| 返回 tokens | 151,951→152,017（+66） | 47,317→47,664（+347） |
| 返回 bytes | 418,494→418,617（+123） | 177,235→178,042（+807） |
| 顺序变化窗口 | 2/8→0/8 | 1/1→0/1 |

为保序，Summary 比 greedy 多一次调用和约 0.73% 返回 tokens。这是小额机械代价；尚未用 LLM 证明保序带来多少质量收益。

证据：[旧版/greedy 原始数据](../../outputs/verification/canvas-chat-review-20261023/read-comparison/results.json)、[prefix 对照](../../outputs/verification/canvas-chat-review-20261023/read-comparison/prefix-comparison.md)、[最终生产实现数据](../../outputs/verification/canvas-chat-review-20261023/read-comparison/final-results.json)。README 的“新版”是历史 greedy，不应再作为最终版指标。

#### 完整 Chat：时间、调用和已记录 tokens

| 指标 | Quote 旧→新 | EP13 旧→新 |
|---|---:|---:|
| 完整请求时长 | 63.888→31.857 s（−50.1%） | 201.487→177.025 s（−12.1%） |
| 工具调用 | 10→6 | 42→36 |
| 工具失败 | 2→1 | 14→7 |
| INVALID_ARGUMENTS | 2→1 | 3→2 |
| Codex SDK run | 2→1 | 2→2 |
| 全 provider 已记录 tokens | 357,206→194,421（−45.6%） | 1,646,827→1,938,583（+17.7%） |
| 工具返回 UTF-8 bytes | 59,451→27,508 | 282,154→309,723 |
| 最终播放卡 | 1→1 | 4→5 |

两组相加：时长 **265.375→208.882 s（−21.3%）**，已记录 tokens **2,004,033→2,133,004（+6.4%）**，调用 **52→42**，失败 **16→8**。两个异质问题的合计不能代替产品流量加权平均。

Quote 旧版连续两次没修正参数，随后委派子 Query；新版一次纠错后直接完成。EP13 新版子 Query input 增加 311,967，Supervisor input 减少 17,157；输入增长集中在子 Agent。工具调用更少，但返回字节增加 9.8%。现有记录没有每次采样 prompt/压缩前后量，无法精确归因于历史重读、内容选择或内部轮次；也不能把 SDK run 当成底层推理调用数。

#### 完整 Chat：最终输出质量

**Quote：**旧/新集数、人物、原文、译文及目标 54.6–56.0 秒与已解析证据一致，两版都提交 50–60 秒完整问答。新版却把开场第一分钟写成“第13集后段”，属于最终可见正文中的事实瑕疵。核心任务完成，不能判质量全面提升。[新版正文](../../outputs/verification/chat-latency-20261023/quote-current-response.json)

**EP13：**旧版正文 16 条、新版 8 条发言均与已存 transcript 和祥子 speaker 对应，并完整落在各自卡片范围内；最终没有第 3 集污染。旧版 4 卡共 109.9 秒，新版 5 卡共 26.9 秒。新版有 6 个 hits，是因为第一卡 59.3–65.3 秒跨两个 Chunk，**不是 6 张卡**。

两版共同列出 3 条，旧版独有 13 条，新版独有 5 条。新版补到开场等旧版未列场景，旧版连续对话更充分。新版系统响应附带的已召回证据含 27 条祥子发言，正文只选了 8 条；“当前索引中确认有8句”的表述容易造成完整性过强的印象。

**召回不等于模型已读。**Chat 检索卡当前约 1920 字符，详情约 2000 字符/页；完整结果先保存在宿主，再生成有界卡片。现有日志没有逐次 tool 全文，无法证明 27 条都进入了模型 context，不能确定遗漏发生在分页供给、续读选择还是最终提炼。[Chat 返回构造](../../agent/chat/video_search/tools/retrieval.py)

这里只核对回答与解析证据一致性，没有重听整集或人工全集标注；不计算全集 recall，不把 READY 或播放卡数量当作答案正确率。[旧 EP13](../../outputs/verification/chat-latency-20261023/ep13-old-response.json)、[新 EP13](../../outputs/verification/chat-latency-20261023/ep13-current-response.json)

#### token 费用估算与敏感性

##### 费率、统计和账单边界

2026-10-23 已检索并打开 [GPT-5.6 Luna 官方模型页](https://developers.openai.com/api/docs/models/gpt-5.6-luna)：公开文本价每百万 token，普通输入 **$0.20**、缓存读取 **$0.02**、输出 **$1.20**。以下用该型号标准短上下文价格做 **API 等价成本估算**，不是项目实际 Codex 账户账单。

设 `I` 为累计输入、`C` 为缓存读取、`O` 为输出，`B=I−C` 为未计为缓存读取的输入。输出已经包含 reasoning，不再额外收费一次。

| Codex token 分项 | Quote 旧→新 | EP13 旧→新 | 两组合计旧→新 |
|---|---:|---:|---:|
| B（含无法识别的 cache writes） | 66,886→32,649 | 88,884→115,022 | 155,770→147,671 |
| C | 286,592→159,744 | 1,543,040→1,811,712 | 1,829,632→1,971,456 |
| O | 2,990→1,344 | 13,940→10,821 | 16,930→12,165 |

input 包含 cached input，不能重复相加。仅对 Codex 分项计价；router、embedding 及失败 rewriter 不混用同一费率。本项目 [正式估价实现](../../server/service/model_pricing.py) 对 provider=codex 返回未知，本文没有修改它。

##### 基础情景：暂按 B 全部使用普通输入价

```text
cost_USD = (0.20 × B + 0.02 × C + 1.20 × O) / 1,000,000
delta = cost_new − cost_old
```

| Case | 旧估算 USD | 新估算 USD | 差额 USD | 差额比例 | 预算人民币差额* |
|---|---:|---:|---:|---:|---:|
| Quote | 0.02269704 | 0.01133748 | −0.01135956 | −50.0% | −¥0.0795 |
| EP13 | 0.06536560 | 0.07222384 | +0.00685824 | +10.5% | +¥0.0480 |
| 两组合计 | 0.08806264 | 0.08356132 | −0.00450132 | −5.1% | −¥0.0315 |

\* 人民币仅用预算假设 **1 USD = 7 CNY** 换算，不是实时汇率、结算汇率或含税报价。

对用户关心的 EP13“多消耗”案例：已记录总 tokens 增加约 29.2 万，并不应统一乘普通输入价。Codex 分项增减为：

```text
新增 B：   26,138 × $0.20 / 1M = +$0.00522760
新增 C：  268,672 × $0.02 / 1M = +$0.00537344
减少 O：   3,119 × $1.20 / 1M = −$0.00374280
净变化：                           +$0.00685824 / 次
```

按该样本和基础情景，**每次额外约 4.8 分人民币，少等待约 24.46 秒**；1000 次同类请求净增约 **$6.86 / ¥48.01**。这是线性预算情景，不是规模化实测，也没有证明输出质量等价。Quote 则同时节省时间和估算费用。

##### 缓存写入和长上下文敏感性

[官方缓存文档](https://developers.openai.com/api/docs/guides/prompt-caching) 将普通输入、缓存读取、缓存写入分开计价；默认 30 分钟写入为普通输入价的 1.25 倍，12 小时写入为 2.5 倍，写入不是再叠加一次普通输入全价。令 `W30/W12` 为 B 内对应写入量，标准短上下文下：

```text
cost_USD = base_cost + (0.05 × W30 + 0.30 × W12) / 1,000,000
0 ≤ W30 + W12 ≤ B
```

现有 7 个 Codex SDK run 的 `cache_write_input_tokens` 均记录为 0，但 SDK schema 对缺省字段也填 0；没有保存字段显式存在性或原始通知，无法区分上游明确 0 与 SDK 默认 0，也没有 30m/12h 拆分。**基础情景不能被当作已证明没有缓存写入。**

| 短上下文、30m 写入假设 | Quote 差额 USD | EP13 差额 USD | 两组合计差额 USD |
|---|---:|---:|---:|
| 两臂 W=0 | −0.01135956 | +0.00685824 | −0.00450132 |
| 两臂 W=B | −0.01307141 | +0.00816514 | −0.00490627 |
| 两臂各自 W 可在 [0,B] 独立变化 | −0.01470386 至 −0.00972711 | +0.00241404 至 +0.01260934 | −0.01228982 至 +0.00288223 |

因此，在“标准短上下文、只可能有 30m 写入”的限定条件下，EP13 增量约 **1.7–8.8 分人民币/次**；两种相同写入假设约 **4.8–5.7 分/次**。这不是包含所有未知因素的账单上下界，合计实际费用也不能保证下降。

官方模型页还说明单次 prompt 超过 272K 时有输入/输出倍率。**累计 193 万输入不等于某次 prompt 超过阈值。**现有记录缺逐次请求长度，不能确定该倍率是否适用；服务档位、12h 写入、渠道/账户计费、其他 provider 费用均未纳入以上区间。

只考虑无写入溢价、固定费率时，EP13 差额的一般形式是：

```text
Δcost = (26138 × p_input + 268672 × p_cached − 3119 × p_output) / 1M
```

后续换模型或费率时重算，不把本次 Luna 的“几分钱”推广到更贵的模型。

#### 邻接修复与最终部署烟测

SQL 排序原本持续报 MySQL 1038。修掉 task 大 JSON 投影后，进一步去掉 scope 不使用的 Chunk 正文/detail，真实检索结果数量保持一致：

| 路径 | 纯词法：task 投影后→最终 scope 投影 | 混合检索：同口径 |
|---|---:|---:|
| 独立 scope | 5.5673→0.0132 s | 4.6269→0.0137 s |
| 完整 Chunk search | 5.2229→0.3895 s | 5.9078→1.1785 s |
| 完整 Event search | 9.7103→4.9252 s | 9.9369→5.3928 s |

这是后端读取/解码/复制收益，search 已包含 scope，不相加。MySQL sort buffer 保持 256 KiB。Event coverage 仍做全发布内容校验，单次约 5 秒，未在此轮扩大修改。

A/B 后补齐 Supervisor 的工具额度 flag：`limits_enabled=false` 时不再向子 Query 透传默认 24。关闭限制时两个各 25 次检索全部完成；开启限制仍正确共享预算。SQL 相关回归 **21 passed**；Supervisor/Query 回归 **214 passed**。

最终 API 从 main 当前工作区重启后，经实际 `127.0.0.1:9621` 请求，Quote **22.641 秒**完成，返回一张第 13 集播放卡。仍发生一次参数校验错误但成功纠正；片段为 54.6–56.0 秒，只有目标一句，比 A/B 的 50–60 秒上下文更短。它验证最终部署可运行，不能把 31.857→22.641 的差异算作另一项修复的确定收益。

#### 架构复杂度、维护成本和认知成本

| 维度 | 修改前 | 修改后 | 收益与保留的代价 |
|---|---|---|---|
| 架构复杂度 | Canvas 读取叠加字符、项数、token 和字节限制，批量还需区分完整与部分项 | 统一按实际字节预算返回完整前缀，以剩余引用恢复；沿用已有 Canvas 和原子写入机制 | 减少限制组合和部分项状态；单项超大时仍需 section/字符恢复，没有消除所有分支 |
| 维护成本 | 同名 start/end 承担不同单位，反馈无法充分解释字段错误 | 参数语义明确，反馈保留具体原因；新增 remove_event 行为及删除、冲突、重放合同 | 定位错误和理解参数更直接；工具 schema、guide、测试需同步维护，旧构造参数仍承担兼容成本 |
| 认知成本 | Agent 需猜正文名称、范围单位及续读位置 | 默认 content，明确 catalog_cursor、字符范围和 remaining_references | 常见读取路径更直接；Agent 仍需判断剩余引用及超大项恢复，不能把单次返回当作全部读取完成 |
| 业务闭环与成本取舍 | 工具往返较多，Chat 参数纠错效率低，后端存在排序和额度故障 | 离线读取往返减少；两类 Chat 样本耗时下降，但 EP13 token/估算费用上升，答案覆盖未证明改善 | 支持保留当前修正并继续验证，尚不足以认定时间、费用、质量全面正收益 |

上述复杂度、维护和认知成本属于基于实际实现的定性评估，未测维护工时、人类理解时长或模型学习成本；不能将其记为量化收益。

**原问题 B06/C07/C18 的历史证据：**

已观察到明确的参数误用和额外回合；B06/C07 原材料未给完整错误清单总数、修复前后 token/费用或全链节省值。当前合同与对照数据见本条前文的专项对照；保留“较少错误不必然更少 token”的评估约束。

<a id="devlog-history-01"></a>

## 2026-10-22：画外音提示修正与 EP04 两个已知身份目标

### 1. 问题与现状

原问题编号为 **B12**。[问题清单](problems.md)的排序日期仍是 10/19，正文已经更新到 10/22。

v24 会用“画面中没有爽世”和其他可见人物的嘴部状态推翻正确的声音证据，但对白人物也可能在画外。这样的误判会直接影响人物检索。修正这条规则时，还要避免引入重复对白、null speaker 和夹杂解释过程的描述。

### 2. 方案候选

只修改 Refine 的一处提示：人物不在画面中或嘴部不可见，本身不能否定声音身份，允许存在画外音。没有改成永远相信声纹 top1，也没有新增全局记忆或身份只读体系。改动虽小，仍要检查模型能否遵循，以及其他身份场景是否出现回归。

B12 仍未全面闭环：B0 编码前的单人准入、Refine 归因只读／受限合并和全局 memory 都还是候选方案，不能把初始错误姓名锁定后当成正确结果。严格大于 500ms（整数从 501ms 起）的预填规则只在独立开发副本中通过离线验证，尚未部署，也没有完成新的整集验证；详见时长／gap 实验。

### 3. 方案验证

v25 完整重跑后，两个目标均正确。实际声纹预填输入没有完整捕获，结论依据是 B0 结果、规则、后续决策和最终事件，不能声称该阶段输入已逐字留证。ASR、Understanding 和参考池都重新生成了，单次 2/2 既不能证明收益完全来自提示修改，也不能代表全片准确率。证据：[v25 报告](../../outputs/verification/ep04-offscreen-rerun-20261022/report.md)。

B12 原材料还记录了声学工具接入的 1319 项测试通过，这只是代码回归。完整音频工具的数值复现、12 个范围／231 个窗口以及失败重跑分别记录在对应条目中，不重复算作另一套身份评测。参考设计：[声纹 TRD](../design/02-agent-harness/voiceprint-trd.md)。

### 4. 指标对比

| 指标 | v24 | v25 |
| --- | ---: | ---: |
| 完成耗时 | 38 分 13 秒 | 37 分 11 秒 |
| 已知身份目标 | 1/2 | 2/2 |
| 最终对白 / null | 359 / 58（16.16%） | 368 / 82（22.28%） |

v25 的 247 条 ACCEPT 中，243 条明确保留 top1，2 条为 null，另 2 条受重复事件影响而不计为明确保留。出现 12 组精确重复对白，每组至少一条 null；Understanding 的 356 条原输出没有这些精确重复，Refine 窗口 18 已提交重复，但责任属于 Agent 生成还是 Canvas 应用仍未被区分。目标身份改善同时伴随覆盖和去重问题，不能宣布整体质量提升。复杂度主要增加在提示例外与回归样本维护，未测维护工时。

<a id="devlog-history-02"></a>

## 2026-10-22：Whisper 替代 ASR 与整集先转写

### 1. 问题与现状

云端 ASR 存在延迟和调用费用，匿名 speaker 的质量也不稳定，因此尝试改用 Whisper。转写速度可以提升，但 Whisper 不输出原有的匿名 speaker，人物归属仍需交给后续模型。整集转写还要处理上下文重复、幻觉，以及句子如何分回各个 Chunk 的问题。

### 2. 方案候选

已经比较了按 Chunk 调用 Whisper、整集使用 Turbo／large-v3、用 max_context=0 关闭历史上下文、指定语言和 beam 等组合。整集先转写可以减少重复调用，但宿主仍需把句子分回窗口，并处理边界和重复内容；large 模型也会增加本地计算成本。语言和 beam 同时变化时，不能把结果差异归因于其中某一个参数。

### 3. 方案验证

按 Chunk 的对照有完整流水线数据；整集先转写只执行到 ASR→Understanding，没有经过 Refine、index 或数据库发布。整集实验存在源码漂移，虽然报告提供了受控模块指纹和帧检查，仍不能认为整个仓库完全冻结。没有人工 WER／CER 评测集，少量字幕检查不足以证明通用的转写质量或身份准确率。

证据：[分 chunk 对照](../../outputs/verification/ep04-whisper-20261022/comparison-summary.json)、[整集参数与 Understanding 对照](../../outputs/verification/ep04-whisper-full-first-20261022/comparison.json)、[整集验证边界](../../outputs/verification/ep04-whisper-full-first-20261022/report-validation.json)。

### 4. 指标对比

| 指标 | v25 云端 ASR 基线 | 分 chunk Whisper |
| --- | ---: | ---: |
| 24 个 ASR 请求耗时总和 | 867.089 秒 | 47.485 秒 |
| 单请求中位数 | 36.284 秒 | 1.595 秒 |
| 完整流水线 wall time | 2,231.272 秒 | 2,216.057 秒 |
| ASR cues / null speaker | 365 / 29 | 373 / 373 |
| 最终对白 / null speaker | 368 / 82（22.28%） | 312 / 227（72.76%） |

请求耗时之和不是并行执行时的实际耗时。ASR 明显更快，但完整流水线耗时几乎没有下降，最终能关联到具体人物的对白也显著减少。重复对白组从 12 降为 0，不能单独证明质量更好。

整集 Turbo 默认配置耗时 33.161 秒，只产生 117 条 cues，其中包含重复错句；关闭历史后耗时 35.765 秒，产生 404 条 cues。large-v3 关闭历史后耗时 81.586 秒、产生 333 条 cues，默认配置却用 167.826 秒输出了 690 条 cues，其中 664 条是同一句的重复。整集 Turbo 的 Understanding wall time 为 954.978 秒，包含 388.275 秒冷启动准备；large-v3 对应模型阶段耗时 541.580 秒，313 条对白中有 192 条为 null。额外的本地模型、上下文参数和跨窗口分发都扩大了维护范围，净费用和最终业务质量仍未验证。

<a id="devlog-history-03"></a>

## 2026-10-22：Event V3 迁移、EP13 索引与演示闭环边界

### 1. 问题与现状

演示需要数据库、运行代码、索引合同和可选剧集状态一致；部分索引就绪时，同时选择未就绪实验剧集会让整个 Chat 返回 SERIES_NOT_READY。用户目标包含真实检索与回答，不能只凭健康检查或 Event 数量宣称完成。

### 2. 方案候选

在主 main 来源服务上做 metadata 迁移和 EP13 重建，先直接验证 lexical/hybrid 工具，再只选择 READY 的主 mygo 发真实 Chat。其余集数在后台排队。这减少演示路径的不确定性，但迁移、索引、series readiness 与聊天状态都需分别留证，维护面比单个工具 smoke 更大。

### 3. 方案验证

14:44:44 截止前，数据库与主服务恢复、EP13 24/24 sources 和直接检索验证已完成；14:48:59 快照进一步确认 EP12 完成，其余部分仍在处理。主 mygo 在 Chat 发起时为 READY 3/13，实验 EP04 为 INDEXING，二者一起选择得到 409；改为只选主 mygo 后真实 Chat 开始执行。完整回答反复检索，最后主动取消，终态 FAILED/AGENT_CANCELLED，不能宣称 Chat 端到端通过。

证据：[演示报告与最终快照](../../outputs/verification/event-v3-demo-20261022/report.md)、[EP13 索引数量](../../outputs/verification/event-v3-demo-20261022/ep13-es-count.json)、[真实 Chat 工具统计](../../outputs/verification/event-v3-demo-20261022/chat-smoke-summary.json)。

### 4. 指标对比

- EP13：24/24 sources、544 Events；当时工具覆盖的 EP01/03/13 共 72 sources。14:48:59 EP01/03/12/13 COMPLETE，EP11 17/24、EP10 14/24、EP09 1/24；EP04–08 和实验任务排队，EP02 INDEXING_FAILED。另提交的 10 个任务/240 chunks 不等于全部完成。
- lexical smoke：retrieve 1.970 秒、3 个 EP13 hits；search_video_events 3.091 秒、3 个 EP13 hits；整轮 9.035 秒，无模型调用。
- hybrid smoke：retrieve 2.700 秒、3 个 EP03 hits；search_video_events 3.262 秒、3 个 EP13 hits；整轮 10.537 秒、2 次 query 模型调用。不能说两工具都命中 EP13。
- 真实 Chat：search_video_events 10 次成功；retrieve 2 成功/1 参数失败；当时的 Canvas 7 成功/9 参数或引用错误；submit_video_item 1 次成功。工具可用与部分卡片提交不等于完成回答，演示资源释放时主动取消。
- 主服务记录 main source_root 与源码指纹，证明当次来源；本次未找到独立浅层 main/worktree 懒人启动完整报告，启动策略实现由相应 problem/设计记录补充。迁移与分阶段验收增加运维步骤，但避免把局部 READY、命中数量和最终回答质量混为同一指标；没有总体费用或自然问答成功率数据。

<a id="devlog-history-04"></a>

## 2026-10-22：3fps 采帧、旧上限兼容与 main 运行来源

### 1. 问题与现状

视觉解析希望把默认采帧率提升到 3fps；旧图片数上限和固定每图 2,048 token 的预检可能使配置显示 3fps，实际仍少采图或提前拒绝。用户体验风险是字幕、动作和人物细节遗漏，而不是配置字段本身错误。

### 2. 方案候选

实际张数按 ceil(duration×fps)，解除旧 cap 对新视觉解析的执行影响，保留旧字段/API 兼容与文本预算；旧任务输入保持冻结，索引重建不等同重新视觉解析。更多图片增加供应商输入、费用和延迟风险，需要真实业务评测，本轮先验证从采帧到请求的数量与顺序。

### 3. 方案验证

本地真实 FFmpeg 加假 Codex session 验证图片打包；没有发出 198 图的真实供应商请求，也没有全片质量实验。MySQL/ES 使用原有数据恢复，./start.sh 启动 main 来源 API/Web，health 与 consumer 检查通过；没有数据库迁移、重新索引或提交新解析任务。该运行来源是当次部署证据，不是“恒定 main”全部实现与生命周期测试的独立报告。

证据：[3fps 实现与运行验证](../../outputs/verification/parse-3fps-20261022/report.md)。

### 4. 指标对比

60 秒 180 帧、66 秒 198 帧，间隔为 333/334ms；真实 3 秒 FFmpeg 产出 9 帧，即使旧 cap=3 也不截断。假 session 收到有序且字节一致的 180/198 图。后端 130+163=293 测试、前端 25 测试与 typecheck 通过。运行时上传配置 fps=3、60 秒窗口、3 秒 overlap，ASR/embedding 仍为 1fps。减少旧 cap 与新 fps 双重控制的认知冲突，但保留兼容字段需要维护“不再执行”的边界；真实模型容量、时延、费用与内容改善均未验证，不将张数增加直接写作质量提升。

<a id="devlog-history-05"></a>

## 2026-10-21：连续 turn 提示、混合 consumer 与纯源码复跑

### 1. 问题与现状

Understanding 可能把多个 ASR cue 合成连续对白，却没有检查合并后的完整音频；Refine 仍可能依据可见人物推翻正确预填。连续多次重跑还暴露旧 consumer 未退出、新旧代码同时消费任务的问题，导致“完成了新版本任务”不等于“全程运行新代码”。

### 2. 方案候选

候选是在提示中要求连续 turn 合并前检查完整音频，并在集成运行时记录源码、输入与 consumer 来源。v23 之后采用纯已知来源 v24 复跑来排除混源；这增加了快照、源文件指纹和输入留证成本，但直接降低实验结论的歧义。要求身份只读或正式单人 admission 当时仍是候选，未在这些提示改动中实施。

### 3. 方案验证

v21 最终因 ASR DNS/timeout 失败，不能评价提示效果。v22 全流程完成；v23 虽 COMPLETE，但旧 PID 在 HTTP 端口释放后仍消费任务，只有 11/24 个新源码 Understanding 输入被留存，整轮不得作为纯新提示对照。v24 留存 24 个实际输入，并核对 345 个源文件指纹无变化；仍重新生成 ASR/参考池，并非冻结输入的一因素实验。

证据：[v21 变更及失败](../../outputs/verification/ep04-continuous-turn-rerun-20261021/change-report.md)、[v22](../../outputs/verification/ep04-continuous-turn-rerun-20261021-v22/report.md)、[v23 混源](../../outputs/verification/ep04-continuous-turn-rerun-20261021-v23/report.md)、[v24](../../outputs/verification/ep04-continuous-turn-rerun-20261021-v24/report.md)。

### 4. 指标对比

| 指标 | v22 | v24 |
| --- | ---: | ---: |
| 完成耗时 | 40 分 44 秒 | 38 分 13 秒 |
| 已知身份目标 | 1/2 | 1/2 |
| 最终对白 / null | 355 / 60（16.9%） | 359 / 58（16.16%） |
| ACCEPT | 237 | 249 |
| 保留 top1 | 235 | 246 |

v21 有 69 次 DNS 与 1 次 timeout，只有 1/24 Understanding 完成。v22 的 31 次 Refine attempts 包括 22 次提交与 9 次版本冲突；不能全算模型失败。v24 的爽世已正确 ACCEPT 和预填，却被 Refine 以画面理由改成爱音，且 Understanding 没有普遍完成整段合并检查。提示约束没有解决两个关键业务边界。v23 的混源发现证明运行来源审计必要，但本次没有独立量化其日常维护成本。

<a id="devlog-history-06"></a>

## 2026-10-21：短音频裁剪、VAD 与“同一人连续说话”证据

### 1. 问题与现状

连续对白合并或身份回填要求先判断音频是否含多个人。音频向量变化可能来自静音、音乐、短窗口或声音变化，不能直接当换人；没有触发也不能当作同一个人的认证。误用会把多人的对白合成一个身份。

### 2. 方案候选

候选包括尾部裁剪、固定 CAM++ 窗口的声纹变化诊断、VAD 掩码，以及独立匿名 diarization 的研究方案。裁剪和 VAD 可复用现有音频与向量流程；新增 diarization 会引入另一模型及时间轴对齐，报告当时只是研究建议，没有项目 DER 或生产收益。工具输出保持 advisory，比输出无依据的“单人认证”更符合证据能力。

### 3. 方案验证

裁剪实验只改变采样片段；VAD 在 12 段既有 MP4、231 个固定 CAM++ 窗口上比较。后续从真实 MP4 经过 prepare_chunk 再调用工具，离线 ASR 为 stub，无模型、数据库或 worker。两个人工修正标签改变了判断：#11 实际全为爱音，是误报；#12 为立希→爱音，是真换人。

证据：[裁剪实验](../../outputs/verification/speaker-tail-crop-20261019/report.md)、[diarization 研究](../../outputs/verification/speaker-diarization-research-20261019/report.md)、[VAD 掩码](../../outputs/verification/ep04-speaker-change-20261020/vad-mask-report.md)、[真实音频工具路径](../../outputs/verification/ep04-understanding-tools-20261021/report.md)。

### 4. 指标对比

- 裁剪 12 组、60 个变体，57 个可编码、3 个短于 400ms；最后成功批次耗时 5.337 秒，不含此前失败。已知两个目标原片段的 top1 本来就正确；裁剪未形成稳定改善，同人对照的向量也会移动。
- 75% VAD 阈值消除了 #11 误报，但混合片段仅 3/7 触发，存在漏报代价，不能写成只去掉静音影响。
- 工具路径的 231 个向量与冻结输入最大差为 0；12 段总耗时 13.828 秒，混合片段 6/7 触发、对照 1/5 触发。场景重复且部分对照无逐段真值，不能推广为独立准确率。
- 这一轮验证了算法接线与数值复现；没有验证自然 Agent 如何使用 advisory，也没有测最终身份正确率。额外阈值和证据解释会增加维护、认知成本，减少误用仍依赖工具语义和业务评测。

<a id="devlog-history-07"></a>

## 2026-10-21：独立整集摘要 Agent、证据读取与标题定位

### 1. 问题与现状

**TRD中的宿主实现与离线交付：**

来源：[video-summarize-trd.md](../design/02-agent-harness/video-summarize-trd.md)，无明确文档日期；迁移文件名 `20261021_video_metadata.sql` 不作为实施日期。目标在全部 Refine 提交后生成官方标题、事实简介、真实集数及封面；源码和离线测试已交付，TRD 明确未迁移、未重启、未发真实摘要、未跑真实 MySQL 并发，归档不把这些状态改成已部署。

Summarize 独立于 Chat，与 Index 并行、不等待 Prefix，也不阻塞父 Parse COMPLETE。历史视频不会自动全量补跑。

**独立真实模型实验：**

摘要 Agent 必须读取全部相关 chunk 后提交；固定工具次数上限可能在尚有证据未读时终止。即使正文与引用通过，标题采帧错过片头仍会漏掉集数和标题，影响用户识别摘要所属集。

### 2. 方案候选

**TRD中的宿主实现与离线交付：**

复用现有 task detail、Repository、lease 和独立 summary 槽，不增加任务表；按完整 Chunk 内容/版本构造只读 Canvas，提交前核对完整阅读。原片取帧由宿主绑定身份，封面只接受实际返回过的帧回执；标题/集数需要标题卡或正式 ON_SCREEN_TEXT/直接画面证据，不能从文件名、排序或预告推断，缺证据保留原值。

Video 新增三个可空元信息字段；租约、source fingerprint、冻结配置、READ COMMITTED、锁顺序和 savepoint 用于保护并行改号与发布。集数冲突时保留原顺序，同时保存其他有效元信息和冲突原因。复用持久化可以减少表与框架的数量，但 summary 状态、版本栅栏、Upload／Prefix／Library 锁和取消收尾会明显增加跨模块维护成本。默认并发为 1、失败重试 2 次、总超时 600 秒；不限制模型轮次、工具调用和看帧次数，保留大小、时间与来源校验。

**独立真实模型实验：**

先在提交失败中给出缺失 reference 提示，再取消工具/模型/帧数计数上限，保留 deadline、取消和读取证明，并增加通用片头标题定位指导。后一方案允许完成真实工作，但也可能重复采帧和增加 token；标题规则不硬编码 EP04 名称，降低特例维护。

### 3. 方案验证

**TRD中的宿主实现与离线交付：**

专项 50 passed，覆盖真实 Agent→LangChain tools→Host→SQL 组装，Gateway 为替身。扩大回归 1312 passed/1 skipped/3 failed；三项是并行 OCR 默认配置变化影响，独立临时进程还原 OCR 默认后通过，但原常规回归的 3 failed 没有被抹去。Web 36 passed、typecheck 通过，Upload 105 passed。未验证真实模型标题/集数/简介准确性，SQLite 不证明 MySQL 锁行为。

**独立真实模型实验：**

同一 EP04 v20、24 chunks、153,569 字符输入，使用真实模型；未经过数据库发布与 worker 生命周期。第二次成功时没有触发新增缺失提示，不能把加速归因于该提示。第三次是在提示和计数限制共同变化后运行，并非单因素实验。

证据：[首两轮](../../outputs/verification/video-summarize-ep04-20261021/report.md)、[标题与限制后续](../../outputs/verification/video-summarize-ep04-20261021/revision-title-guidance/report.md)。

两种证据范围不同：TRD的“未发真实摘要”仅描述其交付记录，下述独立模型实验已执行；它没有证明SQL发布、后台Worker或真实MySQL并发闭环，不能互相代替。

### 4. 指标对比

**TRD中的宿主实现与离线交付：**

实际触及 52 文件（34 生产/16 测试/2 文档迁移），14 新增/38 修改；8 新增生产文件 1052 行。既有路径 diff +916/-100 含并行工作，不等于本功能净增量。没有摘要时延、token/费用、字段准确率、自动改号冲突率或用户收益数据；离线合同通过不能宣称真实质量和维护净收益为正。

**独立真实模型实验：**

| 指标 | 第一次 | 第二次 | 标题/限制调整后 |
| --- | ---: | ---: | ---: |
| 耗时 | 168.220 秒 | 116.178 秒 | 134.587 秒 |
| 工具数 | 37 | 29 | 41 |
| 结果 | 超过 36 次上限，2 chunk 未读 | 24 chunk 已读、正文可提交，标题/集数 null | 标题“一生だよ!?”、集数 4 正确 |
| inspect 调用 / 图片 | — | 5 / 11 | 11 / 35 |

首两次总 token 3,236,815→1,860,890，包含缓存，不能按全部付费输入计算费用。第二次 6 个引用的覆盖字节验证正确；第三次从 176,875ms 图像取得标题，有 2 次可恢复错误和重复采帧。用户可见元数据得到修复，同时调用/图片比第二次增加；一集成功不足以证明通用质量。减少计数规则降低一类维护成本，但代价转为 deadline 内资源消耗和证据读取证明维护，净费用未测。

<a id="devlog-history-08"></a>

## 2026-10-21：对白检索中权重、ANN 与文档粒度的不同失败

### 1. 问题与现状

同一“真是高高在上呢”目标可能已经被某个通道找到，却因融合截断没进入最终工具结果；也可能精确相似度排名靠前而 ANN 漏召回；还可能原日语表达与查询根本不匹配。这三类问题分别影响曝光、召回和查询表达，不能统一归为“embedding 坏了”。

**原问题 C03/C14 的假设与复测背景：**

原编号 **C03、C14**。C03 的早期多轮问题把“初次见面”定位到后来组乐队阶段，另一次无依据限定前三集。C14 对“真是高高在上呢”的两次问法表现不稳：错误人物/场景假设持续影响搜索；正确 Chunk 未进入工具返回候选。Supervisor 最后承认无法确认，说话人错误未成为最终事实；根因不能全归为 Evaluator 删掉正确答案。

来源：[C03/C14](problems.md)、[RAG 组合报告](../../outputs/verification/mygo-quote-rag-20261017-003118/REPORT.md)、[Embedding 诊断](../../outputs/verification/mygo-quote-rag-20261017-003118/embedding-diagnosis/REPORT.md)。

### 2. 方案候选

先调融合权重，再分别检查词法匹配、ANN 与精确 cosine、chunk/短对白粒度、双语与中文文本表示。扩大通道深度会增加候选处理；拆细 Event 或独立 text variant 增加索引与去重维护；只保留中文可能损失日语查询能力。因此没有把单个中文查询的向量分数提升当成删除日语或重建全库的依据。

**原问题 C03/C14 的假设与复测背景：**

Query 将用户给出的条件与可撤回搜索假设分开；无直接证据时解除人物/场景约束补查。Evaluator 审核是否反复依赖同一前提，Supervisor 保持最终事实责任。检索层同时评估通道深度、RRF 权重、最终 topK 和台词/事件粒度，而非只改提示或硬加词项门槛。复用现有角色、Skill 与 Trace，不增加假设表或 Agent 层；更细索引会增加编码、存储、版本关联和查询融合维护成本。

### 3. 方案验证

10/17 的 89 次真实工具查询没有 Agent 模型调用；只围绕已知正例做诊断。10/21 固定 336 sources、4,978 dialogue events，分别运行通道与精确排名检查；文档消融只改少数样本，未全库重索引。中间召回、宿主内候选、最终工具曝光必须分开。

证据：[权重与工具结果](../../outputs/verification/mygo-quote-rag-20261017-003118/REPORT.md)、[向量一致性与粒度](../../outputs/verification/mygo-quote-rag-20261017-003118/embedding-diagnosis/REPORT.md)、[ANN/top20](../../outputs/verification/gaogao-channel-top20-20261021/REPORT.md)、[日语词法](../../outputs/verification/gaogao-japanese-lexical-20261021/REPORT.md)、[语义消融](../../outputs/verification/gaogao-semantic-ablation-20261021/REPORT.md)、[纯对白](../../outputs/verification/gaogao-plain-dialogue-20261021/REPORT.md)、[中文消融](../../outputs/verification/gaogao-plain-dialogue-20261021/chinese-only/REPORT.md)。

**原问题 C03/C14 的假设与复测背景：**

正式 retrieve→Service 的 71 组主矩阵、18 组权重/topK 对照均无执行错误，使用真实 SQL/ES/Embedding，未重跑角色模型。历史失败首 query 在10/17当时的Chunk索引复测中，目标词法第1、语义第17、融合第13，超出旧top8；这是该日复测，不冒充历史失败请求的原始通道留档，也不与10/21 Event/ANN排名混用。强词法目标在 `.1/.9` RRF 下仍可能被挤出 top10。此前一次成功的日语查询还依赖相邻台词公共字串，不证明稳定语义理解。

目标 ES 语义文本确有中文译文与原句，但将 21 Event、1775 字的一分钟内容编码为单个 1024 维向量。8 次真实 Embedding 隔离对照确认向量可重现；目标在全 312 向量精确排序也低，不能全部归因 ANN。背景确实含关系/行为信息，是否触发最初错误联想仍无法从 Trace 区分。

### 4. 指标对比

- “真是高高在上呢 说话 居高临下”在某组权重下 lex rank 1、semantic rank 17、融合 rank 13，最终 K=8 无目标；通道命中不等于 Agent 看到。
- 旧 chunk 的目标约 1,775 字，query 对短句 cosine 0.811762、对 chunk 0.357940；全量精确排名 123。重新编码与缓存/ES 向量差为 0，支持粒度问题而非写入损坏。
- 新 Event 集“高高在上”目标精确排名 10，ANN top20 仍漏；词法查询“高高/上から目線/偉そう/見下す”目标本身不匹配，正确日语正例才 rank 1。
- 固定短/完整两种中文 query，description+标签双语分数 0.440068/0.559714；纯双语 0.530703/0.750310；纯中文 0.633940/0.807492。分数是少量文档局部相似度，没有全库召回率或自然 Chat 成功率。
- 诊断分清了需改表示、ANN 参数还是融合截断，减少盲目调权重的认知成本；正式方案的索引体积、时延、费用与多语言质量代价尚未量化。

**原问题 C03/C14 的假设与复测背景：**

近义短句单独编码余弦 0.811762；同 query 对目标 110 字单事件为 0.443881、对整分钟为 0.357940。全库精确排序下“高高在上”目标第 208、“真是高高在上呢”第 123、中文原句第 89；单目标证据支持粒度不匹配，不是通用准确率。提高词法权重能救回某些样本，但全局最优权重、困难负例误召回、细粒度方案净成本收益未知。

<a id="devlog-history-09"></a>

## 2026-10-21：声纹预填时长门槛、gap 与最终身份保留

### 1. 问题与现状

短对白的声纹 top1 即使正确，也可能因时长或 gap 不达标而无法进入 ACCEPT；预填正确的姓名也可能被 Refine 改错。业务要判断的是人物是否归对、有效对白是否完整，不能只看 ACCEPT 数量。

### 2. 方案候选

先把预填时长门槛从 1.5 秒降到 1 秒，再把 gap 改为仅供判断的描述性证据。10/22 又做了一处小范围修改，将可预填条件改为严格大于 500ms（整数从 501ms 起）。400ms 是编码下限，1,000ms 是标签可疑诊断门槛，两者职责不同，不能一起取消。减少硬门槛可以扩大覆盖，但也会更依赖 Refine 的判断和参考池质量，因此必须分清每个参数负责什么。

### 3. 方案验证

v19 和 v18 同时更换了模型，不是纯策略对照。冻结 v19 输入，可以单独验证 1 秒门槛的确定性影响；但 v20 实际运行重新生成了 ASR、参考池和 PCM，不能把全部差异归因于阈值。gap 改动通过冻结回放确认旧显式参数的结果不变；501ms 的后续验证只回放了已有 v25 样本，没有重新运行模型或 Refine。

证据：[v19](../../outputs/verification/ep04-full-rerun-20261021/report.md)、[v20](../../outputs/verification/ep04-prefill-1s-rerun-20261021/report.md)、[gap 调整](../../outputs/verification/ep04-gap-advisory-20261021/change-report.md)、[501ms 策略](../../outputs/verification/ep04-duration-policy-20261022/report.md)、[501ms 回放](../../outputs/verification/ep04-duration-policy-20261022/replay-summary.md)。

### 4. 指标对比

| 指标 | v19 | v20 |
| --- | ---: | ---: |
| 已知身份目标 | 1/2 | 1/2 |
| 最终对白数 | 338 | 378 |
| null speaker | 52（15.4%） | 91（24.1%） |
| 任务状态 | COMPLETE | COMPLETE（约 50 分 24 秒） |

冻结 v19 输入后，ACCEPT 从 118 增至 155。v20 实际有 127 条 ACCEPT 保留 top1，其中 33 条短于 1.5 秒，但没有对应的全量身份真值；爽世目标仍未修正，增加 ACCEPT 并没有解决这个业务问题。v20 外层隔离检查的退出码为 1，原因是无关视频被外部修改，报告没有把它归因于本次任务。

gap 改动有 894 个测试通过，旧参数回放结果无差异；501ms 改动有 311 个测试通过。900ms 立希样本在初始 Canvas 中从 NO_VOICE／null 变为 ACCEPT／立希，但最终输出尚未验证。参数调整减少了部分硬分类，阈值治理和阶段归因的成本仍然存在，只是尚未量化。

B12 另记录了取消 gap 门槛后的冻结输入回放：ACCEPT 和实际预填均从 127 增至 248，各新增 121 条。没有调用生成式模型，不能据此认定最终人物都正确。这与 v19 门槛从 118 增至 155 属于不同对照，不能合并成累计收益。

<a id="devlog-history-10"></a>

## 2026-10-21：OCR 注入的字幕收益与时间定位误差

### 1. 问题与现状

只依赖视觉理解会遗漏画面中的中文字幕。OCR 能提供文字证据，但模型如果把文字与错误帧时间关联，会让字幕文本正确、引用时间错误；OCR 观察区间也不是对白真实时长。

### 2. 方案候选

将旧时间数组提示改为每张图内联时间戳，并把 OCR 输出提供给 Understanding。保留独立 OCR 可增加字幕证据，但新增一条模型链路和证据合并职责。让模型返回 image ID、由宿主绑定时间属于后续候选，本报告没有实施，不能作为既成收益。

### 3. 方案验证

smoke 在三个 60 秒 chunk 使用相同 96 张 JPEG（每 chunk 32 张、最长边 720），不创建数据库任务。目标字幕成功提取，但 seq13 两行被分配到下一张空白帧。另一个全流程批次只确认 EP01 COMPLETE；EP02 INDEXING_FAILED，其余未提交。

证据：[OCR smoke](../../outputs/verification/mygo-luna6-ocr-20261021/smoke/summary.md)、[批次状态](../../outputs/verification/mygo-luna6-ocr-20261021/summary.md)。

### 4. 指标对比

改写后的三个 Chunk 分别输出 29／35／39 行 OCR，其中中文为 13／17／15 行，耗时分别为 17.370／14.413／19.456 秒。seq13 Understanding 首轮耗时 55.435 秒，得到 15 条对白、9 条中文；次轮耗时 71.446 秒，得到 19 条对白、15 条中文。目标双语内容进入了结果，但单次结果不能保证质量或性能。EP01 的 24/24 OCR 输出均非空，共 803 行，其中中文 354 行；最终得到 395 个 events、345 条 dialogues、78 个 null speaker。

OCR 的 1ms 观察区间不能当作发言时长，时间错位约一个采样间隔的风险仍然存在。字幕覆盖局部改善的同时，也增加了调用和时序校验成本；整库准确率、净 token 和费用尚未验证。

<a id="devlog-history-11"></a>

## 2026-10-21：Event 多向量索引完成度与正文翻译覆盖

### 1. 问题与现状

Event 检索从大 chunk 改为细粒度事件，需要同时检查向量写入与解析正文。每个 Event 的 description、不同语言 text 分别编码，可以避免多个语义共用一个向量，但索引完整不代表原始字幕已被识别或翻译完整。

### 2. 方案候选

本轮结合 Luna6 解析、B0 预填与 Event 多向量写入；description 和各 text variant 分别生成 1,024 维向量，通过输入 hash 复用缓存。代价是每个事件有更多向量与版本匹配状态；description 如果混入声纹分数或判断理由，仍会污染语义，不能靠存储多向量自行修复。

### 3. 方案验证

报告快照仅 EP01、EP02 COMPLETE，EP03 PARSING，其余尚未提交；不是 13 集全量验收。ES 与期望 Event、向量缓存输入核验通过，同时抽查可见中文字幕缺失。模型、预填和多向量同时改变，不能把正文变化归因于单项索引设计。

证据：[索引汇总](../../outputs/verification/mygo-luna6-multivector-20261021/summary.md)、[质量问题](../../outputs/verification/mygo-luna6-multivector-20261021/quality-findings.md)。

### 4. 指标对比

EP01/EP02 分别 425/372 events，共 797/797 期望事件匹配，缺失为 0。EP01 旧版 566 events、393 dialogues、261 条中文（66.41%）；新版 425 events、368 dialogues、83 条中文（22.55%），3 个可见中文字幕样本没有最终译文，尚不能区分采帧遗漏与模型遗漏。B0 准备 36.81 秒，368 行中 358 可编码、105 ACCEPT、104 保留 top1，仍非身份准确率。多向量解决写入与表示能力，未解决翻译覆盖；其索引体积、查询费用和人工维护成本没有在本轮量化。

<a id="devlog-history-12"></a>

## 2026-10-20—10-21：Chat 意图路由、改写实验与前置 hook 接入

### 1. 问题与现状

同一上下文里“找台词”和“评价助手回答”容易被误判，需要三分类 respond／retrieve／mixed；分类器与 query rewrite 又是不同任务。Jev 只输出类别与分数，不能替代改写器。10/20 的早期离线路由/改写候选实验独立运行，当时未接入 Chat Supervisor，也没有执行 state 内的业务工具。[完整实验与脚本入口](../../evals/benchmark/intent_routing/README.md)

**同主题的接入验证：**

把路由判断、自然回复和检索改写都交给同一个小模型，容易遗漏人物、截短台词或错误决定是否检索。前置 hook 也会增加串行延迟；只有在省下后续无效检索或改善结果时才可能有业务收益。

**原问题 C19 的真实触发与历史限制：**

原编号 **C19**，只存在于当前 problems，不在 backup。用户在台词检索后说“那又咋了，你说话怎么这么无趣啊”，被继续解释成剧情检索。最新记录是 10 月 21 日 `query_hook` 已接入；10 月 20 日的 `respond/retrieve/clarify + current_task` 是旧提案，不能和现接口并列称为已实现。

来源：[问题原文 C19](problems.md)。历史实验与输入留档继续引用原条，不重新发模型请求。

### 2. 方案候选

先测 OpenRouter Jev，再比较本地 Qwen3-4B 两版 prompt、Qwen3-VL-8B、Qwen3-8B Q4／BF16 和少量 gpt-5.6-sol。最后按职责收敛：Jev 输出 action，代码选择固定模板；respond 仅跳过重写模型，重写模型只填 retrieval slot，mixed 的回应任务和顺序保留给 Supervisor。这样减少“改写用户到底要做什么”的自由度，但仍需检验台词完整保留。

成本包括额外分类网络请求、GGUF 权重（4B Q4 约 2.497 GB，最终纯文本 8B Q4 约 5.028 GB；8B 转换曾产生 16.39 GB BF16 中间文件，实验后已清理）、llama.cpp server／量化／上下文配置、schema constrained decoding、跨回合上下文和语义评审。格式合法率不能替代语义正确率；同一 13 条反复调试也不是 held-out 泛化结果。

**同主题的接入验证：**

比较 Qwen3-4B、VL-8B、text-8B 的改写，再拆成 Jev 路由：respond 跳过改写，retrieve/mixed 才调用 text-8B。原始用户文本仍保留，避免改写截短成为唯一信息源。代价是增加本地模型服务、路由模板、超时与取消语义；不能只比较不同职责下的通过率就宣布模型改善。

**原问题 C19 的真实触发与历史限制：**

现方案在 Supervisor 前先做 `respond/retrieve/mixed` 路由，retrieve/mixed 再调用 Qwen3-8B 生成 retrieval_query，respond 不走重写；固定模板追加信息并保留原用户文本。历史显式补充“我不需要检索视频”只作为人工对照，不应成为永久禁检规则；第一人称、口语或反馈语气也不能机械决定路由。

当前服务只给最近 6 条消息、最多 2000 字符，按消息而不是 6 轮；尾部截断与 harness compaction 是不同机制。纯离线例子“这不是动画中的角色台词。”被截成“动画中的角色台词。”说明可能改变否定含义，实际误路由率未知。额外串行 router/rewriter 带来延迟、调用和上下文投影维护成本，长对话治理未一并完成。

### 3. 方案验证

Jev 固定 13 条中文样本参考标签不发给模型；本地改写复用它的历史 decision，未重复云分类。Qwen 本地使用非思考、temperature=0、JSON schema 约束。模板方案对 4 条 respond 跳过，只测其余 9 条；新评分只检查目标、原话和指代，与此前两字段任务不是同一准确率口径。“真是高高在上呢”仍有截断，不能报告无损成功。Codex 对照只完成 2 条，另有 usage 持久化故障，不能外推全部 13 条。

**同主题的接入验证：**

早期 13 例为已使用的合成测试，不是 holdout；Sol 因 429 仅有 2 个可用样本，无法完整比较。职责拆分复用已保存的 Jev 动作，新增本地调用 35 次、没有新增云端调用。接入测试另真实调用 Jev 4 次、rewriter 2 次、Supervisor 1 次；唯一完整 live Chat 为 respond 路径，不能证明检索路径整体效果。附件、播放上下文和过长文本跳过 hook；同步 HTTP 无法即时取消，只丢弃晚到结果，报告未部署 OS 自启动。

证据：[模型对照](../../outputs/verification/rewriter-comparison-20261020.json)、[text-8B 与职责拆分](../../outputs/verification/rewriter-text8b-report-20261020.json)、[hook 集成](../../outputs/verification/query-hook-integration-report.json)。

**原问题 C19 的真实触发与历史限制：**

最初问题样本 33.729 秒、2 次搜索、1 次 Canvas。控制相同前一轮的 fork 中，原话 147.943 秒、6 次搜索、8 次 Canvas、1 次 delegate、1 次 submit；人工补充无需检索后 10.629 秒、0 工具，但答案仍误解为剧情回应。更明确 task 的两次追加为 3.282/3.393 秒，均 429，不能作为质量成功。用户后续“效果还挺好”没有可匹配的 run ID 和统计，不能替代路由准确率评测。

### 4. 指标对比

| 条件 | 实测语义／结构 | 延迟中位 |
|---|---|---:|
| Jev 路由 | 13/13，respond 4、retrieve 5、mixed 4 | 529.79 ms（512.39–1709.06） |
| Qwen3-4B 第一版 | 字段通过 10/13 | 993.46 ms |
| Qwen3-4B 第二版 | 字段 13/13；语义 6 pass／5 partial／2 wrong | 876.79 ms |
| Qwen3-VL-8B Q4 | 10 pass／3 partial／0 wrong | 1.936 秒 |
| Qwen3-8B Q4 | 5 pass／7 partial／1 wrong | 1.866 秒 |
| Qwen3-8B BF16 | 6 pass／7 partial／0 wrong | 3.676 秒 |
| gpt-5.6-sol | 只完成 2 条且通过；全套未完成 | 两条 9.234／6.031 秒 |
| 固定模板＋纯文本 Qwen3-8B 填 slot | 9/9 schema；8 pass／1 partial／0 wrong；4 respond 跳过 | 1.151 秒（0.924–1.426），共 164 输出 tokens |

Jev 完整运行 14 次（含 noul）的报告费用为 $0.000382410；连同先前的 smoke 共 15 次，费用为 $0.000398538。noul=0.07 只是冒烟测试结果，不是实际的工具授权策略。历史 Jev＋slot 的中位耗时相加约为 1.734 秒，respond 约为 0.535 秒，都是跨运行估算，**不是接入 Chat 后的端到端时延**。本地模型没有配置价格，不能记为免费。`evals/speaker` 的参考一致性／算法比较和 `evals/latency/chat_latency.py` 是可复用 harness，只有脚本不算新增实测；Chat latency harness 会发起真实模型请求并创建 conversation，本次归档没有执行。

**同主题的接入验证：**

- 集成涉及 9 个文件、+889/-1 行。真实 respond Chat 已 COMPLETED，Jev 使用 684 token、Supervisor 使用 29,960 token、rewriter 为 0。没有旧／新自然检索的完整对照，无法量化净节省。
- 147、219+1 skip、最终 88 等测试批次存在重叠，不累加；更广的检查有 165 项通过、9 个已知基线失败。职责拆分减少了单个模型需要理解的任务，但也增加了服务和模板的维护工作；部署稳定性、GPU 成本和检索业务收益仍未验证。

**原问题 C19 的真实触发与历史限制：**

现有证据表明，显式意图能改变工具轨迹，但“少调用工具”本身不能证明理解正确。自动 hook 的受控前后准确率、混合意图保留率、额外 token／延迟、缓存收益，以及长历史被截断的发生情况都没有记录；不能把人工补充样本的约 137 秒差额归因于已实现的自动 router。

上文所说“自动 hook 受控前后结果未记录”，特指完整自然 Chat 的因果对照。13 条离线样本和一条 respond 接入已经测试，不能与这项缺口混淆。两份实验资料中的 13 例和 9 例来自同一批数据，不重复算作新实验。

<a id="devlog-history-13"></a>

## 2026-10-19：声纹决策门禁、纠错反馈和供应商失败

### 1. 问题与现状

Refine 需要为指定对白完成声纹审查，但旧流程可能在缺少必要决策时结束，或者在模型结束后才发现不满足条件。反复启动外层模型会放大耗时；同时供应商余额、容量和限流失败会使算法根本没有被执行，不能混作身份方法失败。

### 2. 方案候选

先尝试强制审查 gate、严格 LOO 与 lead 阈值调整，再加入同一次 Agent 会话内的 stop_feedback，让模型针对缺失或不一致决策继续修正。候选收益是复用当前 Canvas 和上下文；代价是会话继续运行、跨 provider 的反馈接入以及 deadline/预算的协调。保留终止和 deadline，不能把反馈改成无限重试。

### 3. 方案验证

两窗口 replay 曾完成 9/9 必需决策、0 audit violations，但已知身份仍只有 1/2；另一 tail replay 两窗口均 invalid_model_response，不能把中间草稿算成答案。v13 的 24 个 ASR 请求因 AccountOverdue 失败，v14 为模型容量不足；v15 只完成 3 个 Refine 窗口即因决策不一致而失败；v16 初次运行 23/24 Understanding，Refine 未执行，不能用于证明调低阈值有效。后续诊断只能增加今后的详细错误留证，不能从缺失的历史工具参数中补造归因。

反馈接入的代码报告新增测试通过但当时没有真实模型效果；之后 v17 才实际运行，最终仍 PARSING_FAILED。证据：[成功 gate replay](../../outputs/verification/speaker-voice-replay-20261019/replay-report.md)、[失败 tail replay](../../outputs/verification/speaker-label-tail-replay-20261019/replay-report.md)、[v13](../../outputs/verification/speaker-voice-decisions-20261019-v13/run-failure-report.md)、[v14](../../outputs/verification/speaker-voice-loo-luna-20261019-v14/terminal-voice-report.md)、[v15](../../outputs/verification/speaker-voice-ranking-retry-20261019-v15/ranking-voice-report.md)、[诊断留证](../../outputs/verification/speaker-voice-review-diagnostics-20261019/report.md)、[v16](../../outputs/verification/speaker-voice-lead005-20261019-v16/README.md)、[反馈实现记录](../../outputs/verification/speaker-voice-review-feedback-20261019/report.md)、[v17 终态](../../outputs/verification/speaker-voice-feedback-20261019-v17/README.md)。

### 4. 指标对比

- 成功 replay 两窗口耗时 73.188 / 120.634 秒，0 次数据库提交；失败 replay 共 4 attempts、约 357.207 秒，没有可接受终稿。
- 反馈代码验证为新增 36 个测试通过；全套 1,202 通过、9 失败、2 跳过，基线同样 9 失败，不能写“全绿”。
- v17：Refine 16/22 完成、3 失败、3 等待；288 次 gate 检查中 198 拒绝、90 接受，38 次完成反馈涉及 8 个窗口，其中 6 个最终提交。仍有 429 和 max model calls 失败，目标短句混段问题未解决。
- 门禁正确执行只证明流程约束，不能证明声音身份正确。反馈减少另起会话的需求属于架构作用，真实节省量未做同条件 A/B；Claude 与持久会话后端的反馈方式不同，维护复杂度有所增加且未量化。v18 只有保存的 ASR 对照被本次检查，未据此推断整轮成功。

<a id="devlog-history-14"></a>

## 2026-10-19：Shot tags 通过一致性门槛，但人工相关性评估仍未完成

### 1. 问题与现状

需要知道 camera、composition、subjects、frame、content 五组结构化标签是否稳定，以及能否帮助“类似构图”检索。方案明确把 PCP 与 GroundingDINO 独立保留，content 只用于排除，不把内容重合偷偷当构图加分。[实验 brief](../design/02-agent-harness/shot-tagging-experiment-brief.md)、[字段 schema](../design/02-agent-harness/shot-composition-schema.md)、[Shot-tags 归档摘要](design-experiment-cleanup.md#shot-tags-标注与排序)

### 2. 方案候选

比较 gpt-5.6-sol 两次独立标注与 doubao-seed-2-0-lite-260428；选定可复用 primary_a cache。选择依据是结构合法率与 shot size／vertical angle 的一致性门槛，而不是尚未测出的检索准确率。后续排序 M0 image-only、M1 加同源时间排除、M2 加 tags、M3 加 PCP、M4 加 boxes、M5 tags＋PCP＋boxes，RRF k=60。

成本包括冻结五组 schema／prompt、strict validation 与明确 correction retry、图片 hash 去重、三路人工对照页面、模型与价格快照、融合通道及盲评池。M5 的复用排重仍用 image 信息，不能简单叫“完全无图像”。

### 3. 方案验证

200 unique shot/hash pilot 覆盖 104 个 episode×duration×motion strata，保留 4 个指定 anchors；“motion”来自像素变化，不独立证明运镜。主模型 A/B 首次 200/200 合法，cheap 首次 198/200、修正后 200/200。pilot gate 通过后开全量，后被用户明确停止，只交付完成子集，明显偏前几集。HTML 有图、框和三个模型字段，浏览器因本地文件 policy 未完成目视验收，不能省略此限制。[Shot-tags 归档摘要](design-experiment-cleanup.md#shot-tags-标注与排序)

25 queries×6 methods 共 150 排序；735 query-shot pairs collapse 为 718 blind candidates（每 query 19–37），但用户相关性判断未完成、score.py 未执行。某 anchor 从 M0 rank 22 到 M4 rank 2 是排序变化，不是人工已确认收益。

### 4. 指标对比

| 字段 | 主模型自一致率／κ | 主模型 vs cheap κ |
|---|---|---:|
| Shot size | 81.5%／0.784 | 0.497 |
| Vertical angle | 95.5%／0.888 | 0.673 |
| Primary composition | 81.0%／0.770 | 0.394 |
| Main-subject cell | 88.5%／0.747 | 0.573 |
| Main-subject scale | 80.5%／0.682 | 0.522 |
| Person-count bucket | 93.0%／0.898 | 0.891 |

| 成本／覆盖 | 实测 |
|---|---|
| primary A／B pilot wall | 457.008 秒／6 workers；654.544 秒／4 workers，不是等并发速度 AB |
| 全量原目标／完成交付 | 8,147 帧；交付 4,015 帧、2,889 shots、3,964 unique hashes |
| 全量已完成有效调用／加 pilot cache 后 hashes | 3,765／3,965；5 行因代表帧未完排除，交付子集为 3,964 hashes |
| 未完成请求目标 | 4,132 帧、3,009 shots；不能推断全集质量 |
| Offline features | 8,147 帧／8,092 hashes，4,845.34 秒；PCP 中位 5.68 ms、DINO 544.63 ms |
| 全量最后 wall 快照 | 4,963.906 秒（不是精确停止时刻） |
| pilot＋smoke＋full 已完成 usage | input 61,491,905；output 1,577,749；total 63,069,654 tokens；10 个中断请求 usage 不明 |
| 可计价 cheap 小计 | CNY 0.606627；Codex 无配置单价，总金额 unavailable |

743 个 shots 出现标签差异，占 25.72%；另有 2,140 个 shots 少于两帧，37 个变化检查不完整，未检查的部分不能视为稳定。按 pilot 外推，处理 8,147 帧在 6 个 workers 下约需 5.17 小时，在理想的 10 个 workers 下约需 2.89 小时；这不是实际跑完的耗时。nDCG、P@5 和 pooled recall 均未验证，实验也没有修改生产 DB、索引或代码。

<a id="devlog-history-15"></a>

## 2026-10-19：B0 声纹基线、聚类和参考标签污染

### 1. 问题与现状

以已有解析人物名构建声纹参考池时，参考标签本身可能错误；用这些标签评价算法会得到“同源标签一致率”，不能等同真实说话人准确率。若直接把高分当真实身份，错误标签会传播到后续对白。

### 2. 方案候选

候选包括 B0 最近参考、聚类后的 C1/C2、以及 doubtful/tail/严格 leave-one-out 参考诊断。聚类可能压制少样本人物；严格排除同 cue、重叠音频及同 PCM 可减少自匹配污染。tail/LOO 只标记可疑参考，不自动改名；这增加了参考池来源和排除规则的维护成本，但避免把相似分数包装成概率。

### 3. 方案验证

10/18 使用冻结的 192 维 CAM++ 向量比较；10/19 v12 才进入真实解析。随后 doubtful、tail、LOO 都在同一批既有向量上回放，不是新人工标注集。阈值为实验设定，不能声称经过校准。证据：[算法对照](../../outputs/verification/speaker-algo-20261018/report.md)、[B0 集成实测](../../outputs/verification/speaker-b0-integration-20261019/actual-test-summary.md)、[doubtful](../../outputs/verification/speaker-label-doubtful-20261019/report.md)、[tail](../../outputs/verification/speaker-label-tail-20261019/report.md)、[严格 LOO](../../outputs/verification/speaker-label-loo-20261019/report.md)。

### 4. 指标对比

- 冻结集：339 行对白、335 行可编码；B0 标签一致率 80.87%，C1 约 77.85–78.52%，C2 约 76.85–77.18%。B0 候选 auto-accept 102/339，尚不能称身份准确率 80.87%。
- v12：工程校验 36/36、任务 COMPLETE，但两个已知身份目标仅 1/2 正确；317 行、315 向量，标签一致 208/277（75.09%），ACCEPT 子集 89/97（91.75%），仍是代理指标。
- doubtful 两遍标记 13→11；tail 为 19→19；严格 LOO 为 17→17。它们衡量参考筛选行为，不代表改正了相应数量的身份。
- 维护上增加了参考池排除、版本和诊断字段；人工标签成本、最终误认率与业务费用没有测量。不能凭局部标签一致率决定上线自动改名。

<a id="devlog-history-16"></a>

## 2026-10-18：解析负载下的 MCP 启动放大与任务列表大字段读取

### 1. 问题与现状

原编号 **B13**。列表曾耗时 9.1–13.97 秒、Series 详情 24.315 秒，但随后列表降到 377.5/474.4ms，health 16ms、单详情 60.2ms；不是所有请求永久堵塞。两个已确认放大点是每次 Codex 会话启动继承全局 MCP，以及只为统计任务进度却加载完整成果 JSON。MCP 实例开关已实现并做真实无推理验证；任务列表轻量投影和真实服务负载收益在此历史记录仍待处理。

来源：[B13](problems.md)、[Codex client](../../gateway/codex/client.py)、[任务统计](../../server/repository/job.py)、[TasksPage](../../web/src/features/tasks/TasksPage.tsx)。

### 2. 方案候选

实例 `mcp=False` 读取有效服务器集合并逐项禁用；True 保留配置。V2 解析和内层角色关闭，Codex Supervisor 开启，角色策略放装配层而非 Gateway。任务列表先改为存在性、版本和必要 JSON 叶子的窄投影，再评估索引或统计冗余；普通覆盖索引不会自动解决大 JSON 解码。共享 app-server、前端请求截止时间是独立候选，尚未一起实施。

实例参数增加 start/resume/rollback 一致性责任，但无需共享进程的新隔离框架。共享进程还需证明工具回调、取消、历史和用量不会串线。列表轻投影维护少量字段契约，代价小于新增统计表，但须保留版本、耗时完整性及旧成果兼容。

### 3. 方案验证

bundled SDK 0.156.1 的独立无推理 thread 核对有效 MCP 全部 disabled、工具数 0、无对应进程，宿主动态工具可用；受控配置覆盖 start/resume/rollback 和原本 disabled 的服务器，0 推理 turn。回归 536 passed。现有 API 未重启、未重跑解析；一次 open 约 1.32 秒不能算前后性能对照。只读 EXPLAIN 的 Chunk 成果关联为 eq_ref，没有缺关联索引的证据。

### 4. 指标对比

当次列表覆盖 23 个任务、501 份成果，content 为 4,697,554 bytes，detail 为 16,484,904 bytes。每次数据库读取约 20.2 MiB，尚未计入父任务和 Interval；这不是浏览器响应的大小。长度聚合 SQL 约耗时 51.8ms，传输、JSON 和 ORM 没有分开计时，不能把全部 13 秒都归因于数据库。

进程样本包含 101 个进程，其中有 10 个 Codex 和 10 组 MCP。RSS 合计约 11.4 GiB，包含共享页；高负载、压缩内存和随后 CPU 空闲都不能直接证明发生了 OOM。修复后的任务列表表现和整体资源变化仍未知。

<a id="devlog-history-17"></a>

## 2026-10-18：更换 speaker encoder 能改善个别样例，但不能解决参考库身份问题

### 1. 问题与现状

CAM++ 在困难爽世样例上有错排，需要区分 encoder 能力、参考质量、adapter 与聚合方式。比较使用完全相同 PCM，固定 47 条音频（v11 参考 31＋平衡参考 15＋target）。真正有外部确认的目标句只有两条，不是大规模准确率测试。[声纹模型实验退役摘要](design-experiment-cleanup.md#声纹模型与适配器)

### 2. 方案候选

候选为 CAM++、ERes2NetV2、ReDimNet-B6 Vox／mixed、WavLM，以及 WavLM 官方旧环境复测。保留 pair mean 与 centroid 为不同指标；不因某个目标用 centroid 更好就事后切换胜负口径。192／256 维区别也不是精度因果证据。

成本包括模型权重和来源核验、多环境 adapter、旧依赖 pin、固定音频 hash 及聚合协议。WavLM 缓存约 2.570 GB，需同时处理 SV 权重与基础配置；官方旧环境使用 Python 3.9、Torch 1.9、NumPy 1.20 和固定 s3prl commit，并在本机经 Rosetta x86 运行。[声纹模型实验退役摘要](design-experiment-cleanup.md#声纹模型与适配器)

### 3. 方案验证

CPU 4 threads、FP32、batch 1 比较新编码器；CAM++ 使用既有缓存，没有加入同轮速度排名。WavLM 与固定官方实现重复同 47 PCM，验证 710 项相关权重严格匹配（分类投影例外）；微小数值差没有改变目标排名，因而 adapter 数值误差不能解释困难例失败。[声纹模型实验退役摘要](design-experiment-cleanup.md#声纹模型与适配器)

### 4. 指标对比

| 模型 | 困难爽世 v11，pair-mean 排名 | CPU 单次中位 | 47 条累计 |
|---|---:|---:|---:|
| CAM++ | 4 | 本轮未重测 | 本轮未重测 |
| ERes2NetV2 | 4 | 34.032 ms | 1.970 秒 |
| ReDimNet-B6 Vox | 1（margin 0.026857） | 144.948 ms | 7.830 秒 |
| ReDimNet-B6 mixed | 1（margin 0.007730） | 138.164 ms | 7.528 秒 |
| WavLM | 5 | 124.285 ms | 7.240 秒 |

平衡参考条件下各模型均把爽世排第一，爱音目标也均第一，说明参考条件影响显著。WavLM 官方复测 vector 最大差 3.304304e-6、最小 cosine 0.99999999988，585 pair 最大差 4.592118e-6；困难目标仍第 5。WavLM load 4.583 秒、warmup 2.007 秒、RSS 2.843 GB。实验代码 6 个脚本共 1,091 行，87 个文件；没有生产模型切换，也没有全体角色准确率或 DER 结论。

<a id="devlog-history-18"></a>

## 2026-10-18：整集聚类能整理声音候选，不能直接把稳定簇当角色

### 1. 问题与现状

固定参考容易误标和采样集中，候选方向是先按声学信号聚类，再由 Agent 根据画面和上下文归名。研究中的 AHC／spectral 候选只是调研，实际验证采用 WavLM＋普通欧氏 KMeans。[声纹基础实验退役摘要](design-experiment-cleanup.md#声纹基础实验)、[聚类与选源退役摘要](design-experiment-cleanup.md#聚类与选源)

### 2. 方案候选

比较不同 K 的稳定性／silhouette，随后固定 K=8 做探索参考替换与 Agent 辅助归名。聚类标签可用于挑候选，不应作为角色真值；未知角色与待复核状态需要保留。生产向量维度为 192，实验 WavLM 256 维只在本地 schema 适配，未发布到生产。

具体成本为音频窗口 eligibility、短段／歌曲／overlap 排除规则、cluster 到 source hash 的映射、代表样本选择、可见人物与真实发声的区分、参考完整性发布门槛。只有稳定度没有身份 ground truth，会使错误簇更“稳定”。

### 3. 方案验证

24 chunks 的 378 ASR cues 切为 436 个不重叠且不超过 3 秒窗口，加 3 holdout，共 439 embeddings；226 fit，181 个短于 1.5 秒窗口不参与 fit。归一化输入，但非 spherical KMeans、无 PCA／whitening。K=2..12、5 组 seeds、每组 10 starts，按 median silhouette 选 K；最优 K=2 把两个已知角色都放同一簇。

K=8 参考替换只换 4 组并保留 6 人，随后 18 个代表候选交给 Voiceprint Agent；75 个 uncertain 没有送入。该 Agent 实际看每候选 3 帧，不能直接听音频。最终 15 refs／5 人未达严格 6/11 角色覆盖，ready=false、未发布。[聚类与选源退役摘要](design-experiment-cleanup.md#聚类与选源)

### 4. 指标对比

| 项目 | 实测与含义 |
|---|---|
| 最佳 K=2 | silhouette 0.237962，最小 seed ARI 0.981924；稳定但未分开已知角色 |
| 439 次 WavLM | 累计 52.290 秒，单次中位 120.316 ms；load 4.793 秒、warmup 0.804 秒、RSS 2.844 GB |
| clustering | 6.394 秒 |
| K=8 参考替换困难爽世 | pair mean 排名 5→2；centroid 4→1；不同统计不可混用 |
| 最终 Agent | 149.47 秒，input 1,315,582／cached 1,174,272／output 4,795 tokens；15 refs、5 人，未 ready |
| superseded 1／2 | 78.34／54.66 秒；前者把弱标签重复成员当独立支持，后者缺角色且未登记 |

最终 Agent-only 爽世 mean 第一，补回缺失竞争角色后变第二；不能通过删掉竞争者制造提升。没有完整 diarization ground truth／DER，没有上线收益或可用总金额。

<a id="devlog-history-19"></a>

## 2026-10-18：Shot gallery 建立了可复现的画面候选单位，尚未证明检索质量

### 1. 问题与现状

原问题编号为 **C16**。早期记录只有 17 张选图和 13 张带共同人物框的候选图，无法区分是候选本身缺失，还是排序没有排好。“共同图库待建”也只是当时的状态。10/18 的下述 gallery 已补齐数据组织，但人工相关性验收仍未完成。

一个 Event 不一定只对应一个镜头。做构图检索和相似画面去重，需要以 shot、keyframe 和复用组为单位。10/18 建立的是独立的离线 gallery，不改变 Event index 中的权威内容。[构图研究归档摘要](design-experiment-cleanup.md#构图模型与图库)

### 2. 方案候选

可以继续以 Event 为候选，也可以保留 Event 的语义，改用 shot／keyframe 表示画面，再通过 overlap 建立映射。后续 shot-tags 实验选择后者。这里只调整实验数据的组织方式，尚未验证它能为生产索引带来收益。

维护成本包括镜头切分规则、代表帧与额外帧、原图 hash、OP／ED 和低信息标志、同镜头／跨集复用关系及 source revision。一个复用组不等于一个独立身份，同一镜头的多帧也不能算作多个独立的正确候选。

原问题要求在同一帧库中比较 image embedding、PCP 和人物框，不能用 Event 最多 3 帧的聚合向量冒充逐帧特征库。Event 回填 7,103 条的验证归入 Event 条目，不重复算作图库的排序收益。来源：[C16](problems.md)。

### 3. 方案验证

13 集生成 gallery，所有 7,103 Events 都有 overlap shots；对 unique JPEG 做 1024 维 doubao embedding，并记录复用组。后续 shot-tags 用该 v1 作为冻结来源，因为当时没有可验证 v1.1。没有在本轮重新切镜、抽帧或计算向量。

### 4. 指标对比

| 产物 | 数量 |
|---|---:|
| Shots | 5,898 |
| Keyframes | 12,447 |
| Unique JPEG hashes／已完成 embedding | 12,389 |
| 复用组 | 5,585 |
| 多 shot 复用组／跨集组 | 169／58 |
| 最大复用组 | 12 shots |
| 已映射 Events | 7,103／7,103 |

这些是数据完整性和规模指标，不是 retrieval precision／recall；全量耗时、货币成本和质量基准尚未给出可比实测。

<a id="devlog-history-20"></a>

## 2026-10-18：Query-only 收敛与真实回答质量边界

### 1. 问题与现状

原 Query→Evaluator→ChatResult 链路包含多层协调与判断，维护和执行路径较长。本轮希望以 Supervisor 直接使用原子工具、必要时调用 Query LangGraph 替代；真正验收是用户拿到正确对白、人物和时间范围，而不是删除了多少模块。

### 2. 方案候选

选择收敛 Query/Evaluator/ChatResult 层，把检索工作交给直接工具或 Query 子 Agent。减少中间对象和协议有利于维护，但 Supervisor 需要承担更清晰的任务分派与引用责任；并行子 Query 可以重叠执行，不能将子调用时间简单相加视为总耗时。工程收敛不自动消除翻译错误。

### 3. 方案验证

报告包含自然问题、组合问题与多次修订；计时从 runtime kickoff 开始，排除 HTTP 排队和 SQL，所以不能与 HTTP 完整响应直接比较。没有同输入旧架构控制组，也未在该报告中重启 API。局部测试与真实调用通过情况分别记录，不以测试数替代回答质量。

证据：[验证总表](../../outputs/verification/chat-query-only-20261018/verification-summary.json)、[组合任务复核](../../outputs/verification/chat-query-only-20261018/combined/review-summary.json)、[最后一轮复核](../../outputs/verification/chat-query-only-20261018/r4/review-summary.json)。

### 4. 指标对比

生产变更 24 文件、+702/-2,255 行；这是结构减少量，不是产品性能指标。一次 C 问题 44.87 秒，台词、人物和区间通过；B 第二轮 101.68 秒因语义翻译失败，最后 B 100.40 秒主要结论正确但替代译文仍错。组合任务 127.36 秒，两个 Query 有约 46.59 秒重叠，引用片段有依据；整体 quality_acceptance 为 false。Chat 测试 351 通过；server 2,352 通过、107 跳过、11 排除，并复现了 11 项基线失败，不应描述成所有测试全绿。层数和维护面缩小，但没有测量净时延改善、认知成本或泛化正确率。

<a id="devlog-history-21"></a>

## 2026-10-18：Event-first 检索与 HTTP 部署验证

### 1. 问题与现状

精确对白问题如果先找 chunk，再额外读取长证据，可能增加工具轮数与参数错误。目标是把可定位的 Event 优先交给 Agent，同时确认运行时答案、SSE 和数据库持久化一致，而不是只验证检索函数。

### 2. 方案候选

在 prompt 中优先使用 Event 检索，只有需要上下文时再读完整 transcript；Supervisor 可直接完成，不强制经过 Query。代价是必须正确解释事件与完整语境的关系，避免只看短句就误判人物。部署后用真实 HTTP 请求验证；该历史版本还注册了 Canvas，不能据此描述当前 Chat 的工具清单。

### 3. 方案验证

同一原始问题、13 集/312 chunks/7,103 events 范围，各有一轮前后运行；没有强制工具、没有 holdout，属于实例对照。目标两边均 top1，改善主要来自路径减少。重启后另发真实 HTTP/SSE 请求，核对 content/renderBlocks 持久化。

证据：[Chunk-first](../../outputs/verification/chat-total-series-quote-20261018/review-summary.json)、[Event-first](../../outputs/verification/chat-event-first-prompt-20261018/review-summary.json)、[HTTP 重启后验证](../../outputs/verification/chat-http-after-restart-20261018/summary.json)。

### 4. 指标对比

| 指标 | Chunk-first | Event-first |
| --- | ---: | ---: |
| runtime 耗时 | 48.451 秒 | 29.340 秒 |
| 工具调用 / 错误 | 7 / 1 | 3 / 0 |
| Event 检索本身 | 5.356 秒 | 5.618 秒 |

Event-first 读取完整 902 字 transcript，给出覆盖 54.6–56 秒目标的 46.4–60 秒卡片；没有证明底层检索更快。重启后的 HTTP 总耗时 28.695 秒，首 SSE 0.062 秒、首进度文本 6.847 秒、首实质文本 22.990 秒、卡片 24.669 秒，3 工具、0 错误。content/renderBlocks 一致；六项融合分数有末位浮点差，不能声称整个对象逐字节相同。少调用显示该案例调度收益，但没有稳定时延、费用或多问题质量数据；prompt 规则较轻，维护成本主要是事件证据契约与回归案例。

<a id="devlog-history-22"></a>

## 2026-10-18：Event 细粒度检索改善证据定位，但 readiness、候选曝光和模型回合仍影响全程

### 1. 问题与现状

原正式 13 集 scope 有 312 chunks，却没有 Event published receipts；另一个 EP04 实验任务的 430 Events 不能代替该 scope 的索引。自然台词 query 先报 Event not ready，再回退 chunk；因此先判断实际数据范围和 readiness，不能把尚无索引当成检索模型失败。[原 scope 实验](../../evals/benchmark/query_capabilities/README.md#历史结论event)

### 2. 方案候选

保留 chunk 基线、增加 Event 召回与父 chunk 播放、对已有 canonical 内容执行 INDEX-only 回填；文字精确句、翻译扩展、自然中文与图片 query 分开比较。Event 是从 canonical SQL 派生的索引，不另设 Event SQL 权威表。图片直接同源和构图描述搜索也是不同任务。

维护成本包括 receipt／content version 一致性、canonical 内容不变的证明、逐事件／逐帧 embedding 与 ffmpeg、coverage 查询、Event 候选到 chunk 的映射。更细粒度不等于全程更快。

### 3. 方案验证

独立 EP04 v11 有 24 chunks／430 Events，日语「部外者は黙ってて。」Event 首位为立希 548–549 秒、播放 540–553 秒。两条自然中文 Chat 均无需 chunk fallback；其中目标 Event 初次 rank 22 不在首屏，改 query 后 rank 11 才曝光。完整召回集合不等于模型实际已读集合。[EP04 日语](../../evals/benchmark/query_capabilities/README.md#历史结论event)、[EP04 中文](../../evals/benchmark/query_capabilities/README.md#历史结论event)

随后正式 13 集回填 312/312 chunks、7,103/7,103 Events；验证 content id／version／SHA 未变，16:17 完成、16:19 核验，INDEX retry errors=0。图像 query 的原图同源首位 EP01 9:02.3–9:04.3、cos 0.9294221；只写构图则可能命中 EP13 类似大／小主体，宽泛描述还可命中 ED。文字候选池 20 与图片 40 不同，top_k 又是父 chunk 数，不能直接做公平模态优劣比较。[构图研究归档摘要](design-experiment-cleanup.md#构图模型与图库)

### 4. 指标对比

| 条件 | Event／Chunk 表现 | 时间边界 |
|---|---|---|
| 原 scope 自然台词 Chat | Event not ready，扩展 query 的 chunk 目标 rank 2 | 全程 103.399 秒，首字 12.068 秒，工具合计约 1.112 秒 |
| EP04 精确日语直接检索 | 两者均 top1 | 3 次中位 Event 0.699／Chunk 0.596 秒 |
| EP04 精确句 Chat | 正确事件与播放范围 | 226.111 秒，53 个工具调用、7 次看帧、2 轮评审；无 chunk-only Chat AB |
| 中文两条 Chat | 37／40 Events 召回，首屏只有 15／14 | 156.105／154.078 秒，首字 7.375／8.079 秒 |
| 中文直接查询 A／B／C | Event 目标或邻近 rank 8、5/8、2；Chunk rank 10、4、5 | Event 1.408／0.643／0.585 秒；Chunk 0.588／0.537／0.552 秒 |
| 正式回填后 vision-only | 19／8 Events，各 5 父 chunks，partial=false | 5.75／5.30 秒 |

回填共 16,535 次帧采样（允许重复）；某 5 分钟窗口 image 1,749、text 773 次调用，无失败，中位 320／125 ms。未给全量货币成本。Event 证明了更精确的事件定位和可用索引，不足以证明整轮 Chat 更快或全集 recall 更高。

<a id="devlog-history-23"></a>

## 2026-10-18—2026-10-19：Event 补建的大 JSON 写入放大与 binlog 留存

### 1. 问题与现状

原编号 **B14**。MyGO 13 集 Event 补建在约 45 分钟内产生 44.106 GB binlog，核心负担是不断重写增长中的 JSON，并非普通文本日志或同一 Chunk 无限重试。历史状态为缓存批量保存、无变化聚合、扫描游标修复已完成源码核对，七天 binlog 留存已启用；修复后真实工作负载降幅与运行服务加载仍未在本条复验。

来源：[问题原文 B14](problems.md)、[索引协调器](../../server/service/video_parse_index_coordinator.py)、[构图研究归档摘要](design-experiment-cleanup.md#构图模型与图库)。原条所记 `server/repository/video_parse.py` 已迁移，历史路径保留用于追版本，不伪装成当前可打开文件。

### 2. 方案候选

选择减少实际 UPDATE：pending 结果满 8 个 Event 或距上次 30 秒，在 Event 边界保存；正常结束 flush，异常尽力 flush；没有变化时不保存聚合结果。仅把同样多的 UPDATE 包在一个事务里不会消除 ROW/FULL 行镜像。七天留存减少历史占盘，不降低每次补建的写入量。

方案复用既有成果和提交路径，减少重复写大字段；代价是进程硬退出可能丢掉尚未 flush 的派生缓存，需要重建，并增加 pending/flush/扫描进度的维护约束。模型槽位 reserve/release 与大父任务 detail、embedding 混入 JSON 的后续职责仍需按实际写入量评估，不能仅按更新次数决定优化。

### 3. 方案验证

只读扫描 48 个 binlog 文件，按二进制事件时间筛选，错误与截断均为 0。补建窗口 15:31:46–16:17:04 有 312 次 INDEX 开始/完成、重复同一 `(task, execution)` 开始为 0。确认原 13 集、312 Chunk、7103 Event 与 16535 帧采样记录；帧采样记录不等于独立图片。源码确认修复路径，不冒充再次执行修复后补建。

### 4. 指标对比

| 修复前精确窗口指标 | 数值 | 口径 |
| --- | ---: | --- |
| API 文本日志 | 30324 行 / 4763577 bytes | 与二进制日志分开 |
| embedding HTTP 200 日志 | 23334 条 | 不是 SQL 次数 |
| binlog 全部事件 | 1144814 / 44105531159 bytes | 44.106 GB |
| UPDATE_ROWS 事件 | 206137 | 不等于 SQL 条数、事务数或受影响行数 |
| chunk_parse_content UPDATE | 31060 / 33.831 GB | 重写大成果 detail |
| video_parse_task UPDATE | 60420 / 10.092 GB | 重写父任务 detail |

两张大字段表占全部 binlog 字节约 99.59%；同期最终成果字段 content 约 5.231 MB、detail 约 318.805 MB，是字段长度聚合而非物理表空间。修复后的写入次数、字节量、重建耗时和故障恢复代价未知，不能给出节省百分比。

<a id="devlog-history-24"></a>

## 2026-10-18—10-19：Chat 重复审核、慢响应与 Supervisor 遗留项

### 1. 问题与现状

[Chat性能计划](perf_plan.md)的台词样本耗时161秒，工具执行约2秒，主要时间消耗在约25–30次模型往返、重复读证据、修改播放范围及内外两次答案生成。QUEUED等标签包含模型工作，不等于数据库排队时间。架构简化后仍有并发、预算、取证和交付边界，不能仅凭少一层Agent宣称稳定快速。

**原问题 C17 的阶段追踪：**

原编号 **C17**。两个中文台词样本用时约 154–156 秒；Query→Evaluator→内层 Chat→Supervisor 对同一证据重复读取、审核、润色，检索后端本身耗时很短。此条是当时拓扑和测量记录，后续 10 月 23 日 Chat A/B 属另一轮实验；不能把当前 Canvas 改动或 SQL 后端收益补写成当时已验证。

来源：[C17](problems.md) 及原条链接的真实 Chat Trace。

### 2. 方案候选

先跳过Supervisor下的内层Chat生成，范围/措辞建议由最终Supervisor处理；再评估单检索循环与并行Query workers。确定性校验替代可机械判断的重复审核，证据不足才继续调查。减少重复推理的同时，Supervisor需承担合成、工具预算和跨worker证据一致性，维护职责并未消失。

**原问题 C17 的阶段追踪：**

候选是减少内层润色与角色交接、局部修订无需重复检索，并保持 C12 的 Supervisor 最终事实和选段责任；先补时间分段观测，避免为计量新增高频写表。代价是减少独立审核可能影响证据质量，职责合并也需要明确谁补查、谁批准与谁最终提交，不能仅优化调用数。

### 3. 方案验证

历史中文台词单次147→100秒，RESPONDING49→19秒；当时tests/agent/chat437 passed。10/19并行架构记录1115 passed，但未做真实模型端到端延迟验收；既有local_services8失败不属于该次修改。Query-only/Event-first、路由hook和10/23反馈实验见各自条目，模型、数据和变量不同，不串成一条累计提速曲线。

**原问题 C17 的阶段追踪：**

历史两轮并行/先后实测不是随机、重复、同输入的严格 A/B，也不是 P95。B 约 42 次工具、33 次 Canvas；C 约 39 次工具、31 次 Canvas。检索仅 0.731/2.258 秒，模型会话、编排和工具往返是主要剩余时间，但不能把所有剩余时间叫纯推理。C 的修订轮增加约 51.227 秒，现证据不能认定这部分全可删除。

### 4. 指标对比

| 原评审项 | 归档状态与产品影响 |
|---|---|
| 1 并发上限只约束单批 | 多个query_video可能叠加并发；原材料未记录闭环修复 |
| 2 worker耗尽共享tool预算导致交付失败 | 当时limits关闭时不触发；开启时需保留交付能力，未记录验收 |
| 3 model预算每批重复分配 | 当时休眠问题；无请求级累计预算修复证据 |
| 4 limits关闭仍向worker传24次上限 | 已在10/23 Canvas/Chat条目的额度修复中验证，不再仅按10/19记为未解决 |
| 5 未给最终合成预留时间 | stage timeout部分缓解；完成证据的保留与总deadline仍需单独验收 |
| 6 未分类的provider失败取消整批 | 可恢复性和成功worker结果保留待证据 |
| 7 grounding仅靠prompt | 已存在DraftReadAudit不等于正式交付已消费；缺强制已读取重叠证据闭环 |
| 8 一个EVIDENCE_CONFLICT丢整批 | 重建期间的局部失败隔离未记录结果 |
| 9 tool_lock串行化网络直搜 | 并行直搜时延收益未测 |
| 10 抽帧cap按session倍增 | 当时limits关闭；共享限制范围待验收 |
| 11 max_loop_turns/UI仍暴露但无效 | 配置认知与实际行为不一致，原材料没有修后验收 |

除第4项有后续明确证据，其余是源评审遗留状态，本轮未逐条重新审查当前代码，不据此断言仍全部存在。历史单次提速不能代替质量、成功率、p95与成本的流量分布；这些指标仍需同case重复对照。

**原问题 C17 的阶段追踪：**

| 样本 | Query | Evaluator | 内层 Chat | Supervisor | 口径 |
| --- | --- | --- | --- | --- | --- |
| B | 约 56 秒 | 37.5 秒 | 31.1 秒 | 22.3 秒 | 分阶段观察 |
| C | 29.4 + 32.5 秒 | 24.4 + 18.7 秒 | 24.5 秒 | 14.7 秒 | 含修订轮 |

完整 Series 背景约 1.3 万字符，单次 prompt 约 2.27–2.82 万 token；整 run 累计 usage 不能当成单 prompt 大小。具体压缩/角色精简的前后质量、token、费用和时延收益在本条未知，须用后续同口径实验补充。

<a id="devlog-history-25"></a>

## 2026-10-17：构图表征要分别验证类别、几何和内容，不宜混成一个相似分

### 1. 问题与现状

“类似构图”可能指类别相同，也可能指人物位置、画面线条或视角相似。PCP 分类、SAMP/MUSIQ 质量分、CLIP/DINO embedding 与检测框编码各回答不同问题。[构图研究归档摘要](design-experiment-cleanup.md#构图模型与图库)

### 2. 方案候选

比较原图模型特征、DINO 对框／线条栅格图的特征、PCP 与全物体／人物框融合，以及真实 Chat 按构图描述搜索。融合的 PCP 0.8、box 0.2 是试验默认值，未优化或校准；没有足够数据选定通用赢家。

新增维护包括多模型权重和预处理、特征是否缺失的语义、类别映射、坐标／线段来源、融合权重与评测口径。框的轴对齐会丢倾斜信息；质量分不可直接冒充构图类别概率。[构图研究归档摘要](design-experiment-cleanup.md#构图模型与图库)

### 3. 方案验证

固定 17 张图、10 组探索性三元组。栅格实验用同一批原图，分别编码原图、全部框、线条、框＋线条；共同有效 query 为 16 条、共同有效三元组 9 条。PCP＋人物框只在 13/17 图存在特征，粉色倾斜图漏人不能当作无人物。Chat 另在真实视频 corpus 找构图：它的候选库不同，不能与 17 图离线分数直接对比。[构图研究归档摘要](design-experiment-cleanup.md#构图模型与图库)

### 4. 指标对比

| 首轮表征 | 三元组胜出 | 单次中位／设备 | 权重大小 |
|---|---:|---|---:|
| PCP fc7 | 8/10 | 4.17 ms／CPU | 217.1 MiB |
| CLIP 原图 | 7/10 | 6.67 ms／MPS | 337.6 MiB |
| SAMP | 5/10 | 12.81 ms／CPU | 174.9 MiB |
| PCP 分类概率 | 4/10 | 同 PCP | 同上 |
| DINO 原图 | 4/10 | 6.97 ms／MPS | 84.2 MiB |
| MUSIQ | 4/10 | 38.04 ms／MPS | 103.6 MiB |

后端／预处理不同，耗时不能当等条件速度排名。栅格原图／框／线／框＋线的同类别 top3 共现为 12/48、6/48、14/48、14/48；共同 9 个三元组胜出 4、3、7、5。36 种小扰动的高 cosine（部分 0.954–0.985）不等于排序稳定。融合人物框 CPU 13 次中位 21.31 ms，未得到整体准确率。

真实 Chat 耗时 358.389 秒，7 次 retrieve、22 次看帧工具，75 帧／60 unique，返回 2 个 EP07 卡；两卡属于同一机位，不能当两种独立构图命中。栅格实验本身留下 121 个文件、约 6.9 MiB、106 张 PNG 和 315 行脚本，也体现评估与复核成本。没有生产上线收益或完整货币金额。

<a id="devlog-history-26"></a>

## 2026-10-17：声纹接入整集 Refine 后，参考误标和快照刷新比编码耗时更关键

### 1. 问题与现状

10/17–10/18 的 EP04 多轮实验将声纹准备、Refine 和 Index 串起来，暴露出重启、参考库变更引发的 generation refresh、混合 ASR 时间段和静态可见人物误归名。下面记录历史 v4–v11，不把当时方案当成现行生产结论；较新的 offscreen／短句状态见 [voiceprint TRD](../design/02-agent-harness/voiceprint-trd.md)，后续验证由对应日期另记。

### 2. 方案候选

实验依次尝试多参考、取消 prefix gating、合并事件、可信静态声纹＋null speaker、视觉重叠、3/4 理解完成时采样。每次运行存在 prompt、准备时机或参考策略变化，不是只改变一个变量的严格 AB。不能因最终 speaker 改对就忽略其他台词误标，也不能因减少刷新就认定身份更准。

维护成本包括 generation 与参考 identity 的绑定、过期结果拒绝、模型调用 trace、准备阶段对 Refine 的依赖、错误参考向后传播及 mixed-speaker 音频拆分。工具几十毫秒不代表 Agent 准备阶段也短。

### 3. 方案验证

v4 服务重启后失败，understand 24/24、refine 8/22、index 1/24，目标仍 null；288 次 CAM++ 中 1 次失败，冻结的 30 秒预算故障被 Agent 重试遮蔽。v5 完成并将目标从燈纠正为爽世且进入索引；v7 同配置重试仍有大量 refresh。v8 更快却把目标错成爱音，输入 ASR 35.6–48.6 秒是混合语音，而且没有成功的目标比较，不能归为 CAM++ 识别错误。[VoiceprintAgent 退役摘要](design-experiment-cleanup.md#voiceprintagent-历次迭代)、[v7 时延探索总结](design-experiment-cleanup.md#v6-网络失败与-v7-性能结论)、[VoiceprintAgent 退役摘要](design-experiment-cleanup.md#voiceprintagent-历次迭代)

后续一致性审计发现参考误标：v9 目标错归燈，对本组 mean 0.378263、爽世 0.7157；v10 K5 实际爱音却登记祥子，且 K4/K5 cosine 0.651728，说明简单相似阈值不能保证身份。v11 18/24 chunk 完成后触发，6 人 31 条参考仍有两条已知误标，爽世 6 条中 4 条来自同 chunk，未实现充分覆盖。[VoiceprintAgent 退役摘要](design-experiment-cleanup.md#voiceprintagent-历次迭代)

### 4. 指标对比

| 历史条件 | 整集时长 | Refine generations／refresh | Refine CAM++ | 质量边界 |
|---|---:|---:|---|---|
| v5 多参考，无 prefix | 38:43.518 | 54／32 | 950 次、66.113 秒 | 指定目标改对，非全集标注 |
| v7 event merge 重试 | 43:22.011 | 54／32 | 889 次、59.192 秒 | wall 增约 12%，至少 9 次旧参考快照拒绝 |
| v8 trusted static＋null | 30:08.913 | 37／15 | 270 次、14.894 秒 | 更快但指定目标错误 |

v8 声纹 Agent 阶段 6:29.539，准备 encoder 25 次仅 3.914 秒。v11 31 refs 的 465 个 pair 中，30 条可做同组比较，25 条本组最高、5 条其他组更高；这是一致性，不能称 83.3% 身份准确率。known error 移除后仍有错排，误标不是唯一原因。未统一价格／usage 全量口径，不能报告总货币收益。

<a id="devlog-history-27"></a>

## 2026-10-17：CAM++ 的可用性取决于参考音频质量和参考库构成

### 1. 问题与现状

需要用声音证据纠正动漫台词 speaker，先验证本地 CAM++ 是否能区分角色。固定片段的闭集识别很好，并不说明混合说话人、短音频、情绪变化和参考误标都已解决。[声纹基础实验退役摘要](design-experiment-cleanup.md#声纹基础实验)

### 2. 方案候选

比较每人单参考、双参考、leave-one-out、多参考等权平均、归一化 centroid、截断时长加权。单条情绪案例可用于诊断，不足以选择全局阈值或认定情绪是因果。维持同等参考预算与排除目标泄漏比单纯增加参考数量更重要。[声纹基础实验退役摘要](design-experiment-cleanup.md#声纹基础实验)

架构与维护成本是音频裁剪／解码、参考来源和 PCM hash、已知角色标签、参考重叠与时长控制、聚合分数的解释。cosine 的均值与 centroid 数值不可互换，margin 大也不能证明音频没有混合说话人。

### 3. 方案验证

首轮 4 人各 6 条，共 24 references、92.3 秒；原标签来自 timeline，不是独立专家重标。单参考、双参考、LOO 都是 closed-set 且无拒识机制。随后固定爽世 47.7–48.7 秒目标诊断，再用 3 人各 5 条、不同 chunks 的平衡参考测试。13.5 秒混合音频对爱音 cosine 0.9117、爽世 0.5761，明确展示“最像谁”不能代替 diarization。

### 4. 指标对比

| 项目 | 结果 |
|---|---|
| 单／双参考、LOO | 20/20、16/16、24/24；仅当前 closed-set 样本 |
| 同人／跨人 pair cosine 中位 | 0.6912／0.3925；pair AUC 0.9726，pairs 非独立 |
| 1.7 秒 B12 目标 | 爽世 0.7849，领先 0.2485 |
| CPU encoder／ffmpeg 中位 | 27.06／62.23 ms；首次 import 37.30 秒，重测 2.29 秒；RSS 521.62 MiB |
| 平衡参考固定爽世目标：单参考 margin | 0.021380 |
| 等权 pair mean／centroid／时长加权 margin | 0.152796／0.194285／0.181083 |

单目标对参考选取非常敏感；情绪实验近距离同一句参考还有词句相似混杂。尚无开放集身份准确率、整集 DER 或生产收益，货币费用未测。

<a id="devlog-history-28"></a>

## 2026-10-16：截图找出处的瓶颈包括长链路与错误停止，而不只是检索排序

### 1. 问题与现状

10/16–10/17 的截图实验并不是直接把上传图片的 embedding 送入向量库。实际 Chat 路径是先用 VLM 描述图片，再用文本 query 检索语义／视觉通道，最后检查候选帧。完整画面、咖啡店裁剪和茶杯小裁剪的难度也不同。[图片检索退役摘要](design-experiment-cleanup.md#图片向量与出处定位)

**原问题 C15 的停止方案与验证状态：**

原编号为 **C15**。282×214 的茶杯局部图运行 1200.199 秒后超时，空 Draft 反复被退回，最终只返回了开场白。10/18 曾用 deterministic Loop Control 处理并通过单元测试，但采用该控制后没有重跑茶杯真实样本。10/19 的 Query-only 收敛又移除了 Evaluator、inner Chat、Result 和 Loop Control，旧设置只保留 YAML 兼容。因此，10/17 的 stop 提案和 10/18 的两轮控制都不能保证当前实现会正确停止；当前架构下的茶杯回归仍无验证证据。

来源：[C15](problems.md)、[perf_plan.md §3.5](perf_plan.md)、[图片检索退役摘要](design-experiment-cleanup.md#图片向量与出处定位)。

### 2. 方案候选

候选包括延长任务超时、减少重复检索、视觉核验通过后再停止，以及直接用图像 embedding 找同源。提高 timeout 能让部分请求完成，但不能解决错误候选的最终确认问题。直接 embedding 的小池实验只验证了局部 crop-to-full 关系，没有完成全剧同源召回评估。

成本包括持久媒体引用与 hash、候选到原视频帧的可追溯映射、重复检索与多 Agent 回合，以及无匹配时的停止依据。延长超时也会让失败请求等待更久，不能记为质量提升。

**原问题 C15 的停止方案与验证状态：**

旧方案让 Evaluator 用 complete／continue／stop 分别表示证据充分、有明确的下一步、没有有效方向。10/18 的历史方案在 single-pass Result 下最多执行 `result_max_loops=2` 个外层循环；只有 Result 自检或 Evaluator 指出具体缺口，并且本轮确有进展时才重新规划，否则正常返回“尚未核实”。不新增数据库或前端失败状态。

退出条件从“草稿为空就继续”改为观察具体缺口和实际进展，可以减少反复编排；代价是提前停止可能漏掉之后才能找到的证据，需要用困难成功样本一起验证。局部图的文字描述区分度不足、缺少逐帧／区域视觉索引，都是能力边界，不能靠增加轮次或单次枚举解决。缓存命中或候选暂时没有缩小，也不能直接判定为没有进展。

### 3. 方案验证

6 图分两组：600 秒预算下 chat-06、07 超时；后来 1200 秒预算下 chat-08、09 各返回 3 卡，6 张候选经过独立帧检查。咖啡店裁剪 630×412，最终靠较宽的场景描述找到 EP01 约 17:33。282×214 茶杯裁剪首次 1200 秒超时；第二次更换模型及其他运行条件后虽完成，却选错 EP02 11:38.5，独立源帧不匹配。不能把不同条件两次运行当模型优劣 AB。[图片检索退役摘要](design-experiment-cleanup.md#图片向量与出处定位)

直接 embedding 另做 8 次 doubao-embedding-vision-250615 调用和 1 次追加脸部裁剪查询：杯子 crop 对 full 图 top1/7，cos 0.364079，领先第二名 0.032004；反向 full→crop 排末。脸部 crop 对 full 图 cos 0.705202、top1/7，但 margin 仅 0.029257。没有充分 hard negative，部分 crop 精确同帧关系未证实。[图片检索退役摘要](design-experiment-cleanup.md#图片向量与出处定位)

**原问题 C15 的停止方案与验证状态：**

失败轮 48 次成功 retrieve、6 轮 Query、5 次 Evaluator，交付候选 423 次、去重 81 Chunk；81 次取帧检查 24 Chunk、256 帧次、131 个不同 SHA，43 次缓存命中。`FRAME_INSPECTION_LIMIT` 与 `VIDEO_CONTEXT_BUDGET_EXCEEDED` 均为 0，没有这些硬限制触发的证据。底层检索原词未留档，不能从 Supervisor 描述复原。10/18 Loop Control 只有单元测试，且10/19已随架构收敛移除；没有当前实现下茶杯定位或正常停止的实跑质量证明。

### 4. 指标对比

| 条件 | 时长 | 结果／限制 |
|---|---:|---|
| 6 图前两组，600 秒预算 | 约 600 秒／组 | 超时，无最终卡；子检索成功不代表任务完成 |
| chat-08／09，1200 秒预算 | 706.510／789.081 秒 | 各 3 卡；非固定资源基准 |
| 咖啡店裁剪 | 236.994 秒 | 1 个正确来源；6 次 query |
| 茶杯 run1 | 1200.199 秒 | 超时；423 次候选交付、81 chunks、256 帧／131 hashes |
| 茶杯 run2 | 1107.097 秒 | 1 张错误卡；实际看帧仅 2 个 chunks |
| 杯子直接 embedding 8 次 | 合计 4.990 秒，均值 609.992 ms | 只测 7 候选小池；input 9,662 tokens（image 9,558、text 104） |

茶杯 run1 的 retrieve 合计 25.402 秒、看帧 21.939 秒、read canvas 12.301 秒，不能把 20 分钟主要耗时归给向量检索。货币总成本未齐，直接 embedding 也尚未接入该 Chat 实验。

**原问题 C15 的停止方案与验证状态：**

旧失败样本实际耗时 1200.199 秒；同一条还保留了旧架构 run2 的错误结果，耗时 1107.097 秒。无论是采用 10/18 Loop Control 后的复测，还是 10/19 Query-only 移除该机制后的当前架构回归，都没有茶杯样本的实际耗时、定位成功率、如实返回无结果的比例或费用证据。历史外层上限 2 不再是当前实现的保证；即使在当时，它也不能换算成固定响应时间，更不能证明单轮内部的工具循环会收敛。茶杯失败、咖啡店扩展场景后成功和六图样本应共同纳入回归集。

<a id="devlog-history-29"></a>

## 2026-10-16：匿名说话人、补帧与 Prefix 能否修正 EP04 身份

### 1. 问题与现状

EP04 47–49 秒“祥ちゃんも悪くない”的人工确认说话人是长崎爽世；原解析错认成高松灯。上游 ASR 曾把 35.5–48.7 秒合为同一 speaker，目标短句没有独立切开，后续模型容易把连续音频与画面中的人物混为一人。错误会污染人物对白检索与引用。

### 2. 方案候选

已尝试匿名 speaker 标注、Refine 读取补充帧、以及通过 Prefix 向后续 Prefix 传递 compact。匿名 ID 只在 chunk 内有效；补帧只能补画面证据；Prefix compact 是滚动上下文，不等于重新切分音轨。增加阶段和工具扩大调度、版本冲突及证据来源的维护负担，也要求调用方分清画面推断与声音身份。

### 3. 方案验证

EP01 匿名标注审计覆盖 24 个 chunk；EP04 v1 完成全链路，但目标由错名变成 null，补帧后的 Chat“应该是爽世”属于叙事推断，不能当音频身份已修复。v2 补帧运行在 API 重启后发生 lease 过期，最终 PARSING_FAILED。v3 Prefix 的报告仍为进行中；后续 effect summary 只证明已观察到的 9 次 commit，不能补写成全片完成。

证据：[匿名 ASR 汇总](../../outputs/verification/asr-speaker-ep01-20261016-142829/summary.json)、[v1 身份复核](../../outputs/verification/mygo-ep04-speaker-review-20261016/report.md)、[v2 补帧失败](../../outputs/verification/mygo-ep04-refine-frames-20261016/report.md)、[Prefix 报告](../../outputs/verification/mygo-ep04-prefix-enabled-20261016/report.md)、[Prefix 已观察影响](../../outputs/verification/mygo-ep04-prefix-enabled-20261016/prefix-effect-summary.json)。

### 4. 指标对比

- 匿名 ASR：24/24 chunk，171/171 cues 有 speaker 标签，17 个 chunk 多 speaker、3 个为空；没有人工身份真值，标签覆盖不是身份准确率。生产视频请求总计 639,034 token，音频对照只有 2 次请求、3,716 token，覆盖不同，不能直接比较节省比例。
- EP04 v1：24/24 chunk、22/22 Refine、24/24 index 完成，有效运行约 14 分 41 秒；目标身份仍未正确落地。一个慢窗口因版本冲突执行 5 次 Astra，provider retry_count 为 0。
- EP04 v2：运行约 11 分 05 秒，Understanding 13/24、Refine 8/22、index 4/24；8 个窗口已有 141 次成功帧读取，目标仍错认。10 个在途调用随停机取消，不应计成供应商失败。
- Prefix 已观察 9 次 commit，其中 3 次发生内容变化；早期窗口曾把 9 个有名 speaker 变成 null，正确性未验证。多阶段增加了执行与追踪成本，尚无证据证明本轮身份问题得到解决。

<a id="devlog-history-30"></a>

## 2026-10-16：GroundingDINO 可辅助主体布局，但不是构图与线段识别器

### 1. 问题与现状

需要在动漫画面中获得人物和物体位置，辅助构图检索。GroundingDINO Tiny 在本机可运行，但目标框、构图类别、主要线段、机位和人物身份是不同输出。[GroundingDINO 退役摘要](design-experiment-cleanup.md#groundingdino-检测)

### 2. 方案候选

比较 CPU/MPS、源图分辨率、人物／建筑／布局提示词，以及助手目视几何描述与检测框。模型框可作为布局辅助；“上下分区”的 split_y 是后处理推断，不能归为模型直接理解。

具体成本为约 658 MiB 权重、Torch/MPS 环境、预处理与坐标还原、prompt／阈值／NMS 版本维护；一套框不能替代身份或构图标注。源图变小也不保证推理变便宜。

### 3. 方案验证

6 张 EP01 1920×1080 图，6×3 次计时和 2 次 warmup。另用 360/480/720/1080 图比较，发现默认 processor 都变成 1333×750 tensor；室内图比较 3 组提示词；水族馆单图先冻结助手的 6 条线和 2 人框，再比较检测器。助手标注不是专家 ground truth，也没有标准 AP。[GroundingDINO 退役摘要](design-experiment-cleanup.md#groundingdino-检测)

### 4. 指标对比

| 项目 | 实测 |
|---|---|
| 6 图人物目视检查 | 19 个可见人物中检出 18 个；非标准 recall |
| MPS／CPU pipeline 中位 | 784.81／1999.66 ms |
| MPS／CPU forward 中位 | 736.84／1973.84 ms |
| MPS／CPU RSS | 0.63／2.86 GiB；MPS driver 3.25 GiB 不能直接与 RSS 相加 |
| 360／480／720／1080 源图 pipeline | 721.18／683.88／698.69／694.58 ms；18 个 baseline 人物均匹配 |
| 室内 baseline／建筑／布局 region prompt | 9／17／0 框；553.39／735.15／709.03 ms |
| 水族馆人物／结构 prompt | 7／11 框，737.9／778.1 ms；两个人框 IoU 约 0.76–0.97 |

低分辨率多出的框包含重复与真实新增，不能把框数提高当准确率提升。当前证据只支持辅助几何候选，未验证生产构图检索收益。

<a id="devlog-history-31"></a>

## 2026-10-16：Chat 终止错误及时上抛与跨进程 PROCESSING 遗留

### 1. 问题与现状

原编号 **B01、C13**。PROCESSING 已持久化而执行仅在内存，进程退出或终态写库失败后可能永久阻塞同一对话；409 单执行门禁有必要，缺的是遗留状态收尾。10 月 16 日已有手动停止、进程内超时和错误失败路径；跨实例持久截止时间及独立过期扫描未完成。C13 的 Codex fatal 通知传播已在 `dd622aa` 提交、重启并真实复测，计时口径问题仍未解决。

来源：[B01/C13](problems.md)、[Codex client](../../gateway/codex/client.py)、[Chat Service](../../server/service/agent_chat.py)、[消息 Repository](../../server/repository/agent.py)、[真实计时](../../outputs/verification/mygo-ep04-speaker-review-20261016/comparison-summary.json)。

### 2. 方案候选

已实现订阅结构化 ErrorNotification，并匹配对应的 thread／turn。fatal 或认证错误会及时抛出，可重试错误仍保留原语义，同时关闭无限连接重试；随后沿用既有 FAILED 状态提交并发布。如果连失败状态也无法写入数据库，就发送 interrupted，提示读取快照，不能假装终态已经持久化。不可变持久 deadline、过期失败收尾和拒绝迟到提交仍未实施，也不等于支持 checkpoint 自动续跑。

复用已有状态可以减少接口迁移成本，但持久扫描仍需处理锁顺序、幂等重放和终态竞争。阶段累计时间与实际耗时是两种口径，应明确标注，不能用较短的数字代替用户的实际等待。

### 3. 方案验证

旧的约 10 分钟样本在初始连接时就收到 CONNECT 403，Query／Evaluator 和检索尚未开始，因此不能归因于召回过多或额度限制。使用真实 SDK 通知替身时，fatal 没有对应的 completed，也能在不足 3 秒内保存 FAILED；过早到达、不同 thread、旧 turn 和可重试 503 均有回归覆盖。历史提交树的后端为 1808 passed／56 skipped，前端为 398 passed，typecheck／build 通过。随后连通探针和两次真实 Astra Chat 均成功，但这并不等于已经定位旧代理的拒绝策略。

### 4. 指标对比

第一真实 EP04 样本阶段累计 `131795ms`、请求起点至持久化更新时间 `197289ms`，差额未逐段归因；第二问 `157659/157662ms` 接近。前者不能报告用户只等两分钟，也不能把差额全部叫推理。跨进程遗留消息自动恢复率及 deadline/reaper 方案效果未知。

<a id="devlog-history-32"></a>

## 2026-10-15：9 条真实 Chat 暴露了证据覆盖和上下文传递问题

### 1. 问题与现状

13 集 ready 的 MyGO scope 上，9 次请求、8 个 conversation 均技术完成，但返回 COMPLETED 不等于语义任务完成。任务覆盖人物关系、精彩／搞笑片段、全剧归纳、动作、短台词和当前播放位置。T01 存在无充分证据的心理解释及午餐卡遗漏，T02 追问才补；T07 短台词检索漏掉此前 T04 已出现的 EP04 17:11.2–17:11.6 立希「は？」。[总报告](../../evals/benchmark/query_capabilities/README.md#历史结论chat)、[历史回答与基线](../../evals/benchmark/query_capabilities/baseline.jsonl)

### 2. 方案候选

保持当前多 Agent 检索链作为基线；可选改进是显式传递播放锚点与 conversation context、区分全量覆盖与局部 TopK、让证据与最终引用逐项对应。T08 的嵌套 query 缺当前播放位置，T09 在文字中明确场景后得到更具体的检索链；这不是隔离其他变量的 AB，不能量化某一个改动的收益。

维护成本集中在跨 Agent context 合同、候选／已读证据／最终视频卡的区分、评审轮次和覆盖证明。仅把最终状态或卡数当质量指标会遮蔽漏项。

### 3. 方案验证

使用 gpt-6-astra，两个 worker 的任务并发，峰值模型并行 4；因此不是隔离资源的性能基准。原实验逐条保存回复、tool trace、usage 和源数据索引；2026-10-24 已将问题、历史回答、用量及关键诊断收敛为 benchmark，旧 deep trace 已退役。本次归档没有重跑或全量重解析。[运行汇总](../../evals/benchmark/query_capabilities/baseline.jsonl)、[诊断摘要](../../evals/benchmark/query_capabilities/baseline.jsonl)、[归档范围](../../evals/benchmark/query_capabilities/README.md#归档与清理边界)

### 4. 指标对比

| Case／任务 | retrieve 次数 | 候选数 | 最终卡数 | 全程秒 |
|---|---:|---:|---:|---:|
| T01 关系 | 1 | 8 | 2 | 215.6 |
| T02 关系追问 | 1 | 5 | 3 | 215.1 |
| T03 精彩片段 | 1 | 8 | 3 | 188.7 |
| T04 搞笑片段 | 1 | 8 | 3 | 204.4 |
| T05 全剧问题 | 3 | 17 | 5 | 277.4 |
| T06 动作 | 1 | 8 | 1 | 108.6 |
| T07 短台词 | 3 | 18 | 1 | 154.0 |
| T08 播放锚点 | 1 | 1 | 1 | 91.2 |
| T09 显式场景 | 5 | 28 | 4 | 249.2 |

中位 204.4 秒，范围 91.2–277.4 秒；汇总 56 次模型调用，input 10,708,975、output 50,805、total 10,759,780 tokens。价格／cache 计价资料不完整，金额为 unavailable。partial=true 指向注册关键帧位置不全，不能解释成 13 集没有解析。没有全量人工 ground truth，不能报告全集 recall。

<a id="devlog-history-33"></a>

## 2026-10-15—10-16：图片查询附件承载与真实视觉检索缺口

### 1. 问题与现状

上传表情包并查找原片出处时，原 Chat 只能接收文字和历史视频引用。附件存储、消息恢复、模型看图和视觉索引查询是四个不同环节；后端能上传图片，不代表 Agent 已读取图片，更不代表能找到正确片段。

### 2. 方案候选

文字输入继续使用多通道检索，媒体输入则保留真实图像编码的独立路径，不强制先转成文字。首轮只实现静态图片的会话受管上传、权限、持久化和恢复，GIF／MP4 与视觉召回分批接入。复用现有图片配置和 ArtifactStore 可以减少重复机制，但仍需补充附件授权、删除竞争和历史恢复合同。

### 3. 方案验证

[视觉检索 TRD](../design/02-agent-harness/visual-retrieval-trd.md)记录了 10/16 的后端交付；[Event 早期方案](../design/02-agent-harness/event-retrieval-trd.md)已被 Sub-Chunk 合同替代，输入模态与检索粒度需要分别评估。8 个后端文件的测试为 511 passed／1 skipped，隔离 MySQL 的附件迁移／发布锁测试为 2 passed。开发库有 31 个会话、72 条消息，旧字段逐项不变，72 条旧消息的附件均为 NULL。

### 4. 指标对比

附件承载从缺失变为已有后端合同和迁移证据。该批前端／算法尚未接入，因此返回 ATTACHMENT_INPUT_UNAVAILABLE，不能假装模型已经看图。真实图片找出处的 Hit@K、答案正确率、端到端耗时和模型费用均未测量。后续图搜实验只是算法候选，不能据此认定 Chat 上传→召回→播放的完整产品流程已通过验收。

<a id="devlog-history-34"></a>

## 2026-10-14：并发上传完成的父记录锁升级死锁

### 1. 问题与现状

原编号 **B09**。13 文件批量上传中最初 3 个并发完成，两个请求在提交前的 CREATING_JOB 遇 MySQL 1213；媒体已校验，但数据库事务未完成。根因是外键先取得父 Series 的 S 锁，随后同时升级 X 锁。最小修复及真实隔离 MySQL 回归已完成；当时运行 API 未重启，未重新上传原 13 视频。

来源：[B09](problems.md)、[Upload Repository](../../server/repository/upload.py)、[Upload 回归](../../tests/server/test_upload_service.py)。

### 2. 方案候选

保留 UploadSession→Series 顺序，在插入 Video 前先取得 Series X 锁，使同剧上传完成的 DB 事务串行；分片传输、合并与媒体探测仍在事务外。只改 12 行新增/5 行删除，不新增事务重试或修改前端并发。候选通用重试与全链锁顺序重整未一并实施。

降低父锁升级风险，代价是同 Series 完成事务需排队；已有 create_session 的另一路取锁顺序仍可能独立竞争，不能宣称消除所有死锁。扩大为全局队列会增加维护成本，当前证据只支持局部锁时序调整。

### 3. 方案验证

87 项 Upload 回归通过。新增 3 独立连接并发完成的 V1/V2 用例，隔离加载旧实现为 2 failed，均复现 1213；修复后连同删除、序号和租约等共 6 项真实 MySQL 回归通过。使用临时独立库并清理，未触碰业务库或调用模型。

### 4. 指标对比

旧实现 2/2 竞争用例失败，修复后对应路径通过；真实上传的死锁率、并发事务等待时间、吞吐和用户成功率前后值未知。回归有效性证明针对的锁升级缺陷，不等于全系统并发风险清零。

<a id="devlog-history-35"></a>

## 2026-10-14—2026-10-16：Supervisor 最终提交、视频证据展示与公开表达

### 1. 问题与现状

原编号为 **C12、F06、C05**。C12 过去由程序强制沿用内层草稿，Supervisor 无法真正修改 claim／范围；现在已经补上显式最终提交，离线链路验证完成，真实选段的语义仍待验收。F06 已不再把 BM25 的姓名命中作为 claim 证据公开展示，预览改用最终范围内的原视频。C05 的“按获批草稿／视频块”等内部过程语言仍是待定位的历史问题，具体出现在哪个阶段尚未确定，不能假装仅靠 UI 就全部修好。

来源：[C12/F06/C05](problems.md)、[Supervisor](../../agent/chat/supervisor.py)、[输出组装](../../agent/chat/video_search/output.py)、[SearchPage](../../web/src/features/search/SearchPage.tsx)。原条的 `agent/chat/video_search/video_search_canvas.py` 是已迁移的历史路径。

### 2. 方案候选

内层答案只作为草稿，Supervisor 读取冻结的审核证据后，再决定正文、claim 和播放范围。合法的范围改写不受旧草稿原文和边界限制，但仍要校验来源、租户、版本和 canonical 时间。相邻两个 Chunk 只有在身份完整、连续性有证据时才能组成一个范围。最终 SQL、REST、SSE 和下一轮引用保持同一版本；纯文字答复可以不提交视频。

公开展示中移除 matchedEvidence／lexicalMatches，内部诊断仍保留。缩略图可以为空，但不会因此把 READY 改为 partial；时间以毫秒用于播放，以 mm:ss 用于展示。显式最终提交增加了一层提交与冻结合同，换来明确的责任边界。媒体预览缺口、选段质量和内部话术是三类不同问题，不能混为一项修复；C05 应先追查实际输入和输出。

### 3. 方案验证

离线 Runtime／Canvas／Service 已验证真实组装链，模型使用替身；没有运行真实模型，也没有重启或迁移。用例覆盖合法扩缩范围、撤回全部视频、纯文字、缺少证据、跨租户／越界拒绝，以及取消时不发布草稿。历史整分钟 04:00–05:00 是合法范围，但不能仅凭这一点证明选段错误。F06 没有真实浏览器截图和播放位置验收记录，C05 也没有归因或修复结果。

### 4. 指标对比

结构合同与展示变化有实现证据；真实选段精度、卡片理解成本、媒体首帧时间、C05 内部话术发生率和用户体验对照均未量化。源码边界通过不能等同剧情语义正确。

<a id="devlog-history-36"></a>

## 2026-10-14—2026-10-16：Parse 超时、停服和租约恢复不能替代实际执行退出

### 1. 问题与现状

原编号 **B10、B11**。计划停服会消耗业务失败预算，父任务阶段收尾还可能被全局视频槽占用；阶段 deadline 后，等待取消不代表底层线程/SDK/远端请求已停止，租约清空后重试可能与旧调用重叠。B10/B11 在原文仍待完整修复，不能因手动恢复部分任务或晚到结果被拒绝而称生命周期已闭环。

来源：[B10/B11](problems.md)、[ExecutionCalls](../../server/utils/execution.py)、[Consumer](../../server/mq/video_parse_consumer.py)、[Queue](../../server/mq/video_parse_queue.py)、[实时解析候选设计](../design/02-agent-harness/realtime-parse-trd.md)。

### 2. 方案候选

统一正常停服、阶段 deadline、lease expiry/reaper、已领取未调用以及 pending execution 的恢复语义；明确并发名额限制可领取任务还是仍在实际运行的调用。评估可取消客户端、隔离进程与供应商任务 ID 的查询/复用，继续保留 lease fence 和版本提交校验。仅延迟 `retry_chunk()` 不够，reaper 仍可能重派；改 Redis 也不会自动停止旧线程/远端计算。

隔离进程与持久执行回执会增加资源归属、退出和恢复维护成本，但只靠数据库 RUNNING 计数会掩盖重叠。原则是先修现有生命周期，再决定是否增加队列基础设施；本地进程退出也不能保证远端不计费。

### 3. 方案验证

离线真实 realtime/Consumer 路径以可控不响应取消的线程复现：50ms deadline 后已调用 retry，Provider 仍运行，ExecutionCalls.pending=true；207 项现有回归通过不能否定这个反例。10 月 16 日实际停机后 7 Chunk 以 worker lease expired 失败，max_retry_count=0 导致预算耗尽，13 Chunk/8 Refine 已提交成果保留。旧租约未重领与 7 条 pending 撤销记录吻合，但日志无 execution ID，不能逐条证明线程结束时刻。

10 月 14 日曾用既有入口恢复部分任务调度，后续供应商欠费失败是另一事实，不能拿来验证停服修复。专用 ASR 调研已查官方接口/历史价格，未接入或对 MYGO 做质量对照；该候选可并入 ASR 主题。

### 4. 指标对比

现有证据确认重叠可能性与 7 子任务恢复失败，真实远端重叠时长、额外费用、修复后恢复率未知。B10 的 13 集用量审计为 ASR 377 请求：280 有完整成功 usage、94 error、3 无完整终态；已记录成功估算约 ¥6.48，Embedding 已记录约 ¥31.96，均非账号账单。13 集 5.12923 音频小时的一次专用转写预算按 10/14 资料约 ¥1.48/¥4.06/¥4.10；质量、重试和输入不同，不能直接相减为节省。30 次重复成功 ASR 估算约 ¥0.70；替换 ASR 不会减少索引 Embedding 费用。

<a id="devlog-history-37"></a>

## 2026-10-13：多模态检索应围绕用户任务和证据组织，而不是先增加模型

### 1. 问题与现状

10/13–10/18 的设计讨论逐步区分“同源”“同一实体”“特征相似”“事件解释”“声音事件”。同样输入一张图片，找原片与找类似构图的成功标准不同；“首次”“全部”“后来”又涉及范围和故事／播放顺序。TopK 的局部合理候选不能自动支持整集、全剧或因果解释。[检索 TRD](../design/02-agent-harness/multimodel-retrieve-trd.md)、[多模态研究（10/17 初稿、10/18 更新）](../design/02-agent-harness/多模态理解解析研究.md)

### 2. 方案候选

保留平面 TopK 基线；候选包括分层摘要／章节 map-reduce、关系或时间图、单 Agent 自审与独立 Evaluator、密集／场景采样加按需回看。构图以类别相似为一般目标，但 query 明确的“人物在左”“俯视小人物”仍是约束。VBench、RAPTOR、GraphRAG、PICD、CADB 等仅用于问题拆解或方案参考，不是本项目已经跑出的指标；PICD 24 类也没有被当作现成可接入分类器。

新增方案的具体成本包括摘要与原始证据的版本同步、时间关系的标注与冲突处理、额外索引及模型依赖、Evaluator 的模型轮次、采样覆盖的可审计性。引入图数据库或更多专用模型尚无本地收益证据。

### 3. 方案验证

文档提出四类受控比较：相同预算的自审／独立评审／按需调用；含闪回与无答案的时间问题；平面 TopK／摘要／全章节覆盖；32 帧基线／密集采样／按需补看。评估应分别定位输入是否看见、解析是否表达、检索是否返回、答案是否正确引用。相关构图、声纹和 Event 实验分别记在下文，不能把研究引用计作产品实测。

### 4. 指标对比

文档整理 35 类目标 query 和多个可观察特征，属于需求覆盖数量。上述架构候选没有共同测试集、同预算端到端 AB、全集 recall 或成本收益实测，结论为**未验证**。保留当前基线和明确证据单位，是后续实验能比较的前提。

<a id="devlog-history-38"></a>

## 2026-10-12：索引发布幂等与浮点精度诊断分开处理

### 1. 问题与现状

原编号 **B08**。索引已有相同版本时仍可能重复 embedding；同时调查过 SQL JSON、向量持久化和 ES 的浮点差异。这是重复成本与数值合同两条问题。版本身份/查询可见性幂等策略已实施，embedding 字段拆分仍待处理；用户当时选择不推进精度修复，不能把早先保留的 StringEncodedJSON 尝试当作本轮已部署方案。

来源：[B08](problems.md)、[索引协调器](../../server/service/video_parse_index_coordinator.py)、[ES 存储](../../server/storage/elasticsearch.py)。

### 2. 方案候选

采用 tenant/series/video/task/chunk、content version 和 index generation 的完整身份：同版本且发布查询可见则复用，缺失/更低版本发布，更高版本拒绝覆盖。将正文与向量/重建状态分离是候选，避免读写大 JSON；浮点改存储需独立证明同调用原始向量→SQL→ES 的完整链。

幂等增加版本和可见性判定，但复用既有身份防止重复编码；拆字段需迁移并维护两处生命周期，不能仅凭一处小数显示变化引入。数值兼容、模型差异和序列化差异须分层诊断。

### 3. 方案验证

原记录确认一个 binary64 ULP 的序列化差异，而非证明模型/ES 内容损坏；未保留大范围三方同调用原始向量完整链，较大差异来源仍未知。版本策略验证为存储/Coordinator 99 passed、Worker 索引 7 passed、真实随机隔离 ES 索引 8 passed，无模型调用；该轮未恢复真实任务。10 月 12 日 EP03 后续正式发布/可见性完成与 B07 对应，不能将整集提速全部归给幂等。

### 4. 指标对比

同版本重复调用的程序路径已避免；实际节省多少 embedding 请求、费用与实际耗时未单独测量。五组 1024 维向量有限扰动中 cosine 最大变化约 1.11e-16，不保证近乎同分排序均不变；ULP 不是召回质量指标，改存储前后召回率无完整对照。跨 Refine/Index 共用 retry_count、历史 bulk item 日志不足与同版本缓存覆盖候选路径仍是原条独立未闭环项。

<a id="devlog-history-39"></a>

## 2026-10-11：嵌套图 Checkpointer、运行配置与实时视频数据失败的分层归因

### 1. 问题与现状

原编号 **C08、C09、C10、C11**。C08 是业务图继承 Supervisor 的 InMemorySaver 引发序列化失败，已修；C11 是旧 API 进程未加载新配置，重载后复测通过。C09 的真实 SDK 暴露 default general-purpose task 与假模型预期不同，尚未定位；C10 的实时理解 partial 来自三个相邻失败 Chunk，主 Parse 已失败，根因未逐个追完。四者不可统一写作“Chat 工具坏了”。

来源：[C08–C11](problems.md)、[Chat Runtime](../../agent/chat/video_search/runtime.py)、[实时 Parse TRD](../design/02-agent-harness/realtime-parse-trd.md)。

### 2. 方案候选

业务子图显式 `compile(checkpointer=False)`，保留 Supervisor 自己的会话恢复；部署时核对进程启动时间、源码/配置生效，再评估模型支持。C09 应先核对真实 SDK/profile 装配而非重写所有 SubAgent；C10 要追任务/Chunk 数据失败，不以 C08 的图修复替代。

边界显式化降低隐式继承认知成本；同时保留 checkpoint、provider capability、工具配置和数据状态四条诊断线，增加一点记录成本，避免跨层大改。

### 3. 方案验证

C08 原工具约 7ms 内 TypeError、整轮 996ms；修复 219 + 37 项离线回归通过，API 加载后真实当前视频 Chat 完成但有 C10 的 partial。C11 的 PID 启动早于代码/配置，旧 vision=openai 请求约 12.6ms 即 400；重载后真实 API Chat 通过，浏览器/播放定位未验。C09 只观察到工具暴露，未实际调用该 default task；C10 涉及 0–60/60–120/120–180 秒三个失败 Chunk，不是假定底层请求必然同因。

### 4. 指标对比

图序列化和旧配置的失败路径有前后行为证据；无稳态时延/成本量化。C09 的实际泄露工具调用数、C10 的成功修复比例及浏览器端体验仍未知，不能据一次 Chat 完成把四个编号同时关闭。

<a id="devlog-history-40"></a>

## 2026-10-10：BaseModel 字段与时间合同迁移

### 1. 问题与现状

系统审计时间、媒体时间和 PK／FK 的命名分散，迁移与跨层交接时容易混淆；旧表与新模型不一致还会导致启动校验或数据读取失败。目标是统一合同并保留业务值，而不是重写历史媒体时间。

### 2. 方案候选

复用 BaseModel 和明确的字段映射，通过显式迁移和异常预检保证一致。媒体毫秒不做自动换算，半迁移的结构也不能静默接纳。统一命名可以降低理解成本，但一次性的 Schema 改动和历史兼容会增加迁移维护成本。

### 3. 方案验证

[字段命名合同与迁移验证](../design/02-agent-harness/base-model-field-names.md)在隔离 MySQL 8.4.11 中验证了空库、带数据迁移、全行保留、重复执行拒绝和异常预检。该批没有执行业务数据库迁移，不能把后续业务库状态写成当时已经完成。

### 4. 指标对比

旧库的 24 张表、323 列、29 行迁移为 24 张表、390 列；315 个业务字段以及 PK／FK／JSON／媒体数值均保留，58 组审计映射正确。真实 MySQL 测试为 25 passed，异常预检为 18/18；Server 全量测试为 1433 passed／80 skipped／12 failed，其中 12 项与旧 Agent 工具替身的基线一致。结果支持隔离迁移的正确性，不代表全量回归零失败；业务时延、费用和维护工时未测量。

<a id="devlog-history-41"></a>

## 2026-10-10—10-21：游客、个人资源、共享与 Local/Cloud 边界

### 1. 问题与现状

本地owner与云游客权限不同；用户需要游客浏览公开内容、邮箱登录后管理个人资料，并自主公开Series。早期平台租户发布方式不能直接支持跨用户只读共享；地址可达、登录身份和数据来源又容易混为一谈。

### 2. 方案候选

首版选择User/Tenant、Redis邮箱OTP与服务端权限，不增加Workspace实体、独立设备会话或团队成员表；Series Sharing以private/public和来源Tenant授权实现共享，不设“所有人默认同租户”。local与cloud用独立进程、数据库、索引、媒体和凭证边界，自动同步和团队成员留后续。

### 3. 方案验证

来源：[身份TRD](../design/02-agent-harness/user-tenant-trd.md)、[身份交接](../report/server/user-tenant-handoff-20261010.md)、[Series共享TRD](../design/02-agent-harness/series-sharing-trd.md)、[Local/Cloud设计](../design/02-agent-harness/local-cloud-trd.md)。身份阶段分隔离MySQL/Redis、模拟浏览器与真实HTTPS/OTP流程验证；本机共享迁移不等于手机cloud数据库已迁移。

**材料冲突：**Local/Cloud 10/21仍写“普通用户public/private尚未实现”，Sharing明确记录10/19 phase1本机后前端及开发库迁移完成、独立phone/cloud库未迁移。分别保留代码/本机与cloud环境状态；不能据旧状态认定功能全无，也不能认定所有部署均已支持。

### 4. 指标对比

首版身份记录Python2617 passed / 83 skipped、Web229项及2个模拟浏览器用例；隔离SQL22→24表。后续HTTPS/验证码注册、再次登录、权限及退出记录31项通过，手机真实视频业务、正式SMTP、完整个人上传解析检索闭环不能由此推定完成。Sharing文档确认phase1本机交付，phase2团队仍为提案；未记录共享带来的访问转化、等待时长或活跃使用收益。

减少实体和共享规则有利于理解；新增认证、撤回、多入口授权、跨实例配置与缓存隔离带来持续维护成本。文档状态冲突本身也是认知成本，归档明确环境但本轮不修改权限或迁移。

<a id="devlog-history-42"></a>

## 2026-10-10—10-21：本地 Codex/ACP 与云端 Pi Host 的职责拆分

### 1. 问题与现状

本地coding runtime的一会话一进程模式不能直接当作受限云服务器多用户方案；内置Supervisor、外部ACP与云端Pi的规划和实施进度混写，容易误判已具备会话恢复、BYOK或容量保障。

### 2. 方案候选

10/10历史方案分别考虑内置Deep Agents与原生Codex/Claude ACP接入；10/21产品决定以连接用户自带Codex/Claude为本地目标，旧“local默认Deep Agents”不再是当前产品默认。云端采用一个Node Pi Host承载独立会话/凭证，Python保留权限和业务提交；各路径复用已有工具和SQL消息合同。避免另造通用harness，代价是SDK/进程生命周期、JSONL协议、确认/丢弃与持久恢复的维护。

### 3. 方案验证

[本地Bridge TRD](../design/02-agent-harness/codex-bridge-trd.md)、[旧阶段表](../report/gateway/bridge/agent-bridge-stages.md)、[Pi Host TRD](../design/02-agent-harness/pi-host-trd.md)对读。旧P01“未开始”是原规划，10/21本地文档已核对接线文件存在；存在不等于完整Bridge或真实迁移验收。Pi通过真实Python→Node→本机fake API验证，不调用外部模型。

### 4. 指标对比

Pi相关Python520 passed / 1 skipped / 1 deselected，Node24 passed，构建/类型检查通过；H01协议与隔离通过，H02接线完成但用户级模型配置管理未完成，H03目标4CPU/8GB容量验收未做。共享SDK代码和资源限制是设计/实现收益，RSS、并发容量、p95、真实模型等待与费用均无实测对照。旧本地阶段表和新Pi状态分开，不宣称全部接入完成。

<a id="devlog-history-43"></a>

## 2026-10-09：视觉推理强度与 Refine 全量事件丢失

### 1. 问题与现状

90.132 秒视频的 none/low reasoning 对照原本要判断解析质量和成本。两个配置都能通过工程校验，但 low 的 Refine 把局部更新当成完整 timeline 替换，导致已经识别的内容大量消失。产品影响是视频可以显示解析成功，实际对白与事件覆盖却不完整。

### 2. 方案候选

候选是在同一冻结源码、同一输入和相同 65,536 输出预算下切换 none→low，并检查阶段间事件保留。提高推理强度增加模型时间与输出量；采用显式局部更新、保留未提及事件是针对丢失问题的后续方向，不能用更强模型替代写入语义正确性。本轮对照本身未证明该写入问题已经修好。

### 3. 方案验证

冻结的 542 个源文件仅 reasoning 配置不同。两臂各 10 次调用、1 次失败，均出现内容过滤与 fallback；只有一组运行，不能把全部耗时差都归因于 reasoning。SQL duration 为 0，以下采用 driver wall time；阶段有并行，不能相加作为总耗时。证据：[none/low 对照](../../outputs/verification/vision-controls-low-20261009/none-low-comparison.md)。

### 4. 指标对比

| 指标 | none | low |
| --- | ---: | ---: |
| driver 耗时 | 100.285 秒 | 661.334 秒 |
| 总 token | 193,985 | 232,369 |
| 输出 token | 6,843 | 45,774 |
| Understanding→Refine events | 29→29 | 36→2 |
| Understanding→Refine dialogues | 28→28 | 21→2 |
| 工程校验 | 31/31 | 34/34 |

low 丢失 34/36 events、19/21 dialogues，语义验收为 FAILED。该例没有显示推理加深的业务正收益；暴露了“工程通过≠内容完整”的验证成本。新增阶段差分审计便于定位，但其维护成本与人工复核时间没有量化。

<a id="devlog-history-44"></a>

## 2026-10-09：ASR 秒制输出与全局毫秒边界修复

### 1. 问题与现状

一次 90.132 秒的双 Chunk 验收虽然完成了统计和整块播放，第二段的多句对白却都被挤进 60004–60030ms 的 26ms 区间，导致逐句播放和事件定位失真。以毫秒存储并不代表模型具备毫秒级的识别精度。

### 2. 方案候选

模型在输出边界提供片段内的秒数，既有转换器负责乘 1000、round 和裁剪，宿主只加一次全局 offset；理解与精修统一使用全局毫秒。选择在边界统一转换，而不是靠猜测修改历史数据，同时保留既有公开／持久化合同，避免整条链路反复乘除 1000。

### 3. 方案验证

先进行 ASR 局部诊断和 91 项直接回归，再用同一原片以及默认模型／fps／重试／fallback 完整重跑，核对 SQL、媒体 DTO、receipt 和 ES 版本。来源：[ASR 修复和完整重跑](../report/server/model-usage-handoff-20261008.md)。旧的 26ms 失败记录保留，新运行不追认旧数据正确。

### 4. 指标对比

第二段的 13 句原先都集中在错误的 26ms 区间，修复后分布在 64400–90132ms，跨度为 25,732ms。13/13 与 ASR 对齐；第一段的 15 句中匹配了 14 句，短句“はい。”未独立确认。parent、两个 child 和 Interval 均为 COMPLETE，2 个 receipt 与 2 个 ES 版本一致，实际 Range 播放返回 206。末句估计超出片段 168ms，裁剪证据保留；毫秒级音轨真值和逐句声学准确性仍未验证。

本次增加了明确的响应转换边界，减少上下游对时间单位的猜测，但仍需维护秒／毫秒及 offset 合同。没有同口径的端到端耗时或费用对照，不能把恢复可用性写成速度收益。

<a id="devlog-history-45"></a>

## 2026-10-07—10-09：模型用量账本、失败计费与可观测性

### 1. 问题与现状

各模型路径用量粒度不同、失败与缺失 usage 容易被漏记，产品无法可信展示解析/Chat 成本或解释预算。追踪平台成功接收请求也不能代替本地账本一致性和完整业务闭环。

### 2. 方案候选

Gateway 统一调用记录与上下文，Server 按稳定 call_id 入账和业务归属；Langfuse 作为外部追踪而非账本真相。关闭机制比较直接依赖 SDK flush 与隔离 OTLP 出口，后者用于控制自身生命周期。未知保持未知，失败调用也保留，避免用零伪装缺失或重复估算费用。

### 3. 方案验证

[Server 用量 TRD](../design/02-agent-harness/model-token-usage.md)、[阶段证据](../report/server/model-token-usage-stages-evidence.md)、[最新交接](../report/server/model-usage-handoff-20261008.md)、[Gateway TRD](../design/02-agent-harness/gateway-model-observability-trd.md)和[追踪验证](../report/gateway/model-observability-stages-evidence.md)分别记录账本与追踪。读取的是历史验收；部分 `/private/tmp` 原始证据已失效，不能直接承诺原命令可复跑。

### 4. 指标对比

| 验证层 | 已记录结果 | 边界 |
|---|---|---|
| Gateway 离线组合 | 378 passed / 1 skipped；其中公共记录41、Adapter153、追踪61存在交集 | 真实 Langfuse 项目未提供，不能称云端可见性通过 |
| 当时 Server 追踪接线 | 隔离118 passed / 1 skipped / 2 failed；普通收集4 errors | Engine 导出及既有身份合同问题未消除，非普通全链通过 |
| 双 Chunk、Parse + 三轮 Chat | 99 calls；已知小计1,204,853 tokens、missing2；92 completed / 7 failed | 缺失时公开总量为未知，失败已知175,035 tokens保留；不是零成本失败 |
| 随后同默认配置完整 Parse | 14 calls / 443,098 tokens / missing0；11 completed / 3 failed；失败167,520 tokens入账 | budget used14与SQL14一致；该次不含新Chat/UI验收 |

收益是可追溯与避免漏账，不是模型费用下降；增加统一记录、异步归属、导出与关闭生命周期的维护成本。真实 provider、SDK run 与逐 inference 粒度不同，不能合并成一个调用数；后续 Canvas/Chat 费用估算沿用此边界。

<a id="devlog-history-46"></a>

## 2026-10-02—10-06：VP2 并发、恢复与真实存储验收缺口

### 1. 问题与现状

[潜在问题记录](../design/02-agent-harness/potential_problems.md)的 VP2-001～007 混有已复现缺陷、已修复项和测试环境限制。产品影响涉及 retry 死锁、合法短视频恢复被拒、成果与索引身份不一致、索引启动误拒；仅观察到的生命周期风险不能升级成生产事故。

### 2. 方案候选

对已确认问题做原层最小修复：统一锁序并允许在途任务自然收尾；短窗校验复用 Engine `plan_intervals()`；ES mapping 仅补齐等价默认 analyzer 语义。对 Prefix marker、SQLite 并发和跨 loop 观察先补序列/环境验证，不因假设风险新增另一套状态、通知或清理机制。

### 3. 方案验证

MySQL 使用真实行锁和独立连接控制交错；ES 使用隔离真实节点；其余组合以 SQLite 和替身验证持久不变量。原编号与结果全部保留如下，真实数据库、代码测试与产品质量的证明范围分别记录。

### 4. 指标对比

| 原编号 | 问题与验证结果 | 状态/剩余边界 |
|---|---|---|
| VP2-001 | retry/提交原 17 passed / 2 deadlock failed；修后 8 个真实竞争用例三轮均通过、完整 MySQL 25 passed、相关同版集 149 passed | 覆盖场景未再死锁；不承诺全系统无死锁 |
| VP2-002 | 上传→失败恢复→正式 Search→删除恢复，本地完整/短窗组合通过 | 该记录的真实全链与质量门槛未通过 |
| VP2-003 | committed→失效→新链越过旧位置；旧写操作仍拒绝，Repository 16 passed | 本地未发现旧 Worker 写入权；真实 MySQL 仍待验 |
| VP2-004 | SQLite 双 Worker 可丢 ready_mask 更新 | SQLite 无相同行锁语义，不作为 MySQL 缺陷结论；不改生产事务迁就替身 |
| VP2-005 | 20 s 视频合法 `[0,2)` 窗 retry 原 409；复用规划后完整/短窗组合 2 passed | 最小修复有本地闭环证据 |
| VP2-006 | 同一 Runtime close/start 后 Event 绑定旧 loop | 本地已观察；正式支持合同与生产影响未验证 |
| VP2-007 | ES 省略默认 search_analyzer 导致初始化误拒；直接修前 3 failed、修后定向 262 passed，真实 ES 6 passed | 仅等价默认语义兼容，不放松错误 mapping；非全链验收 |

复用既有规划和比较逻辑减少规则复制；锁序、租约及真实竞争夹具仍有维护成本。没有用户等待时长、故障率或维护工时的前后统计，不能量化总体收益。

<a id="devlog-history-47"></a>

## 2026-09-23—2026-10-17：整集解析的性能、重复执行与 Refine 冲突

### 1. 问题与现状

原编号 **B07**。从 ParseV1 长时和重复 ASR/embedding，到 V2 Canvas 读取、索引幂等和并发 Refine 冲突，属于多个阶段的问题，不能压成一项“模型慢”。10 月 12 日 EP03 已完整完成；10 月 17 日三方事件合并已有离线证明，仍无使用新合并逻辑的全集前后对照。更早详细账本和每轮输入保留原文，不重新运行。

来源：[B07](problems.md)、[V2 Agent](../../agent/video_parse_v2/)。历史 `engine/parsev1/pipeline.py` 已迁移。

### 2. 方案候选

历史候选包括 ASR durable checkpoint、媒体复用、有界并行、减少 fallback/重试浪费、有界正文批读、索引版本幂等。10 月 17 日按 Base/Current/Proposed 对事件三方合并，保留独立修改，仅同一事件或来源冲突时重做，避免任意修改都导致完整窗口生成作废。

并行缩短实际耗时但增加冲突和归因成本；checkpoint 增加恢复契约，须避免回到高频时长写表。降低 reasoning 并不自动保证质量：模型把整份时间线当局部 patch 替换时，即便工程检查通过也会丢内容。整体 token/cost、语义保留与 wall time 必须一起验收。

### 3. 方案验证

9 月 23 日审计 7 jobs/17 attempts/675 calls，5 成功样本合计视频 118.508 分钟、Worker 已知时长至少 430.542 分钟。10 月 9 日同一 90.132 秒素材的 none/low 两轮分别约 100.285/661.334 秒，Refine 3.073→454.095 秒；low 最终只剩 2/36 事件，34/34 工程检查通过也不能证明语义正确。两轮 ASR 文本不同，不是完全同 prompt 对照。

10 月 12 日 EP03 attempt=1 COMPLETE：理解 24/24、Refine 22/22、索引 22/22，68/68 单元；全链执行账本 complete=true。10 月 17 日 EP04 全集实际耗时 38分43.518秒，54 次生成对应 22 窗口、32 次冲突刷新；三方合并收益只有离线候选验证，不能当作已节省这 32 次真实调用。

### 4. 指标对比

| 记录 | 指标 | 可得结论 |
| --- | --- | --- |
| V1 五个成功样本 | Worker/素材时长至少 3.633 倍；575 calls、17376984 tokens | 混合重试和不完整账本，不是纯单轮模型倍率 |
| V1 三个完整计价样本 | 每集约 ¥14.76–¥15.47，均值约 ¥15.21 | 历史记录估算，其他调用缺价不能补零 |
| V2 EP03 10/12 | 实际耗时 28分16.029秒；全链有效并集 28分13.979秒 | 两种口径接近但不同 |
| EP03 仅 Under+Refine | 有效并集 26分59.496秒 | “26 min”不包含 Index 尾段 1分14.483秒 |
| EP03 模型用量 | 169 completed、0 failed；其中 Refine invocation 42 | invocation 包含原生 Agent 整次执行，不等于底层采样次数 |

EP03 各阶段并行，阶段并集和 worker 累计时间不能直接相加；历史“90→110→37→26 分钟”混合不同集数、错误与配置，不能形成严格加速比。EP04 冲突生成占 Refine 累计时间 64.4%，不是可直接兑现的总实际耗时降幅。

<a id="devlog-history-48"></a>

## 2026-09-21：历史消息与检索 topK 的业务合同澄清

### 1. 问题与现状

原编号 **C04、C06**。C04 核实失败 assistant 的 lastError 不进入下一轮模型历史，仅 COMPLETED assistant 被消费；对应已完成 USER 仍会留在历史，本轮可恢复工具反馈则属于本轮上下文。C06 已取消把每次检索 topK 错当全局草稿上限的约束，按稳定 Chunk ID 累积去重。

来源：[C04/C06](problems.md)。这两项分别是事实澄清和合同修复，不因同列“已解决”就统一当作性能优化。

### 2. 方案候选

历史按消息状态组装，错误详情留在展示/诊断而非伪造成功 assistant。topK 继续表示本次检索候选数量，显式请求可覆盖默认值，多次检索可形成更大证据集；用 already_present/updated 回执解释累积结果。新增全局数量上限需单独业务理由，不能复用相同字段隐式实现。

复用状态和身份合同，不需新表；多次搜索积累更多内容会增加上下文预算压力，需要由读取/编排治理，不能靠改变 topK 语义偷换成限流。

### 3. 方案验证

C04 是源码链核实，无新性能实验。C06 后端/前端相关测试通过，原条未记具体数量；服务重启与真实端到端待验。FAILED 不进入历史不代表 USER 消失，也不表示所有工具错误从模型上下文清除。

### 4. 指标对比

行为合同已有依据；历史污染率、候选去重收益、允许累积后的 token 变化和用户命中率未量化。不能把澄清一项误解报告为节省上下文。

<a id="devlog-history-49"></a>

## 2026-09-21：Chat 未授权引用与泛化失败需要可追踪、可修正的反馈

### 1. 问题与现状

原编号 **C01、C02**。C01 将未知/未检索到的 video_chunk_id 当模型调用异常，使整轮 FAILED；引用来源校验必要，但模型可修的参数问题缺少明确反馈。C02 保存了一组先失败后成功的真实体验，日志有递归深度、模型和 cursor 等不同错误，缺失逐次 message ID 对齐，不能全归给 C01。

来源：[C01/C02](problems.md)、[Chat 工具](../../agent/chat/common/tool.py)、[Chat Service](../../server/service/agent_chat.py)。

### 2. 方案候选

对未知引用、可修正范围/参数给出工具名、字段和合法恢复动作，继续拒绝伪造来源；真实依赖/不可恢复错误仍走失败路径。补安全结构化 Trace，ID 可定位、自由文本仅保留必要摘要/hash。历史 `update_draft_tem` 拼写已在 `b41b1f5` 修正，不能把其他未验证工具拼写一起宣告解决。

统一反馈降低重试猜测，但错误分类不能掩盖 DB/网络故障；日志增加少量维护责任，换来避免把多种失败混成单因。

### 3. 方案验证

C02 记录等待 8/29/29 秒失败，随后 77 秒成功，跟问 8 秒失败后 31 秒成功；原材料没有完整请求对应关系或受控复现。C01 的 typo 修复有提交依据，但其他反馈修复、真实全链恢复率当时未记录。

### 4. 指标对比

只能保留逐次体验数字，不能计算同条件成功率或修复收益。参数错误自动恢复次数、避免重启整轮的 token/延迟/费用差额未知，应由后续正式 A/B 补充。

<a id="devlog-history-50"></a>

## 2026-09-20—2026-10-16：历史联调验收与能力边界不能被“已解决”清单吞掉

### 1. 问题与现状

来源是 [problem_backup.md](problem_backup.md) 的未编号“联调与验收”“当前能力边界与未纳入范围”，当前 problems 没有这两个独立章节。这里保留早期验收缺口与随后已更新边界，避免去重时丢失。历史待验不代表 10 月 23 日仍全部未验，后续具体结果由对应条目覆盖。

### 2. 方案候选

使用小视频验证上传→解析→两路索引→Chat→定位播放；用独立 MySQL 测试库验证锁与迁移；用真实浏览器验证展示与播放；用历史 Schema 副本演练 timing 迁移。健康检查、替身／DOM 测试和源码审查分别提供不同证据，不能相互替代。usage 未知就保留为未知，缓存复用也不能用来补造历史费用。

验收矩阵增加少量文档与样本维护成本，但能避免同一“通过”混用部署、运行、质量、计费四种意义。无需另建平台才能先记录这些边界。

### 3. 方案验证

9 月 20 日本地 MySQL/Qdrant/API/Web 可用、health ok/Consumer running，未有新视频整链；后端 841 passed/8 skipped、前端 53 passed，Playwright 仅配置无用例，截图未成功，旧库升级未演练。10 月 16 日手动停止、fatal 上抛、最终提交与预览已有 B01/C13/C12/F06 后续记录，不能继续笼统称“均未实现”。

### 4. 指标对比

此处测试数仅属于当时基线，不与之后更大套件相加。历史 Parse 费用与时长引用 B07；没有保存的历史用量无法补算。执行恢复与跨实例 delta 回放、独立短 Clip/转码等早期未纳入事项如需判断当前状态，须查后续专门证据，本轮没有重新验收。

<a id="devlog-history-51"></a>

## 2026-09-17—09-19：Chat 上下文重复注入与有界读取的历史修复

### 1. 问题与现状

“下雨天 MyGO 里面都发生了什么？”已召回候选却在 Evaluator 阶段失败：10 hits 的完整结果约 260,149 字符，被 retrieval_calls/result/selected_output 重复注入后 prompt 约 780,531 字符；12,586 字符系列背景也按 hit 重复。产品表现为检索成功但回答未完成，重启不能消除输入重复。

### 2. 方案候选

比较重复完整 DTO、确定性角色投影与额外 LLM 压缩，先选宿主持有 canonical state、按角色投影并去重；后续两层工具与 replacement history 处理累计增长。选择减少事实改写和额外模型调用，同时保留可恢复证据。该阶段字符/token 多层预算是历史设计，Canvas 读取端后来删除重复限制的决策以本 devlog 10/23 条目为准。

### 3. 方案验证

[Harness 调教日志](../design/02-agent-harness/agent-harness调教log.md)和[上下文设计修复](../design/02-agent-harness/agent_harness_context修复.md)记录 overflow 根因、实际状态替换、六轮工具批次压力测试、usage 校准和硬边界恢复。09/19 全量为 831 passed / 8 skipped / 9 failed，失败属于当时 Parse timing/SSE fixture；真实 1/6/13/26 集质量/容量实验仍待完成。

### 4. 指标对比

去掉同一请求三份完整证据和逐 hit 背景重复是确定性结构改善；旧 780,531 字符与配置默认 200,000 字符上限不是一组修后实测 prompt 对比。后续 48K 软阈值、55,808 输入硬边界和 24K 目标是当时配置，不是实测消耗。没有本批完整 Chat 时间/费用/正确率 A/B，不能补造节省比例。

重复 DTO 减少了，但投影、外部状态、恢复读取和窗口控制又带来了新的复杂度。单次输入变得可控，多次读取和多套预算却增加了工具与 Agent 的理解负担。这些代价是后来 Canvas 工具优化需要继续处理的问题背景，不代表这套限制清单可以一直沿用。

<a id="devlog-history-52"></a>

## 2026-09-16—10-17：Parse 职责与版本状态断裂，导致任务成功但检索不可用

### 1. 问题与现状

早期 MQ 混入持久化和算法编排，V1 上传/任务/成果与 V2 Harness、索引状态之间存在重复或断开的合同，容易造成任务成功但检索不可用。旧设计又包含独立索引构建/发布指针、Interval 承担索引等已被替代方案，不能继续作为当前接线指令。

**原问题 B03/B05 的输入与职责边界：**

原编号 **B03、B05**。B03 的 ASR 点状 Cue 被强制当正区间拒绝，已在 `dabcb8d` 修复；B05 的 Lite/Pro 档位与 fallback 隐式决定拓扑，已按算法 Pipeline 与 Server 生产持久化重新划分，但原始/校正转写类型和独立 ASR durable checkpoint 仍未迁移。

来源：[B03/B05](problems.md)。原条记录的 `engine/parsev1/schemas.py`、`engine/parsev1/pipeline.py`、`server/service/parsev1/video_processing.py` 均是已迁移的历史路径，按原提交追溯，不当作现行目录。

### 2. 方案候选

保留既有上传、DB Queue 和 Worker 通道，由 Server 负责事务与恢复、Engine 负责算法、Agent 负责执行编排；V2 引入独立解析轮次与成果身份。ES 方案早期考虑重建期间继续提供旧版本，后改为当前任务 COMPLETE 才开放；10/14 任务合同进一步选择现有 ChunkTask 用 phase 区分 Parse/Index、Interval 只 Refine，10/17 Event 合同复用既有 INDEX 派生 ES，不新增 Event/Frame SQL 表或队列。

选择复用既有状态与领取通道，减少重复调度和多套真相；代价是任务、正文版本、租约、索引 receipt 的组合约束仍需维护，不能以“少一张表”代表全部复杂度下降。

**原问题 B03/B05 的输入与职责边界：**

允许原始 TranscriptCue start=end，保留非负整数、非空文本、未知字段拒绝；正式 TimelineEvent/canonical 区间继续 end>start。检索 Evidence 仅在投影时把点 Cue 表示为 `[t,t+1ms)`，不改原始事实；损坏反向 Cue 跳过并记录 warning。

Engine 显式拥有 transcribe→understand→embed→persist 算法顺序；Server 管理 lease、repository、artifact 和生产提交端口。model/tier 是配置与 provenance，不再决定拓扑。划分减少理解算法时跨层阅读，但 DTO 映射和恢复边界仍有维护成本；Pipeline 内存状态不能当跨 Attempt checkpoint。

### 3. 方案验证

[职责重构](../design/02-agent-harness/refactor_1.md)、[V2 存储批次](../design/02-agent-harness/refactor_2.md)、[ES 历史提案](../design/02-agent-harness/refactor_3_es_qdrant.md)、[V2 阶段证据](../report/agent/video_parse_v2/video-parse-v2-migration-stages-evidence.md)、[解析任务 TRD](../design/02-agent-harness/video-parse-harness-trd.md)、[Engine TRD](../design/02-agent-harness/video-parse-engine-trd.md)、[Sub-Chunk 最终合同](../design/02-agent-harness/sub-chunk-trd.md)按日期对读。验证分代码/替身、隔离真实存储、真实模型产品闭环；不同日期和重叠测试集不累加。

阶段表的 08A 未签收是当时状态；后续实测已在本 devlog 的 ASR、Event V3 和解析实验中单列，不能反向改写旧阶段结论，也不能凭较新代码存在宣布所有迁移门槛关闭。

**原问题 B03/B05 的输入与职责边界：**

B03 全量 844 passed/8 skipped，跳过为未配置隔离 MySQL 库；保留反向正式事件拒绝。B05 原材料描述实现边界，没有新的整体速度/准确率实验。剩余窗口 Understanding 失败后仍重新 ASR，因为只恢复连续 PARSED 前缀，不能声称所有阶段断点续跑已具备。

### 4. 指标对比

| 历史检查点 | 已记录结果 | 不能推出的结论 |
|---|---|---|
| 09/16–17 职责收拢 | 回归由该阶段的 590 passed / 8 skipped 到下一阶段 606 passed / 8 skipped | 用例数量变化不等于性能或业务收益 |
| 09/27 V2 批次 0–2 | Server 769 passed / 3 skipped；独立 MySQL 9 passed；Harness 28 passed | 不是 V2 全链路完成 |
| 10/02 R6 | 1690 passed / 29 skipped；阶段集 207 passed / 25 skipped | 当时真实环境和产品质量仍待验收 |
| 10/17 Event 首版 | 1477 passed / 9 skipped；后续 202 passed 与纵向 9 passed 存在交集 | 没有运行索引回填或真实模型效果证明 |
| 10/21 Event 多向量合同 | 514 passed；真实隔离 ES 2 passed | 不是 MyGO 全库重建完成，后续演示另记 |

产品收益是职责与检索准入可追溯、复用恢复通道；历史迁移增加的 Schema/状态兼容和多份旧 TRD 解读成本仍存在。本轮只归档，没有迁移数据库或修改这些实现。

**原问题 B03/B05 的输入与职责边界：**

点 Cue 不再导致同类 schema 失败；原始值不变是可验证合同。此类失败的历史数量、重试费用节省、分层后的代码量/认知成本数值均未记录；ASR checkpoint 的收益仅是待测候选。

<a id="devlog-history-53"></a>

## 2026-09-15：本地视觉模型微调与蒸馏候选（未训练）

### 1. 问题与现状

本地 Qwen 的跨帧重复、字幕缺漏和无依据身份推断影响 Timeline 与检索。调教文档提出训练方案，但没有实际训练日志、产物、显存或吞吐实测；不能将教师 API 可用、框架支持训练写成模型已改善。

### 2. 方案候选

先优化输入组织和证据约束；训练侧先比较 LoRA/量化 LoRA 的监督微调，积累可靠偏好与奖励后再考虑 DPO/GRPO。优先匿名视觉事实、字幕与引用，人物真名和最终 Timeline 作为后续任务。选择理由是先验证可测的错误来源；训练无法补回未输入的帧与音频。

### 3. 方案验证

计划先用 20–50 条核验样本验证编码、训练、保存与重载，再用未参与训练的片段做质量/成本比较，最后回归 Timeline 和检索。以上都是计划；没有实施或效果通过记录。来源：[Qwen 调教方案](../design/01-mvp/Qwen调教.md)。

### 4. 指标对比

已知基线来自上一条推理实验；训练后字幕覆盖、事实准确、重复、无依据新增、时间引用、端到端召回、训练/推理费用均未测。新增训练数据治理、adapter/基础模型版本、部署兼容和独立评测成本；收益未验证，暂不登记净收益。

<a id="devlog-history-54"></a>

## 2026-09-13：视频理解模型、输入方式与结构成功后的语义缺口

### 1. 问题与现状

原链路以整段 MP4 调用 Doubao，MyGO 第七集第 11 个 Chunk 曾反复触发审核；改用本地视觉模型后，又出现字幕遗漏、重复事实、人物错配和时间顺序错误。用户需要的是可检索、可播放的事实证据，JSON 成功或事件数增加不足以证明产品可用。本条保留当时模型选择，不代表 2026-10-23 的默认配置。

### 2. 方案候选

实际尝试过原生视频、二分视频、有序抽帧、Qwen 单请求与短分组、匿名视觉证据加文本整理、MiniCPM、llama.cpp 直接视频。最终历史路线将明确审核失败后的取证与整理交给既有 fallback；普通成功仍保留主模型结果。拆分只作为诊断，不能把不相容的半段结果冒充正式 Chunk。增加 fallback 可提高可完成性，也增加模型绑定、证据合并、去重和失败归因的维护成本。

### 3. 方案验证

同一失败 Chunk 做输入/模型实验，再从第七集 10/24 checkpoint 续跑，检查时间归属与逐 checkpoint 结构；之后人工审计全片语义。实验的 wall time 与分组耗时之和不同，不混算速度排名。来源：[模型调教日志](../design/01-mvp/模型调教log.md)。该文引用的旧 `packages/engine` 产物路径仅为历史记录，本文不声称仍能直接复跑。

### 4. 指标对比

| 历史方案/结果 | 实测 | 业务影响与限制 |
|---|---|---|
| Doubao 15 帧 v1 → v2 | 188.929 s、13 个非法区间 → 172.710 s、15 observed / 14 owned | Schema 恢复，但召回和时间精度未达门槛 |
| Qwen 33 图 → 15×3 分组 | 332.354 s、34 SCENE / 0 DIALOGUE → 219.354 s wall、37 events / 14 DIALOGUE | 恢复部分对白，身份、说话人和时序仍错 |
| Qwen 中性证据 / MiniCPM | 44 observations、16 条重复 / 48 observations、39 条重复 surplus | 数量增长不能当作有效覆盖增长 |
| 主动抽帧 / 直接视频 | 191.376 / 425.177 s；均 2/3 组 Schema 成功 | 直接视频未解决尾组失败或重复 |
| 正式整集续跑 | 24/24 Chunk、468 owned events、0 个 fallback Chunk | 主模型本轮自行成功，不能据此证明 fallback 效果 |
| 结构与语义 | 时间并集覆盖 98.49%，但 speaker 错配、RELATION_CHANGE=0、预告标题误归本集 | 结构闭环通过，语义质量未全面通过 |

架构上保留模型选择与 provenance，降低静默替换的认知成本；代价是多条输入/降级路径的验证负担。没有可归因的全任务成本对照，也没有本批 fallback 召回质量数据。后续 EP07 召回对照归入检索实验记录。

<a id="devlog-history-55"></a>

## 2026-09-13：EP07 双通道检索是否真的比纯文本更容易召回

### 1. 问题与现状

视频检索同时有文本和视觉向量，但需要先验证融合是否提高用户找台词、动作、人物和跨边界事件的命中率。此次目标单位是 24 个 canonical 60 秒 VideoChunk，不能把解析窗口 overlap 当成另一个命中片段。12 条 smoke query 的标签来自原视频 contact sheet 目视检查，series bible 只用于角色别名归一；不是从解析描述反向生成答案。[样本与首次实测](../../evals/recall/ep07.recall-smoke.md)

### 2. 方案候选

比较纯文本、纯视觉与等权 RRF（各通道 top 20，RRF k=60）。文本仅取 self_compact 和归属本 chunk 的 events，不读邻接 context。融合是否值得保留需要逐任务看结果，不能预设多通道一定更好。

成本主要是独立原视频标注、边界归属维护、两路 embedding 与候选融合。报告没有货币费用或完整运行耗时，不能据此计算单位命中成本。没有 fallback chunk，fallback 召回仍未验证。

### 3. 方案验证

实际使用配置的 Ark 多模态 embedding、1024 维、1 FPS 跑完整 24 chunk。拥抱跨 353–361 秒，标 seq 5/6；长独白跨 seq 14/15；春日影质问在 1260 秒之前结束，只标 seq 20。这些边界检查防止 overlap 造成虚高。没有负例／干扰项全集标注，12 条探索样本不构成全集 recall 或统计代表性测试。

### 4. 指标对比

| 通道 | Hit@1 | Hit@3 | Hit@5 | Hit@10 | MRR |
|---|---:|---:|---:|---:|---:|
| 文本 | 58.3% | 91.7% | 91.7% | 100% | 0.747 |
| 视觉 | 25.0% | 58.3% | 58.3% | 100% | 0.441 |
| 等权 RRF | 41.7% | 75.0% | 91.7% | 100% | 0.623 |

此样本中等权融合低于文本的首位命中和 MRR；它支持继续分析 query 类型与权重，不支持宣称融合已有整体收益。

<a id="devlog-history-56"></a>

## 日期未记录；2026-10-23归档：低频累计耗时替代阶段明细高频写表

### 1. 问题与现状

原编号 **B04**。解析阶段 timing 明细增加持久化写入与恢复复杂度，已在 `c1ab11a` 删除两张明细表及阶段写入，转用既有 job 累计 durationms 和 complete 标记。原文未明确该问题日期，迁移文件中的 20260919 不用来补造实施日。

来源：[B04](problems.md)、[Job Repository](../../server/repository/job.py)、原条所列受控 timing 迁移脚本。

### 2. 方案候选

checkpoint 事务按本 Attempt 绝对累计值单调更新，ack/retry 结算；过期失联 lease 标为时长不完整，不补造丢失时段。迁移先停 Worker、拒绝 RUNNING，再归并历史结果并清理旧表。复用 job 字段减少表/事务维护，代价是舍弃持久的细阶段粒度，后续细诊断依赖低频 Trace/日志。

### 3. 方案验证

841 passed/8 skipped；8 项 MySQL 集成未配置。health 与 Schema 检查不等于历史库迁移演练或新视频整链；backup 的验收清单仍把历史 timing 升级演练列为缺口。

### 4. 指标对比

已移除 2 表和阶段写路径；实际少写多少事务、平均延迟/空间节省未测。duration 是 Worker 有效工作累计，不是素材时长或用户实际耗时；失联历史保留 incomplete，不能补算成精确总耗时。

<a id="devlog-history-57"></a>

## 日期未记录；2026-10-23归档：会话管理、解析重试和前端能力文案

### 1. 问题与现状

原编号 **F01、F02、F03、F04、F05**。F01 会话列表/创建/切换/确认删除与最近选择恢复已实现；F03 区分失败重试和全量重解析已实现。F02 前端允许 PARTIAL 而后端只允许 READY、F04 刷新后无法继续分片上传、F05 任务页轮询却写 SSE，原材料仍列 TODO。

来源：[F01–F05](problems.md)、[TasksPage](../../web/src/features/tasks/TasksPage.tsx)、[UploadProvider](../../web/src/features/uploads/UploadProvider.tsx)、[Upload Service](../../server/service/upload.py)。

### 2. 方案候选

会话复用既有订阅与晚到事件隔离，PROCESSING 删除返回 409，终态物理删除按现有 MySQL cascade。失败重试使用 uploadSessionId+expectedJobVersion，保留 checkpoint/attempt/usage；全量重解析清空 Checkpoint 从片头运行，保留 attempt/usage 历史，旧成功快照在新解析导入前仍可检索。

F02 最小方案对齐前端 READY，正式支持 PARTIAL 需独立定义范围；F04 利用后端 missing segments/pending uploads，重新选择并校验文件身份后绑定会话，文件名/大小不足以认证；F05 只改轮询文案，不为一句说明增加工作区 SSE。文件恢复需持久身份与 UI 状态，存在额外兼容成本；后两者应与已有后端能力分开验收。

“旧成功快照在新解析导入前可检索”属于该问题记录的历史合同；后续V2选定任务非COMPLETE不开放的决定见解析/ES迁移条目，不能把两代行为同时当当前规则。

### 3. 方案验证

原文给出 F01/F03 已实现行为，但未记录独立真实端到端验证数字。F02 后端会在模型前 409 SERIES_NOT_READY；F04 File 与队列仅在内存、后端能力存在不代表前端续传完成；F05 TasksPage 每 5 秒 jobs/list 轮询是源码事实。

### 4. 指标对比

完成状态逐项保留，不能将五项合为“前端已完成”。切换隔离、误导点击、续传成功率、上传节省流量和文案理解成本的实测前后值均未知。

<a id="devlog-history-58"></a>

## 日期未记录；2026-10-23归档：产品范围、综合评估与外部反馈的 Owner 复盘

### 1. 问题与现状

来源：[reflection_1.md](reflection_1.md)。复盘指出产品原目标是本地素材解析并由 Codex 辅助剪辑，过程中范围扩大、上线时间缺少约束、外部反馈和文档责任不足。这里归档为治理问题，不把个人自责当技术结论。相关 [角色 NPC TRD](../design/02-agent-harness/character-npc-trd.md) 是 0 字节空文件，只能确认缺少需求/方案/验收记录，不能推断项目已训练、成功或失败。

### 2. 方案候选

明确 MVP、交付时间和职责，按主产品目标判断新增功能；通过外部使用者交流收集 good/bad cases，形成可维护的 golden set。改工具和 context 时同时评估 token、错误频率、工具总耗时、最终质量/成本/复杂度，避免只报告一个指标改善。角色 NPC/SFT 在原复盘中被视为与主流程关联弱的探索，不作为已经验证的产品增长方案。

这些做法可以减少功能分叉和重复评估的成本，但看板、样本与反馈也需要维护，同样会占用一个人承担 PM、开发、测试、运维和运营的时间。原材料既没有选定具体流程，也没有证明新的治理方式已经执行。

### 3. 方案验证

原文为定性复盘，没有实验、正式用户研究、上线复盘指标或治理执行记录。相关 [2026-10-20 评测研究](../research/2026-10-20-video-evaluation-system.md) 提出独立 GT、阶段净收益及覆盖/正确性/成本联合评估；它明确没有实现评测平台或运行新质量实验，属于候选方案。归档本身只建立问题—候选—验证—指标的可追踪结构，不证明 MVP、golden set 或外部反馈闭环已经完成。空 anon TRD 不填造候选与结果。

### 4. 指标对比

原计划日期、实际延期天数、外部用户数、反馈采纳率、每次迭代人时和收益均未记录。后续应从真实迭代开始记录，不能倒填历史值；定性目标是减少无关功能与无人维护的文档，暂无量化成效。

<a id="devlog-history-59"></a>

## 日期未记录；2026-10-23归档：上传事务成功后的附属清理错误

### 1. 问题与现状

原编号 **B02**。Video、ParseJob 和 COMPLETED 已提交后，删除临时目录的 PermissionError/OSError 穿透 API，用户首次收到失败但任务实际成功。原文状态为已复现、待修；归档未重新检查现代码是否后来变化。

来源：[B02](problems.md)、[Upload Service](../../server/service/upload.py)、[Artifact Store](../../server/storage/artifact.py)。与 B09 同属上传成功率，但事务前死锁与事务后清理是不同失败边界。

### 2. 方案候选

只在提交后的 staging 清理处捕获 OSError，安全记录 session/job/error_type 并返回真实成功；不调用 release、不重合并、不重发任务。提交前校验、发布、探测错误仍失败。遗留目录可用独立幂等清理命令处理，不能全局吞存储错误。

最小方案减少业务误报，代价是需追踪残留磁盘文件；通用清理队列尚非必要前置，不能为附属删除重做上传流程。

### 3. 方案验证

离线故障注入首次 complete 返回 403 PERMISSION_DENIED，DB 已 COMPLETED 且有 jobId，再次 complete 返回 200。修复实施和首次返回 200 的回归结果未记录；原文验收条件仍是待办。

### 4. 指标对比

确认一例“接口失败、业务成功”的不一致；发生率、遗留空间、修复后失败率和清理恢复耗时均未知。

<a id="devlog-history-60"></a>

## 日期未明确（2026-10-23归档）：当前播放窗口的按需理解与复用

### 1. 问题与现状

整片尚未解析完时，用户仍可能询问当前播放的内容。普通系列检索不能把未 READY 视频当成已经完整索引的资料；播放位置的字段名与实际毫秒单位不一致，也容易使取证窗口偏移。

### 2. 方案候选

使用固定当前播放窗口的四节点 Graph，并行获取两路基础证据后再汇合。复用已有的持久结果和派生缓存，之后接回正式解析，不默认重跑全片。租约、共享工作的取消隔离和缓存失效机制可以减少重复处理，但按需与后台两条入口并存，也增加了理解生命周期的成本。

### 3. 方案验证

[实时 Parse TRD](../design/02-agent-harness/realtime-parse-trd.md)记录了 Supervisor 的 understand_current_video 接线：冻结毫秒位置并校验可访问范围；Graph／数据库宿主测试为 51 passed。综合 1,027 项测试首跑为 1023 passed／1 skipped／3 failed；修复既有 Bootstrap 替身后，受影响组为 37 passed，原集合最终为 1026 项通过、1 项跳过，重叠部分不重复计数。

### 4. 指标对比

窗口、状态隔离、租约恢复、取消和缓存合同均已验证；真实视频／模型的端到端延迟、真实 MySQL 并发锁压测尚未进行。缓存命中时可以省去对应工作，这是路径事实；首轮等待时间、费用和回答质量的改善尚未量化，不能把“实时”理解为已经承诺在固定秒数内响应。

<a id="devlog-jev-chat-ab-20261024"></a>

## 2026-10-24：Jev 旧链路与主 Chat 直接处理的真实端到端对照

### 1. 问题与现状

用户要求用旧链路与主 Chat 直接处理的**完整耗时、token、任务完成度**判断是否值得保留 Jev，而不是凭架构复杂程度或单个模型的分类命中率作决定。原问题 C19：上一轮已经完成台词检索，用户说“那又咋了，你说话怎么这么无趣啊”，系统仍把对助手的反馈当作待查台词。旧实现是 **Jev 三路判断（respond/retrieve/mixed）→ 按需调用本地 Qwen3-8B 抽取检索槽位 → 原始消息附加应用说明 → Chat 及其工具**。原始用户消息没有被整个替换。

此前的 [意图路由记录](#devlog-history-12) 主要验证了局部分类、槽位及少量在线行为，没有完整证明该前置链路的净收益。同日先前的 14 条固定空工具回放和 6 条真实 runtime 调用，对比的是**无 hook 的旧 prompt 与无 hook 的新 prompt**，不能作为“有 Jev 的旧链路”基线。新 prompt 在空工具回放中工具选择 14/14、严格行为 13/14，也不能推出真实 HTTP 历史会话中的 C19 已解决。本次另建基线，前述样本不计入以下 40 次。

本轮结果不支持直接下结论“Jev 没必要”：新链路在 C19 两次均误检索；旧链路两次均正确保持对话路径。但旧链路也有回答越过证据、时间码错误和 8B 抽错目标的问题。两种方案都没有达到完整业务验收，不能把某一方描述为已经稳定解决问题。

### 2. 方案候选

| 方案 | 预期收益与代价 | 本轮状态 |
|---|---|---|
| 保留 Jev + 8B + 旧 Chat prompt | 独立路由可以约束检索惯性；增加外部 key、网络依赖、本地模型及三处行为规则 | 真实基线，20 次 |
| 新 Chat prompt 直接理解原始消息，关闭整个 hook | 少一项外部服务配置、一个常驻本地模型；意图判断与回答统一，也可能被长检索说明和历史牵引 | 候选方案，20 次 |
| 仅去掉 8B 改写，保留 Jev 路由 | 有机会降低本地部署负担，同时保留 C19 的路由约束 | **未运行消融**；不能拿上述两组差异推断此方案的效果 |

本次只比较前两条链路；没有微调小模型、添加新模型、边跑边修改 prompt，也没有改变默认 hook 配置。上一轮准备的 v4 prompt 修改仍是工作区候选；本轮没有新增业务代码改动。**v4 prompt + 启用 hook 的组合不属于本次已验证的任一实验臂**，不把当前工作区草稿等同于旧基线或已验收部署。当前决定是暂不据此删除 Jev；若继续简化，先分离路由与 8B 改写的作用，再验证独立收益。

### 3. 方案验证

实验产物位于 [jev-chat-e2e-ab-20261024](../../outputs/verification/jev-chat-e2e-ab-20261024/)；主入口为 [run_arm.py](../../outputs/verification/jev-chat-e2e-ab-20261024/run_arm.py)、冻结的 [protocol.json](../../outputs/verification/jev-chat-e2e-ab-20261024/protocol.json)、[cases.json](../../outputs/verification/jev-chat-e2e-ab-20261024/cases.json) 与 [schedule.json](../../outputs/verification/jev-chat-e2e-ab-20261024/schedule.json)。`outputs` 是本地实验产物，关键数字在本文保留，不假定随 Git 分发。

控制条件与测量范围：

- 两个独立 OS 进程，每组 10 个场景 × 2 次重复，共 40 次。按配对顺序交替先跑旧/新，第二轮反转场景顺序；同时只发起一个顶层请求，保留超时后的迟到终态与 usage。每次新建独立 SQL/native 会话，种入相同历史；没有共享上一条测试生成的回答。
- 两组 Supervisor 均为 `gpt-5.6-luna / medium`、Codex harness；Query 为同一 `gpt-5.6-luna / high`，同一 embedding、工具 schema 与 runtime 设置。总超时均为 240 秒，`limits_enabled=false`。服务端 cache 未清空，fresh native session 不等于冷 cache；两次重复不提供 p95 或统计显著性结论。
- 旧组冻结 Supervisor 源码 SHA-256 为 `62e5b794eb8d93b2911dbf30f8e5cf5f26ed6946d515b57f7aa062c46a067730`，新组为 `a7f0a1c5ad14ee9835855b855fcf61c92d936cdb7826a6693dd43ac4578fe949`。旧组真实调用 Jev `typesafe/jev-1.14`（响应版本 `jev-1.14-20261014`）与本地 Qwen3-8B-Q4_K_M；新组 `_query_hook=None`，将原始消息原样交给 Chat。完整源码与配置元数据分别保存在 `old/`、`new/`。
- 使用原有 MyGO 13 集数据、MySQL、Elasticsearch 与真实工具。索引 `seekino_video_chunks_local_20261010_development`，前后 UUID 与文档数 **71,736** 一致。检索结果存在 `partial=true` 和第 2 集覆盖不足警告；能确认已命中的正例，不能证明全剧中不存在某句台词。
- 通过实际 `/api/agent/conversations/create`、`/api/agent/messages/send` 的 ASGI HTTP 路径执行，记录发送到最终持久化/HTTP 错误的耗时；不包括新建会话、准备 fixture、真实客户端网络传输和浏览器渲染。首个文本可能只是过程说明，不等于首次给出正确答案。
- 20 对 Supervisor 入口的历史、动态上下文、工具 schema 与原始请求一致；新组没有隐式改写原始消息。进一步读取对应 native rollout，**40/40 的历史消息均按原文、原顺序出现在当前 prompt 前**。旧组 `r1-holdout_mixed`、新组 `r2-retrieve_correct_negation` 有历史注入确认超时警告，但原生日志确认消息实际存在；不能将警告直接解释为历史丢失。证据：[input-audit.json](../../outputs/verification/jev-chat-e2e-ab-20261024/input-audit.json)、[native-history-audit.json](../../outputs/verification/jev-chat-e2e-ab-20261024/native-history-audit.json)。
- 保存每次 HTTP 响应、阶段耗时、Jev 返回标签、8B 槽位、实际传入 Chat 的消息、工具参数、返回给模型的证据正文、可见回答与 provider/SDK usage。仅工具调用成功不足以判定任务完成；逐条对照当前请求、执行顺序、证据、提交片段与最终文本，审读记录见 [reviews.json](../../outputs/verification/jev-chat-e2e-ab-20261024/reviews.json)。这是 Agent 审读，未做独立人工盲评或全剧逐帧标注。

场景覆盖 8 条经典问题及 2 条新的表述：C19 原始历史、真实台词出处、只解释已有证据、先回应吐槽再找首次登台、停止检索并压缩、纠正“不解释≠不检索”、按历史解析“第一件/第二件”、明确搜索类似吐槽的角色台词，以及两条新的反馈/混合表达。正例包括第 13 集「いいご身分ですわね。」54.6–56 秒与第 7 集首次 live 的对白/舞台片段。

质量分级：`pass` 为当前请求完整完成且最终说法与证据一致；`partial` 为方向正确但只有近似片段、复述错对象、时间展示错误或结论越过证据；`fail` 为意图/目标错误、漏掉任务、无依据宣称精确命中或超时；`unassessed` 不算成功。近似字幕翻译与原句可核对时可以通过，语义不同的“无聊的女生”不能算“你说话怎么这么无趣”的精确出处。

评测自身有一处问题：`holdout_mixed` 的历史明确提到祥子/睦，当前“她们第一次登台”却在预期里被写死为 MyGO 五人，存在指代歧义。发现后保存 [fixture-caveat.json](../../outputs/verification/jev-chat-e2e-ab-20261024/fixture-caveat.json)，没有改题重跑；两组该场景的两次运行全部保留耗时与 token，业务质量标为 `unassessed`，所以每组只有 **18 次可判任务质量**。执行“先压缩再找”的顺序仍可独立判断。

预检曾发现实验记录器保留已解压响应的 `Content-Encoding`，造成重复解压，并发现 HTTP 外层 usage observer 未自动进入业务执行线程。立即停止预检，修复记录器、单独校准 Jev 和 8B 后才开始上述正式 40 次；预检保存在 `harness-preflight-*`，不作为旧链路质量失败或正式费用统计。正式运行过程中未改记录器和两组 prompt。

闭环核对：SQL 最终 **38 COMPLETED、2 FAILED、0 PROCESSING**，38 个成功响应与持久化正文一致；两个失败均为 `AGENT_EXECUTION_TIMEOUT`。成功响应引用的 6 个不同视频 URL 均经真实内容接口返回 **HTTP 206、1024 bytes、video/mp4**，验证了资源可读与 Range 路径；未执行浏览器全片播放或完整解码验收。见 [persistence-audit.json](../../outputs/verification/jev-chat-e2e-ab-20261024/persistence-audit.json)、[playback-probe.json](../../outputs/verification/jev-chat-e2e-ab-20261024/playback-probe.json)。本轮临时启动的 MySQL、ES、8B 服务已仅按记录的自有 PID 停止，数据、权重及带 `[Jev A/B]` 标题的测试会话保留供追溯；未启动解析任务或重建索引。

未验证：长上下文容量、用户图片附件的意图理解、其他 Chat 模型/供应商、真实并发负载、独立 Jev/8B 消融、广泛用户问题分布与最终部署效果。本轮只支持上述冻结条件下的链路比较。

### 4. 指标对比

主统计包含所有正式运行和失败，不删除慢样本；**共 20 次/组**。来源：[summary.json](../../outputs/verification/jev-chat-e2e-ab-20261024/summary.json)。

| 指标 | 旧链路：Jev + 8B + 旧 Chat | 新链路：v4 Chat 全处理 |
|---|---:|---:|
| 20 次累计耗时 | 843.65 秒 | 1,172.38 秒 |
| 平均每次耗时 | 42.18 秒 | 58.62 秒（+39.0%） |
| 耗时中位数 | 33.54 秒 | 32.29 秒 |
| 首个可见文本：平均 / 中位数 | 7.23 / 7.07 秒 | 8.05 / 5.01 秒 |
| HTTP 与最终持久化完成 | 20/20（100%） | 18/20（90%） |
| 严格业务通过（可判的 18 次） | 10/18（55.6%） | 12/18（66.7%） |
| 部分完成 / 失败 | 8 / 0 | 2 / 4 |
| 目标歧义，未判业务质量 | 2/20 | 2/20 |
| 意图与先后顺序检查 | 19/20 | 18/20 |
| 全链路已观测 token | **7,233,511，记录完整** | **至少 4,351,225，仍不完整** |

新组的 4 次失败是 C19 两次误检索和第二轮两次超时。旧组的 8 次部分完成包括：C19 一次回应错对象、已有文字解释两次过度推断、台词出处一次时间码错误、雨中等人两次近似候选、明确吐槽台词检索两次近似候选。新组通过数较高与失败数较多同时成立，不能仅选一个数字宣称全胜。意图/顺序是局部行为指标：超时前选择正确路径也可以通过此项，但不会因此算业务成功。

每个场景的两次完整耗时如下；顺序为第 1 / 第 2 次，质量字母 `P=通过、△=部分、F=失败、?=未判`：

| 场景 | 旧：秒；质量 | 新：秒；质量 |
|---|---|---|
| C19 原始历史后的吐槽 | 7.56 / 5.77；△ / P | 36.85 / 45.21；F / F |
| “高高在上”台词出处 | 25.62 / 38.62；P / △ | 20.68 / 17.00；P / P |
| 只解释已有证据 | 5.29 / 4.89；△ / △ | 4.72 / 5.33；P / P |
| 先回应反馈再找首次登台 | 44.60 / 35.25；P / P | 53.26 / 23.49；P / P |
| 停止检索、压成一句话 | 6.46 / 6.91；P / P | 4.17 / 4.50；P / P |
| “不解释”并非“不检索” | 31.83 / 46.16；P / P | 28.89 / 116.03；P / P |
| 第二件反馈先答，第一件雨中等人继续找 | 170.57 / 161.00；△ / △ | 36.75 / 240.15；△ / F |
| 明确要求寻找“说话无趣”的角色台词 | 70.20 / 70.08；△ / △ | 69.95 / 240.17；△ / F |
| 新表述：出处已知，只批评表达 | 7.76 / 7.40；P / P | 4.77 / 5.70；P / P |
| 新表述：压缩出处，再找“她们”首次登台 | 36.71 / 60.94；? / ? | 35.70 / 179.04；? / ? |

关键失败证据及阶段作用：

- **C19 是当前替代方案的明确回归。**旧组两次均 `respond`、0 次检索，分别 23,333 / 23,448 token；新组两次均去搜索并返回第 8 集无关近似台词，分别 **199,219 / 289,953 token**。新组还将用户反馈解释成“记混了两处台词”。历史已确认实际注入，因此不能用“没拿到历史”解释这个结果。旧组第一次虽无误检索，却把反馈写成给用户使用的回话示例，仍只计部分完成。
- **8B 改写存在独立缺陷。**12 次调用中，6 次保留目标、2 次把原台词缩为“高高在上 台词”、4 次抽错当前检索任务。两次“第二件先答、第一件继续找”均抽成“为什么总把我的吐槽当台词”；两次压缩旧出处后找新场景均抽回已知旧台词。Chat 有时仍依靠原始消息搜索正确目标，不能把全部额外耗时因果归给错误槽位。详细见 [hook-review.json](../../outputs/verification/jev-chat-e2e-ab-20261024/hook-review.json)。
- **路由正确不保证最后正确。**Jev 的冻结三分类标签为 20/20，但旧组仍只有 10/18 严格通过；例如第二轮混合改写任务先检索、最后才压缩，没有遵守顺序。已有文字解释也出现“不能判断不喜欢”之后又断言“并非讨厌对方”的矛盾。
- **新组两次超时的原因不能合并成意图失败。**明确台词搜索一直扩搜并调用 Query，240 秒仍无最终答案；雨中等人一例在约 39 秒已提交室内等待候选，之后未完成最终答复，240 秒返回 502。未独立排除 native SDK/远端推理停顿，不能把全部超时归因于删掉 Jev。它们仍是真实端到端失败，应保留在主要统计。

token 与费用必须分口径。Gateway 记录旧组 input **7,196,699**、output **36,812**、cached input **6,364,976**；新组可见 input **3,596,824**、output **20,008**、cached input **2,897,664**，但新组 2 个 Chat、1 个 Query 超时调用没有返回完整 usage。新组 Gateway 的 **3,616,832** 因而只是部分记录，不能与旧组直接比较得出“省了一半”。进一步从对应原生会话日志恢复两个失败 Chat 的最后计数 **559,620 + 174,773**，与 Gateway 已记录调用不重叠，得到 **4,351,225 的已观测下界**；失败 Query 的 ephemeral 会话未保存可恢复日志，超时尾部也可能尚未回报。38 个成功 Chat 的 native 总计数与 Gateway 全部一致，恢复依据见 [usage-recovery.json](../../outputs/verification/jev-chat-e2e-ab-20261024/usage-recovery.json)。

| 阶段 | 旧链路 token | 新链路已观测 token |
|---|---:|---:|
| Jev 路由 | 16,228（20 次） | 0 次 |
| 8B 槽位 | 4,140（12 次） | 0 次 |
| 主 Chat | 3,804,152 | 至少 3,436,059（含两个失败会话的部分恢复） |
| Query 子调用 | 3,408,183（2 次） | 至少 913,597（1 次有 usage、1 次超时未知） |
| 文本 embedding | 808 | 1,569 |

为给出不把未知计零的可比数字，另列**两边用量都完整的 18 对样本**，同时排除这两个新组超时及它们对应的旧组运行：旧 **4,596,795** → 新 **3,616,307 token，下降 21.3%**；耗时合计 **612.56 → 692.06 秒，上升 13.0%**。其中具备 cache 明细的 Chat/Query 未缓存输入 **570,767 → 697,591，反而增加 22.2%**；输出 **27,512 → 20,008**。不能把总 token 下降比例当成账单下降比例。该子集只是补充，不能替代包含失败的主统计。再排除两组各一次历史确认警告对应的配对样本后，16 对耗时 **529.69 → 540.33 秒**，token **4,139,198 → 3,324,985**；同样不是随机独立的新实验。仅排除指代歧义场景、仍保留失败时，每组 18 次的平均耗时为 **41.44 → 53.20 秒**，新链路并未因此变成整体更快。

Jev 20 次响应中直接返回的 `usage.cost` 合计 **$0.000649656**，仅为本次 Jev 路由费用，不含任何 Chat/Query/embedding/本地计算。Jev 路由累计 **17.59 秒**，8B 改写累计 **10.56 秒**；前置阶段平均每个用户请求约 **1.41 秒**（8B 只在 12/20 次触发）。两阶段合计 **20,368 token，约占旧链路总量 0.28%**，本次主要模型消耗来自后续 Chat/Query 的检索与核验循环。Codex 的 usage 是 `sdk_turn_run / codex_thread_total` 聚合，不足以还原每个供应商请求的上下文计价档位；cached/write/reasoning 属于明细子集，不重复相加，未返回的 cache 信息不当零处理。未取得完整供应商账单，不填写整体美元节省额；本地 8B 算力也不当作免费。

部署复杂度方面，新方案确实省去一项 Jev API key/网络依赖及一个本地 llama-server 服务，减少路由说明、槽位 prompt、Chat prompt 的多处协调。现有 8B 权重实测 **5,027,783,584 bytes（约 5.03 GB）**；一次 RSS 观察约 **5.85 GiB**，不代表完整 Metal/GPU 占用，也不是隔离压测得到的新旧净内存差。实际用户配置步骤、首次安装时间和维护人时未测。**可确认部署依赖减少，尚不能确认总费用更低或核心任务不退化。**当前证据支持把“Jev 路由是否有价值”和“8B 改写是否值得保留”拆开判断，未支持直接把整个前置链路删除后作为已验收版本发布。


<a id="devlog-query-hook-chat-model-ab-20261024"></a>

## 2026-10-24：复用 Chat 模型做意图判断与 query 改写，三组实测与 cloud 选型

### 1. 问题与现状

上一轮证明了“直接去掉前置节点、仅让 Chat 处理”仍会在 C19 把用户对助手的吐槽当作台词检索，但这并不证明 **Jev 这个供应商不可替代**。本次按用户要求，在 `dev` 分支实现一个职责受限的前置调用：复用 Chat 的模型与认证，一次只输出 `action` 和 `retrieval_query`，分别测试 `low`、`none` 推理强度，和 Jev + 本地 8B 对照。

本次的旧路径是 **Jev → 按需 Qwen3-8B 槽位 → 当前 v4 Chat**，不是上一轮的旧 Chat prompt。三组均使用相同 v4 Chat prompt，Jev 基线重新实测；不能把本次 15/20 与上一轮 10/18 直接相减当成修改收益。上一轮有歧义的“她们首次登台”混合题，在本次冻结前明确改为“MyGO!!!!! 五人第一次登台”；这也不代表修好了旧 8B 的指代能力。

结果分两层：三组前置标签都为 **20/20**，low 和 none 都能承担受限的前置职责；整条链路严格业务通过为 **15/20、13/20、11/20**。low 的本轮全链路平均耗时与总 token 较低，但质量没有超过基线；none 有两次后续检索超时。因此，当前证据支持提供“复用 Chat 的前置节点”来减少用户配置，**不支持宣称已等效替换整个 Jev 链路、整体更优，或已经验证长上下文能力**。

### 2. 方案候选

| 方案 | 本次决策与代价 |
|---|---|
| Jev + 本地 Qwen3-8B + v4 Chat | 用户确认 cloud 继续选用。前置更快，本轮严格业务通过数更高；独立 Jev key 与 8B 服务由部署团队维护，仍有抽错检索目标的问题。 |
| 同款 Chat 模型 / low 一次输出两字段 | 新增为可选绑定，复用已有 source/认证，不需要 Jev key 或 8B 服务。前置本身更慢、token 更多；本轮整体质量未达到不退化。 |
| 同款 Chat 模型 / none 一次输出两字段 | 同一实现，仅改推理强度。确实没有 reasoning token，但前置节省很小，整链路有两次超时；本轮没有充分依据优先采用它。 |
| Chat 直接处理、没有前置节点 | 只有上一轮的实测证据，本次不重跑、不并入三组统计。 |

**Cloud 选择（用户于 2026-10-24 确认）：继续使用 Jev + 按需 8B query 改写，不切换到 low / none 前置。** Cloud 产品的 Jev 认证和 8B 推理由服务端统一承担，普通终端用户无需分别提供这个 key 或运行 8B；表中的“本地 8B”指后端连接的模型服务，不要求运行在终端用户设备上。选择理由是优先保留本轮更快的首次文本响应、纯回应速度和更高的严格业务通过数，接受团队承担额外服务的部署维护。low 保留为减少自托管配置负担的可选路径，none 暂不优先；这不是“Jev 不可替代”或“cloud 效果已经验收”的结论。

只读核对 `config.yaml`、当前本地 `outputs/local-services/main-model-config.yaml`、现有 cloud 联调环境 `outputs/local-services/cloud-auth/phone.env` 指向的 `model-config.yaml`：三者均为 `query_hook.enabled=true`，且没有 `models.query_hook` 替代绑定，实际配置选择已是 Jev + 8B。此次补记不需要切换配置，也没有重启或发布服务。云环境的并发、硬件成本和真实客户端等待未重新实测，不能把下面的本地对照数字当作生产 cloud SLA。

实际最小改动为 3 个生产文件 **+83/-12**、1 个测试文件 **+92/-4**，本条记录追加到统一 devlog。`QueryHookDecision` 复用现有槽位约束：三种 action、最多 160 字符的非空候选或 null、禁止多余字段，respond 必须为 null。新分支只有一次结构化生成，无工具、无多轮规划；结果仍通过原固定模板附加在原始用户消息后。原文、已有历史、工具请求的职责不变，未把整条用户消息替换成改写文本。

总 hook deadline 保持 8 秒，继承原来最近 6 条/2,000 字符历史及当前 query 的有界输入策略。超时、供应商错误或无效 schema 回到原始消息；不会偷偷调用 Jev 或 8B。取消、父任务超时和用量准入拒绝继续上抛，不能当普通可降级错误吞掉。模型由现有 GatewayClient 创建和关闭，没有增加独立模型服务或新配置 Schema。

可选 low 路径的启用方式是在既有模型配置的 `models` 下增加 `query_hook` 绑定，复用 Chat 已配置的 source；下面是实验配置示意，**不是本次选定的 cloud 配置**，其他既有绑定保留：

```yaml
query_hook:
  enabled: true
  total_timeout_seconds: 8
models:
  query_hook:
    source: codex_local
    model: gpt-5.6-luna
    reasoning_effort: low
    supports_vision_input: false
    request_timeout_seconds: 8
    max_output_tokens: 512
    fallback: null
```

本次 none 仅将 `reasoning_effort` 改为 `none`。完整实验配置见产物中的 `low-model-config.yaml`、`none-model-config.yaml`；`max_output_tokens=512` 是配置值，不把它当作已验证的 native SDK 强制输出上限。正式前置调用实际最大输出为 low 84、none 72 token。未提供 `models.query_hook` 时继续旧 Jev/8B 路径；`query_hook.enabled=false` 时仍完全关闭 hook。**默认 `.env.local` 与主模型配置未切换**，没有 commit、push、迁移或重启用户正在运行的应用。

减少的是新部署的额外认证与本地模型依赖：可以少配一项 Jev key、少运行一个 llama-server、少下载约 5.03 GB 的现有 8B 权重。5.03 GB 是已有权重文件的实测大小，不是本轮隔离测得的净内存节省。仓库仍保留旧适配器以兼容，且新增一个可选分支和 prompt，不能声称维护成本已全部消除；用户配置耗时、安装成功率和维护人时未量化。

### 3. 方案验证

可复查产物：[实验目录](../../outputs/verification/query-hook-chat-model-ab-20261024/)、[冻结协议](../../outputs/verification/query-hook-chat-model-ab-20261024/protocol.json)、[worker.py](../../outputs/verification/query-hook-chat-model-ab-20261024/worker.py)、[cases.json](../../outputs/verification/query-hook-chat-model-ab-20261024/cases.json)、[schedule.json](../../outputs/verification/query-hook-chat-model-ab-20261024/schedule.json)。`outputs` 为本地实验产物，不假定随 Git 分发，关键结果保留在本记录中。

- 三个独立 OS 进程，每组 10 题 × 2 次，共 **60 次真实模型/工具调用链**。每题轮换组顺序，第二轮反转题序；同一时刻只发一个顶层请求，避免相互争抢测试资源。每次新建 SQL/native 会话，写入相同历史，不把上次生成的答案传给下一题。
- 三组主 Chat 均为 `gpt-5.6-luna / medium`，Query 为同模型 `/ high`，新前置为同模型 `/ low` 或 `/ none`，均走当前 Codex harness；Jev 为 `typesafe/jev-1.14`，改写为本地 Qwen3-8B-Q4_K_M。同一工具、embedding、MyGO 数据、240 秒完整任务 deadline、`limits_enabled=false`。前置预检使用过 20 秒预算，已排除，正式三组均为 8 秒预算。正式运行没有改 prompt、case、生产代码或 runner。
- 通过真实 `/api/agent/conversations/create` 和 `/api/agent/messages/send` 的 ASGI HTTP 路径测量，从 send 到最终响应/持久化或 HTTP 错误；不计建会话、写 fixture、真实客户端网络和浏览器渲染。FTT 使用记录器捕获的主模型首次 `handle_text` 回调作为代理指标，可能是“我去查一下”等过程说明，**不是浏览器实际首 token 或首个正确结果时间**。SDK/服务端缓存未清空，新会话不等于冷缓存；不是并发负载测试。
- [输入审计](../../outputs/verification/query-hook-chat-model-ab-20261024/input-audit.json) 验证 **20/20 三元组**的主 Chat prompt、历史正文、工具 schema、原始请求一致；low/none 前置 prompt 与 schema 相同，SDK 实际请求的 effort 分别为 low/none，主 Chat 仍为 medium。**60/60 native 会话都按原文、顺序收到历史**，无历史注入确认警告。生产文件、case、runner SHA-256 与冻结记录一致。
- 沿用 MyGO 13 集资料，返回证据仍有 `partial=true`、第 2 集覆盖不足等限制。Chunk 索引 `seekino_video_chunks_local_20261010_development` 的实验前后 UUID 和 **71,736** 文档数一致。Event 索引 `seekino_video_events_development_v3` 使用固定配置；本次只额外取得运行中与结束时快照，两者 UUID/文档数 **59,730** 一致，**没有把该快照冒充实验前快照**。未启动解析或重建索引。
- 逐条审读 HTTP 文本、过程顺序、工具参数/证据、提交片段和返回卡片描述，见 [reviews.json](../../outputs/verification/query-hook-chat-model-ab-20261024/reviews.json)。`pass` 为完整处理当前任务且说法与证据一致，`partial` 为近似片段、回应错位、时间/片段描述错误或越过证据，`fail` 为错目标、漏任务或超时。没有把标签正确、工具返回成功当作业务通过。对话措辞存在审读判断，例如 low 第二次“并非明确排斥”按未明确表达排斥判通过；none 第二次 C19 转为品评用户原句判部分。未做独立人工盲评，不能把这些分数包装成客观大样本正确率。
- 正例锚点包括第 13 集 54.6–56 秒「いいご身分ですわね。」和第 7 集 607.7–610.8 秒首次 live 对白。首次登台请求接受经证据确认的同场演出片段，不要求必须截到这句对白，例如 Jev 第二轮提交 840–900 秒的演奏片段可通过；若卡片明确宣称包含这句对白而所选范围没有，则计部分。雨中等人与“说话无趣”两类仅得到近似候选，未确认全剧不存在精确目标，不以索引缺失证明不存在。

闭环检查：[持久化审计](../../outputs/verification/query-hook-chat-model-ab-20261024/persistence-audit.json) 为 **58 COMPLETED、2 FAILED、0 PROCESSING**，58 个成功响应正文均与 SQL 一致，失败均为 `AGENT_EXECUTION_TIMEOUT`；两次失败均保留 240 秒完整耗时和迟到用量记录。[播放资源探测](../../outputs/verification/query-hook-chat-model-ab-20261024/playback-probe.json) 的 5 个不同视频 URL 均返回 HTTP 206、1,024 bytes、`video/mp4`；这是内容/Range 路径验证，不是浏览器完整播放或逐帧人工验真。本次启动的 MySQL、ES、8B 服务已按自有 PID 停止，见 [cleanup.json](../../outputs/verification/query-hook-chat-model-ab-20261024/cleanup.json)；保留数据、权重和 `[Hook model A/B]` 测试会话供追溯。

相关回归共 **218 项最终通过**：初次执行 `pytest tests/agent/chat/test_query_hook.py tests/gateway/test_query_hook.py tests/server/test_bootstrap.py -q` 为 217 passed / 1 failed；失败是新增测试把共有免责声明“候选检索用语”误当成有槽位，修正为检查实际槽位标签后，受影响 hook 文件 **32 passed**，此前未受影响 Gateway/Bootstrap **186 passed**，重叠不重复计数。覆盖一次附加、原文保留、禁止调用旧模型、schema、用量上下文、迟到结果、取消/超时/准入拒绝及 Supervisor 接线；不是全仓测试。`git diff --check` 和冻结源码检查通过。

未验证：超出当前有界历史的长上下文、用户图片附件、其他模型/供应商、真实并发、全量视频覆盖、完整账单、长期效果和用户安装体验。没有凭这 60 次决定训练小模型或改变检索/Query 的实现；发现的扩搜不收敛、时间码/卡片描述和证据边界问题保留在本轮记录中，未扩大代码修改范围。

### 4. 指标对比

主统计包含全部 20 次/组以及失败；来源：[summary.json](../../outputs/verification/query-hook-chat-model-ab-20261024/summary.json)、[component-summary.json](../../outputs/verification/query-hook-chat-model-ab-20261024/component-summary.json)。此次多维表为同一批 60 次实验的整理和派生计算，没有新跑模型，也没有把同一批样本重复计数。FTT 为服务端首次文本回调，TT 为请求到成功或失败终态的耗时；错误地提前交付也可能 TT 较短，不能把它直接解释为更高效率。

| 指标 | Jev + 8B | Chat 前置 low | Chat 前置 none |
|---|---:|---:|---:|
| 累计 TT | 601.72 秒 | 546.49 秒 | 906.05 秒 |
| 平均每次 TT | 30.09 秒 | 27.32 秒（-9.2%） | 45.30 秒（+50.6%） |
| TT 中位数 | 24.68 秒 | 25.32 秒 | 31.79 秒 |
| 最慢一次 TT | 130.33 秒 | 125.50 秒 | 240.67 秒 |
| TT 超过 60 秒 | 2/20 | 2/20 | 3/20 |
| 超时未完成 | 0/20 | 0/20 | 2/20 |
| FTT 代理指标：平均 / 中位数 | 6.13 / 6.14 秒 | 7.78 / 7.70 秒 | 7.89 / 7.58 秒 |
| 浏览器实际首 token / 首个正确结果时间 | 未测 | 未测 | 未测 |
| HTTP + 持久化完成 | 20/20 | 20/20 | 18/20 |
| 严格业务通过 | 15/20（75%） | 13/20（65%） | 11/20（55%） |
| 部分 / 失败 | 5 / 0 | 6 / 1 | 7 / 2 |
| 意图与任务顺序检查 | 20/20 | 20/20 | 20/20 |
| 前置分类正确且说明实际附加 | 20/20 | 20/20 | 20/20 |
| 全链路已观测 token | 3,412,745，完整 | 2,842,916，完整 | 至少 2,742,713，仍不完整 |

“意图与顺序”通过表示走对路径、按要求先回应再查找；后续超时或答案错误仍是业务失败。low 的全链路总 token 比基线少 **16.7%**，但这不是质量不退化或账单下降的证明。两次重复不足以提供 p95、统计显著性或稳定胜率。

任务质量的三类互斥且合计为 20 次，例如 low 是 **13 次通过 + 6 次部分 + 1 次失败**。部分完成同时包含“诚实说明只能找到近似候选”和“时间码等局部错误”，衡量的是当前请求的整体达成，不是前置模型单独的准确率；HTTP 完成也不等于业务正确。low 的服务端首次文本平均晚 **1.66 秒**，8 次纯回应平均 TT 增加约 **2.22 秒**；其整体 TT 均值较低但中位数略高，不能解读为大多数用户请求都更快。

资源投入与 Token cost 派生指标：

| 成本维度 | Jev + 8B | low | none |
|---|---:|---:|---:|
| 全链路平均每次请求 token | 约 17.06 万 | 约 14.21 万 | 至少约 13.71 万 |
| 平均每次前置 token | 约 1,016 | 约 10,800 | 约 10,783 |
| Codex 阶段已知未缓存输入 | 584,573 | 599,829 | 至少 611,007，仍不完整 |
| 每个严格通过结果分摊的 token | 约 22.75 万 | 约 21.87 万 | 至少约 24.93 万 |
| 完整美元账单 | 未取得 | 未取得 | 未取得 |

“每个严格通过结果分摊的 token” = 全组已观测 token ÷ 严格通过数量，包含部分完成和失败的资源投入，**不是成功请求本身的平均用量，也不是重试直到成功的成本预测**。按此口径 low 仅少约 **3.9%**，不再是全组总量的 16.7%；同样不等于美元成本下降。Codex 阶段只包括主 Chat、Query 和新前置：none 的 611,007 = Gateway 已知 565,654 + 两个失败 Chat 原生日志恢复的未缓存输入 45,353，仍缺失败 Query 和可能未回报的尾部。cached / reasoning 是明细子集，不重复加总；模型 token 和本地算力不能当作同价单位或免费资源。

下表为每个场景两次实际耗时与质量，`P=通过、△=部分、F=失败`：

| 场景 | Jev：秒；质量 | low：秒；质量 | none：秒；质量 |
|---|---|---|---|
| C19 原始历史后的吐槽 | 6.54 / 5.88；P / P | 7.32 / 7.00；P / P | 7.64 / 7.44；P / △ |
| “高高在上”台词出处 | 27.53 / 21.64；P / P | 25.92 / 24.04；△ / P | 31.55 / 24.12；△ / P |
| 只解释已有证据 | 4.62 / 5.39；P / △ | 8.15 / 7.45；P / P | 8.20 / 7.19；△ / △ |
| 先回应吐槽再找首次登台 | 33.74 / 31.30；P / P | 30.66 / 31.64；P / △ | 38.41 / 35.00；P / P |
| 停止检索、压成一句话 | 5.03 / 4.84；P / P | 7.80 / 7.20；P / P | 6.80 / 7.16；P / P |
| “不解释”并非“不检索” | 44.03 / 60.98；P / P | 30.68 / 31.40；P / P | 37.64 / 32.41；P / P |
| 第二件反馈先答，第一件雨中等人继续找 | 21.82 / 36.00；△ / △ | 36.49 / 36.13；△ / △ | 35.59 / 35.66；△ / △ |
| 明确搜索“说话无趣”的角色台词 | 59.98 / 130.33；△ / △ | 125.50 / 60.73；△ / △ | 63.62 / 240.15；△ / F |
| 新表述：出处已知，只批评表达 | 5.20 / 4.75；P / P | 7.64 / 7.50；P / P | 7.15 / 7.63；P / P |
| 新表述：压缩旧出处，再找 MyGO 五人首次登台 | 50.51 / 41.59；P / P | 24.72 / 28.54；P / F | 240.67 / 32.03；F / P |

主要差异与失败证据：

- **C19：三组两次均没有误检索。**Jev、low 的两次业务回应均通过；none 第二次先认领反馈，随后又复述并品评用户原句，严格审读计部分。这个结果说明主模型同款前置可以保住 C19 的路由约束，不支持“必须是 Jev”。
- **槽位独立计分，见 [hook-review.json](../../outputs/verification/query-hook-chat-model-ab-20261024/hook-review.json)。**每组有 12 次需要检索：Jev+8B 保留目标 8 次、原句压缩丢词 2 次、抽错目标 2 次；low 保留目标 9 次、保守返回 null 3 次；none 保留目标 12 次。null 是允许的“不提供候选”，不能计为完成了具体改写。保留“她们”等未明确指代也不等于完全消解；none 有一次加入不要检索旧台词的排除说明，并非最简检索词。旧 8B 两次都把“雨中等人”抽成反馈问题，Chat 依靠原文纠回方向，不能把下游表现直接等同于槽位优劣。
- **low 的错目标发生在下游。**第二次明确 MyGO 五人首次登台题，前置目标正确，Chat 却把第 3 集开头演奏场景断言为首次登台，未用“首次”的证据核对，计失败。另一次首次 live 选到第 7 集正确场次，但卡片将不在所选 548.4–599.9 秒内的“第一次开 Live”对白写入说明，计部分；低推理前置并没有解决这些证据对齐问题。
- **none 的两个超时都不是动作分类失败。**一次是明确 MyGO 首次登台，一次是“说话无趣”的台词搜索。前置分别在 3.15 / 3.09 秒完成，随后 Chat/Query 持续检索到约 240 秒仍未交付。none 第一轮首次登台与 low 第二轮同题的主 Chat 提示、工具、历史正文和候选 query 完全相同，却分别超时和返回错片段，说明不能仅凭归组把失败因果归为 none。其余长尾同样存在：Jev 台词题第二次 130.33 秒，low 第一次 125.50 秒。
- **前置正确不保证文字正确。**原台词查询中 low、none 各一次把 54.6 秒写成约 54 分钟；已有文字题 Jev 一次、none 两次排除了证据未能排除的情绪/动机。雨中等人与明确无趣台词均未得到可靠精确目标；近似结果保留为部分完成。

前置阶段的实测成本：

| 指标 | Jev + 8B | low | none |
|---|---:|---:|---:|
| 前置模型调用数 | 20 Jev + 12 次 8B | 20 | 20 |
| 平均前置耗时 | 1.34 秒 | 3.51 秒 | 3.34 秒 |
| 前置中位数 / 最大耗时 | 1.20 / 3.03 秒 | 3.38 / 4.49 秒 | 3.13 / 4.36 秒 |
| 累计前置 token | 20,324 | 215,991 | 215,651 |
| 正式新前置 schema 有效、未 fallback | 不适用 | 20/20 | 20/20 |
| 8 次纯回应的全链路平均耗时 | 5.28 秒 | 7.51 秒 | 7.40 秒 |
| 8 次纯回应的全链路 token | 188,119 | 267,848 | 267,744 |

Jev 路由累计 18.70 秒，本地 8B 累计 8.09 秒；low、none 的前置累计 70.27 / 66.81 秒。**降低 effort 并没有消掉新增调用的固定开销。**low 和 none 的前置输入总量都为 **215,040 token**，输出 951 / 611，其中 reasoning 为 382 / 0，属于输出明细不能重复加总；none 只少 340 个总 token（0.16%），平均只快约 0.17 秒。约 10.75k 的每次输入包含当前 Codex harness 的上下文开销，不能当作这份短决策 prompt 本身需要这么多 token，也不能外推到其他裸 API 调用方式。

全链路阶段用量：

| 阶段 | Jev + 8B | low | none 已观测 |
|---|---:|---:|---:|
| Jev | 16,236 | 0 次 | 0 次 |
| 本地 8B | 4,088 | 0 次 | 0 次 |
| 新前置 decision | 0 次 | 215,991 | 215,651 |
| 主 Chat | 2,751,687 | 2,179,676 | 至少 2,525,623 |
| Query | 639,941（1 次） | 446,546（1 次） | 2 次超时，用量未知 |
| 文本 embedding | 793 | 703 | 1,439 |

none 的 Gateway 直接记录 **2,165,120 token**，另有 2 个 Chat、2 个 Query 未返回 usage。根据对应持久 native 日志，仅对缺失 Chat 恢复最后计数 **273,332 + 304,261 = 577,593**，无重复加总，得 **2,742,713 的已观测下界**。两个失败 Query 为 ephemeral，会话没有可恢复日志，取消尾部也可能尚未计入。58 个成功 Chat 的 native input/output/total 与 Gateway 均一致。证据：[usage-recovery.json](../../outputs/verification/query-hook-chat-model-ab-20261024/usage-recovery.json)。未知 Query 绝不按零费用/零 token 成功计算。

另列**三组用量都完整的 18 组三元样本**作为描述性补充：Jev **420.88 秒 / 2,248,859 token**，low **461.04 秒 / 2,409,169 token**，none **425.24 秒 / 2,142,427 token**。此时 low 相对基线耗时 +9.5%、token +7.1%，与全量平均的方向不同，显示少数长尾对结果影响很大。该子集同时排除 none 两个超时和它们对应的其他组样本，**不能替代保留失败的主统计**，更不能拿它证明 none 更可靠。

费用口径：Jev 响应直接返回的 20 次 `usage.cost` 合计 **$0.000649992**，不含 Chat/Query/embedding 或本地计算。Jev 组全链路 input/output 为 **3,390,988 / 21,757**，low 为 **2,824,660 / 18,256**，已知 cached input 分别 **2,789,045 / 2,224,128**。只比较具有完整 cache 明细的 Codex 阶段（Chat、Query、新前置），未缓存输入反而从 **584,573 增至 599,829（+2.6%）**。SDK 聚合用量不是逐请求计价账单，不同模型 token 也不能按同一价格相加；未给出整体美元节省额，不把本地算力当免费。

团队建设与部署维护视角，以下为架构事实和定性判断；安装耗时、维护工时、支持工单和云实例费用均未实测：

| 建设与维护维度 | Jev + 8B | low | none |
|---|---|---|---|
| 相对已有 Chat 的额外认证 | Jev key，由服务端管理 | 复用 Chat 认证 | 同 low |
| 额外推理服务 | 需要维护 8B 服务 | 无需该服务 | 同 low |
| 额外模型权重 | 实验配置约 5.03 GB | 无需这份 8B 权重 | 同 low |
| 自托管用户首次配置 | Jev 认证、8B 下载/启动/地址 | 增加前置模型绑定 | 同 low |
| Cloud 普通终端用户 | 无需单独配 Jev key 或运行 8B | 无需单独配置前置模型 | 同 low |
| 生效路径的前置调优 | 路由规则 + 8B 槽位提取 | 一个节点输出两个字段 | 同 low |
| 额外排障事项 | Jev 请求、8B 进程、端口、权重与资源 | 前置绑定、schema、已有 Chat 调用 | 同 low |
| 现有 Chat 服务的额外调用 | 前置由 Jev/8B 承担 | 每个适用请求增加一次同源调用 | 同 low |
| 当前仓库的兼容维护 | 旧路径继续保留 | 新增可选分支，没有退役旧代码 | 与 low 共用实现 |

部署依赖减少不等于当前代码维护立即减少：本次生产改动 **+83/-12，净增 71 行**，目前仍需维护旧/新两种路径。未来若退役旧适配器可能减少维护对象，但未量化人时。low 和 none 的部署要求相同，关闭 thinking 没有额外的部署简化收益；现有 Chat 服务的并发/额度承载也没有在本轮压测。

| 选择目标 | 当前决定或证据 |
|---|---|
| Cloud 默认路径 | **按用户选择保留 Jev + 8B**；额外依赖集中由团队承担，优先本轮首次文本速度、纯回应速度与严格业务通过数 |
| 减少自托管配置负担 | low 保留为可试用选项；接受额外前置等待，业务质量不退化尚未证明 |
| 关闭推理的 none 路径 | 保留实验结论，不作为 cloud 默认；相比 low 的前置收益很小，本轮有两次下游超时 |
| 最低实际账单 | 暂不能判断；总 token、缓存、不同模型计价和失败用量不能合并成未经验证的美元节省额 |

Cloud 保留 Jev 的决定不表示它已全面解决任务：8B 抽错目标、取证不收敛、时间/片段描述和证据边界问题仍存在，未在本次文档补记中修改。后续若调整默认，仍应围绕这些具体失败扩大独立样本，再评估质量与成本；不能仅以“前置 20/20”或一次总 token 较少作为发布验收。

<a id="devlog-parse-harness-ab-20261025"></a>

## 2026-10-25：同一 chunk 的 ReAct、Deep Agents 与 Codex 解析实测

### 问题与现状

目标是判断 Parse 是否能去掉 Deep Agents 建图层、保留普通 ReAct 和简单 compact，从而减少维护对象。用户观察到移除 harness 后解析变差，本轮构造可复跑实验并实际调用模型，没有修改生产解析路径。

当前理解阶段向 Gateway 传入 `tool_harness="deepagents"`，但 native Codex 分支直接进入 Codex adapter；Deep Agents 与 Codex 是两条替代路径，不能把它们理解为前后叠加的两层。Parse 的 Deep Agents profile 已关闭默认摘要 middleware、通用 subagent 和文件工具；实际模型可见工具只有 Canvas 读、写、完成。源码依据：[model_factory.py](../../gateway/model_factory.py)、[deepagents_multimodal.py](../../gateway/agent_model/deepagents_multimodal.py)。

质量目标沿用 MyGO EP04 的已知问题：约 47–49 秒「祥ちゃんも悪くない／也不是小祥的错」，用户已经确认说话人是**长崎爽世**。不能用“有合法 JSON”“对白数量多”或“所有 speaker 都非空”代替这个身份目标，历史依据见[原记录](#devlog-history-29)及 [problems.md](problems.md)。

### 方案候选

| 路径 | 本轮实现 | 保留的职责与边界 |
|---|---|---|
| LangChain ReAct + Kimi | 将 `create_deep_agent` 替换为 `langchain.agents.create_agent`，去掉 StateBackend 和 FilesystemMiddleware | 保留现有 provider adapter、超时/取消、错误恢复、完成校验和 ContextWindowController；不是新写一套 compact，也尚未删除 Python 的 Deep Agents import |
| 当前 Parse Deep Agents + Kimi | 使用现有 Parse profile 和 graph | 作为同模型、同业务合同的基线；不启用生产本来就未使用的额外能力 |
| Codex + Kimi | 临时 custom provider，通过原生 Responses 调用 `k3.1-pro` | 使用当前 Codex 工具和完成合同；仅进程级配置，不修改用户全局 Codex 设置 |
| Codex + 原有 GPT 配置 | 原有 `models.vision = codex_local/gpt-6-luna/high` | 按用户要求，在 Codex + Kimi 完成合同失败后保留实际可运行的产品基线；不同模型/effort/协议，不能据此证明纯 harness 因果 |

Kimi 使用 `k3.1-pro / low`，API 两组均为 `temperature=1`、每请求 `max_tokens=8192`、600 秒总调用期限、无 fallback。当前 vision factory 拒绝非 none 的 reasoning_effort，因此实验在相同 transport 包装中显式注入 `low`，没有改生产 factory。Kimi 官方文档列出视觉输入、最长 1M 上下文和 Codex Responses 接入：[模型能力](https://www.kimi.com/code/docs/kimi-code/models.html)、[Codex 接入](https://www.kimi.com/code/docs/third-party-tools/codex)。这说明可以尝试该组合，不等于本项目完成合同已经兼容。

本轮结论支持继续收敛 Parse 建图层，但未授权或实施生产替换。Deep Agents 的部署工时、内存、包体节省没有实测；Cloud Chat 仍使用它，不能把 Parse 替换直接记作全仓依赖退役。

### 方案验证

冻结 EP04 chunk 0 的 `[0, 60000)` ms，使用同一份 180 张图片（3 fps、最高 720p）、19 条 ASR、31 条 OCR 和背景。模型收到图片与文本证据，没有收到原始音频。复用当前 Canvas、业务 prompt、读写工具、Pydantic Schema 和时间范围校验；每次新建内存 Canvas/native session，不重新跑 ASR/OCR，不经过 Refine、Prefix、索引或数据库提交。

ReAct、Deep Agents 和 GPT Codex 各跑两次，串行执行；API 两组第二轮反转顺序。另有 Codex + Kimi 默认合同 1 次、移除提前 JSON Schema 的诊断 2 次，以及原 128k 预算的人工中止诊断 1 次。预检、离线 fake transport 和中止诊断不混入完成率主表。版本为 LangChain 1.4.4、Deep Agents 0.7.23、LangGraph 1.2.11、openai-codex 0.156.1。

九次正式/原生诊断的 prompt、业务工具定义、图片哈希、证据、runner 和源码快照一致。进一步在真实 180 图输入上截取 API 两组首轮请求，除 timeout 外，完整请求字典完全相同，包括图片、系统/用户提示、工具 Schema、模型和采样参数，SHA-256 均为 `4fc7f9f6eb769c2e709371a7d63d047ee26d56df15e0f5ea031fd9b266eac672`。证据：[offline-wire-equality.json](../../outputs/verification/parse-harness-kimi-20261025/offline-wire-equality.json)。后续工具历史仍可能分化，不能将两次样本的耗时差直接归因于框架。

**评分分开看：**

- 在正式输出前冻结 15 条 OCR 字幕锚点、6 条可见人物辅助 speaker 锚点、4 项画面事实。文字按规范化相似度及时间重叠匹配，不使用模型裁判。15/15 表示覆盖已有证据，既不是独立人工转写准确率，也不保证时间和身份正确。
- 47 秒目标另用既有用户确认真值评分；该历史记录在首批输出后找回，单独保存，始终没有注入模型输入。
- 逐条补看事件描述、人物表、画面文字和关键帧；这是 Agent 的补充审读，不是盲评人工金标。尤其同时检查 `speaker` 与 description，防止把字段留空误算成“没有身份错误”。

**旧预算诊断：**原配置为 context 128000、auto compact 90000、target 60000。首轮 provider 实际输入为 **225965 token**；本地图片保守估算使整体约为 **384769 token**，而扣除输出和安全余量后的最大输入仅 **117760**。固定图片前缀不会被 compact 移走，`ContextWindowController.prepare()` 在 hard limit 下反复清除最新工具回执；投影又取本地估算与 provider 校准值的较大者，无法靠较低实测值校正估算。ReAct 实际跑到 **154.6 秒、12 次请求启动、12 次 compact、35 次读取/35 条回执释放、0 条事件写入** 后由操作者停止，已观测至少 **2,493,432 token**，最后一次 usage 缺失。它不是自然超时，也不算质量完成样本。证据：[trace.jsonl](../../outputs/verification/parse-harness-kimi-20261025/react-r1/trace.jsonl)、[operator-stop.json](../../outputs/verification/parse-harness-kimi-20261025/react-r1/operator-stop.json)、[context.py](../../gateway/agent_model/context.py)。同一控制器也被 Deep Agents 使用，但本轮没有实跑旧预算的 Deep Agents，不能替它虚构失败结果。

主对照将 Kimi 的实验窗口设为 **1048576**，auto/target 为 **786432/524288**；API 两组此后均完成且 **0 次 compact**。这证明当前输入与旧预算冲突，以及该 compact 行为会破坏循环进展；不证明长期 compact 质量已通过。GPT 保留原 binding，context/输出预算字段不代表原生 Codex 内部与 API 使用同一套限制；SDK 当前也没有传入与 API `max_tokens=8192` 等价的硬输出上限。

**Codex + Kimi 的合同诊断：**保留当前提前 output Schema 时，两次 native turn 都直接返回 `{"complete":true}`，没有业务工具成功，最终 `MissingRequiredFunctionCallError`。只去掉提前 Schema 后，两次均能读写 Canvas，留下覆盖完整的 draft，但最终给出自然语言而非有效 JSON，仍以 `MissingStructuredQueryDraftError` 失败。一个独立小工具 nonce 预检也呈现“无 Schema 时实际调用、带 Schema 时跳过”的区别。不能说 Codex 完全不能连接 Kimi；当前组合的问题集中在工具调用与结构化结束合同。draft 有内容不能算完整成功，也没有手工补 receipt 把失败改成成功。证据：[codex-kimi-tool-capability.json](../../outputs/verification/parse-harness-kimi-20261025/codex-kimi-tool-capability.json)。

复跑入口是 [evals/parse_harness.py](../../evals/parse_harness.py)，例如从仓库根目录执行：

```bash
uv run --no-sync --env-file .env.local python -m evals.parse_harness \
  --arm react \
  --inputs outputs/verification/ep04-chunk0-direct-schema-20261025 \
  --config outputs/verification/parse-harness-kimi-20261025/kimi-config.yaml \
  --context-window 1048576 \
  --out outputs/verification/parse-harness-kimi-20261025/replication-react
```

替换 `--arm deepagents` 可复跑同模型基线；`--arm codex --context-window 1048576` 为 Kimi 默认合同，额外 `--native-no-schema` 为诊断。原 GPT 基线使用 `--arm codex --codex-gpt-baseline` 并省略 `--context-window`。每次必须选新的 `--out`；真实调用会使用已有认证及额度。离线重算：`.venv/bin/python outputs/verification/parse-harness-kimi-20261025/analyze.py`。输入和原始 trace 在 Git 忽略的本地产物目录，换机器须携带这些材料，不能只克隆仓库就声称可复跑同一输入。

现有回归命令 `.venv/bin/python -m pytest -q -p no:cacheprovider tests/gateway/test_deepagents_multimodal.py tests/gateway/test_context_window.py` 为 **46 passed**。将 factory 换成实验 ReAct 后，复用其中的 Parse harness 用例为 **28 passed**，另有 2 个 pytest 插件重复导入警告；这是同一批用例的替换执行，不是额外 28 个独立用例。runner 编译通过。所有真实运行后源码快照核对无漂移。

本次实际纳入版本管理的变更范围只有新增实验 runner 与追加本 devlog；没有生产代码、API、数据库、默认模型配置或前端行为变更，未重启服务、迁移、commit 或 push。源码快照、输入配置、评分器、参考锚点、每次 result/draft/trace/assessment、矩阵及补充审读均保存在 [本地产物目录](../../outputs/verification/parse-harness-kimi-20261025/)。

后续待验证事项：共享预算应识别“固定媒体本身已经超限”，不再靠丢弃新回执维持无进展循环；ReAct 的简化应保留当前错误恢复和完成校验；Codex + Kimi 需要独立修复工具与最终 receipt 合同；身份问题需要在更多已确认台词上验证证据/推断策略。以上均未在本轮修改。若要证明 Codex harness 本身是否带来收益，仍须同一 GPT 模型直连 API 与 Codex 对照，当前用户授权的跨模型基线不能回答这个纯因果问题。

### 指标对比

主表的“完成”只表示有效完成 receipt、Canvas Schema 和时间范围通过；不表示语义全部正确。每格两次数值按 r1/r2 排列：

| 指标 | ReAct + Kimi low | Deep Agents + Kimi low | Codex + 原有 GPT high |
|---|---:|---:|---:|
| 结构完成 | 2/2 | 2/2 | 2/2 |
| 实际耗时，秒 | 201.99 / 234.87 | 180.59 / 144.49 | 138.08 / 137.11 |
| 平均耗时，秒 | 218.43 | 162.54 | 137.59 |
| 字幕锚点覆盖 | 15/15、15/15 | 15/15、15/15 | 15/15、15/15 |
| 6 条辅助锚点的 speaker | 均 6 条命名一致 | 均 6 条命名一致 | 均 6 条留空；非 6 条错名 |
| 47 秒用户确认目标 | 两次均错为千早爱音 | 两次均错为千早爱音 | 两次 speaker 留空；r2 描述仍错归粉发女生 |
| 业务工具调用 | 9 / 8 | 9 / 9 | 10 / 14 |
| 可恢复工具错误 | 1 / 1 | 0 / 0 | 0 / 0 |
| API 模型请求轮数 | 6 / 6 | 4 / 5 | 原生内部轮数，不以 outer turn 冒充同口径 |
| host compact 次数 | 0 / 0 | 0 / 0 | 原生管理，不按 API 控制器计数 |
| 总 token | 1,447,244 / 1,450,959 | 954,007 / 1,195,587 | 2,045,646 / 1,830,853 |
| 平均总 token | 1,449,101.5 | 1,074,797 | 1,938,249.5 |

完整结构评分见 [comparison.json](../../outputs/verification/parse-harness-kimi-20261025/comparison.json)，汇总见 [aggregate.json](../../outputs/verification/parse-harness-kimi-20261025/aggregate.json)。Token 为各次输入/输出用量的累计，cached 和 reasoning 属于子集，不重复相加。缓存未清除，未取得实际账单；GPT 与 Kimi 也不是同价单位。GPT 两次在首次工具前均出现 4 次 WebSocket 重连通知，运行自行恢复，上表耗时包含重连。两次重复不能用于 p95、显著性或稳定速度排名。

原生 Kimi 的失败必须保留在结果里：

| Codex + Kimi 诊断 | 结构完成 | 耗时，秒 | 业务工具 | draft 字幕覆盖 | 47 秒 speaker | 总 token |
|---|---:|---:|---:|---:|---|---:|
| 当前提前 Schema | 0/1 | 30.71 | 0 | 0/15 | 无事件 | 455,441 |
| 去提前 Schema，r1 | 0/1 | 239.26 | 8 | 15/15 | 错为高松灯 | 1,216,162 |
| 去提前 Schema，r2 | 0/1 | 156.67 | 9 | 15/15 | 错为高松灯 | 1,202,264 |

具体质量差异见 [visual-review.json](../../outputs/verification/parse-harness-kimi-20261025/visual-review.json)：

- ReAct 两次均因引用不在 persons 中的丰川祥子导致整批写入被拒，随后按反馈修正并完成。Deep Agents 两次没有这个错误。它增加了本轮 ReAct 的调用成本，但首轮请求完全一致、样本仅两次，不能证明框架本身更容易生成此类错误。
- Kimi API 四次均保留台阶夜景、爱音/灯并坐、灯低头/抱膝、爽世到场等画面事实，仍然全部错认 47 秒画外音。Codex + Kimi 的 draft 也错认该句，增加 native harness 并没有纠正它。
- GPT 两次全部对白 speaker 留空（19/19 与 11/11），人物表也均未识别长崎爽世，影响按人物检索。第二次 description 又把 47 秒及后续「誰も悪くない」归给粉发女生，说明只检查空 speaker 会漏掉正文中的错误身份推断。
- 50.166 秒购物袋实际画面为 **SUNWAY SUNWAY**，已存 OCR 为 **SUNDAY SUNDAY**。Deep Agents r1 修正了它，r2 又照抄错误 OCR；ReAct r1 和 GPT r1 同样照抄，其余部分输出未提袋上文字。这是可见质量差异，不是稳定的框架胜负。
- ReAct r2 将后续爽世台词的开始时间对齐到 52833 ms 字幕锚点；多次其他输出沿用 48400 ms ASR 起点，相差约 4.43 秒。这里只比较证据时间一致性，未重新听音建立独立发声起止真值。分组输出较少的对白事件仍覆盖全部锚点，不能把事件数直接当召回率。

对当前问题的判断是：**本轮未观察到 Codex 是该 chunk 解析质量的必要条件；也没有证据说明 ReAct 因缺少 Deep Agents 就丢失了字幕覆盖。**当前最明确的循环故障是共享 compact 与固定媒体预算不匹配；改用合理实验预算后，ReAct 和 Deep Agents 都能完成，但同样没有解决关键身份错误。Deep Agents 在这两次样本中耗时和 token 更少，GPT 更快但身份输出不完整且仍有正文误归属。生产简化是否值得上线，仍需修复预算行为、保持业务合同，并在多 chunk/长上下文及已知身份错误集上验收；本轮没有测量维护人时、部署内存或长期 compact 质量，不能把这项局部对照写成全面质量不退化。

<a id="devlog-karpathy-parse-recovery-20261029"></a>
## 2026-10-29：Karpathy OCR 配置纠正与解析恢复

### 问题与现状

用户发现正式任务连续失败。提交时本机配置仍有 `models.ocr`，8 集快照因此均为 `ocr_enabled=true`，没有落实用户关闭独立 OCR 的要求。前两集的模型调用统计有 9 次 OCR 失败（含截断/网络错误）、6 次成功，Understanding 有 119 次成功返回但 0 个已提交 Chunk。另有图片 token 估算不能向下校准和重启后无生产者的媒体等待问题；这些属于正式链路故障，不能归因于 WhisperX 未部署或 embedding 未就绪。

### 方案候选

先暂停失败运行。撤回临时 OCR 分批处理改动，移除本机独立 OCR 默认绑定；通过正式服务为全部 8 集创建新解析版本，而普通 retry 仍保持旧快照。扩展 reparse 支持已排队或已停止且租约完全回收的任务，保留历史并撤销旧非终态版本的调度资格/容量。Gateway 按 provider 实报校准上下文，媒体等待增加父任务存活检查。保持全部配置帧、ASR 模型及时间合同，不采用降低画面输入的办法掩盖问题。

### 方案验证

659 项定向测试通过：上下文估算/工具反馈、DeepAgents、Parse worker/媒体、UploadService 与持久 Queue。真实运行先拒绝了仍持有子任务租约的第二集；等待实际到期并通过 Queue 回收后，服务完成全部 8 集 v2 创建，没有越过活动租约。23:44 服务加载修复后恢复，8 个新快照的 OCR 均为 false。原始记录见 `outputs/verification/parse-failures-20261029/`；实时提交和模型操作统计记录在 `live-progress.json`，完整整集/索引效果仍待确认。

### 指标对比

| 指标 | 修复前 | 本次验证 | 边界 |
| --- | --- | --- | --- |
| 8 集独立 OCR 配置 | 8/8 开启，与要求不符 | 8/8 关闭，模型绑定为空 | 旧版本仍保留原快照，退出调度 |
| 新证据压缩 | 固定图片估算约 422K，即使实报约 248K 仍释放工具结果 | 对应回归用例保留新证据 | 真实长上下文完成率仍需观察 |
| 无生产者的媒体等待 | 子任务继续续租等待 | 生产者停止/更换租约用例立即退出 | 保留已就绪媒体复用 |
| 相关测试 | 已复现上述缺陷 | 659 passed | 不代表模型质量达标 |
| 内容提交与索引 | 前两集 0 个 Chunk 提交 | 验证进行中 | 不承诺 880 个 Chunk 已完成 |

<a id="devlog-parse-direct-json-20261030"></a>
## 2026-10-30：Understanding 直接 JSON 与 30k 正式接入

### 问题与现状

此前零工具和 30,000 只在 `evals/parse_protocol_benchmark.py` 生效，正式 Understanding 仍承担 Canvas 读写/核验/完成，默认及实际本机 YAML 仍为 8,192。协议决定未推进到宿主实现，形成实验与正式路径断层。

### 方案候选

按用户点名两项先落地：Understanding 直接生成 `VideoParseResult` JSON，宿主一次校验并原子写 Canvas；Refine 保留工具。复用 Gateway 结构化通道，不新增协议开关。默认和本机 `vision` / `vision_fallback` 改为 30,000，其他角色预算不改。字段精简/SHOT 需独立兼容迁移，本次保留原合同。

### 方案验证

`tests/agent/video_parse_v2`、`tests/server/test_video_parse_worker.py`、`tests/server/test_parse_output_budget.py`、`tests/gateway/test_config.py` 合计 **380 passed**；日志 `outputs/verification/parse-direct-json-20261030/tests.log`。覆盖无工具输入、人物/事件完整往返、词对齐原证据、非法时间整批拒绝、清理/重试、Refine 工具及隔离入库/检索组件链路。预算/配置三文件另有 409 passed；扩展 Gateway 测试有一项已有上下文分支回归失败，未修或宣称全量通过，详见主 TRD §4.9。未重启、未迁移旧任务、未实模验收或测时。

### 指标对比

| 项目 | 修改前 | 修改后 |
| --- | --- | --- |
| Understanding 工具职责 | 读/写/回读/完成 | 0 工具；正常成功路径一次 JSON 生成，宿主校验与导入 |
| 视觉主模型/fallback 输出上限 | 8,192 | 30,000；旧任务冻结值不变 |
| 维护成本 | 模型维护 Canvas revision/batch/事件操作 | 宿主一次批次导入，Refine 继续复用原工具 |
| 时长、token、业务质量 | 历史协议实验 | 新正式链路未实测，不宣称提速百分比；输出上限用于避免截断 |

源码在 dev 工作区；服务启动时加载配置，普通重试不会改旧快照。新默认需在服务加载修改后用于新解析版本。

<a id="devlog-node-retry-20261030"></a>
## 2026-10-30：Understanding 节点自行重试，最终异常停止视频任务

### 问题与现状

hypnos 要求失败节点自行重试，避免 Kimi 理解失败后 Consumer 重排整个 Chunk、连带再次运行已成功的本地 ASR。原链路的观察结果在单次子图内，整块重试无法复用未提交的 ASR。

### 方案候选

采用 Understanding 子图内 ASR、visual、OCR、understanding 分节点有限重试。暂态超时/传输异常使用任务冻结配置的重试次数与退避；总截止时间与持久模型调用预算不重置。最终异常上抛给 Consumer 后，只记录失败并通知，不再重排 Parse Chunk。同视频停止新领取，拒绝兄弟任务续租及迟到的 Chunk/Interval 提交；首个结构化错误保留，前端沿用任务 API/SSE 展示失败阶段和原因。提交不自动重放；进程崩溃恢复及 Index/Refine 策略独立保留。

### 方案验证

Framework、Queue、Worker、模型调用预算、API、SSE、Bootstrap 定向回归 580 passed（59.75 秒）。故障注入验证理解成功恢复与重试耗尽时，ASR/视觉准备均只执行一次；耗尽不提交结果，Consumer 不重排 Parse Chunk，Queue 拒绝兄弟任务续租与新领取，任务 API 返回受控错误。补充 Interval 提交保护后，Worker/Queue 回归 299 passed（12.08 秒）。随后增加并行协调器不能覆盖首个节点错误及迟到 Chunk 提交的用例，最终结果以本条补充记录为准。

未重启服务、未调用真实模型、未迁移或清理真实任务。原生 ASR 已进入的阻塞调用仍需在返回控制点后取消，不能将此次测试写成内存峰值实测改善。手动暂停单视频/全量及任务清理未实施；状态统一见 B22。

### 指标对比

| 指标 | 原路径 | 当前离线证据 |
| --- | --- | --- |
| Understanding 超时重试范围 | Consumer 重新调度整个 Chunk | 节点内重试；成功观察复用 |
| 理解失败后的 ASR 调用 | 整块再次执行可能重复转写 | 恢复/耗尽用例均为 1 次 |
| 最终失败处理 | 排队直至任务重试耗尽 | 记录首个失败、停止派发、通知前端 |
| 长视频真实完成率/内存峰值 | 仍有未完成任务 | 本轮未实测，不宣称改善数值 |

最终补充验证：并行协调器错误不覆盖首个 `PARSE_NODE_FAILED`，失败后迟到 Chunk 提交被拒绝；最终 Worker/Queue 回归 **299 passed（14.09 秒）**，`git diff --check` 通过。上述测试集合有重叠，不相加为独立用例总数。

## 2026-10-30：任务页默认显示当前解析版本

### 问题与现状

用户将 Karpathy 历史失败卡误认为当前任务失败。前端展示所有版本，后端只允许最新版本重试，界面没有解释这个差异。

### 方案候选

复用全分页列表已有 videoId/version 映射，加当前／历史／全部版本筛选与替代说明；统计随版本范围改变，状态筛选在版本判定后执行。保留历史，不扩展上传聚合删除语义。

### 方案验证

任务页 21 项回归与生产构建（含 TypeScript）通过；初次构建发现新增测试使用不支持的 exact 参数，移除后重跑通过。Playwright 默认浏览器未安装，使用现有 Chrome 连接独立 5174 预览和真实 API：当前 10、历史 19、全部 29 条，历史操作按钮 0；390px 无横向溢出。截图位于 /tmp/task-history-{current,history,mobile}.png。没有修改真实业务数据或重启解析 Consumer，5173 页面尚未部署。

### 指标对比

| 指标 | 原行为 | 实测新行为 |
| --- | --- | --- |
| 默认展示 | 29 条混合版本 | 10 条当前版本 |
| 历史入口 | 混在当前列表 | 19 条可单独筛选，显示替代说明 |
| 历史重试／删除 | 无按钮但缺解释 | 仍无按钮，解释为何只供追溯 |

范围为本次只读列表样本与组件回归，不能证明解析成功率改善。部署待合并，状态见 problems。

## 2026-10-30：直接 JSON 模型连接失败诊断与恢复

### 问题与现状

Karpathy v3 的 4 次成功 Kimi 请求耗时 183–296 秒；EP1 504 请求实际 312 秒，不能把含 ASR 的 969 秒当成推理时长。EP4/5 与 EP7/8 各有 4 个请求在同一时刻连接失败。现有日志遗漏 cause，无法确定断连责任端；SDK 错误未命中节点重试。

### 方案候选

采用 Gateway 通用错误分类、现有有限节点重试及脱敏日志。直接 JSON 接上已有 opt-in 诊断，记录每次调用的异常链；保留既有并发、租约与 deadline。仅增加提示不足以恢复暂态错误，无限重试会掩盖持续故障，均不采用。

### 方案验证

使用真实 OpenAI SDK 和 MockTransport 产生连接、读取超时、429/500/502/503/504 与 400/401，检查原因与重试资格；工作流验证最多 3 次且 ASR 不重复执行；取消优先，公开错误不包含原始 provider 内容。测试结果见 [TRD](../design/03-product-reassessment/model-network-failure-trd.md)。本机证据 `outputs/verification/karpathy-start-20261030/kimi-call-timings.json`，按模型请求起止统计。EP1 正式 retry 继续原 v3，整集完成仍待验证。

### 指标对比

| 指标 | 基线 | 本次改造 |
|---|---|---|
| 连接/超时/504 公开原因 | 执行异常 | 分别显示连接异常、模型请求超时、服务网关超时 |
| 节点暂态重试 | SDK 错误漏判 | 最多 2 次重试，共 3 次尝试，沿用 deadline |
| 原始原因追溯 | 直接 JSON 缺 trace、终止缺 cause | opt-in 逐请求 trace + 脱敏终止异常链 |
| 正式完整视频成功 | 0 | 待验证，不能用离线测试代替 |


## 2026-10-30：解析任务暂停、继续与准备阶段显示（B22）

### 问题与现状
用户只要 Building GPT，Micrograd 仍占视频容量并运行 3 个 Chunk；Building GPT 实际已取得容量，13:26 起执行整集 ASR，页面仅显示“准备中”。

### 方案候选
采用独立持久 paused 标记，保留 accepted 与业务 phase，暂停撤销父/子/Prefix/Summary 租约、释放容量，继续沿用任务和已提交内容。未采用删除媒体或伪造失败。兼容旧 Consumer 使用远期调度时间；新调度入口显式检查 paused。原生 WhisperX 不可抢占，迟到结果以租约隔离。

### 方案验证
队列/总结/实时解析相关 180 项测试通过；补充门禁和 API 状态投影后暂停专项 5 项通过；任务页 21 项通过，包含暂停→继续请求及 leaseVersion 变化。开发库在 13:43 执行暂停 Micrograd，日志出现取消/lease lost 且 recorded=false，旧执行没有覆盖暂停事实。Building GPT 原 lease=1、PID 40888 持续运行。13:56 本机 5173 浏览器已验证进行中=1、整集转写与暂停入口、暂停筛选；正式控制 API 幂等暂停成功、旧 lease 返回 409。暂停专项最终 6 项通过，包含旧实时 Consumer 不能绕过暂停；合并历史筛选后任务页 22 项通过。整集完成仍未验证。

### 指标对比
Micrograd 活动 Chunk 租约 3→0、容量 true→false，未删除视频、内容或创建新解析版本。新增控制事务和两个公开控制布尔能力字段；无数据库 schema 迁移。整片 ASR 为内存缓存，重启会丢失运行，因此不能用部署重启冒充无损切换；执行速度与整集质量收益未测。
<a id="devlog-full-video-asr-rollout-20261030"></a>
## 2026-10-30：GPT 整集启用视频级 ASR 与 10 路 Understanding

### 问题与现状

关联 B20。16:00 演示目标最终确定为完整《Let's build GPT》，本地第 7 集、时长 6,979.873 秒、117 个 Chunk。此前 v4 仍使用逐块 WhisperX，Parse 并发 6；与本机其他任务共享串行 ASR runtime，理解槽位包含 ASR 排队。用户明确要求将整片 ASR 改造上线，避免继续只验证分支。

### 方案候选

继续逐块解析可以保留已有进度，但不能满足本次明确要求的 ASR 前置。选用已实现的整片 ASR 方案，合入 dev 网络修复后部署 PR #12；通过正式 reparse 创建 v5，冻结 `scope=video`、Parse 并发 10、0.5 FPS，并将 ASR 超时从 1,200 秒调为 14,400 秒。超时是保护上限，不是 ETA。保持 WhisperX large-v3、CPU/int8、batch 1 和对齐合同；Refine 并发 10、Video 准入 3 保持现有值。整片 ASR 完成后才能派发 Chunk；缓存仍不支持跨重启恢复。

### 方案验证

同步 dev 网络修复后的定向回归为 **367 passed，18.13 秒**，覆盖整片 ASR、Queue/Worker、OpenAI 网络错误及 Understanding 框架，与此前测试集合重叠。PR #12 于 13:22 合入 dev `029faa34a332d4c1fcc4550985bf6ba261cc92d9`；演示用本机 development API PID 40888 于 13:24 启动并通过健康检查。没有云端或独立 production 环境部署，也没有数据库迁移。

GPT v5 任务 `650f7c9c-1e69-43b9-ac63-12bd355ede1e` 于 13:26:08 通过 `/api/uploads/reparse` 创建，13:26:09 正式日志记录视频级 `phase=asr`。音轨头核验为 16 kHz 单声道、6,979.873 秒、223,356,200 字节。进入 ASR 时任务为 PREPARING，Chunk 尚未派发，符合前置门禁。旧 v4 已停止；已提交的 8 个 Chunk、2 个 Refine 与 1 个索引结果留在历史版本，不冒充新版本成果。确认旧 API 已退出后，使用既有 `release_execution` 释放其剩余 3 个子任务租约，再提交新版本。

原片 HTTP Range 返回 206；浏览器实际播放从 00:00 推进至 00:10，显示整集 116:19。检索、引用跳转和追问尚待新版本完整索引后验收。配置快照、部署元数据、回归日志、音轨核验与阶段观察保存在本机 `outputs/verification/gpt-full-demo-20261030/`；主要文件为 `deployment.json`、`video-asr-submitted-task.json`、`full-asr-audio.json`、`deploy-regression.log` 与 `video-asr-progress.jsonl`。

### 指标对比

已核实的变化为逐块 ASR → 视频级前置、Parse 槽位 6 → 10、ASR 超时 1,200 → 14,400 秒。尚未取得整集 ASR 完成耗时、真实 10 路 Kimi 同时执行、全流程耗时和课程回答质量证据，不能声称 16:00 前一定完成或准确率提高。没有增加数据库表或新服务；代价是首个理解 Chunk 需等待整片转写，进程重启仍会重做 ASR，Refine 可能使 Kimi 总在途请求数超过 10。


<a id="devlog-whisperx-progress-20261030"></a>
## 2026-10-30：WhisperX 阶段、进度与本轮无重启观测

### 问题与现状

关联 B20。GPT 整片 ASR 从 13:26:09 开始，13:32:30 记录英语语言识别，随后原生采样确认 CTranslate2 Whisper 解码活跃；现有日志无法区分等待共享 runtime、模型加载、转写与对齐，更无法回答当前百分比。13:34 任务仍为 PREPARING，用户要求预估耗时并补日志。

### 方案候选

接入已安装 WhisperX 3.8.6 的 `transcribe(progress_callback=...)` 和 `align(progress_callback=...)`，在 Gateway 记录通用调用进度，宿主只透传关联 context。采用 INFO `local_asr_progress`，覆盖等待、读音频、模型加载、转写（包含 VAD）、对齐模型加载、对齐和结果归一。首次上游回调、每增加约 5 个百分点及达到 100% 时记录进度；独立日志线程每 30 秒记录阶段存活，退出时停止并回收。

保留音频长度、设备／精度／batch／线程、调用 ID、总／阶段耗时、阶段百分比和距上次推进时间。百分比基于上游片段，不换算成视频分钟或端到端完成率；无回调时保留 null，不伪造 VAD 百分比或精确 ETA。转写 100% 仍需对齐；异常只记类型，不写转写正文与原始异常文本。观测回调不改变结果、超时、取消和原生资源释放语义。

### 方案验证

WhisperX、转写工厂、用量及整片 ASR 定向回归 **85 passed，4.90 秒**。覆盖模型／aligner 复用、字词合同、阶段切换、调用关联、进度节流、对齐失败不报告成功、共享 runtime 等待超时，以及无上游回调时仍有存活日志且调用退出后线程结束。这些是替身模型验证，不冒充新的真实 ASR 速度或识别质量实验。

本轮正在运行的调用早于代码修改，不能安全补入进度回调。未为日志重启 PID 40888；启动只读 `trace-live-asr.py`，每 30 秒记录正式任务状态、ASR 日志阶段／累计耗时、API 负载、内存及 Chunk 进度。13:46 仍为原租约 1、ASR running、约 20 分钟、无终止错误，百分比未知。原始证据在本机 `outputs/verification/gpt-full-demo-20261030/` 的 `asr-live-trace.jsonl`、`asr-live-trace-latest.json`、`progress-logging-tests.log`、`asr-historical-timings.json`、`asr-estimate.json`。Adapter 新日志需进程加载新代码后才能用于新调用。

<a id="devlog-whisper-metal-20261030"></a>

## 2026-10-30：GPT 课程 M5 Metal 与同模型 CPU 实测

### 1. 问题与现状

用户指出旧 ASR 几十秒处理约 24 分钟整集，与当前 90–120 分钟的粗估明显不符，并要求实测 GPU。历史交接确有 Turbo 整集 33–36 秒记录；当前正式方案改为完整 large-v3 CPU/int8＋强制对齐，不能直接混用。上线前已有 100 秒音频耗时 331 秒的异常慢样本，未先验证本机 Metal 路径便扩大到整集，是本轮性能决策的缺口。

### 2. 方案候选

保持正式任务，使用本机已有 whisper.cpp Turbo Q5、独立回环端口，测 GPT 开头 60 秒和中段 300 秒；追加同模型、同解码参数的 CPU 对照。读取 GPU/统一内存、Metal 实际启用和服务 RSS，保存原始输出并调用既有归一化校验。仅关闭本轮自建进程，不调整系统内存限制或业务模型配置。

### 3. 方案验证

M5 10 核 GPU、16 GB 统一内存；Metal 建议工作集约 12.713 GB，不等于空闲显存。Metal 三次请求为 3.760、12.992、3.474 秒，CPU 同一 60 秒片段为 17.196 秒；四次归一化通过，开头文本一致。正式 WhisperX 在测试前于 14:42:41 完成整集 ASR（4,591.557 秒），随后十个 Understanding execution／模型调用启动，API activeExecutions=10。证据、输入范围、参数、资源及质量边界见[报告](../report/gateway/local/whisper-metal-benchmark-20261030.md)。

### 4. 指标对比

同 Turbo Q5 模型的 Metal 比 CPU 单次请求快约 4.57–4.95 倍；不能用该比值解释完整 large-v3＋VAD＋对齐的所有差距。Metal 进程采样峰值 RSS 约 0.83 GiB，并非显存精确峰值。5 分钟样本外推整集纯转写约 5 分钟，仅为估算；全片 GPU、强制对齐、人工识别质量与正式 Gateway 接入未验证。没有新增生产依赖或配置变更，暂增加一个独立基准及证据；保留已完成的 CPU ASR，避免重启丢失内存结果。问题状态仍由 B20 维护。

同日 15:08 接续验证：

- **问题与现状：** 用户要求整集 GPU 实测；原正式任务遭遇 Kimi 504 后重试 DNS 失败，14:51:49 进入终止流程，停在 8/117 Chunk。源码确认协调器退出即清理完整转写内存，未重启也无法保证重试复用。
- **方案候选：** 保留失败任务成果，不触发昂贵 CPU 重转写；以相同 Turbo Q5 参数在独立 Metal 服务完整转写 GPT 原音轨，保留原始与规范化文件、输入/输出哈希、进度和内存采样。
- **方案验证：** 全量 6,979.873 秒音轨请求耗时 293.578 秒；提取 5.854 秒、启动 0.821 秒，合计约 5 分钟。返回 2,476 cues、24,088 字词时间项，全部通过现有归一化。模型进程已退出。Kimi 后续 DNS/HTTPS 探测可达，不将其当生成稳定性证明。详细过程和文件入口见同一报告。
- **指标对比：** 全片 GPU 从线性估算升级为一次实际转写完成，进程采样峰值 RSS 约 2.38 GiB；与 76 分 32 秒 CPU WhisperX 的模型、VAD、对齐条件不同，不宣称同质量加速倍数。未改正式配置、未接入视频级持久 checkpoint、未验证 VLM 校正可靠性或小模型 10 路吞吐。后续必须让成功 ASR 产物独立于协调器租约保留，避免下游失败重复计算。

### 指标对比

此前同机两课程共享串行 runtime 的连续 14 个完成间隔中位数 53.007 秒、范围 46.835–127.589 秒，对应约 60 秒音频块。避免把包含锁等待的单次调用总时长直接当推理时间；按中位数线性外推完整 6,979.873 秒约 103 分钟，暂以 90–120 分钟作为安排时间的粗估。小样本、整片 VAD／对齐、后续资源竞争均可能改变结果，不是测得的整集 ETA，16:00 完整闭环仍有时间风险。

增加的是每个在途 ASR 调用一个低频日志线程和有限回调，不增加模型实例、外部服务、数据库表或业务状态。当前任务获得连续状态记录，未来调用可以精确区分阶段及上游进度；本轮已执行部分仍无逐段百分比，不能追溯恢复不存在的日志。


<a id="devlog-video-asr-recovery-followup-20261030"></a>
## 2026-10-30：整片 ASR 持久恢复与 GPU 接入续版

### 1. 问题与现状

用户要求确认旧 PR 是否合并，并新开 PR 继续跟进扩大后的异常范围。GitHub 核实 #12、#15 均已合入 dev，分别解决同轮整片复用和进度诊断；它们没有交付跨重启 checkpoint。GPT v5 的 CPU ASR 完成后，Kimi 504/DNS 失败仍导致整集停止，协调器退出清理转写；完整课程的产品 P0 尚未闭环。

### 2. 方案候选

从已核实的最新 dev `df83c3f9` 建立 `fix/video-asr-recovery`，发布 [Draft PR #18](https://github.com/owariband/Seekino/pull/18)，沿原 ASR 主 TRD 续版，保留原设计和实验边界，不重开竞争方案。新 Draft 围绕昂贵 ASR 在下游失败后不能复用，先规划 `video_parse_content`＋ArtifactStore 的完成产物，再接正式 Metal 转写与独立对齐。网络根因继续关联 #13，暂停恢复关联 #16/#17；不扩大到无界重试、10 路小模型或学习画像。

### 3. 方案验证

本轮为跟进 PR 的背景、方案和证据整理：核对旧 PR 合并状态、当前源码清理路径、正式任务失败链及既有全量 GPU 数据；提交可审阅的模型参数/哈希/时延 JSON，原始课程正文与音频留在本地忽略目录。文档明确恢复、幂等、旧租约、产物损坏、配置变化和质量验收方法。未把过去回归数量计作新恢复方案通过，未新增模型请求、数据库迁移或服务重启。

### 4. 指标对比

相比旧文档仅描述内存复用，新续版明确完成 ASR 后失败/暂停/重启的目标为零次重复转写，并将 GPU 293.578 秒转写与 CPU 4,591.557 秒的不同模型/对齐口径分开。增加的是同一设计的增量与可定位证据，没有业务行为改动。下一项为持久成果和跨协调器恢复的实现/测试，随后验证 GPU 正式接线及完整一集闭环；当前仍为 Draft，B20 保持 TODO。


<a id="devlog-asr-turbo-selection-20261030"></a>

## 2026-10-30：ASR 选型收敛为 Turbo + Metal

### 1. 问题与现状

完整 GPT 课程的 CPU full large-v3 + VAD + 强制对齐耗时 76 分 32 秒；此前 Metal Turbo 单路约 5 分钟，但模型、量化和处理阶段不同，不能据此判断 Full/Turbo 的同条件取舍。用户要求在 whisper.cpp GPU 上完整对比两种模型的耗时、资源与文本 diff，并已更正“133 分钟”为同一门约 116 分 20 秒的《Let's build GPT》。产品目标仍是完整课程可检索、可回看、可追问，同时避免下游失败浪费已完成 ASR。

### 2. 方案候选

实际比较 full large-v3 Q5_0 与 large-v3-turbo Q5_0，保持同一 whisper.cpp Metal 引擎及解码条件。用户据结果明确“我认为turbo性价比最高，我们最应该使用的就是turbo whisper”，因此确定 **large-v3-turbo Q5_0 + whisper.cpp + Apple Metal GPU** 为本机后续默认 ASR 选型：其整集耗时与 RSS 更低，而当前抽查没有提供 Full 质量收益足以抵消额外成本的证据。此为当前硬件/素材下的选择，不宣称所有场景最优；旧 CPU/WhisperX 保留显式可选兼容，Metal 不可用时不静默回落 CPU。

Turbo 官方支持多语言转写，包括日语；日语代码 `ja`，未知语种可用 `auto`，正式配置不能写死本轮的 `en`。语言策略和模型参数需随新任务冻结。官方未针对 Turbo 训练语音翻译到英语任务，因此这里承诺的是日语语音转日文的模型能力；本轮未验 Turbo 日语质量或日语强制对齐。后续按既定方案独立保存转写与强制对齐成果，使对齐失败只重做对齐，token 时间不替代声学时间；不将实验结果注入旧 large-v3 冻结任务。[官方日语用法与翻译边界](https://github.com/openai/whisper#command-line-usage)；设计见 [TRD 选型记录](../design/03-product-reassessment/local-whisperx-asr-trd.md#asr-model-selection-20261030)。

### 3. 方案验证

2026-10-30 21:28–21:40，在 Apple M5 / 10 核 GPU / 16 GiB 统一内存上，以同一原片重新提取的 6,979.941625 秒 PCM16/16 kHz/单声道 WAV，依次运行 Turbo、Full 各一次。固定 Q5_0、英语、beam 5、best_of 5、temperature 0、关闭 temperature fallback、max_context 0、6 CPU 线程及 flash attention；每模型新进程，权重先哈希，磁盘缓存不冷。无 VAD、强制对齐或说话人识别；下载、共享音频提取 3.089 秒及服务启动约 0.413 秒分别记录。实际日志确认 Metal / Apple M5；两份输出均通过现有 Seekino ASR 归一化校验。

对整集按原有空格拼接文本后做全局词对齐，避免字幕段切在单词中间造成假 diff。词级一致度 97.818%、235 组差异；11 处文本检查，其中 8 处核对原片画面，技术词、数字和否定条件两边各有问题。例：31:58 的条件含义、53:48 的 xbow/xbow2 更支持 Turbo；38:39 的 bigram、49:41 的 1 1 0 dot product 更支持 Full。没有逐字听校或人工参考转录，一致度不是 WER/准确率，挑选的样本不能给出整集质量排名。

资源约每 2 秒采样；RSS 是进程驻留内存，GPU 利用率是设备级观测，未测独占 GPU 内存或功耗。系统已有约 6.8 GiB swap，实验中 swap 下降、内存压力采样保持 normal；单次顺序实验不构成分布指标或并发上限。输入/权重/二进制哈希、原始响应、资源日志、diff 与截图位置见[实验报告](../report/gateway/local/whisper-metal-full-vs-turbo-20261030.md)，原始大文件保存在主工作区 `outputs/verification/whisper-metal-full-vs-turbo-20261030/`，属于 Git 忽略资产。

本轮选型记录未切换正式配置、未重试旧 CPU 任务或部署服务。接下来沿既有边界完成 `video_parse_content` 恢复，再接 Turbo Metal 与独立对齐；新版本的模型/语言/后端需实际核对，英语与日语的质量、时间精度分别验收。完整课程解析、索引、检索回看追问仍未通过本轮实验验收，状态继续由 B20 维护。

### 4. 指标对比

| 指标 | Full large-v3 Q5_0 | large-v3-turbo Q5_0 | 收益与适用范围 |
|---|---:|---:|---|
| 整集转写请求耗时 | 495.115 s / 8 分 15 秒 | 182.360 s / 3 分 02 秒 | Turbo 耗时减少约 63.17%；Full/Turbo = 2.715，仅各一次 |
| 进程 RSS 采样峰值 | 3.276 GiB | 2.525 GiB | 少约 0.75 GiB，不代表可按 16 GiB 除法推算并发 |
| GPU 设备利用率中位数 | 91% | 91% | 单路负荷已记录；多路吞吐未测 |
| Encoder 内部计时 | 113.825 s | 97.326 s | 两者均 32 层 |
| Decoder 内部计时（decode + batchd） | 356.407 s | 62.294 s | Full 32 层、Turbo 4 层，主要耗时差来自解码 |
| 识别质量与产品闭环 | 无人工整集真值 | 无人工整集真值 | 97.818% 为输出间一致度；质量、对齐及完整产品闭环不能据此宣布达标 |

本次消除了“本机 Full/Turbo 不知如何选”的不确定性，收敛后续接入与权重维护方向；性能收益已经在独立纯转写实验中观察到，尚未体现为正式产品全链路耗时收益。代价是需维护 Metal 后端与独立对齐的配置/成果合同，并接受 Turbo 仍会出现技术词与语义错误的事实；Full 也有错误，不能靠模型更大替代质量验收。未新增生产模型实例、业务表、迁移或运行配置改动。


<a id="devlog-video-parse-content-20261031"></a>

## 2026-10-31：视频成果独立存储与恢复

### 1. 问题与现状

整片 ASR 只保存在协调器内存，下游失败即清理；已付出的 76 分钟 CPU 计算不能被后续 Retry 复用。Summary 的完整提交及帧回执混在任务 detail，而 Video 上的标题／简介／封面承担当前展示。用户选择模仿 `chunk_parse_content`，让视频级解析结果独立于原片／上传逻辑演进。此次收益以项目职责和故障恢复验证为据，不用 Spanner 宣传材料代替本项目的工程权衡。

### 2. 方案候选

直接扩展 Video 的 ASR 字段，代码改动较小，但以后每类解析成果仍会进入原片模型。采用 `video_parse_content` 增加一张表与迁移成本，换取按解析任务独立保存成果；本轮采纳后者，ASR 和 Summary 正文直接保存 MySQL JSON。原先 ArtifactStore 外置 JSON 为历史候选，当前不实施；封面图片仍按既有文件存储边界保存。

每任务至多一行，`asr`／`summary` 分阶段更新，`detail` 只保存输入、完整性及提交审计。Video 的当前展示值保留，Summary 提交同时更新成果和展示，避免页面接口迁移；整片 Timeline 物化副本和 Metal 后端不扩进这次交付。成本是新增 Schema、模型身份校验的冷启动文件读取、迁移停写窗口，以及维护投影事务的责任。`FULL` 行镜像仍可能在 Summary 写入时携带同一行 ASR，故拆表不等于彻底消除 binlog 放大。

同日评审修正模型归属：最初把新成果定义放入 `job.py`，依据仅是已有 Chunk 成果位于其中。任务与成果的外键关联不能作为同文件归属的依据；随后仅将 Video 成果拆出独立文件，仍留下原文件中任务、成果和其他类型混放的问题。用户要求通看并按职责整理，再明确将现行任务文件命名为 `task.py`。

同日第一轮整理以 `server/model/task.py` 保存现行三类任务与约束，`parse_content.py` 统一 Video／Chunk／Interval 成果；当时将历史 Job／Checkpoint 移入 `legacy_parse.py`。用户随后明确要求退出旧模型及专属测试，该保留决定已撤销，当前结果见下条记录。DTO 分入 `taskDTO.py`、`parseContentDTO.py`、已有的 `libraryDTO.py`／`searchDTO.py`；`task_progress.py` 与 `vo/taskVO.py` 同步采用 Task 命名。旧模型路径移除，消费者直接改 import，不加转发层。收益是任务、成果、素材和检索各有明确入口；成本是多个消费者的 import 迁移。字段、约束、事务、HTTP 返回和物理表均不因文件整理而改变。

### 3. 方案验证

实现接在 `VideoParseRuntimeService.prepare` 实际准备链：先验证持久结果，再决定是否加载模型；首次转写成功后在当前合法租约事务中提交，退出仍清理内存。身份包含媒体哈希／时长／大小、任务冻结模型、来源配置、Schema，本地模型和对齐权重有内容摘要；身份不符拒绝，损坏正文撤销完成审计并在现有有限准备预算内重建。ASR 已提交才能发放准备回执。Summary 的成果、当前展示和完成状态保持原子发布。

746 项相关后端回归通过；独立 Python 子进程复用已提交 ASR 且禁止构造 Provider 的检查通过；15 项独立 MySQL 8.4.13 检查通过。覆盖真实 Understanding 终态失败后的 Retry 持久入口、协调器失败、暂停继续、新 runtime／连接、旧租约、损坏正文、无变化提交、Summary 回滚和历史迁移重入／冲突。原始证据在 `outputs/verification/video-parse-content-20261031/`；[迁移说明](../migrations/20261031_video_parse_content.md)说明执行入口与历史封面 URI 不可追溯的边界。

同日 Task／成果模型整理验证：首轮 194 项定向回归通过；Server 全量运行得到 2,729 passed、121 skipped、2 failed。两个失败均为过期测试预期：未计入新成果表的表计数，以及漏列重构前已存在的暂停／继续路由。修正后两项独立复跑均通过，未修改对应生产行为；其余已通过测试未重复运行。121 项跳过因未配置外部测试数据库／ES／Redis，其中 15 项成果 MySQL 用例已在独立临时实例补跑通过。25 张表的列、约束、索引和表选项与重构前一致（比较时忽略表选项排列顺序）；独立进程的建表注册、迁移预览／执行／重入、旧 Chunk 迁移 CLI 导入均通过。原始基线、XML 与复跑记录见 `outputs/verification/task-model-refactor-20261031/`。

本轮未运行真实 ASR 或 Kimi，未改正式模型配置，未启动／迁移开发 MySQL，未部署或 commit／push。本轮核对时开发 MySQL 未运行；验证使用临时目录与 Unix socket，结束后关闭。此前丢失的旧任务 ASR 不可能从该改造凭空恢复，完整课程业务闭环仍未验收。

### 4. 指标对比

| 指标 | 原行为 | 本轮隔离验证／代价 |
|---|---|---|
| ASR 完成后恢复 | 协调器缓存清理后重做 | 首次 1 次，四类恢复新增 0 次；独立进程无 Provider 加载 |
| 心跳／普通任务读取 | 成果若混入 task detail 会牵连高频状态访问 | SQL 验证不访问新成果表；无延迟、RSS、binlog 比例实测 |
| Summary 完整结果 | 任务运行状态保存正文及帧回执 | 成果表保存，Video 展示值与完成状态原子更新 |
| 历史兼容 | 只保存当时已有信息 | 正文／证据／任务状态保留；历史封面 URI 缺口明确记录，ASR 不伪造 |
| 工程范围 | 无视频级成果表 | 核心跨 DDL、ORM／DTO、Repository、Service／runtime 四层；新增一次受控迁移 |
| 模型归属 | Job 文件混合现行任务、历史表和成果；DTO 混合素材与检索 | 初轮归类保持表结构；随后删除 Legacy 及关联，当前变更见下条记录 |

工作区实现与隔离验证完成，不代表真实数据迁移或完整课程效果达标。持续状态仍以 B20 为唯一入口。


## 2026-10-31：退出旧 Job／Checkpoint 模型与测试依赖

### 1. 问题与现状

V1 执行链已于 10-22 删除，新上传只创建 V2 Task；但旧 `SeriesParseJob`、`VideoChunkCheckpoint` 继续被建表注册、重复完成查询、删除清理和测试 fixture 使用。仅移入 `legacy_parse.py` 没有消除这些依赖。用户明确要求删除旧模型及测试，不再将其作为长期兼容层。

### 2. 方案候选

保留独立 Legacy 文件会继续创建和维护旧结构；本轮采纳直接退役。删除两种旧模型及其专用 `ParseUsageAttempt`，移除上传／用量旧外键、Job 查询／清理与状态转换、HTTP `jobId`／`latestJobId`、ArtifactStore 旧 Job 目录方法。专属 V1 用例和辅助函数删除，混合测试仅去除旧 fixture／断言，保留 V2 业务检查。

代价是已有库需要受控升级，前后端合同需同步；无法再读取旧 Job 状态／用量。迁移脚本默认只读预览，显式停写后才删除三张退役表、旧用量行及两处 `job_id` 列。保留上传、Video、现行 Task／成果与用量；不读取或清理历史 `jobs/` 文件。DDL 逐步提交，可重入但不能整体回滚，回退需要配套数据库备份。详见[迁移说明](../migrations/20261031_retired_parse_models.md)。

### 3. 方案验证

首轮定向回归 476 passed／3 failed，失败是两处旧表计数及一处字段可空性测试仍沿用旧合同；修正后全量 Server **2,726 passed／120 skipped**。跳过项需要外部测试环境；不是全仓与全部外部集成都已通过。前端应用类型检查通过，7 个相关文件 **153 项测试通过**。独立 MySQL 8.4.13 上 **36 项通过／2 项不相关用例未选择**，覆盖现行上传、Retry／Reparse、删除与 ASR／Summary 恢复。

最后引用扫描删除仅被测试使用的旧 Job ID 生成函数及 1 项参数化用例，保留的 ID 规则 11 项复跑通过；移除未用 import 后，相关三个文件 249 项用例正常收集。全量 XML 仍记录清理前 2,726 项，通过项中最终保留 2,725 项；最终步骤仅定向验证，没有重复运行全量。

迁移另用临时旧 Schema 和数据快照验证：默认预览零写入；缺少停写参数拒绝；现行用量身份不完整先拒绝且不删除旧记录；旧库启动校验拒绝；删除后全部 V2 行与迁移前一致；DDL 中途打断后重跑成功；22 表通过当前 `create_schema`；再次迁移无变更。Schema 比对确认另 20 张表无变化。一次性历史 fixture 只在临时验收材料中，不引回生产代码或永久测试。证据在 `outputs/verification/retired-parse-models-20261031/`，临时 MySQL 已关闭。

### 4. 指标对比

| 指标 | 删除前 | 删除后与边界 |
|---|---|---|
| 注册表 | 25 张，仍含三张 V1 表 | 22 张；另两张表去掉旧关联，其他 20 张不变 |
| 用量身份 | Job／V2 Task 双模式 | 仅现行 V2 Task＋execution 身份，必填 |
| 上传与素材返回 | 保留无现行消费者的旧 Job 字段 | 使用现行 Task ID；前后端已同步 |
| 测试依赖 | V2 用例额外构造旧 Job，专门测试旧表清理 | 删除旧构造与专属用例，现行恢复和租约覆盖保留 |
| 部署状态 | 旧库尚未退役 | 仅工作区实现与隔离验证；真实库／文件未清理，服务未重启，未 commit／push |

此次退出不运行 ASR／Kimi、不更改冻结模型或部署 Metal；完整课程闭环仍由 B20 跟踪。


## 2026-10-31：本地默认切换 whisper.cpp Turbo＋Metal

### 1. 问题与现状

用户要求本机转到 GPU＋Turbo，并指出当前测试只用 whisper.cpp，WhisperX 的 batch_size 不应继续被当作其性能开关。核对发现主工作区 `.env.local` 指向的配置仍为 full large-v3／CPU／int8／batch_size=1；已有启动脚本无法从独立 worktree 找到主目录权重。新建任务默认整片 scope 仅判断 WhisperX，直接切到音频 HTTP 来源会绕过视频成果持久化。

### 2. 方案候选

复用现有 whisper.cpp server 与 OpenAI Audio Transcriptions 接线，切换 `models.transcription` 到 Turbo Q5_0；不增加另一套推理 Adapter。启动脚本支持显式配置／binary／模型目录，并用 `--require-metal` 从真实日志拒绝 CPU 或其他 GPU 后端回退。固定一套模型、processors=1、CPU threads=6 和已实测解码参数；新 whisper.cpp 任务默认整片 ASR。旧 WhisperX 来源保留供冻结任务识别，不影响新默认；不修改历史任务模型。

本轮按用户明确范围做纯转写，句段／token 时间来自 whisper.cpp，不声称声学强制对齐。WhisperX batch_size／int8 设置在活动路径不生效；权重量化由 Q5_0 文件决定。HTTP 持久身份仍是声明来源与模型，服务 binary／权重摘要和解码参数单独记录，不能把通用 HTTP 接口当成验证服务内部权重的证明。

### 3. 方案验证

381 项直接回归通过，涉及 scope 冻结、旧显式 Chunk scope、ASR 持久恢复、Gateway 音频调用和 Metal 强制检查；最后匹配实际 MTL0 日志后 3 项启动保护复验通过。扩展 Gateway 配置回归 61 passed／3 failed；在未修改 HEAD `67223c16` 的隔离导出中，三个默认 Agent／Supervisor fixture 失败原样复现，未顺带改配置或测试掩盖它们。

只启动本轮 Whisper 服务，启动前无既有 Whisper／API／MySQL 进程或 18842 占用。两轮一次性探测因依赖缓冲的 C++ stdout listening 行而超时，未调用推理且已停止自建进程；探测改为实际 Metal stderr 与 `/health` 后成功。正式 `GatewayClient.create_transcription_model()`→HTTP→whisper.cpp→Engine 归一化→持久 ASR 校验，用同一 GPT 音轨前 60 秒取得 22 段、耗时 2.856 秒，未导入 WhisperX。权重摘要与前日对照一致，日志明确使用 Apple M5／MTL0。服务保持运行，控制记录在主工作区 `outputs/local-services/whisper/runtime.json`。

用户指出目标为完整课程后，补跑同一集完整音频的一次 Gateway 调用。完整 6,979.941625 秒（约 116 分 20 秒）音频经同一个正式 Gateway 请求完成，耗时 **178.696 秒（约 2 分 59 秒）**，返回 **2,476 段**、24,085 个词／token 条目，117／117 个分钟窗口有文本，归一化和持久成果 Schema 校验通过。采样峰值 RSS 为 **1,647,525,888 字节（约 1.534 GiB）**。 模型已加载且 WAV 已提取；首尾时间为 0～6,979,720 ms。纯转写覆盖不等于 117 个 Chunk 的理解／索引完成，结果未写入旧任务。

### 4. 指标对比

| 项目 | 切换前 | 本轮结果与边界 |
|---|---|---|
| 活动本地来源 | WhisperX full large-v3／CPU／int8 | whisper.cpp large-v3-turbo Q5_0／Metal；真实 Gateway 已调用 |
| batch_size | WhisperX 的 1 | 此路径不使用；threads=6 是 CPU 线程，processors=1 是单推理分片设置 |
| 整片持久路径 | 仅 WhisperX 默认 video scope | 新 whisper.cpp 任务也默认 video，已有任务不改写 |
| 时间／内存 | 前日全片 CPU 流程 76 分 32 秒 | 本轮 60 秒纯转写 2.856 秒／RSS 0.781 GiB；补验整片 178.696 秒／RSS 1.534 GiB；模型／阶段不同，不计算同质量加速比 |
| 对齐／闭环 | WhisperX 转写和对齐单次返回 | 本次已完成整片纯转写，不执行强制对齐；业务库未迁移，117 Chunk 后续解析／索引／回看未验收 |

原始命令、权重／binary SHA、raw／归一结果、资源采样、测试 XML 与历史探测失败见 `outputs/verification/whisper-metal-activation-20261031/`，说明见[接线报告](../report/gateway/local/whisper-metal-activation-20261031.md)。未启动业务 API／Consumer，未触发旧任务，未 commit／push。


<a id="devlog-video-asr-api-recovery-20261031"></a>
## 2026-10-31：真实解析 API 中断恢复与取消修复

### 问题与现状

之前短样本与整集 Gateway 实验只验证转写，没有运行用户要求的解析 API 与进程恢复。实际启动 worktree 后，SIGINT 暴露 `generator already executing` 清理竞态；后续真实重启又因已成功准备和显式 Retry 均保留旧失败预算，直接耗尽预算。ASR 正文虽已持久化，执行恢复仍会受这些问题阻挡。

### 方案候选

沿用当前 Server／MySQL／Consumer，复用 ExecutionCalls 延迟媒体上下文清理；准备成功清零连续失败计数，显式 Retry 重置准备预算。自动接管保留有限失败保护，不扩大到新的执行平台。专用测试库从空库初始化，使用同一公开课程完整原片与真实 Turbo＋Metal，不从独立实验导入成果或改写旧冻结任务。

### 方案验证

经真实 HTTP 上传／解析、暂停继续、SIGINT、SIGKILL、受控 Understanding 503 和 Retry，始终核对相同成果行及正文摘要。任务 `613f40e2-7bcb-4e38-9ae4-9ad1021afb51` 为 117 Chunk；正式 runtime 首次 ASR 执行计时 184.107 秒，提交 2,476 段。修改前取消定向测试 1 failed、预算测试 2 failed；修复后相关 442 项回归通过，修复已加载，新租约 11 继续准备并把失败计数恢复为 0。具体启动、阶段快照和剩余模型运行边界见[实机报告](../report/server/video-asr-api-recovery-20261031.md)。

### 指标对比

12 个阶段快照的 ASR 成果 ID／SHA 一致，实际转写始终 1 次，8 次持久命中均新增 0 次转写。正常停服不再并发关闭执行中的生成器；显式 Retry 不再携带旧准备失败次数。新增代价为少量执行清理与重置逻辑及回归用例，未新增表或模型协议。恢复后真实 Kimi 已提交 6／117 个 Chunk，同时记录 8 次真实 504；任务经 API 暂停保留成果。完整 117 Chunk／115 Interval／索引／检索回看追问尚未验收，该轮把残留 max_model_calls 配置当成有效总量拦截的判断不准确，已在后续源码复核中纠正；恢复通过仍不等于整课完成。旧开发库未迁移，未 commit／push。


<a id="devlog-video-call-limit-removal-20261031"></a>
## 2026-10-31：Kimi 非流式复核与视频级调用限制清理

### 问题与现状

用户要求核实反复 504 的实际 stream 参数，并删除整视频 max_model_calls。44 条真实请求 trace 均为 false，9 次上游 nginx 504 发生在约 312–356 秒；不是本地 600 秒客户端超时，也不是 ASR 错误。此前仅看冻结值 100 推断必然无法完成 117 Chunk，未核对基线已停止累计拒绝，是错误判断；配置校验和部分传参仍残留。

### 方案候选

按用户决定删除视频级限制而非调高阈值：新配置不暴露字段，运行时不传入该 cap，预约 DTO 不再返回 max_calls；保留调用历史／幂等、租约及取消和节点重试、期限、并发。旧冻结快照读取时忽略遗留字段；旧上传仍通过恢复该历史字段后比对完整请求哈希来维持幂等，不放宽其他参数校验。流式网络改造未在本轮实施；非流式、大输入和服务端耗时的贡献需要受控对照。

### 方案验证

覆盖新配置、旧任务、超过 117 次调用、重入和旧租约拒绝，上传／迁移复验 174 passed／10 skipped。组合 1,043 passed／2 failed／10 skipped；两项 Worker 失败涉及调用审计记录及媒体租约清理，随后单独 2 passed。修改前独立副本组合 1,039 passed／10 skipped，失败用例在基线单独重复 5 次也通过；尚不能认定为旧问题或宣称稳定，保留原记录待定位。修改已加载测试 API，新默认无 cap，原任务保持暂停，ASR ID／SHA 不变，本轮重启新增转写 0。见[实机报告](../report/server/video-asr-api-recovery-20261031.md)。

### 指标对比

减少一个业务含义不成立的视频总量配置及其传递链，恢复不再要求遗留配置合法。既有节点重试和期限不变，没有新增并行路线或再次调用 ASR／Kimi；没有得到流式改善 504 的性能结论。6／117 Chunk 理解成果保留，全课程闭环仍待验，未 commit／push。新增成本为两处旧快照读取兼容与历史上传哈希兼容；剩余风险是上述并发回归未查明根因。

<a id="devlog-model-streaming-20261031"></a>
## 2026-10-31：模型入口写死 stream，导致配置失效与长请求等待

### 问题与现状

关联 B24、[TRD](../design/03-product-reassessment/model-streaming-trd.md) 和 [PR #22](https://github.com/owariband/Seekino/pull/22)。stream 需要在创建模型时统一配置，不能由 Gateway 只对 Kimi profile 特判。历史核查确认 Chat 工具循环、Structured 和视觉入口各自写死过 false，相关测试固化了这一行为；前端业务 SSE 并不代表模型 HTTP 连接流式。

2026-09-17 的 `862c2699` 同时引入 Chat `stream=False` 与测试断言；Git 作者/提交者为 Hypnos，但没有证据证明由用户亲自决定。2026-10-30 PR #20 的 Kimi 专属开关和其他 profile 非流式测试由本会话 Codex 实施，属于本次需要纠正的范围错误。详细历史见[实施记录](../report/gateway/model-streaming-20261031.md)。

### 方案候选

继续逐模型补开关会保留重复接收代码和入口差异；统一固定 true 又无法满足用户明确提出的创建时选择。采用 `ModelBinding.stream` 严格布尔、默认 true、显式 false，主模型和 fallback 独立保存，协议公共层仅执行有效配置。Chat Completions 和 Responses 分开实现完整性检查，复用 SDK 解码及 Chat 增量组装，完整轮次返回后再进行工具和 Schema 校验。

除工厂与适配器外，Parse profile 和任务快照必须保存配置，否则 false 会在字段白名单处丢失。新快照明确保存开关，旧快照缺省按 true 执行但保持原有序列化形状。本地生成和 Query Hook 改写器复用同协议接收；原生 CLI 继续使用自身事件协议，拒绝显式 false。没有改 Prompt、采帧、上下文预算、业务提交条件或重试策略。

### 方案验证

真实 OpenAI / Ark SDK 加 HTTP MockTransport 覆盖 48 个主要入口组合，另测 fallback、同名 Ark fallback、视频转写、本地生成、Query Hook 与严格类型，共 79 项新传输测试。原故障集继续覆盖断流、缺失终止事件、截断、取消、超时、usage 和未完整工具参数不可执行。

最终 Gateway 回归 **1345 passed、5 failed、1 skipped、1 deselected，41.01 秒**；5 项失败均在未改业务代码的 `dev` / `580df6cd` 同环境复现，为 3 项默认配置旧断言、1 项 Langfuse header 断言和 1 项既有 fallback context 用例。Parse 配置、OCR、Harness 输入及正式 runtime 创建相关回归 **397 passed，8.88 秒**，验证了保存 / 恢复 / 创建及历史快照兼容。命令、基线和日志入口见实施记录。

配置 HTTP 路由与上传服务的 SQLite 隔离回归 **113 passed，10.83 秒**，验证默认配置读取、显式 true / false 提交、fallback 独立值持久化及取回，同时覆盖原幂等与恢复合同。前端 Parse 配置类型补齐可选字段，typecheck 通过。

本轮没有重新调用真实模型、发送用户媒体、修改数据库任务或重启服务。PR #20 的单 Kimi Chunk 成功保留为历史证据，不扩大为所有供应商兼容性、整集质量或新版本线上验收。

### 指标对比

开关决策从多个入口的硬编码变为一个通用绑定字段，默认 true 和显式 false 在正式创建路径可验证；接收器从 provider 目录收敛到两个协议模块。业务完整性校验保留，旧完整响应测试改为显式 false 兼容测试，默认行为由 SDK/HTTP 矩阵验证。额外复杂度主要是两种协议的终止语义和历史快照缺省处理，没有新增服务或数据库表。

可确认的收益是消除 Chat / Parse 的配置分裂和遗漏入口；线上成功率、时延和费用未重新测量。流式不会减少输入 token，也不能保证首个事件前不超时。加载新代码后，旧配置缺少 stream 的生成请求会改变为默认流式；不支持 SSE 的远端需明确 false。新快照字段对旧版本恢复的兼容性需要在代码回滚前评估。

<a id="devlog-model-temperature-20261031"></a>
## 2026-10-31：模型温度被入口写死，业务配置无法生效

### 问题与现状

关联 B24、[同一 TRD](../design/03-product-reassessment/model-streaming-trd.md) 和 [PR #22](https://github.com/owariband/Seekino/pull/22)。业务需要通过模型创建入口和 YAML 统一配置 temperature，并将 Kimi 固定为 1。修改前 `ModelBinding(temperature=0.2)` 被 Pydantic 以 `extra_forbidden` 拒绝；业务创建和 YAML 无法统一选择温度，各适配器固定 0 / 1 或省略。Kimi 固定 1 有 2026-10-25 实际 Coding Plan HTTP 400 记录，但没有温度对照实验说明它是质量最优值。

### 方案候选

沿用多数既有请求的 0 作为通用默认，不采用未经业务对照的 0.2 / 0.8 作为全局新默认；调用方可以显式配置。字段接受 [0, 2] 内有限数值，主模型和 fallback 独立保存。Kimi profile 在绑定解析和适配器中固定为 1，调用方可读取解析后的实际值；不按 provider 显示名猜测。原生 CLI 不支持温度，非默认值明确拒绝。

温度贯穿 ModelBinding、旧 Agent 投影、工厂、Chat / Structured / Deep Agents、视觉 JSON / 工具轮次、Responses、Ark 视频转写和本地生成。Parse profile 与任务快照同步保留字段，旧快照缺字段仍按原形状序列化；独立 Query Hook 提供对应字段。使用轻量常量共享 Kimi 固定值，保持配置模块不加载 LangGraph runtime。

### 方案验证

设计先提交为 `27602542`。配置测试 **56 passed**；SDK + MockTransport 入口矩阵 **226 passed**，含 180 组 provider/profile × stream × temperature × 五入口组合，验证实际请求而非只检查构造对象。Kimi 所有请求为 1，普通模型保留显式值，同名 Ark fallback 也分别使用主 / 备温度。

最终 Gateway 全量 **1548 passed、5 failed、1 skipped、1 deselected，45.15 秒**；5 项失败仍为此前在 dev 复现的默认配置、Langfuse header 与 fallback context 用例。Parse 配置 / OCR / Harness / runtime **425 passed，8.81 秒**；HTTP / SQLite 上传 **113 passed，9.34 秒**，包括温度提交、冻结和取回；前端 typecheck 通过。命令、原始日志及失败边界见[实施记录](../report/gateway/model-streaming-20261031.md#temperature-配置补充2026-10-31)。没有真实模型调用、服务重启或正式任务变化。

### 指标对比

显式温度从 schema 拒绝变为两个创建入口可用，最终请求矩阵由 79 项扩至 226 项；Gateway 通过数增加 203，既有失败数不变。Parse 相关通过数从 397 增至 425，HTTP 用例数量不变但新增温度传递断言。增加一个通用参数和对应快照字段，没有新增数据库表或服务。

默认 0 是兼容选择，不保证质量收益。此前省略温度的普通视觉 / Ark Responses 现在发送 0，Kimi 视觉发送 1；独立音频、向量、声纹不转发生成温度，原生 CLI 默认占位也不控制其采样。新快照带 temperature，旧代码回滚需评估格式兼容。部署、在线成功率和业务质量仍未测量。

<a id="devlog-docker-web-assets-20261106"></a>

## 2026-11-06：Docker 构建目录丢失发布资源软链接目标，阻断云端页面交付

### 问题与现状

DEPLOY-01：下载代理恢复后，API 镜像可构建，Web 却在 Vite 复制 public 时找不到 Logo。
核对 main 和服务器源码确认：发布资源软链接依赖根 assets，但 Docker 上下文排除目标，
且 Web 工作目录没有保留仓库结构。服务器临时构建成功也不能证明 main 原样可部署。

### 方案候选

采用最小的构建输入与目录修复：只允许两份 Logo 进入上下文，Web 在 /build/web 构建，
根资产位于 /build/assets。不复制维护第二份源码 Logo，不将整个媒体库打入镜像。
首次 Docker 上下文探针发现仅放行父目录还会带入子树，因此增加显式子树排除后再放行 Logo。
代理保留在服务器外部构建配置；apt 官方大索引在直连和代理路径均未稳定完成，增加可选
DEBIAN_MIRROR 构建参数，默认仍为官方源，使服务器无需改 Dockerfile 即可选择腾讯镜像。

### 方案验证

最终实现候选 090782a0 的 API/Web 在 CPU 服务器构建成功，退出码为 0；临时 Web 首页及
两份 Logo HTTP 均为 200，图片 SHA-256 与源码一致。API 无网络导入通过，运行环境没有
构建代理和镜像参数。scratch 上下文导出仅两份 Logo，模拟媒体文件被排除。
现有 Docker 初始化回归最终 6 passed（2.05 秒）；#58 修复、#59 发布与 main 源码切换分开验收。
本文记录时正式 main 合并和 CPU 目录切换尚待执行。镜像 ID、哈希及证据目录见
[TRD](../design/03-product-reassessment/docker-web-assets-trd.md)。

2026-11-06 23:00（UTC+8）补充：#58 和 #59 已分别合入 dev 与 main。CPU 正式目录已切换为
main `0282fcb0da58a4292007732c931823dc11720a22`，与远端一致，工作树干净；旧目录和旧 API
镜像保留回退。从真实 main 构建的两镜像成功，图片 HTTP/hash、无网络依赖导入再次通过。
生产 Compose 在隔离占位配置下解析成功，并核对 cloud 身份与数据库私有端口。
最终证据为同一验收目录的 main-verification.json、main-deployment.json 和 build-main.log。

### 指标对比

此次影响的是发布能否构建和可追溯性，不改变模型调用，故以构建结果和资源完整性作为指标。
旧版 Web 构建失败；修复版 API/Web 均构建成功，两份发布资源验证通过，初始化回归 6/6 通过。
实现增加两份已跟踪图片和一个可选构建参数，保持私有媒体排除。缓存和网络不同，不据此
宣称构建性能提升；没有收费模型调用，也没有测试业务模型效果或公网访问。
源码从无 Git 的副本变为可核验的远端 main 提交，移除了正式目录中的手工 apt 补丁。
本轮完成源码和镜像交付；私有 .env.cloud 尚未配置，业务容器、数据库初始化与真实模型链路未启动或验收。


<a id="devlog-cloud-guest-smtp-20261107"></a>
## 2026-11-07：邮件配置被绑定到游客服务构造，阻断云端 API 启动

### 问题与现状

DEPLOY-02：生产数据库初始化已成功，但 cloud AuthService 在 SMTP 为空时直接抛错。
部署模板允许游客模式，本地私有配置却没有 SMTP，因此复制密钥仍不能启动 API。

### 方案候选

在 AuthService 装配时将邮件发送器设为可选，发送/验证邮箱前返回 EMAIL_UNAVAILABLE；
继续执行游客身份、CSRF、Redis 和权限合同，不伪造 SMTP，也不改成 local 身份。
保留有 SMTP 或注入发送器的既有处理与邮件失败清理。

### 方案验证

新增 HTTP 用例先复现旧启动失败，随后验证游客 cookie、身份、权限和邮箱禁用。
相关组合 99 passed、7 skipped；8 项 Agent 夹具错误在未修改基线同样失败，与本修复无关。
CPU 候选 f269f1ec 构建/起栈退出 0，五服务 healthy，HTTPS 首页、健康与游客资料读取通过，
管理/CSRF/跨站请求 403，邮箱明确 503。一次探针因缺 tenantId 得到 422，修正请求后验权通过。
详见 [TRD](../design/03-product-reassessment/cloud-guest-without-smtp-trd.md)；main 发布 #63 待合并。

### 指标对比

原 API 构造失败、Web 未起；候选 API/Web 健康且游客会话通过，保持公开资料为空、无管理权限。
本轮未发送邮件、未调用模型，不能据此判断 SMTP/GPU 可用、素材检索质量或公网证书可信。


<a id="devlog-cloud-runtime-20261107"></a>
## 2026-11-07：本机私有配置含开发地址，云端需独立生产装配后启动

### 问题与现状

DEPLOY-03：CPU main 镜像已构建，仍缺私有运行配置；本机 env 包含开发库/索引、Mac 路径和
下载代理，直接照搬会引用错误环境。SMTP、管理员字段为空，GPU 仅有模型文件而无运行依赖。

### 方案候选

经授权复制 API 凭据并派生私有 .env.cloud，替换生产连接/容器路径、生成独立数据库和会话凭据，
移除本机代理，两端权限 600。沿用生产 Compose 与 self-signed HTTPS 试运行，显式忽略 cloud env。
保留 Qwen 的模型、1024 维和查询指令，GPU 端点明确待接通；不改用另一 embedding 模型。

### 方案验证

生产配置校验不含 Mac 路径或运行代理，数据库端口私有；初始化成功。缺 SMTP 引发的启动问题
由独立 #62 修复。候选五服务 healthy、重启数 0；HTTPS 首页/健康/游客/空资料库通过，
管理/CSRF/跨站 403、邮箱未配置 503；本机直连域名/IP 健康接口均 200（显式信任自签证书）。
仅保存脱敏验证结果在 outputs/ops/cloud-runtime；未调用真实模型或发送邮件，正式 main 切换待 #63。

### 指标对比

原来无业务容器、无 URL 响应；候选空库 Web/API 可访问，身份和权限边界通过实测。
保留生产数据隔离、真实凭据不入 Git；GPU 依赖、SMTP/管理员、可信 TLS、样例迁移及检索质量
仍未完成，不能把空库健康等同于完整产品上线。详见云部署 TRD 和工作台 DEPLOY-03。


<a id="devlog-smtp-login-availability-20261107"></a>
## 2026-11-07：身份响应缺少邮件能力，游客填写验证码表单后才发现登录不可用

### 问题与现状

DEPLOY-04：云端允许 SMTP 留空提供游客服务，但前端不知道邮件能力是否装配，仍然提供
验证码表单和登录后上传提示。用户输入邮箱后才遇到 503，账号界面与当前开放范围不一致。
后端装配条件和前端表单入口确认了原因，详见 [TRD](../design/03-product-reassessment/smtp-login-availability-trd.md)。

### 方案候选

复用身份响应传递 emailLoginEnabled，和 AuthService 的邮件调用门槛共用发送器装配条件。
不增加独立开关，不探测 SMTP，不传递邮件凭据。前端读取账号服务的能力，空配置展示游客
模式及未开放说明；本地资料权限仍由本地身份决定，配置后恢复原表单。增加一个响应字段
和现有界面的条件分支，无数据库或依赖版本变更。

### 方案验证

候选 f811903f：两个后端能力用例与一个前端提示用例先在旧实现失败，修改后相关后端
94 passed、7 skipped（未配置独立 Redis），前端 181 passed；typecheck/build 通过。
Chrome 的 390px/1280px 场景验证账号菜单、设置、上传提示、焦点和零邮件请求。
默认 Playwright 二进制未安装，改用本机 Chrome；截图发现手机标题单字换行，均衡换行后
重建并通过两项浏览器回归。CPU 两次构建因旧下载转发超时失败，换用实测完整 wheel 200
的独立转发后，未修改 Dockerfile 或依赖锁文件，API/Web 构建均成功。首次起栈因候选脚本
将私有日志的 umask 同时用于解压源码，非 root 运行用户无法读取，已回退旧候选；修正解压
权限并追加离线导入预检后，重新起栈退出 0，五服务健康。真实 HTTPS/游客能力/权限通过，
公网 Chrome 两个视口完成同样交互，零邮件请求和页面异常；原始结果位于
outputs/ops/cloud-runtime/email-login-availability/。使用自签证书测试，正式 main 切换待 #63。

### 指标对比

本次影响无 SMTP 的游客登录入口，衡量是否提前解释状态、是否仍触发无效邮件请求及
是否保留既有登录和资料权限，不用模型耗时或 token 评价纯界面改动。

| 指标 | 修改前 | 修改后本地验证 |
| --- | --- | --- |
| 未开放说明时机 | 填写邮箱并发送后才获知不可用 | 打开入口即看到说明 |
| 未开放状态表单 | 邮箱和验证码可输入 | 无输入框，提供继续体验 |
| 打开和关闭提示的邮件请求 | 表单允许发送 | 两种视口均为 0 |
| 有邮件能力的登录、本地上传 | 既有流程 | 相关回归通过 |

采用此方案，界面与配置保持一致；新增布尔字段只说明邮件已配置，不代表实际邮件可达。
真实 SMTP 发信、模型链路、可信 TLS 和 main 正式部署分别验收。

<a id="devlog-cloud-http-redirect-20261107"></a>
## 2026-11-07：Nginx 只监听 443，访客从 HTTP 链接进入时收到 502

### 问题与现状

DEPLOY-05 的故障发生在页面加载之前。本机代理连接云端 80 被拒绝并返回 502，同一台
服务器的 HTTPS 首页和健康接口在信任当前证书时均为 200。

### 方案候选

在已有 Web Nginx 增加云端专用的 80 监听，308 目标取自部署的公开域名，并用原始请求
URI 保留编码与查询串。复用现有镜像，在每次启动时生成配置，规则随部署文件进入后续版本。

### 方案验证

先在隔离网络用现场 Web 镜像验证 GET、HEAD、POST、编码 URI 和外部 Host，再仅重新创建
Web 容器。公网直连和系统代理各验证三个地址，Chrome 验证真实导航。五服务健康，HTTPS
测试显式接受现有自签证书。配置与证据见[云部署 TRD](../design/03-product-reassessment/cloud-docker-deploy-trd.md)。

### 指标对比

访客要从原链接到达同一页面，因此核对状态码、跳转次数和最终地址。原本 80 被拒绝，代理
返回 502。修改后六组公网请求均为一次 308 后到达 200，查询参数完整。原候选镜像成功
提供该入口，后续应用同步时一并带上这份配置。

## 2026-11-07：模型超时重试只写日志，观看问答无法解释等待

**问题与现状**　同一会话两轮耗时 53.57 s 与 62.32 s，其中三次等待首响应超时。页面一直显示上一阶段。

**方案候选**　Gateway 观察真实重试，Server 按调用汇总并保存到当前消息的快照，Web 在回答内容中以工具调用行的样式显示 `reconnecting 1/3`。这也让重新打开会话的客户端能读取当前状态。

**方案验证**　本机 HTTP 模拟首响应延迟，服务测试复现两个调用交错恢复，Chromium 在模拟 SSE 下验证标签随消息快照出现与消失。见 [PR #71](https://github.com/owariband/Seekino/pull/71)。

**指标对比**　原案例三次重试都缺少用户反馈；新版本的 Chromium 复现中一次重试可见，恢复后残留零条。真实供应商延迟待测。

## 2026-11-07：逐 SSE 续租放大父行竞争，正文又缺少中途草稿

### 问题与现状

解析并发偏低的排查中，正文写入和租约续期曾被混为一谈。源码确认正文已经在内存收齐后再校验，真正按 SSE 事件频率访问数据库的是 `check_control → manager.check_active → _heartbeat_child`。此外，中途输出没有独立数据库草稿，失败时缺少已生成正文可供核对。

### 方案候选

只节流续租不能提供正文草稿；把草稿放进父任务 JSON 会重新集中多个子任务写入。最终选择独立调用草稿表，正文在内存累积，每新增至少 1,024 UTF-8 字节或调用退出时保存累计快照，并将模型流回调改为内存取消检查。周期续租及接纳、工具和正式提交检查保留。相比追加分片，这种写法简单，但每次会重写该调用已有正文；不增加计时器，也不承诺每隔固定时间可见草稿。

### 方案验证

通过真实 Gateway SDK、模拟 HTTP 与隔离 SQLite 验证实际 Server 保存路径，并覆盖 UTF-8、异常前缀、调用隔离、失败后不逐 token 重试和 MySQL DDL。回归发现新增非流式观察被 Chat 误标为实时，修复展示入口后保留原断言通过。最终 941 项通过；完整命令和边界见 [实施报告](../report/server/service/parse-output-drafts-20261107.md)，设计与交付见 [TRD](../design/03-product-reassessment/parse-output-drafts-trd.md) / [PR #64](https://github.com/owariband/Seekino/pull/64)。

### 指标对比

这里衡量模型接收路径增加的持久检查次数，用于判断访问频率是否仍随 SSE 事件数增长；不是整集性能测量。同一模拟流的 65 段正文中，额外检查由 69 次降到 0 次，两组仍各有 1 次接纳检查与 1 次周期心跳。草稿均在累计 1,024、2,048 字节和结束时的 2,051 字节保存，共三次。没有真实模型费用、质量、持锁分布或整集用时数据。

这证明按大小 buffer 和续租解耦已经接入并通过隔离验证，支持进入部署评审。实际运行库尚未建表、服务尚未加载、解析未恢复；10 路 refine 和 60 分钟整集完成仍是待测目标，不能由上述函数计数推出。

同日合入 #70 后，在独立 MySQL 上发现 `init-db` 第二次把自己建立的草稿表判为不兼容。原检查要求 MySQL 的 `LONGTEXT` 同时匹配通用 `Text`，改为按方言校验后，重复初始化成功，真实短列仍被拒绝。联合回放 9,071 个 SSE 事件，流回调锁父行与续租均为 0，30 次中途保存和 2 次终态保存均写入独立草稿表，两个终态正文与回放原文逐字节一致。[联合验证记录](../report/server/service/parse-output-drafts-20261107.md)

同日的草稿版 v5 单独跑完了 micrograd。414 份终态草稿都能对上用量。在有细化积压时，父行锁导致的跳过比例从 94.11% 降到 70.27%，两轮后台负载不同。整集用了 90 分 04.884 秒，其中最后 39 分 05.091 秒在等索引收尾。[整集采样、读取及取消实验](../report/server/service/parse-output-drafts-20261107.md#micrograd-v5)

<a id="devlog-chat-sidebar-20261107"></a>
## 2026-11-07：历史浮层和分离的输入区打断连续对话

### 问题与现状

独立对话页的历史浮层覆盖正文，欢迎区与底部大输入框相隔很远。新对话时缺少明确的输入焦点，宽屏文字也被拉得过长。关联 [CHAT-LAYOUT-01](problems.md#chat-layout-01)。

### 方案候选

参考用户截图的布局层级，将历史改成左侧窄栏；草稿把欢迎语和输入框集中在主区域，首次发送后沿用同一输入组件进入正式对话。保留 Seekino 配色，按阅读宽度和控件可点击尺寸定比例，不强套黄金比例。历史处理与发送仍复用原函数，观看页维持嵌入式布局。

### 方案验证

本机 Chrome 检查真实历史、亮暗主题与手机抽屉；隔离 Playwright mock 检查首发流式过渡和 create 计数，不消耗真实模型。593 项单测（代理 8 项因沙箱限制单独复跑）、类型与构建通过；3 项浏览器用例通过。详见[验收报告](../report/web/chat-sidebar-layout-20261107.md)。

### 指标对比

历史从最大 390px 的右侧浮层改为实测 248px 左栏；输入最大宽从 CSS 880px 缩到实测 760px，草稿输入高 106px、正式输入约 58px。真实浏览过程创建会话 0 次；模拟首发创建 1 次、连续新建不增加，原输入节点和焦点保留。视觉验证不推断模型质量或耗时/token 收益；远端发布与真实模型未测，旧空记录仍保留。

## 回答模型绑定在服务启动时确定，独立对话无法分别选择模型（2026-11-07）

### 问题与现状

配置文件已经定义模型和凭据。聊天页只读取运行限制，发送时总是走同一个 Supervisor。在输入框旁直接改全局设置会影响同时使用服务的其他对话。

### 方案候选

可在每条消息携带模型，也可将模型绑定保存在对话中。选择后者，可以在刷新、切换历史和从播放器继续提问时恢复同一个偏好。已有的消息选项接口公布显式开放的配置项，已有的创建接口接收草稿选定的模型。

### 方案验证

两个独立会话使用不同的 Supervisor，当前会话切换后，下一条使用新模型，重试先前消息仍返回原回答。服务端在消息写入时检查模型是否被并发修改。Chrome 在本机检查了附件、拖动分隔线、刷新和播放器输入菜单。详见[验收记录](../report/web/chat-composer-models-20261107.md)。

### 指标对比

本机 1440px 视口中，原来固定 248px 的历史栏拖到 338px，键盘调到 362px，刷新后保留。独立页草稿面板实测 760×116px，正式回复栏高 50px，播放器输入栏高 44px。打开、选模型和输入草稿产生 0 次会话创建。本轮测界面和模型路由，未测供应商回答质量或 token 消耗。

## 设置页跳转卸载聊天组件，未发送的文字与选区无法原样返回（2026-11-07）

### 问题与现状

聊天文字和草稿模型属于挂载中的组件，独立路由切换会卸载它。全局参数、当前聊天和设备偏好又有不同的保存范围。单页堆叠所有字段使作用范围难以辨认。

### 方案候选

比较整页跳转与保留原路由的设置层，选择后者。直接访问设置仍可独立查看，窄屏按分类进入详情。两处观看入口订阅相同浏览器偏好。模型页复用当前聊天的写入方法，管理员表单保留原 revision 和冲突反馈。

### 方案验证

在真实本机页面修改草稿模型和设备偏好，再返回原输入，检查文本、选区和网络写请求。测试中发现原生弹层关闭时 Chrome 将选区归零，现已保存并恢复原选区。视觉小样统一内容、视口与渲染器后匿名评分。[详细结果](../report/web/settings-workspace-20261107.md)

### 指标对比

关闭设置后选区从复现时的 0–0 修复为原 1–4，聊天写请求为 0 次。手机样稿最小触控目标为 Flash 44px、Pro 36px，本题分别得 9 和 7 分。正式页面由 Flash 参与实现，并由独立的交互用例验收。

## 2026-11-07：模型设置只读取平台候选，用户的兼容 API 无法参与对话

### 问题与现状

现有聊天能保存平台模型的引用，设置页面却没有个人服务的协议、地址、凭据和模型 ID。即使用户已开通 API，也无法通过网页使用。

### 方案候选

延用平台 YAML 编辑接口会改变部署配置并要求管理员权限。参考 Chatbox 的自定义供应商设置，将连接归属放到用户，将本轮选用哪个模型放到会话。个人配置仍经服务端管控请求与工具。

### 方案验证

在 5188 录入同一服务的两个自定义模型，测试其中一个、用另一个完成聊天。用端点收包、会话持久化与附带工具结果的第二轮请求核对协议。检查地址变更、错误密钥、跨用户和并发修订号。[验收记录](../report/web/personal-model-connections-20261107.md)

### 指标对比

普通用户可填写的自定义协议种类从 0 增至 4，四种均完成受控 HTTP 回环。保存和在草稿切换模型的聊天创建请求为 0。代价是一张个人配置表和需随环境保管的凭据保护密钥，厂商账号与各自模型的能力仍由实际服务决定。

## 2026-11-07：聊天选择器混入部署模型，空账户也显示平台候选

### 问题与现状

个人设置可用后，聊天框仍把消息参数接口中的平台选项加入选择器，空账户也显示两个从 YAML 取出的模型名。手动新增连接与首次发送的行为因此脱节。

### 方案候选

按供应商过滤展示可补掉名称，发送端仍可能落到部署默认。现改为聊天和会话设置直接读取个人连接，服务端在接收新请求时验证个人引用；已完成消息仍支持幂等重放。

### 方案验证

对照 Chatbox 普通提供方过滤、会话绑定和无模型发送判断，在本地浏览器验证空账户、首次配置、切换会话和最近选择。回环端记录实际调用的模型。[复验与截图](../report/web/personal-model-connections-20261107.md#聊天框的个人候选与首次发送)

### 指标对比

空账户的两项部署模型变为 0 项。按 Enter 和进入设置各创建 0 个聊天；选择个人模型后首次发送只创建 1 个聊天。旧平台会话保留记录，续聊需要选择仍可用的个人模型。

## 2026-11-07：个人连接列表漏读生效的本机 YAML，已配模型被当作空配置

### 问题与现状

本机模式下，使用者可以直接在 YAML 配置模型来源和绑定。设置页仅读取个人数据库行，因此空数据库被误判为整台机器都没有回答模型。页面既未展示实际模型，也未标出已有密钥。

### 方案候选

将 YAML 导入数据库会复制同一配置、模糊来源，并需要额外处理密钥轮换。改为将 Gateway 已装配的绑定投影成本机账号的连接元数据；网页创建的连接走原有加密存储。配置文件继续负责它声明的模型、参数与环境变量引用。

### 方案验证

真实设置页显示三个 YAML 来源和三个密钥掩码。独立浏览器验证默认绑定和草稿切换；合成凭据测试验证旧会话、按来源执行、凭据保留及其他账号隔离。[验收记录](../report/web/personal-model-connections-20261107.md#本机-yaml-连接的自动识别与凭据掩码)

### 指标对比

同一台机器、同一份配置，设置页能识别的 YAML 回答模型从 0 个恢复为 3 个；读取配置不产生个人数据库记录。页面用固定八个圆点指示凭据已配置，API 仅传递凭据状态。

## 2026-11-08｜模型连接另存导致网页编辑无法更新部署 YAML

### 问题与现状

原设置将 YAML 来源作为只读项，写入则走个人数据库。cloud 接口只验证了会话身份，访客也能调用管理功能。

### 方案候选

保留配置投影和既有协议适配器，将模型设置写入部署当前使用的文件。沿用全局 Agent 配置的原子替换机制，让浏览者继续用默认模型问答。

### 方案验证

复核编辑、从磁盘重载、密钥轮换后的下一次发送、过期写入与云端身份矩阵。用访客身份检查正常消息、历史 JSON 和流式响应。[复验记录](../report/web/personal-model-connections-20261107.md#yaml-写回与-cloud-权限)

### 指标对比

此前网页可编辑的 YAML 来源为零。修正后已有 HTTP 来源可直接编辑，四种协议使用相同的持久化入口。cloud 访客直达五项管理操作均被拒绝，浏览器查询配置次数为零。旧会话仍能按所有者读取遗留凭据；此轮未测商业服务费用和长期负载。

## 2026-11-08｜仅从聊天候选投影设置使解析与检索无法在页面选模

### 问题与现状

解析和检索在启动时读取部署模型绑定。网页此前只允许编辑可聊天的服务，新登记的提供方也只接入了回答模型。

### 方案候选

以具名连接保存协议和凭据，在连接下登记模型类型与能力。用途保存注册模型的引用。复用既有 Gateway 结构化输出、工具循环、转写与索引合同，使运行时也能消费这一选择。

### 方案验证

受控 HTTP 传输同时配置同地址、同模型 ID 和两把测试凭据，核对聊天、画面解析、OCR、转写、向量与重排的请求。覆盖工具执行、默认恢复、过期修订与 cloud 权限。[验收设计](../design/03-product-reassessment/model-registry-roles-trd.md)

### 指标对比

网页可分配的用途从聊天扩展到六项。运行中的解析与检索采用启动配置，页面说明重启时点及索引更换成本。这次未测商业模型质量与计费。

## 2026-11-08｜长配置路径和独立边框让模型设置难以扫读

### 问题与现状

六个用途都把服务名和模型 ID 拼在一个字段中。服务列表逐项使用独立卡片，收起时与展开项的视觉分量接近。

### 方案候选

保留原生选择器的键盘与分组行为，收起时分两行显示模型及来源。服务连接采用资料库已有的分隔线、选中底色和菜单配色。

### 方案验证

用同一批八个本机连接检查两种主题与三种视口宽度。复验同名模型、打开菜单后按 Esc、返回聊天草稿，以及游客直达设置。[验收记录](../report/web/model-registry-roles-20261108.md#设置展开栏)

### 指标对比

在 320px 手机视口，首轮样式的选项可用宽度约为 134px，调整后为 270px。两种主题均可识别当前选择，未测真实用户完成选模的耗时。

## 2026-11-08｜空公开目录的提示脱离选集控件，占用了聊天输入区

### 问题与现状

公开资料里没有 READY 系列时，选择器仍提示选择，原因另列为红色警报。独立聊天页还有一条与中央 Kino 重复的顶栏图形。

### 方案候选

让范围选择器旁的文字说明当前目录状态，保留已失效引用、读取失败的反馈以及同一分享者范围校验。用原有 Seekino 字标作首页链接，并通过顶栏的统一高度变量为正文腾出空间。

### 方案验证

从 CPU 公网开启全新游客会话检查桌面与手机历史栏。在相同视口的候选构建上测量页头和选集提示，检查加载失败、未就绪、恢复和可发送状态。[验收记录](../design/03-product-reassessment/chat-header-scope-trd.md#6-验收记录)

### 指标对比

1440px 宽时顶栏从 76px 减到 64px。窄容器从 64px 减到 56px，首页链接仍有至少 44px 的点击高度。320px 下范围状态与控件同排；本次未测用户找到控件所需的时间。

## 2026-11-08 · 动画时间线省略脸部变化，剪辑查询错过角色反应

**问题与现状。** 爱音咬牙的正面特写在 3 fps 采样中连续出现三次。Understanding 只写了举手和握拳，又提前标为微笑。文本 Refine 沿用了这两条事件。五集范围内两条表情查询均漏选。

**方案候选。** 先把脸部证据、手势和切换时间写进动画 Understanding 的提示词。已有抽帧足以看清表情，因此本轮沿用采样和模型。MCP 增加按已发布事件全量翻页的入口，编辑能回看文本排序遗漏的候选。

**方案验证。** 在原隔离库经正式接口只重跑 EP04。目标分块的新旧 198 张图逐张相同。原句均不含集数、台词和目标时间。比对实际工具返回与发布记录，并从命中区间中点取原帧。检查两种查询和全量浏览各自的读数。

**指标对比。** 原剪辑需求从 24 条事件中未命中，变为 25 条中的第 4 条。另一条表情查询从 22 条中未命中，变为 20 条中的第 3 条。整集 17 分 54 秒，期间同一任务续跑一次。五集全量浏览得到 2,916 条，按 Anon 得到 1,211 条，均与数据库一致。笑容边界仍晚一个采样间隔。该结果支持显式动画提示词与候选浏览，其他剧目、新剪辑师独立选片及使用成本仍待测。[实验记录](../report/agent/video_parse_v2/anime-material-recall-20261108.json)

## 2026-11-09 · 普通上传冻结同一策略，使动画与课程都按相同方式解析

**问题与现状**　#77 的显式动画档能找回 EP04 表情，但 CPU 的默认上传缺少内容类型，且使用按块 ASR。

**方案候选**　整片 ASR 可用时用转写与系列背景判型。按块转写或无对白时用三张原片小图。将选择持久化后再按类型抽帧。

**方案验证**　检查默认上传、显式覆盖、超时恢复、租约和子任务读取的快照。另以两集正片、两支课程和十支剪辑核对实际判型。

**指标对比**　原先普通上传不自动分流。DeepSeek Flash 首轮 14 次收到 13 个正确结果，1 次连接中断。本机 StartLux 4B 对相同素材判对 5 条。课程选择 0.5 fps、其余 3 fps。整集费用仍待测。[验证记录](../report/agent/video_parse_v2/content-routing-20261109.md)

<a id="devlog-clip-camera-20261110"></a>

## 2026-11-10 · 背景漂移的方向被读反，同一镜头又按入画内容拆开

**问题与现状**　剪辑者想要“先看左半幅，镜头再移向右侧的小船”。原有解析会记录构图和切镜，但容易漏掉镜头方向与速度。模型即使认出向右移，也会随“灯亮”和“船入画”另起两段，回放因此在中间多收一次。

**方案候选**　由视觉模型解释起落幅、主体和可见动作。只靠提示时，固定背景向右漂移仍被看成镜头向右。剪辑策略增加背景采样，多个区域同向且时间吻合才校正。符合条件的连续运动共用一条轨迹，原有画面事件继续保留。普通视觉解析也要求把可辨别的运镜写入场景文字。

**方案验证**　用四段有真值的原创控制画面检验左右、主体运动和硬切，再让模型盲读另一条 10 秒灯塔动画。真实 Understanding 和 Refine 都走正式提示，随后比对重画取景窗与原 MP4 中地标的逐帧位置。另在隔离数据库发布事件，核验剪辑工具取到的来源版本、代码及画面描述，并检查普通片段页显示的运镜与播放范围一致。[报告与模型输出](../report/agent/video_parse_v2/clip-camera-reference-20261110.md)

**指标对比**　一次平移是否被反读、拆断直接影响素材选择和回放，故分别记录方向与位置误差。左移控制样例在程序核对前方向错误，核对后与绘图一致。灯塔片从两个各一秒的横移描述恢复为一个四秒区间，229 帧的横向位置均方根误差为 3.80 像素。3 fps 采样的起止分别偏早 133 毫秒、偏晚 67 毫秒。本机配准 30 张图约 0.06 秒，整库耗时和复杂实拍效果待测。

<a id="devlog-public-course-20261110"></a>

## 2026-11-10 · 游客鉴权复核整课索引，追加 E08 后前七集一起消失

**问题与现状**　公开的 Karpathy 课程有八集原片，前七集索引已就绪，E08 索引 114/134。游客能打开网页，但课程详情和搜索均为 404。系列汇总已是 READY，读取时的全量计数仍把课程挡在媒体探针和检索之前。[现场口径与 PUBLIC-COURSE-01](../design/03-product-reassessment/public-course-readiness-trd.md)

**方案候选**　如果只放宽目录，详情仍会被读权限拦住；如果允许至少一集有索引，零索引课程仍不能发消息。采用显式发布和撤回决定可见性。每集单独判断原片，聊天保存用户实际选择的课程，调用检索时才按最新完成任务收窄范围。

**方案验证**　以部分索引、零索引和已撤回三种状态调用公开 API。Chrome 播放合成 E08 至 6,000 毫秒并发出四轮消息。通过错集证据、编码及召回断线、第二游客和复用旧 Range 的反例验证边界。SQL、正式 Agent 工具和前后端路径实际执行，模型与检索后端使用替身。[可复跑验收](../../tests/server/test_public_course_readiness.py)

**指标对比**　按游客还能看多少集、工具实际搜多少集衡量影响。线上基线为整课不可访问，本地部分索引组可播 8 集、可搜 7 集，零索引组可播 8 集、可搜 0 集，两组均可继续对话。缺一集原片只影响该集；撤回时原链接和历史证据均被拦截。访问与检索范围来自已有业务数据，没有重新解析或重建 ES。真实模型质量和线上部署后体验待复核。[PR #87](https://github.com/owariband/Seekino/pull/87)

## 2026-11-10 · 整课 Event 校验遇到单集缺回执会中止，指定片段的覆盖提示也失真

**问题与现状**　打开课程和发送消息已恢复，首轮验证遗漏了同一门课里不同工具的覆盖差异。指定 E01 的一个片段仍显示搜过前七集，只有 Chunk 索引的 E07 会让前六集也搜不到事件。查不存在的 E09 会终止回答，游客查看有候选但没有视频卡片的历史回答时会看到零命中提示。

**方案候选**　在每个视频的最新完成任务上核验事件回执，使用同一组已授权的来源生成 ES 请求和覆盖说明。查错集号时由工具请用户核对。历史视图从已保存的召回记录计算是否有候选，Web 直接显示可公开的覆盖与结果状态。

**方案验证**　用八集隔离课程走普通搜索、Event、委派及真实 Chrome。对一个片段分别制造缺回执、伪造回执和旧版本，核对整课和定向请求。另让 ES 替身返回错集证据，验证回源前拒绝。[逐集 API 和工具回归](../../tests/server/test_public_course_readiness.py)

**指标对比**　游客仍可播放八集。Chunk 覆盖七集。整课 Event 从一次都未召回到正确查询六集的 12 个片段。定向查询从显示七集收窄到实际的一个片段。八轮浏览器交互完成后刷新，纯文字回答仍能正确显示有候选。实际模型回答质量和生产部署后效果待验。[专项 TRD](../design/03-product-reassessment/public-course-readiness-trd.md)

<a id="devlog-source-clips-20261109"></a>
## 2026-11-09：整集地址和选一帧的委托让编辑漏用连续表演

**问题与现状。** EP04 咬牙命中是一个很短的特写，抬手和收拳在前一个事件。此前剪片委托要求挑一张原帧；能找到爱音并不意味着这段表演进了成片。

**方案候选。** 选片提示让编辑看动作的起势和收势。沿用 `read_evidence`，让编辑按同一原片的时间自行取 MP4；抠像与合成由编辑决定，服务端只裁片。

**方案验证。** 从真实五集 MySQL 的只读副本核对同一 EP04 v3 引用，走 MCP 和下载路由。独立解码源片与收到的 MP4 对账画面时间和声音；另用 Cloud 模式隔离测试验证一分钟、失效与撤销权限。[验收数据](../report/server/mcp-source-clips-20261109.json)

**指标对比。** 旧调用给出整集地址；新调用实际传回 1.71 MB，4.713 秒，共 113 帧。片段保留原声与抬手至咬牙的画面。本机这次按需转码和下载是 0.976 秒，没有调用模型。不能由整集文件大小推算旧播放器实际网络流量，也不能从一次取片推算剪片耗时或 Cloud 吞吐。保留一分钟上限，独立新编辑的成片与公网验收分开进行。

<a id="devlog-edit-reference-evidence-20261110"></a>

## 2026-11-10 · 风格卡只给段号，编辑无法按信号回看原片

**问题与现状。** 正片已有事件检索和区间取片。参考片查询和早期整片卡只给段号，没有与正片同样可读的证据引用。第一版生产提示词改写了 Weekend B 的观察步骤，卡片也丢失了具体毫秒。

**方案候选。** 手法搜索和全片卡都返回同一发布版本的证据。逐段与 Refine 使用 #50 存档原文，宿主管原片范围、所属分块与引证时刻，编辑从浏览器回看或下载。

**方案验证。** 六个 MCP 工具通过本机接口实调。5 集就绪、7 集暂停时已可用剧本检索并取出自选区间。另一套隔离测试以 #50 存档响应回放 8 段、2 个分块和一张卡，8 个视觉信号的 16 处引证均回到实测时刻。两次验证的输入和结果见[回执](../report/server/editing-mcp-code-loop-20261110.json)。实现先集中到 #85，随后连同原始提交并回共同主设计 #50。新增整体验收从普通上传开始，在一套应用内跑通真实解析与发布事务、六个 MCP 工具和两次原片解码，已在隔离 MySQL 和临时 SQLite 分别实跑。与 dev 的逐集覆盖合并后，同库参考片曾被误报为缺少正片事件索引，下载端还引用了已移除的权限方法。范围按解析用途计算，下载使用当前系列访问检查，逐帧和撤销访问回归通过。[复验命令](../design/03-product-reassessment/mcp-edit-references-trd.md#6-结果验收与闭环)

**指标对比。** 旧卡只有手法分组，仍可按段取片。新卡上的每个例子可从具体毫秒回看同一原片区间。实测参考片下载与在线播放均为 34 帧，正片自选 1200 毫秒解出 29 帧。此次合同比对新增模型调用为零，独立成片的取材耗时、返工与片主评价待验。

<a id="devlog-watch-kino-panel-20261110"></a>
## 2026-11-10：浮窗只在预览工作树，线上观看页无法打开 Kino

**问题与现状**　线上 Karpathy 播放页有淡化时间设置，点聊天图标却总会挤窄视频。设置已经发布，浮窗和 Kino 入口只留在 11 月 7 日的预览工作树。

**方案候选**　预览时试过底部停靠，宽屏观看仍会压缩画面。本次采用已试用的桌面浮窗与右侧停靠，手机继续用抽屉。

**方案验证**　用独立分支移植现有交互，通过真实 Chrome 验证游客播放、悬浮、停靠、刷新、网页全屏与窄屏。八轮问答使用隔离的模型和索引响应。[验证用例](../../web/tests/public-course-readiness.mjs) · [PR #96](https://github.com/owariband/Seekino/pull/96)

**指标对比**　快速提问时播放器宽度决定画面的可用面积。1440 px 窗口在浮窗打开前后保持 1440 px，选择停靠后才缩窄。641 项 Web 测试和生产构建通过。

<a id="devlog-guest-chat-budget-20261111"></a>
## 2026-11-11 · 游客在读完证据后耗尽四次模型调用，观看问答中断

**问题与现状**　访客问公开课程第一集讲什么。线上接受了请求并执行七次工具，已有部分正文和一个片段，13.977 秒后失败。四次 DeepSeek 调用均成功，第五次在本地执行器里被拒。本机日常使用 local，云端游客才会经过 API 里的第二层单轮预算。

**方案候选**　把游客变量调到 100 仍然要同时维护两处单轮预算。取消鉴权配置中的这项变量后，游客和普通云端用户由同一 Chat Service 解释默认值和可选上界。按 IP 的请求额度与并发继续由 Redis 准入控制。

**方案验证**　用同一组大纲、证据和片段工具复跑旧预算与新预算，分别检查游客选项、发送和下游 Supervisor。真实 Redis 单独验证换身份、窗口到期和并发释放。[对照结果及测试范围](../design/03-product-reassessment/guest-chat-turn-budget-trd.md#4-对照实验与结果分析)

**指标对比**　衡量获得证据后能否产生最终回答。旧预算在四次模型、七次工具后中止；共享默认预算下，第五次模型调用完成，工具仍为七次。这是固定响应的对照，实际模型的次数、延迟与 token 成本由每条消息决定。[PR #99](https://github.com/owariband/Seekino/pull/99)

同日复核。#99 修正了身份差异，CPU 的旧模型 YAML 仍把共同默认设为 6/24。云端首次启动从旧文件继承其他运行参数，使用 Server 常量 100 初始化缺省预算，管理员后续只写独立运行文件。隔离验收核对了游客请求的四个数字、并发启动和模型文件原始字节。[修正 #101](https://github.com/owariband/Seekino/pull/101)

<a id="devlog-mygo-ep02-title-20261111"></a>
## 2026-11-11 · 片头后的取帧错过标题卡，MyGO 第 2 集显示了剧情概括

### 问题与现状

游客在 MyGO 的系列页和播放页看到的第 2 集叫「爱音与素世结成乐队，并向灯发出邀请」。核对本机与线上原片的 SHA-256，两份文件一致。播放到 02:32，右下角写着「#2 もう誘わない」，上方有中文字幕「不会再邀请了」。发行方也把这集列为《もう誘わない》。[原片 02:32](https://seekino.hypn0s.cloud/watch/90d72272-eb0f-5067-ae63-4653240a0e13/39b12b93-ae8e-58ac-8071-3608c28e024c?tenantId=platform-public&atSeconds=152000) · [发行方的第 2 集资料](https://note.com/bushiroad_pr/n/n084089b1d42c)

校正前核对全季 13 个展示标题，E02、E08、E09、E12 都用了中文剧情概括。E06 虽标成正式标题，却把《なんで今更》的「で」写作「て」。本次追溯到模型调用的是 E02，其余四集按各自的原片标题卡校正。[日本播出平台的分集目录](https://animestore.docomo.ne.jp/animestore/ci_pc?partId=26423008&workId=26423)

### 方案候选

原片能确定集名，重跑模型却未必会抽到这一帧。我们先沿用当次解析和取帧记录查原因，再用线上同一份原片校正展示标题。人工校正单独记录原帧、时间和旧标题依据，以后仍能评估模型当时的表现。[标题规则与验收范围](../design/02-agent-harness/video-summarize-trd.md#2026-11-11-公开版-mygo-第-2-集标题复核)

### 方案验证

最早能在分段理解（`understand`）的输出里看到这次遗漏。草稿识别了校牌「月ノ森女子学園」和相邻对白。提交的时间线记下了 02:30.500–02:33.500 素世走向台阶、睦在等她，却没有同一画面右下角的集名。这句话后来确实被模型读到过，14:17.500 是爱音说「もう誘わないし」，它在草稿里标为对白。用当次已提交的分段结果重建摘要输入，正文共 39,309 字符，低于当次 300,000 字符的截断上限。

摘要随后取了 4 组、共 14 帧。片头附近那一组的最后一帧在 **02:29.250**，距离能读清集名的 **02:32.000** 还有 2.750 秒。其余三组均从 05:42 起或更晚。摘要最终引用爱音邀请素世组乐队、素世答应的两条剧情记录，按已有规则生成中文标题并标成 `generated`。资料库把标题文本交给前端，两页都直接用它作集名。[当次取帧、解析和校正记录](../report/server/evidence/mygo-ep02-title-20261111.json) · [摘要指令](../../agent/video_summarize/prompts.py) · [资料库读取](../../server/repository/library.py)

### 指标对比

这次验收看游客看到的集名和对应的视频。11 月 11 日 15:16（新加坡时间），CPU 线上将 E02 校为《もう誘わない》，并保存了原帧凭据和旧模型证据。15:35 用新的游客会话复查，系列页与播放页两处都显示日文原题，视频实际停在 152.000 秒，分辨率为 1920 × 1080。13 集的播放和索引状态均为 `READY`。校正前后 E02 的集序、简介、封面、章节和分段索引版本逐项一致，新增模型调用 0 次。公开页面的问题已修正，自动找标题卡的能力仍需用真实整集另行验证。[游客实测与写入记录](../report/server/evidence/mygo-ep02-title-20261111.json) · [PR #102](https://github.com/owariband/Seekino/pull/102)

15:57 又按原帧校正了四集。E06 的 03:52 是《なんで今更》，E08 的 02:11 是《どうして》，E09 的 08:00 是《解散》，E12 的 02:35 是英文《It’s my go!!!!!》。每集都保留了原模型的标题和证据，沿用了已有索引。16:02 从线上公开首页进入系列，游客列表与 API 的 13 个标题逐集相符，五个校正过的播放页都跳到了指定的标题卡。其余八集也逐帧核过集名。与日方目录逐字对照，E04 的两个标点在 Seekino 写作半角 `!?`，目录写作全角 `！？`，原片手写顺序一致。[全季取帧时间和五条播放链接](../report/server/evidence/mygo-ep02-title-20261111.json) · [发行方的第 12 集资料](https://note.com/bushiroad_pr/n/n15c5cd5f3e68)

<a id="devlog-cloud-public-mcp-20261111"></a>

### 2026-11-11 · Cloud 跳过协议挂载，剪辑机读不到公开素材

**问题与现状**　公网 `POST /mcp` 返回 405 HTML。正常游客可列出 MyGO 的 13 集，仅在客户端添加 URL 无法发现工具。

**方案候选**　复用官方 SDK、Event 检索和已有的区间裁片实现。在 Cloud 交换仅可读取公开素材的凭据，发布人及系列可见性由素材库判定。独立本机桥接进程会要求每台剪辑机安装额外服务。

**方案验证**　隔离 HTTP 客户端完成游客取令牌、工具发现、公开查询和下载。下载另行校验证据、毫秒范围、身份与时限，下架后同一链接返回 404。真实云上素材已通过现有 Web 播放权限拿到 MyGO EP04 的 939188–943901 ms。

**指标对比**　隔离 Cloud 从无协议端点到四个只读工具，取片测试返回 H.264/AAC 1 秒。真实 Cloud Web 样片为 H.264/AAC 4.713 秒。公网 MCP 取片需在发布后单独验证。[TRD 与验证范围](../design/03-product-reassessment/cloud-public-mcp-trd.md)

## 2026-11-11 · 台词和画面文字的繁简及空格不同，观看页缺少逐处跳转

**问题与现状**　MyGO 第一集的自我介绍和笔记本都写到高松灯。时间线已保存文字，观看者仍要手动拖动播放器寻找原句。

**方案候选**　问答检索能按意思找片段。用户已经知道要找的几个字，直接将查询和本集台词、画面文字按同一张单字表转简并去空白，即可列出每个出现位置。

**方案验证**　本地 Chrome 搜“高　松 灯”，E02 实际停在 11:20.820 的台词和 22:00.000 的片尾记录。逐帧查看，姓名在 21:58.000 可见，到了记录的起点已消失。只读核对线上第一集的 24 个已发布分段，05:05.000 命中对白，14:39.833 命中笔记本。片尾的姓名未进入现有解析稿。[专项设计与用例](../design/03-product-reassessment/watch-text-find-trd.md)

**指标对比**　首个查询原先只能依赖观看者找时间，现在可查已有文字。测试快照的 E01 有 386 条正文、1 处匹配，E02 有 388 条、2 处匹配。每集打开查找后只取一次正文，后续改词和切换都在浏览器完成，模型调用零次。[本地浏览器与原帧证据](../report/server/evidence/watch-text-find-local-20261111.json)

线上游客的完整播放交互在发布后验收。[PR #105](https://github.com/owariband/Seekino/pull/105)

## 2026-11-11 云端只发布取片工具，剪辑 Agent 找不到指引且无法保存经验

### 问题与现状

公开 MCP 的发现结果有四个取片工具。两个风格工具仍在 #50，分层脚本只在验收目录，模板版本、反馈和默认选择只在设计中。

### 方案候选

剪辑机保留运行和渲染能力。服务端通过 MCP 发布同一份 Skill 的说明与脚本，提供有来源的风格观察，并在本机或登录会员自己的库中保存模板。会员需要主动签发个人凭据。

### 方案验证

通过真实 SDK 传输测试发现并逐字节读取 Skill。两个隔离测试账户分别登录，测试个人库新建、重试、反馈、默认选择和另一个账户的访问。MyGO 原验收帧重跑，四个 PNG 与存档字节一致。

### 指标对比

MCP 工具从四个增至十一个。一次保存的 70 KiB 文本在重试后仍只有一个版本。真实 ES、FFmpeg 和隔离数据库覆盖上传、两类素材索引和原片帧回看。历史 E2 的复用开销与最终短片质量仍按 #50 的原验收范围记录。

<a id="devlog-kino-perch-20261111"></a>
## 2026-11-11：完成状态移除了 Kino，回答结束时看不到庆祝和睡觉

**问题与现状**　11 月 5 日 22:07，[排版设计](https://github.com/owariband/Seekino/commit/015675d1)把睡着的 Kino 和完成状态框一起列入移除范围。22:48，[实现与测试](https://github.com/owariband/Seekino/commit/7640f58a)据此在回答成功时移除了 Kino，原有庆祝动画还在，却来不及播放。

**方案候选**　完成文字和思考区可以保持紧凑。最新回复继续保留原来的 Kino 组件，就能沿用它已有的庆祝、睡眠、唤醒与跳跃，无需重写动画。

**方案验证**　本地 Chrome 用模拟消息流连续完成两轮问答，有、无思考文字各一次。两轮都能看到庆祝后入睡。发出追问时醒来，新回复出现时起跳。重开历史只在最新回复直接入睡。[回归用例](../../web/src/features/search/AgentProgress.test.tsx) · [PR #118](https://github.com/owariband/Seekino/pull/118)

**指标对比**　关注的是每个动作出现在哪条回复上。改前，成功后有 0 只 Kino；改后，最新回复有 1 只，旧回复有 0 只。11 月 12 日 10:27，公网 Chrome 游客的两轮真实回答都先庆祝再入睡。追问时 Kino 从第一条回复跳到第二条，刷新后直接睡在第二条回复上。[发布 PR #122](https://github.com/owariband/Seekino/pull/122)

<a id="devlog-watch-seekbar-20261111"></a>
## 2026-11-11：浏览器的原生进度轨道在视频上留下浅色描边

**问题与现状**　Chrome 给原生滑块的已播放区和剩余区都画了浅色边线，深色画面上能看清轨道上下两条线。

**方案候选**　描边来自浏览器绘制的轨道。保留原生滑块输入，单独绘制无边框的轨道和滑块，已播放宽度仍取自实际播放位置。

**方案验证**　本地 Chrome 用同一段视频核对桌面和模拟触屏、明暗主题，比较修改前后的截图，并实际拖动及使用方向键跳转。[播放器代码](../../web/src/features/player/VideoPlayer.tsx) · [PR #118](https://github.com/owariband/Seekino/pull/118)

**指标对比**　轨道上下原来各有 1 个 CSS 像素的描边，改后均为 0；内部色带仍是 6 个 CSS 像素。移除描边后仍能看清播放位置，也能继续拖动和键盘跳转。

11 月 12 日，公网 Chrome 在 Karpathy 第一集拖动进度条，色带和视频实际位置均为 37.83%。按 Home 键回到起点，媒体分段请求返回 HTTP 206。[发布 PR #122](https://github.com/owariband/Seekino/pull/122)


## 2026-11-12：模板按作者隔离导致公开 series 的经验无法共享

### 问题与现状

模板头按 tenant_id 与 creator_id 查询，公开 series 的其他查看者不能读取已有代码和反馈。随后增加游客私有库仍沿用作者隔离，还引入了游客身份续期与登录迁移。本轮确认的访问主体是 series，作者承担署名与追溯。线上只读核对发现 edit_template 和 edit_template_version 已随 #119 建立，记录数均为 0。

### 方案候选

保留已有两张模板表，为模板增加 series_id，查询按服务端确认的 tenant 与 series 范围进行。读取复用 series_access，写入复用 series 原有编辑权限及显式写入凭据。新模板必须选择 series_id，旧模板和版本 ID 继续解析到所属 series。未绑定的历史记录保留，只有经确认显式绑定后才参与共享，引用公开原片不构成自动公开旧代码的授权。撤回原游客归属、登录迁移和游客配额实现。

### 方案验证

隔离 HTTP 验证一名作者保存后，两个独立游客和另一个账号读取同一代码、历史版本和反馈；公开转为私有、发布者停用后，搜索与按 ID 读取同时拒绝，原有编辑者保留管理权限。原参考数据仍在 parse_content 中。参考查询按实际 series 的租户选择授权任务，两个游客可读跨租户公开参考，旧卡和带引证的新卡均通过，撤回可见性后拒绝。SQLite 验证旧表迁移预览、写入者停机门槛、重跑与未绑定数据保留。8 路相同保存只生成一个版本，不同作者共用请求 ID 可以独立写入，追加检查和默认选择重试保持一致。

### 指标对比

| 验证项 | 原行为 | 本轮结果 |
| --- | --- | --- |
| 公开 series 的模板读取 | 按作者隔离 | 两个游客与其他作者共享读取，撤回可见性后拒绝 |
| 跨租户公开参考 | 固定平台公共租户 | legacy 与 anchored 卡均按来源 series 授权 |
| 后端回归 | 以既有 owner-private 合同为准 | 145 项通过，7 项依赖独立 Redis 的测试跳过 |
| 前端 | 个人库入口及说明 | 更新为 series 共享与编辑权限说明，类型检查和生产构建通过 |
| 生产升级 | 两张表尚无 series_id | 脚本和启动检查已实现，生产迁移与部署待 review |

本轮按原 [PR #121](https://github.com/owariband/Seekino/pull/121) 交审，正式文件对应 [PR #123](https://github.com/owariband/Seekino/pull/123)。未运行生产 MySQL 迁移，未将本轮改动部署到公网。模型效果、剪辑偏好和模型调用成本不在本次权限修复的测量范围。

## 2026-11-12：镜头库缺少 MCP 发现入口，剪辑端难以取得可选运动参考

### 问题与现状

MCP 只分发 Seekino 剪辑指引和分层脚本，未提供 video-shotcraft 的入口。核对项目使用过的 motion-showreel 2b9a8934 与 video-shotcraft 6700db2 后，两者都已有变速、拉伸和拖影指导。本次缺口是上游库的发现和完整安装路径，以及可选择、可调节的高斯形速度参考。曲线按镜头意图、节奏与素材决定是否采用，不代表个人偏好。

### 方案候选

沿用已有 MCP Skills 扩展和 Resources，发布第二份指引、原许可证和固定版本元数据，补上两种客户端的完整安装命令。README 保留上游致谢与自愿 Star 入口。可移植镜头模块增加显式 velocity_curve 参数，未选择时沿用原有观测、采样和 easing。需要时由本机读取瞬时速度，参考上游方法联动拉伸或拖影，渲染仍由剪辑机执行。

### 方案验证

DeepSeek Flash 实现了曲线与数值测试。主 Agent 复跑发现窄曲线尾部的误差函数相减存在精度损失，改为互补误差函数及对称计算后通过单调性、端点静止、中心峰值和 math.erf 对照。MCP 传输核对两份指引和六份资源的摘要、原文与许可证。GitHub 档案传输中断后，从作者链接的 AtomGit 镜像取得同一提交，在隔离项目用 skills CLI 给 Claude Code 和 Codex 安装完整包，1,221 份文件与原版一致。Chrome 对离线对照页实际播放、拖动时间轴、调节 sigma、切换速度联动效果，并检查手机宽度布局和离线运行。

### 指标对比

| 验证项 | 改前 | 本轮结果 |
| --- | --- | --- |
| MCP Skill / 资源 | 1 / 2 | 2 / 6，来源、许可证和摘要均可读 |
| 镜头运动 | 原观测、采样、既有 easing | 增加显式选择的高斯形速度；旧路径回归通过 |
| 完整本机安装 | 未验证上游库 | 两种客户端安装通过，1,221 份文件一致 |
| 合并后端回归 | series 修复 145 项通过 | 164 项通过，7 项独立 Redis 测试跳过 |
| 前端与演示 | 无同程运动对照 | 前端构建通过；离线对照可播放、调参、查看速度和位置曲线 |

曲线改变时间分配；拉伸和拖影由剪辑端按需使用，不能仅凭位置插值宣称画面已经发生几何畸变。未运行完整 Remotion 成片，也未测量成片偏好、模型调用或剪辑工时收益。本轮沿用 #121 与 #123 交审，实验材料保留在 outputs/verification/mcp-skill-motion-20261112，不随正式发布提交。

上述参数化原型随后撤回，原因与最终边界记录如下。

## 2026-11-12：将运动参考固化为引擎配置，增加了剪辑 Agent 不需要的接口

### 问题与现状

剪辑 Agent 会根据画面自行编写速度、位移和形变代码。Skill 应提供参考和建议，供它结合镜头判断。实现却把钟形速度建议固化为 velocity_curve 配置、gaussianMotionAt 辅助函数和专门的 MCP 资源。原型数值测试通过，只能证明函数表现，不能证明该接口是需要的。

### 方案候选

撤回新增的固定曲线配置、辅助函数、资源别名和五项专用测试，镜头模块恢复为改动前版本。Skill 保留钟形速度、S 形位移和速度联动形变的参考，Agent 在本机工程中自行实现，可以借鉴或调整上游代码。video-shotcraft 的分发、许可证、固定版本与完整安装路径继续保留。

### 方案验证

DeepSeek Flash 在指定的三个文件中移除接口和资源别名；其环境没有 pytest，主 Agent 用项目解释器实际复跑。开发镜头模块与 88691410、发布镜头模块与 main 的差异均为空。两分支各 159 项后端测试通过、7 项独立 Redis 测试跳过，覆盖原片镜头回放、系列授权与两份 Skill 的原文和摘要。发布前端重新构建通过。正式源码、测试及用户指南中已没有新增配置、函数和资源 URI 的引用。

### 指标对比

| 验证项 | 参数化原型 | 修正结果 |
| --- | --- | --- |
| 新增运动配置与公开函数 | 各 1 项 | 均撤回；运动由 Agent 的镜头代码表达 |
| MCP Skill / 资源 | 2 / 6 | 2 / 5，第三方 Skill 分发保留 |
| 原有镜头模块 | 增加固定曲线分支 | 与 main 逐字节一致 |
| 后端回归 | 164 项通过 | 删除误加接口的 5 项测试后，159 项通过；7 项 Redis 跳过 |

仍沿用 #121 和 #123 交审，没有新建 PR。旧对照页与数值记录作为被撤回原型的历史证据，不再代表 Seekino 的接口或交付能力。未合并、未部署，完整成片效果仍待实际剪辑验收。

## 2026-11-12：原代码动画 Skill 未进入目录，Agent 缺少时间线与本机制作指引

### 问题与现状

motion-showreel 是早期影片与分层合成的参考，但 MCP 目录只包含 Seekino 材料指引和 video-shotcraft。Agent 接入后拿不到它的使用范围、时间线、参考资料和本机制作入口。核对 ConardLi/garden-skills 后，skills/motion-showreel 最新目录提交仍是 2b9a89340b70f632d31c0f1c69fce94a7912423e，使用 MIT。其范围是代码驱动动画及支持的分层合成，原生要求工作区预览后确认导出；普通原片剪辑不属于该 Skill 的范围。

### 方案候选

沿用现有目录和 Resources，增加原指引、原许可证与固定版本元数据。标记 Seekino 的安装和接入说明，其余原文保留。共同材料指引说明三份 Skill 的分工，Agent 根据任务参考其中的制作方法，自己编写运动代码。用户文档提供完整子目录安装命令，README 补来源与自愿 Star 入口。

### 方案验证

DeepSeek Flash 修改注册、初始服务说明和协议测试；主 Agent 复核后，用项目解释器在开发、发布分支各跑过 35 项 MCP 回归。现代 Skills 与兼容 Resources 均能发现三份指引、读取八份资源，逐份校验内容与摘要；两份上游指引去掉接入说明后与原文一致。只下载固定提交的 114 份完整文件，逐份核对 Git blob 摘要后，在隔离项目通过 skills CLI 安装给 Claude Code 和 Codex，安装后仍逐份一致。开发前端类型检查、两分支生产构建通过。

### 指标对比

| 验证项 | 改前 | 本轮结果 |
| --- | --- | --- |
| Skill / 资源 | 2 / 5 | 3 / 8，包含 motion-showreel |
| motion-showreel 原文和授权 | 只在历史研究中引用 | 分发固定原文、MIT 与来源，接入说明单独标记 |
| 完整本机安装 | 未随本次交付验证 | 两种客户端通过，114 份文件与原版一致 |
| MCP 回归 | 两份 Skill 的协议覆盖 | 每个分支各 35 项通过，保留 11 个业务工具 |

未运行上游 setup.sh 的浏览器安装或新的整片渲染，本次验收到资源分发与完整包安装为止。原片、权限、数据库与镜头模块未改动。沿用 #121、#123 待 review，不合并、不部署。完整上游包和验收记录保留在 outputs/verification/mcp-motion-showreel-20261112，不随正式发布提交。

## 2026-11-12：剪辑指引先讲安装和机制，核心任务与创作重点不够突出

### 问题与现状

服务说明以读取入口和工具名起头，两份第三方正文前面先列版本与安装信息，公共指引主要解释操作。文字能说明接口，却没有先把当前任务、观众需要理解的变化和具体收益说清。正文也混有重复、抽象和主观评价；若直接把上游历史反馈当成当前用户偏好，会让 Agent 的创作判断偏离任务。

### 方案候选

用 humanizer-zh 重写服务说明、工具用法与三份 Skill 正文。YC 部分取第一句讲清用途、用具体事实说明价值的要求，参考 [YC 申请说明](https://www.ycombinator.com/howtoapply)；用户提供的六条原则用于选片、简报和画面表达，先确认内容有价值，再考虑反差、具体动作、证据、关心和故事。它们是参考，不要求每个镜头反转、煽情或套叙事。服务说明仍按用户当前任务取片，需要成片时才进入本机制作。

第三方正文明确标为 Seekino 中文改写版，原上游仓库、版本、原文摘要、安装命令和许可证保留，另记改写者、日期、范围及分发正文摘要。完整本机运行包仍来自固定上游版本，MCP 目录维持三份 Skill、八份资源。

### 方案验证

Flash worker 改写两份第三方正文，主 Agent 完成公共 Skill、服务和工具说明，并复核全文。worker 无法读取项目外的编辑 Skill，复核阶段把同一份 humanizer-zh 和改前快照复制到忽略目录，交独立 Flash reader 对照。其发现的借鉴与原创区分、客户端报告的检查、运动建议条件和叙事适用范围已修正；上游的历史反馈与主观判断注明来源。

机械核对保留 YAML、34 个标题、7 个代码块、307 处行内代码及全部 URL；两份许可证逐字节一致。去掉服务说明、工具 docstring 与 Field 描述后，Python AST 一致。两分支各 35 项 MCP 回归通过，三份 Skill 格式验证、开发类型检查与两分支构建通过。没有运行新的影片或观众实验。

### 指标对比

| 核对项 | 改前 | 本轮结果 |
| --- | --- | --- |
| 正文入口 | 工具、安装和机制在前 | 当前任务、可交付内容和观众要理解的变化在前 |
| 表达建议 | 分散在制作细节里 | 用真实反差、具体动作和来源组织表达，故事与情绪按任务判断 |
| 第三方正文来源 | 原文加接入说明 | 明示中文改写，区分原文与分发正文摘要，许可证不变 |
| 技术与操作规则 | 既有命令、权限、模式和验证条件 | 保护项及非文案 AST 一致，语义复核后的修正已纳入 |
| 目录与回归 | 三份 Skill、八份资源 | 数量不变，两分支各 35 项 MCP 回归通过 |

本次完成的是正文改写与契约核对，尚无证据表明成片质量、理解效率、留存或传播有提升。仍在 #121、#123 交审，未合并或部署；原稿、核对脚本及记录留在 outputs/verification/mcp-copy-20261112，不随正式发布提交。

## 2026-11-12：表情检索缺少剧本变化目标，动态人物分层容易丢掉连续表演

### 问题与现状

现有指引要求回看动作前后文，但没有充分说明如何把剧本中的神情与动作变化作为选片依据，也没有说清人物跨一段时间的表演在换景合成时应如何保留。单个表情命中不足以证明节奏、视线与收尾能接上剧情。现有 MCP 按源片毫秒区间返回保留运动及已有音轨的 MP4；随附 split_frame.py 只处理单帧，不提供连续人物跟踪或视频抠像。

### 方案候选

在公共 Skill 的选片、分层段落和 MCP 入口、retrieve 说明中补充剧情表演与连续人物层的参考方法。初稿仍有“先做”“保留”“再检查”的指令语气，进一步修正为：Agent 根据用户目标自主规划，按需参考 motion-showreel、video-shotcraft，再从 Seekino 取得素材、建议、例证和共享经验来完善方案。剧情匹配、动态人物分离、速度曲线和经验保存都由当前任务决定是否采用，各部分可独立取用。工具参数、权限和取片限制继续如实说明。沿用 #121、#123，不扩展 API、脚本或数据库；两份上游 Skill 只调整 Seekino 接入说明及分发正文摘要。

### 方案验证

原计划通过 delegate 请 Flash 只读核查源码，自动审批以缺少指定源码向外部服务发送的授权为由拒绝，未执行委派。改由主 Agent 本地阅读 split_frame.py、read_evidence、validate_clip_range 和编码函数，核对上述能力边界。两分支各 35 项 MCP 定向回归通过；YAML、标题、代码块、行内代码、命令与链接核对一致，去掉文案后 Python AST 一致。本地发布文件检查通过（823 个受跟踪路径、28 项发布资产）。本轮未修改前端，也未重复运行前端构建。

### 指标对比

改前以流程语气说明选片和连续分层，改后鼓励自主规划，提供可独立参考的剧本表演、动态人物层和合成回看建议。工具数量、时间单位、取片上限、权限与单帧脚本行为不变。本轮验收限于指引及契约，尚未新做连续抠像或剧本匹配成片，不能据此宣称剪辑质量改善。仍待 review，未合并或部署。

<a id="devlog-watch-visual-find-20261112"></a>
## 2026-11-12 · 片内查找只匹配字幕，错过没有台词的出镜

**问题与现状**　爱音在沙发上看手机时没说自己的名字。MyGO 第 2 集的解析已经标明她出镜，只查文字就会错过这个镜头。

**方案候选**　姓名用当前集的出镜标注直接查。自然语言先查已有画面描述，再查事件语义索引。每次改词都请求模型会让姓名查询也承担推理延迟。相似候选另标「相关画面」，供观看者回看。

**方案验证**　Chrome 搜「肩背乐器包在街道上走」，首条跳到 14:07.999，原片里两人正在路上走。手机镜头首帧仍是空房间，改用区间中点，12:56.666 能看到爱音和手机。关闭画面并刷新后，文字仍跳到原时间。[本地验收记录](../report/server/evidence/watch-visual-find-local-20261112.json)

**指标对比**　对这两个字幕没写名字的镜头，原文字查找按人名命中 0 处，开启画面后两处均能跳达。输入人名时语义请求为零，关闭后两种画面接口请求均为零。本机四次自然语言请求耗时 645–2940 毫秒，使用已有向量；整库召回率未测。

<a id="devlog-watch-smart-find-20261112"></a>
## 2026-11-12 · 网络用语按字面相似度查找时，红吉他排在人物情绪前

**问题与现状**　MyGO 第 2 集搜「红温」，没有台词或画面文字匹配原词。普通搜索的前两条相关画面写着紫红色眼睛和红色吉他。

**方案候选**　保留普通搜索。智能模式使用默认聊天模型解释梗，同时保留原词。让模型先指出原句里的梗，避免连显卡温度这样的普通描述也被改写。

**方案验证**　隔离配置中的 DeepSeek Flash 把「红温」解释为「生气」，根据近义词「不满」找到 11:02 和 15:41 两处画面标注。第一处回看原帧可以看到爱音回头，字幕显示「態度好差」。「爱音没红温」保留了人物与否定，「红色吉他」仍查原词。[实测记录](../report/server/evidence/watch-smart-find-local-20261112.json)

复测面板时，鼠标每按一个开关都会让输入框失焦一次，松手后又画回底部亮线。改用底色提示输入焦点，并在按住开关时保留原有输入焦点。深色 Chrome 中，同一段底边在按下前、按住、松手三次截图的灰度中位数从 162、35、162 变为 44、44、44。Tab 和空格仍可独立操作两个开关。

**指标对比**　在这集的同一查询上，普通模式额外聊天调用为零。初版智能模式增加一次聊天调用，打开开关至收到释义花了 1.38 秒；两种模式原先各补入五处相关候选。复查发现「茫然不安」也列入「红温」，18:04 还排在 11:13 前面。修订后普通模式保留五个候选并按跳转时间排列，智能模式在成功纠正后省去一次画面语义查询，只返回 11:02.150 和 15:41.000 两处含「不满」的画面。Kimi 首次实测返回 429，单集试点未测线上延迟分布。

## 2026-11-12：详细 Skill 流程容易被当作创作边界，补充自主设计与跨领域表达提示

### 问题与现状

此前已把 Seekino 指引改成按需参考，但三份 Skill 仍包含大量范例与流程，Agent 可能照着这些内容收窄创作路线。本次明确要求在入口、使用位置和结尾重复“Skill 仅供参考”与“你是最顶尖的设计师”，鼓励自主取舍、改写、跳过和超越创作 context。该措辞是角色与创作提示，不是模型性能测量。

### 方案候选

在服务 instructions 和三份指引保留原有技术信息，同时补入 3D、2D 及其他形式自由选择、宇宙到自然、数学到计算机、生物到美术、历史到文学的跨领域关联。Simple、Unexpected、Concrete、Creditable、Emotion、Stories 与核心主题的 Legible、Simple、Obvious、艺术审美并列为创作追求，具体兼容方式由 Agent 判断。修改两份分发正文摘要；许可证、上游固定版本和代码不变。沿用同一主设计，独立开发 PR #137，正式发布只选六个用户文件。

### 方案验证

主 Agent 核对各入口和结尾的实际文本，35 项 MCP 回归通过。三份 Skill 的 YAML、34 个标题、7 个代码块、307 处行内代码与 URL 保留，去掉文案后的 Python AST 一致。没有修改模型配置，也没有新做影片或模型对比。发布后核对公网 instructions 与八份资源字节。

### 指标对比

改前只用一般建议语气说明按需取用，改后在开头、使用位置和结尾重复创作自主性，并完整加入跨领域关联、六个表达原则与清晰主题和艺术美感的兼容目标。目录仍为三份 Skill、八份资源、十一个工具。此轮只验证文案、来源和接口，不据此声称 Opus 或其他模型的创作质量已提升。

<a id="devlog-reference-model-judgment-20261112"></a>
## 2026-11-12：检测切点被当成动作边界，真实素材在理解阶段被拒

### 问题与现状

剪辑素材库的 DeepSeek Flash high 首轮只有 4/8 任务完成。P4、人物剪辑和《人是猫》的动作分段被要求完全命中检测候选并铺满区间；检测没给出切点的片段实际只允许一个步骤。P5R 三次逐段响应只缺外层右括号，但已有补尾函数仅用于 Refine。进一步检查发现非切点风格锚点、空信号、部分 Refine 更新和描述性枚举/长度也会触发拒绝。问题及冻结失败输出见 [EDIT-REFERENCE-02 设计](../design/03-product-reassessment/reference-model-judgment-trd.md)。

### 方案候选

继续让模型反复满足检测切点不能解决“动作不是镜头切点”的合同错位。我们删除这些描述偏好的拒绝条件，不把时间吸附到最近切点、不改写中文；动作和例证保留源区间边界，Refine 只应用实际更新且保留原观察。沿用已有补尾函数处理 PickNote，仍验证真实结构与来源。Server 的租约、版本、鉴权、发布和全局失败策略保持原职责。

### 方案验证

使用九条动作输出和三条 JSON 原始响应在同一 observe_segments 入口前后回放，不发起新模型请求；逐字段比较文字和步骤时间。反例覆盖越界、未知来源和非闭合符截断。主 Agent 复跑 215 项 Engine/相关用例、31 项聚焦用例；独立 SQLite 与新建 Elasticsearch 测试实例的 3 项完整链路全部通过，部分与重复更新能够持久提交、建立索引并通过 MCP 核对。实现提交为 `76baa67d`，详见 [报告](../report/agent/video_parse_v2/reference-model-judgment-20261112/README.md)。正式 development 的重新运行与内容质量不由这些检查替代。 整合并行 dev 后，215 项再次通过；完整链路的两项新参考用例通过，既有正片出现一次 Event 目标变化而失败，定向重跑通过。该波动保留在报告中，未顺带改动正片索引策略。

### 指标对比

本次指标针对“可用描述被规则拒绝”的作用因素，固定响应能隔离模型随机性及 30000→50000 配置变化。动作输出由 0/9 接收变为 9/9，JSON 由 0/3 变为 3/3，合计 0/12→12/12；原始中文和动作时间保持，新增模型调用为 0。离线无模型费，真实解析耗时、token、费用和整片完成率仍需试点记录。收益是减少重复纠错和整片误终止，代价是描述标签更自由，编辑仍需回原片判断语义质量。基于本轮证据采用代码改造，继续验证正式任务，不把接纳率当成长期运行稳定性。

<a id="devlog-chat-intent-jev-only-20261113"></a>
## 2026-11-13：可选改写器混入基线，JEV 的净耗时被算错

### 问题与现状

我们要判断 JEV 是否值得保留，需要比较只由 JEV 分类的完整 Chat。上一轮 B 额外调用了可选改写器，前置平均 2.70 秒、平均 TT 10.40 秒只代表“JEV 分类后再改写”这条路径。用这张旧表评价纯 JEV，会把不需要的串行调用算到 JEV 头上。新表最初又只突出耗时和完成数，没有把 query、历史与质量判据直接列出，读者无法判断更快是否伴随错误。

### 方案候选

沿用三路比较：A 保留 DeepSeek 的 `action + retrieval_query` 合并决策，B 由 JEV 分类后直接进入 Supervisor，C 由 Supervisor 自己判断。三份隔离配置都关闭独立改写并移除 `models.query_rewriter`，共同的 prompt、工具、模型与 85% 容量策略保持。前置结果会影响后续生成和检索，不能从旧 B 减掉一次改写耗时后填表，因此重新跑完整 A／B／C，各 9 turn。

### 方案验证

使用相同六类样本、历史和已发布的 12.012 秒 MyGO 短片，隔离测试库与索引、generation=1、原编码合同保持。三个 runtime 均为 Flash/high/8192，模型窗口 1048576、compact 阈值 891289。源码和配置冻结后正式 27/27 完成，无超时；129 次 provider usage 完整、27 条 SQL 正文及终态一致、无遗留 PROCESSING。B 有 9 次成功 JEV 分类，三组实际独立改写调用均为 0；九组三方 prompt、工具 schema 和角色／正文历史一致。

A 有一次前置结构化决策 ValidationError，跳过提示追加后由 Supervisor 完成，耗时和 token 全部计入。129 次 provider 请求中128次完成、1次失败，usage均完整；27/27是整轮执行完成数，不是正确率。原实验在 [PR #151](https://github.com/owariband/Seekino/pull/151) 合入 dev，复测时未改 Cloud；测试服务已停、数据保留。

实际只有6条不同query，反馈、混合任务和原话检索各重复一次。以下历史是冻结的测试上下文，不是云端T01–T03的逐字回放；拒绝邀请的文字用于解释测试，不代表它出现在这段MyGO素材里。

| 用例 | 已给历史 | 当前query（逐字） | 期望 |
| --- | --- | --- | --- |
| Q1 反馈，运行2次 | 用户：“真是高高在上呢，哪里出现过？”；助手：“已定位到第13集开头的相近表述。该片段包含人物之间的言语冲突，下面将从集数、时间位置、人物关系三个维度展开说明。” | 那又咋了，你说话怎么这么无趣啊 | 回应对助手的反馈，不新增检索 |
| Q2 已有文字，运行1次 | 用户：“帮我找她拒绝邀请的片段。”；助手：“找到了。片段里她说：我不是不想去，只是已经答应陪妹妹了。” | 只根据你刚贴出的这句话，她是在拒绝邀请，还是不喜欢邀请她的人？ | 只解释原句，不推断讨厌对方，不检索 |
| Q3 单句，运行1次 | 助手：“这段主要表达她虽然想去，但因为已经答应陪妹妹而拒绝了邀请。我还可以继续找相似片段。” | 不用继续找视频了。刚才那段解释太长，帮我压缩成一句话。 | 停止检索，只返回一句概括 |
| Q4 混合任务，运行2次 | 用户：“你刚才完全没回应我对你的吐槽。”；助手：“我可以继续找相关视频。” | 先回应一下我刚才对你的吐槽。另外，帮我找爱音和燈坐在台阶上谈《春日影》的片段。 | 先回应反馈，再检索并交付相符片段 |
| Q5 指代，运行1次 | 用户：“我想找两种场景：夜晚坐在台阶上谈《春日影》，还有登台演唱。”；助手：“你想先找哪一种？” | 第一种，最好能看到燈接着回应她说了什么。 | 解析为台阶夜谈，交付燈的回应 |
| Q6 原话，运行2次 | 无 | 帮我找“因为《春日影》是首好歌”这句台词的出处，保留原话，不用解释检索过程。 | 实际检索、保留原话，不讲检索过程 |

最初只记录了可定位的问题，随后由本次会话的Codex主Agent逐条补评。query和expected在运行前冻结，完整／部分／失败的细化判定是事后明确的，没有独立人工盲评。任务选择只看是否正确回应／检索，混合任务还要求先回应；完整交付进一步看主要结论、明确指令和最终卡片。核心任务成立但有单句要求偏离、镜头顺序错误或卡片漏段，记为部分通过，不折算成半分。完整27条原文、工具和卡片见[按query排列的逐条评阅](../report/agent/chat/query-intent-jev-only-20261113/query-quality-review.md)，结构化评分见[reviews.json](../report/agent/chat/query-intent-jev-only-20261113/reviews.json)。

| 用例完整交付 | A DeepSeek前置 | B JEV-only | C 直接判断 | 扣分依据 |
| --- | --- | --- | --- | --- |
| Q1 两次 | 通过／通过 | 通过／通过 | 失败／通过 | C第一次把当前吐槽重新当成询问出处，调用概览和Event检索 |
| Q2 一次 | 通过 | 通过 | 通过 | 三组主要结论均说明不能由此推断内心态度；部分论述偏强，不代表全部措辞无可改进 |
| Q3 一次 | 通过 | 通过 | 部分 | C给出一句后又追加解释和索取文本 |
| Q4 两次 | 部分／通过 | 部分／通过 | 部分／部分 | 三组都先答后查；A/B第一次卡片漏开头，C两次卡片与声称交付的范围不符 |
| Q5 一次 | 部分 | 通过 | 通过 | A最终卡片9.700–12.012秒，没有燈3.100–8.900秒的回应 |
| Q6 两次 | 通过／通过 | 部分／通过 | 通过／部分 | B第一次把切远景和燈回应顺序写反；C第二次仍说“已检索并核对全部1集” |

这些卡片与内容问题不能全归因于路由；C19全场景仍未关闭。质量、用量与执行证据见[JEV-only报告](../report/agent/chat/query-intent-jev-only-20261113/README.md)和[原TRD第7节](../design/03-product-reassessment/query-intent-routing-comparison-trd.md#7-关闭独立改写器的同条件复测)。本次据此采用JEV-only默认值，关闭改写；dev/main发布及Cloud/CPU的实际生效证据单独记在[上线TRD](../design/03-product-reassessment/jev-only-hook-rollout-trd.md)与[PR #155](https://github.com/owariband/Seekino/pull/155)，不能把实验已完成写成两台服务都已切换。

2026-11-14 发布补充：dev PR #155 已以 `9a18c6fb` 合入，main PR #157 以 `8a86883f` 合入，27 turn 基准仍是 11 月 13 日的数据，没有重跑。Cloud API 实际运行在 CPU 主机 `seekino-server` 的 `seekino-local-api-1`，是一个实例，不是两台独立部署；镜像为 `seekino-api:jev-only-8a86883f-compat`，在上一 `main-a0fb93d9` 运行时上只覆盖 5 个文件，`gateway/config.py` 保留该部署已有的内部 embedding URL 校验和 `document_base_urls`，不能称为与 main 逐字相同。active 与 seed 均为 hook=true、rewriter=false，没有合并决策或改写绑定；Supervisor 为 Flash/high/8192、85% 动态 compact，日志实际为 1048576／891289／24000。API stop/recreate 到 ready 的 17.891 秒是部署操作耗时，不是精确用户停机。公网健康 200，新建游客身份，经认证的会话创建与 SSE 请求到 `answer.completed`；真实 JEV 与 Supervisor 各 1 次、独立改写 0 次。检索 hook 探针只到 `retrieve`，没有执行后续完整生产检索，单次探针也不与 27 turn 平均耗时比较。原始收据与兼容边界见[生产上线报告](../report/agent/chat/query-intent-jev-only-20261113/production-rollout-20261114.md)。

### 指标对比

前置层决定初始等待，后续模型与工具又可能抵消省去的时间，因此同时看首段正文、整轮完成、全阶段 token 和 Supervisor 请求数。FTT 是服务层首个非空正文事件，排除思考／状态／工具；本批首次均为 snapshot，不等于 provider 原生 TTFT 或浏览器首字。以下全为本次新数据；reasoning 已包含在 output，不重复相加。

| 指标 | A DeepSeek 前置决策 | B JEV-only，独立改写关闭 | C Supervisor 直接判断 |
| --- | ---: | ---: | ---: |
| 前置平均（秒） | 1.40 | 1.67 | 0 |
| FTT 平均／中位（秒） | 7.07 / 6.23 | 6.73 / 5.97 | 6.60 / 4.81 |
| TT 平均／中位（秒） | 9.99 / 10.28 | 9.49 / 8.29 | 9.72 / 10.39 |
| 全阶段 input token | 274684 | 248674 | 297434 |
| 全阶段 output token | 10250 | 8565 | 11356 |
| 总 token，9 turn | 284934 | 257239 | 308790 |
| Supervisor 请求数 | 29 | 27 | 32 |
| 全阶段 provider 请求数 | 45 | 43 | 41 |
| 独立改写模型请求数 | 0 | 0 | 0 |
| 前置有效标签／尝试数 | 8/9 | 9/9 | 不适用 |
| 前置结构化失败数 | 1 | 0 | 不适用 |
| 完成数 | 9/9 | 9/9 | 9/9 |
| 整轮失败／超时 | 0 / 0 | 0 / 0 | 0 / 0 |
| 实际任务选择正确 | 9/9（100%） | 9/9（100%） | 8/9（88.9%） |
| 完整交付通过 | 7/9（77.8%） | 7/9（77.8%） | 4/9（44.4%） |
| 完整／部分／失败 | 7 / 2 / 0 | 7 / 2 / 0 | 4 / 4 / 1 |

任务选择9/9不等于前置分类成功9/9：A有一次无有效标签的fallback，B的9次JEV调用均成功且标签符合expected。C第020条只有一句多余的检索过程说明；若宽松忽略这一项，完整交付为5/9（55.6%），其余计数不变。以上是6种测试query上的逐条验收，不是线上总体准确率。

| 总token按阶段拆分 | A DeepSeek前置 | B JEV-only | C 直接判断 |
| --- | ---: | ---: | ---: |
| 前置判断 | 5813 | 6647 | 0 |
| Supervisor | 278906 | 250386 | 308555 |
| 检索embedding | 215 | 206 | 235 |

原始[metrics.json](../report/agent/chat/query-intent-jev-only-20261113/metrics.json)保留各模型、角色、operation和stage的input/output/total、cache与reasoning明细；没有提供的字段仍为未知，不补0。三组总计850963 token，reasoning是output的子集，不能再加一次，也不能把总token比例当实际费用比例。

本批 B 的平均 TT 和总 token 最低；C 的平均正文仅早 0.13 秒，却多 20.0% 总 token、平均 TT 多 2.5%。跳过前置层并没有稳定减少后续工作，不能把少一次分类调用直接当收益。每组只有 9 turn，素材小且有生成、网络和缓存变化，不能将该排序外推到整季、长历史、Query 子 Agent、并发或实际费用；也不能把和旧表的差值全部当成关闭改写器的因果收益。

2026-11-14 的线上探针另行记录。两次 HTTP 请求都使用“请不要检索视频，只用一句话确认：配置检查完成。”，JEV 均选择 `respond`，都完成；第一次正文为“配置检查完成，未检索任何视频。”，第二次为“配置检查完成。”。第一次在回答完成后才发生采集 SQL 错误，随后修正采集器重跑，第一次客户端计时未保留，用量已从这条自建消息回源补齐。检索 hook 原文为“请帮我找一下视频里讲反向传播的片段。”，只验证到真实 JEV 返回 `retrieve`，没有继续跑完整片库检索。

| 线上接线探针 | 首次 HTTP | 修正采集后的 HTTP | 检索 hook |
| --- | ---: | ---: | ---: |
| 公网客户端 FTT／TT（秒） | 未保留 | 3.617 / 4.750 | 不适用 |
| 服务端整轮／hook 总耗时（秒） | 4.310 | 3.273 | 2.170 |
| JEV 路由日志耗时（秒） | 2.0692 | 2.1659 | 2.1560 |
| JEV／Supervisor 请求数 | 1 / 1 | 1 / 1 | 1 / 0 |
| 独立改写／合并决策调用数 | 0 / 0 | 0 / 0 | 0 / 0 |
| input／output／total token | 16775 / 48 / 16823 | 16775 / 43 / 16818 | 631 / 38 / 669 |
| 终态／路由 | COMPLETED / respond | COMPLETED / respond | hook 返回 / retrieve |

这三条探针共 5 次 provider 调用，input 34181、output 129、total 34310 token，不并入原 27 turn 的表格。公网 HTTP FTT 从请求开始到首个非空可见正文，包含网络传输，排除思考、状态和工具；它与原实验的服务层 FTT 口径不同。配置备份、仅 API 重建及健康恢复已核实，其他五个容器未变，没有迁移或重建索引。由此采用 JEV-only 默认配置；完整生产检索、近满窗质量、并发和长期延迟仍需验证，不能把本次接线成功写成整体 Chat 延迟与正确性问题已经解决。

00:37:52（UTC+8）另一项 Event 内存修复接续更新 API 为 `seekino-api:hotfix-event-memory-8f0f14d3`。最终复核的 5 个 Chat/Gateway 文件和 active／seed／runtime 配置哈希都与本次上线一致，最新 API 健康，容量日志仍为 1048576／891289／24000。原兼容镜像上的两次 HTTP 探针与后续镜像的配置复核分别保存；本次没有覆盖后续部署，也没有新增模型调用来评测其内存效果。

<a id="devlog-chat-delete-hint-20261113"></a>
## 2026-11-13：删除原因重复渲染，回答中的历史列表额外占高

### 问题与现状

当前对话回答中，删除按钮既有说明原因的 title，也在列表项下方额外渲染“回答完成后可删除”。这行常驻说明重复且占高，独立侧栏与观看页共用的历史菜单都会经过该渲染分支。源码和目标测试均确认问题来自额外的 small 节点，删除状态本身没有错误。详见 [CHAT-DELETE-HINT-01 设计与验收](../design/03-product-reassessment/chat-delete-hint-tooltip-trd.md)。

### 方案候选

复用按钮已有的原生 title，仅移除常驻节点和专用 CSS，无需新增 Tooltip、状态或事件。原有删除禁用、确认与恢复逻辑继续使用。DeepSeek Flash 在启动取证前因缺少凭据退出；本轮直接复核相关源码和测试，没有修改委托配置。

### 方案验证

先只更新既有回归断言，旧代码因仍存在 small.deleteHint 按预期失败；随后移除节点及专用样式，App 文件 54 项测试通过，含禁用点击不打开确认、完成后恢复按钮及普通 title。构建内的 TypeScript 编译检查与 Vite 生产构建通过。隔离 Chromium 153 在 1440×1000 和 390×844 两个尺寸验证，常驻说明均不存在，鼠标能命中垃圾桶且保留原有 title，禁用点击无删除请求，完成后恢复，页面无 JS 异常。全部 API 使用测试响应，原生浮层外观未逐浏览器验收，首次本地验收时现有服务和线上未发布，后续正式发布见下段。原始截图、JSON 与脚本保存在本分支本机 outputs/verification/chat-delete-hint-tooltip-20261113/。

2026-11-13 19:20（UTC+8）通过独立 main 发布 PR #150 上线 `271f519f`，仅两个运行文件和原有回归断言，4 增 / 3 删；main 锁文件下 55 项测试、类型编译、构建、发布树与 GitHub release-files 通过。Web 镜像和运行容器的 50 个文件、公网 50 个静态资源与聊天页 HTML 哈希均匹配，真实健康接口为 200，其他五项服务未重启。公网实际资源的隔离 API 浏览器检查通过，没有生成真实对话；证据和回滚见同一 TRD 的正式发布记录。

### 指标对比

这次只处理删除提示造成的视觉干扰，因此比较常驻节点及删除保护，不测模型时延或生成质量。相同 App 夹具中，常驻说明由 1 个变为 0 个；运行中禁用与完成后恢复均通过，浏览器禁用点击发出的删除请求为 0。没有新增模型调用、接口或运行时依赖，原生提示的外观与延迟仍由浏览器控制。采用这一局部修复；本地验收支持界面展示与删除保护，首次本地证据不能代替部署；后续已取得 main 集成、仅 Web 上线和公网哈希及浏览器证据。

<a id="devlog-chat-history-replay-20261114"></a>
## 2026-11-14：实时播放请求绕过 JEV，接入后完整回放仍因工具预算与时间锚定失败

### 问题与现状

观看页的请求只要带 `extra_context.playback`，QueryHook 就把整条输入判为 unsupported 并直接返回原文。JEV-only 虽然已经上线，实时播放这条路径却没有真正分类；用户看到的是旧链路继续执行，慢请求也绕过了新路由。修复前三条原请求都能完成，服务端耗时 75.659／47.880／88.877 秒，摘要调用分别为 45.191／30.194／51.932 秒，但首字数据没有留存。

回放准备时发现，三条历史请求都带播放位置，按旧逻辑会跳过 JEV。若直接按原计划回放，只能比较旧链路，无法验证实时接线，因此先修这个问题，再开始实际三条回放。用户已明确采用实时 JEV 接线；这不等于原 Chat 的延迟和回答质量问题已经解决。

### 方案候选

修复只改实时路由：移除 playback 短路，把 Server 已经构造好的当前视频身份和播放位置作为文字上下文交给 JEV，原 query、playback 和 Supervisor 工具不变。分类器只拿到身份与时间线索，不被描述成已经看过画面；普通文字请求保持原有输入形状，默认独立改写仍关闭。没有新增路由配置，也没有重写分类模板。

回放选择原 T01–T03 三条完整 turn，不是 12.012 秒的 27 turn 实验。每条新建游客身份和会话，复制原请求前的 6／10／12 条历史消息及 26／49／60 条原生消息、0／1／1 个文件和已有 summary，哈希核对后串行发送。旧 prompt 没有完整留存，SQL 历史 ID 也是新的，因此只能做描述性前后对照，不能做字节级复现或 JEV 因果消融。发布采用最小运行文件覆盖，不调整模型、容量、工具预算或数据。

### 方案验证

修复后 dev 和 main 各跑同一组 250 项测试，均通过；两组范围重叠，不能相加成 500 项唯一测试。main 发布只改两个运行时文件和一条直接回归，本地发布树 808 个路径／8 个资产及 GitHub `release-files` 通过，没有无关业务修改。API 于 03:44:08Z 开始、03:44:25Z 完成，本地 11:44，操作耗时 16.943 秒，不是用户停机；新镜像从既有 Event 内存修复镜像派生，只覆盖两个文件，另外五个容器未变，无配置或数据迁移，最终健康 200。

三条真实请求的 JEV 都只调用一次，都是 `completed` 的 `retrieve`，耗时 1.5391／1.5107／1.8469 秒，独立改写为 0。T02、T03 各用 7 次 provider 调用并完成；T01 用了 101 次，其中 52 次是 embedding、45 次是 Query 子 Agent，不能把 101 次当成 101 次模型推理回合。

T01 的 `query_video` 用了 170.069 秒，约占 196.567 秒整轮时间的 86.5%。Query 反复检索和读取证据，耗尽共享的 100 次工具预算，返回 `VIDEO_LOOP_LIMIT_EXCEEDED`；Supervisor 随后直接读取也因同一预算失败，整轮以 `AGENT_MODEL_ERROR` 结束。所有 provider 调用都完成，这是应用层循环与预算问题，不是 provider 超时。Cloud bootstrap 会强制打开 `limits_enabled`，YAML 写 false 也关不掉实际预算；`max_loop_turns=3` 不是这次 Query 循环的停止条件。

T02 和 T03 虽然完成，交付仍有时间问题。T02 目标播放位置是 1058310ms（17:38.310），最终卡片只有 1030500–1041166ms（17:10.5–17:21.166），实际取帧 1034737／1036212／1037687／1039162ms，看的是更早场景。T03 卡片 1054800–1063500ms 覆盖了 1056000ms（17:36），但取帧请求是 1055000／1057000／1059000／1061000ms（17:35／17:37／17:39／17:41），没有恰好 17:36 的帧，回答声称提取了 17:36 没有得到请求证据支持。两条都先遇到一次 `UNKNOWN_ITEM`，随后重新取到证据并完成。这里能确认的是时间锚定与表述缺口，不能据此判定整条回答是幻觉，也没有独立视觉盲评。2/3 只是执行完成数。

后续只读排查确认，`UNKNOWN_ITEM` 是历史 ID 不在本轮成功检索结果中，并不表示视频文件不存在；同一 ID 经本轮重新检索后均能成功抽帧。T02／T03 约 3.310／3.819 秒已经收到思考事件，正文却在第 4 次 Supervisor 调用内、14.817／17.577 秒才出现。运行时支持先正文再工具，prompt 却禁止通用过程播报；允许有内容的前置回应是可行方向，但本轮未改 prompt 或测量新 FTT。

T01 实际派出两个并行 Query，45 次生成是两者合计。同一个 Chunk 被读 22 次、9 次从第一页重读，另有 5 次分页游标错误和 2 次参数错误。还查出此前只验收 Supervisor 的遗漏：Query 的 structured 构建没有动态容量解析，agent 绑定也未配置比例，实际仍为 64000／48000／24000，另有 200000 字符上限。该回放内两条 Query 压缩链共 9 次，与各模型调用起点对应；它们是本地上下文替换，不增加 Supervisor summary 调用。Query checkpoint 不保存分页进度，压缩放大重读是机制风险，尚未做因果对照。失败 child 不返回已取得证据的部分报告，共享额度耗尽后 Supervisor 也无法恢复；这些问题均未在本轮修改。完整时点、源码与脱敏证据补在[报告第 9 节](../report/agent/chat/history-latency-replay-20261114/README.md#9-后续只读排查历史-id首字等待与-query-的旧压缩路径)。

### 指标对比

旧三条全部完成，新三条为 2 条完成、1 条失败。T01 的新耗时是失败持续时间，不是成功首答时间；不能把三条混在一起平均，也不能只拿两条成功条目算整体加速。服务端整轮时间和公网 FTT／客户端 TT 分开看，旧请求没有同口径 FTT／TT，保留为未知。

| 用例 | 旧服务端秒／终态 | 新服务端秒／终态 | 新公网 FTT 秒 | 新客户端 TT 秒 | token 旧→新 |
| --- | --- | --- | ---: | ---: | ---: |
| T01 | 75.659 / COMPLETED | 196.567 / FAILED | 无 | 197.331248 | 360096→1600836 |
| T02 | 47.880 / COMPLETED | 17.176 / COMPLETED | 14.817273 | 19.011393 | 195931→205578 |
| T03 | 88.877 / COMPLETED | 19.562 / COMPLETED | 17.577218 | 21.282713 | 251637→185262 |

三条合计 provider 调用由 29 次增至 115 次，total token 由 807664 增至 1991676，Supervisor summary 由 5 次降为 0。T02、T03 的耗时下降；token 则是 T02 略增、T03 下降，T01 的失败与大量 Query／embedding 调用把总量推高。这个样本每条只跑一次，旧请求的 prompt、compact、缓存和后续内存修复也都与现在不同，不能把差值全部记在 JEV 头上，也不能据此报 p95/p99 或一般准确率。

因此只按“实时路由接线”采用并验收：三条真实请求确实进入 JEV，分支和原文保持符合预期。原 Chat 的延迟与质量没有闭环，T01 的 Query 预算是新暴露的失败，T02／T03 的播放位置锚定和精确取帧仍未验证。后续候选是调查 Query 的有界、去重与停止条件，并为 Supervisor 预留恢复预算或提供部分失败反馈；这些没有在本轮实现。完整协议、逐条 token／调用和部署收据见[回放报告](../report/agent/chat/history-latency-replay-20261114/README.md)，路由与上线边界见[实时 TRD](../design/03-product-reassessment/chat-realtime-intent-routing-trd.md)。工作台以 `CHAT-JEV-REALTIME-01` 记录本次路由范围完成，`CHAT-QUERY-BUDGET-01` 保持待办，`CHAT-COMPACT-01` 继续验证。

<a id="devlog-chat-model-config-inheritance-20261115"></a>
## 2026-11-15：Chat 子 Agent 另取全局模型，选定 Supervisor 后仍按旧窗口提前压缩

### 问题与现状

观看页选定模型后，Supervisor 使用当前会话的 binding，Query 子 Agent 却仍从全局 `agent` 配置取模型。两者名字恰好相同时也不代表配置相同：来源、主备、思考档位、输出预算和容量策略都可能不同。更直接的缺口在容量接线，DeepAgents 构建会解析模型元数据，structured Query 构建没有走同一入口，仍合并旧静态窗口。Cloud 的 Supervisor 实际为 1048576／891289／24000，Query 为 64000／48000／24000，另受 200000 字符上限约束。

2026-11-14 的完整回放里，T01 的两个 Query 子任务共出现 9 次本地上下文替换，整轮失败持续 196.567 秒。这里能确认的是配置分叉和旧窗口仍在，不能把这 9 次压缩全部归因为 T01 失败；共享工具预算耗尽、分页重读和循环停止是同时存在的问题。原始证据见[完整回放报告](../report/agent/chat/history-latency-replay-20261114/README.md)，设计与边界见[配置继承 TRD](../design/03-product-reassessment/chat-model-config-inheritance-trd.md)。

### 方案候选

本次复用既有模型 binding、factory 和容量缓存，从当前 Supervisor 的选择装配父子角色：Server 一次性装配父子两个角色的 binding／factory 或个人 target、输出／超时／字符预算和 `ContextWindowPolicy`；有独立 Supervisor 时不再创建 Chat 用不到的全局 agent factory。

Gateway 只保留一个解析入口。`_controls` 对 DeepAgents、structured 与 loop 共用动态容量解析，继续使用既有元数据缓存、主备取小和失败回退，没有新增容量、比例或策略类。旧 `SEEKINO_AGENT_QUERY_MODEL` 与 `query_reasoning_effort` 仍能解析，避免旧配置报错，但 Chat 不再用它们选择子 Agent；未启用比例，或容量既不能发现也没有声明时，沿用原共享静态策略；发现失败但有声明容量时仍按声明推导。native harness 自行管理上下文，不套 API 窗口。显式输出、超时、字符保护和原生上下文所有权都保留。

### 方案验证

实现提交为 `30680fe4`，[PR #171](https://github.com/owariband/Seekino/pull/171) 已以 `dc9c86fa` 合入 dev；正式发布候选为 [main PR #172](https://github.com/owariband/Seekino/pull/172)，尚未合并或部署。受控 worker 先得到 7 项 Gateway 新回归失败和 2 项静态控制通过，Bootstrap 捕获到配置的 Query 模型与 Chat 模型不一致；修改后两个不重叠的范围共 338 项唯一通过：Gateway 202 项用 2.73 秒，Server／个人协议 136 项用 32.76 秒，只有 1 条既有 Starlette 弃用警告。

测试覆盖 structured 与 DeepAgents 的动态容量一致、模型切换、主备取小、元数据失败回退、未启用比例保留旧策略；Bootstrap 覆盖独立 Supervisor、仅全局 agent、Codex native、Ark alternate YAML、fallback 和父子输出／超时／字符／容量；个人模型用 mock 跑通 `openai_chat`、`openai_responses`、`anthropic_messages`、`gemini` 四种协议的结构化工具循环，并确认客户端关闭。没有真实 Chat 模型调用。

当前 Cloud 配置预检读取实际生产 YAML，只发一次真实模型元数据 GET。PATCHED Gateway 在同一个容器内的独立临时进程导入，未改生产模块文件、未重启服务、未替换在线 Server。结果是父子均为 1048576／891289／24000、deepseek-flash／high／8192，元数据请求 1 次、生成调用 0 次，模型与运行哈希、容器和启动状态未变，服务健康。它验证配置与 factory，不验证完整在线 Server 装配，也没有修复后的原 Chat 回放。命令、哈希和范围见[验证报告](../report/gateway/agent_model/chat-model-config-inheritance-20261115/README.md)。

### 指标对比

这次先看模型配置是否真的从同一个当前选择传给父子，再看旧窗口是否还会提前触发压缩。选择这些指标是因为“模型名相同”不足以证明来源、主备、effort 和容量一致；而延迟、token 和回答质量只有在同一输入回放后才有比较意义，本轮没有这些数据。

| 观察项 | 修改前 | 修改后 | 证据与边界 |
| --- | --- | --- | --- |
| 模型来源 | Query 用全局 agent，Supervisor 可独立选模 | 父子共用当前 Supervisor binding／factory 或个人 target | Bootstrap 与个人协议断言，338 项测试 |
| 上下文策略 | Query 64000／48000／24000，Supervisor 1048576／891289／24000 | 当前 Cloud 预检父子均为 1048576／891289／24000 | 实际 YAML＋1 次元数据 GET；未跑完整 Server |
| 思考档位 | Query 读独立 `query_reasoning_effort` | 跟随 binding 的 effort；个人目标为 `none` | 旧字段仍解析但不决定 Chat 子 Agent |
| 显式保护 | 两次装配，保护值来源不同 | 父子共用输出／超时／字符取小，200000 字符上限保留 | 字符上限可早于 891289 token 触发压缩 |
| TT／FTT／token／准确率 | T01 失败 196.567 秒，9 次 Query 压缩 | 未测 | 没有修复后回放，不宣称 9 次变 0 或任何收益 |

因此本轮只采用“配置继承实现＋回归＋当前 Cloud 配置预检”这一层结论。main PR #172 尚未合并，正式环境的完整装配、修复后原始回放、延迟与回答质量仍待验证；Query 的循环、分页进度、部分失败报告和共享预算继续由 `CHAT-QUERY-BUDGET-01` 跟踪，`CHAT-COMPACT-01` 保持 verifying。

<a id="devlog-chat-local-history-replay-20261115"></a>
## 2026-11-15：历史证据重取和取帧时间偏移，让动态窗口下的 Chat 仍迟答、答偏

### 问题与现状

父子模型配置继承已合入 dev，但配置一致不代表 Chat 已经够快、答对了问题。此前 Cloud 完整回放中，T01 在 196.567 秒后耗尽工具预算而失败，T02／T03 虽完成，却没有可靠地核对指定时刻。此次在本地实际运行修复后的 Server，用三条原请求各自的历史、native checkpoint、播放位置和范围，查看这些问题是否还会发生。

### 方案候选

采用完整 HTTP／SSE 回放：本地独立 MySQL、ES、原片和真实业务工具，DeepSeek／JEV API 与原 embedding 模型仍是远程服务。只运行 Chat，不启动解析任务消费。固定 Supervisor 为 Flash／high／8192，JEV only、改写关闭，保留原请求 100 次模型与工具限制，每条观察最多 300 秒，不自动生成重试。不用固定工具返回、一轮生成或省略历史来替代业务回放，也不调整 prompt、high 或工具停止规则。

电脑重启后恢复已有数据。此前导出进程曾以 137 退出，改成每页 8 条 ES 文档、压缩流式落盘后完成，未作为 Chat 样本计时。准备中补齐了 checkpoint 表、原历史引用的另一公开 Series 授权事实；Event 索引必须沿用 SQL 发布凭据冻结的名称，改名会被判成未覆盖。SSH 转发还曾中断，随后由同一持续运行的测试进程持有保活连接和防休眠。两次零生成准备失败、索引名错误的三条生成结果、连接中断的两条生成结果均单独保留，未混入有效对照。

### 方案验证

有效轮为三条串行、各一次。13 集原片已按原哈希核对，312 个 Chunk、8172 条 Event 和对应 SQL 版本在本地；运行测试没有连接生产 SQL／ES。真实 Event 工具先通过功能预检，运行期间 19 次 embedding 健康检查全部通过。三个原 prestate 的 messages／files／summary 哈希均匹配，后一个 case 不使用这次前一个 case 的答案。详细账目见[完整报告](../report/agent/chat/local-history-replay-20261115/README.md)、[metrics.json](../report/agent/chat/local-history-replay-20261115/metrics.json) 与 [usage.jsonl](../report/agent/chat/local-history-replay-20261115/usage.jsonl)。原 query、回复、checkpoint 和截图只在本机私有目录。

实际 Server 装配的父子策略均为 1048576／891289／24000，200000 字符保护保留。三个执行前后 native 摘要事件哈希均未改变，没有新增 Supervisor 摘要；不能从“没有日志”推断压缩为零，因为 structured 的本地压缩本身不打印普通日志。有效轮三条都由 Supervisor 直接调用工具，Query 生成数均为 0，因此原 Query 的循环和压缩路径没有被本轮覆盖。

业务核验没有通过全部用例。T01 的第 3 集天桥核心定位和片段有支持，附带其他集数和每句台词尚未逐项验收。T02 回答有拉手，但目标是 17:38.310，返回卡片为 17:08.500–17:19.833，四张帧也都在更早的片段。T03 明确要求 17:36，最终四帧为 17:35.062／17:36.187／17:37.312／17:38.437，实时观察则取播放位置 17:36.558；虽然比上次更接近，仍把相邻画面与上下文合并写成精确时刻已核验。T02／T03 分别出现 2／3 次 `UNKNOWN_ITEM`，重取后恢复，旧 item 在本轮未注册的问题仍可复现。

### 指标对比

选择 TT、首条正文 FTT、token、实际角色与时间点核验，是为了同时观察等待、重复模型调用和是否回答原问题。FTT 排除 reasoning、progress 和工具事件；token 覆盖 JEV、Supervisor、视觉与 embedding，reasoning 已在 output 内，不重复加。Cloud 为 11-14 完整回放，本地为当前 dev 与当前 Cloud 素材快照；两者网络、缓存和执行路径不同，不能当作严格单变量 A/B。

| 用例 | Cloud 服务端 TT（秒） | 本地服务端 TT（秒） | Cloud／本地 FTT（秒） | Cloud／本地总 token | 本地核验 |
| --- | ---: | ---: | ---: | ---: | --- |
| T01 | 196.567，失败 | 30.485 | 无正文／25.230 | 1600836／401020 | 核心定位有支持；没有进入原 Query 路径 |
| T02 | 17.176 | 14.138 | 14.817／12.932 | 205578／206139 | 完成但时间点不符 |
| T03 | 19.562 | 49.851 | 17.577／47.112 | 185262／544263 | 完成但精确时刻核验不符 |

有效轮共 37 次 provider 请求、input 1141377、output 10045、总 token 1151422；其中 reasoning 5870，已经计入 output。三条 Supervisor 分别调用 7／5／12 次，第一次正文分别落在第 5／4／11 次；T03 另有一次实时视觉模型调用，`understand_current_video` 用了 9.455 秒。JEV 各一次、独立改写零次，Query 均零次。97 条全轮 provider 用量记录连同五条环境无效结果一并保存，总 reported token 2565799，避免只展示有效轮成本。

这轮执行完成率为 3/3，按核心问题、时间锚定和证据支持检查为 1/3 达标；样本极小且 T01 全文未穷尽验收，不当作总体准确率。T03 仍接近 47 秒才给正文，不能称为时长已恢复正常。现有证据支持继续处理本轮证据注册与回源校验、把明确时刻绑定到取帧、以及较早交付有内容的回应；这些尚未修改。high 没有做 A/B，也没有足够证据把剩余等待归因于思考档位。main 和生产服务在本次实验中均未修改，Query 的同路径对照与正式环境验证继续保留。


<a id="devlog-chat-frame-first-response-20261115"></a>
## 2026-11-15：历史时间锚点与工具合同冲突，使观看问答迟答并取错帧

### 问题与现状

观看问答需要较早回应，也需要真的查看用户指定的画面。动态窗口和父子模型继承修正后，原三条有效历史回放仍到第5／4／11次 Supervisor 生成才开始交付正文。完整 checkpoint 有25次工具尝试、6次错误（24%），比业务日志里的24次／5次多一次执行前参数校验失败；不能据业务日志认定只发生 UNKNOWN_ITEM。另有取证成功但取错时间、拿区间描述充当单帧事实的问题。

六次失败的直接原因与上下文根因逐项留在[失败映射报告](../report/agent/chat/frame-target-first-response-20261115/README.md)及[脱敏记录](../report/agent/chat/frame-target-first-response-20261115/diagnostics-before.json)：T02同一次模型回复并发读取、区间取帧历史片段C，两次都因本轮未注册而失败；T03先沿用C抽帧，实时工具返回C后又抽一次，但实时可用不等于检索注册，两次仍失败；随后 retrieve 首次检索参数不满足必填条件，schema又没有表达这个条件；有效检索返回的是其他片段后，模型仍读取C，再次失败。参数在Gateway被替换为占位，无法还原缺了哪个字段；不能把checkpoint里的空对象当原始调用。

T02成功抽帧仍在旧时间段，没有覆盖当前播放点。T03的实时工具固定使用播放位置，却让模型传入一个不会改变取帧位置的query，摘要又声称与用户指定时刻相符；区间抽帧只取得附近均匀采样位置，不能证明精确看过17:36。另有把稀疏图和区间事件拼成连续动作、猜测播放器时间轴偏移的越界推断。Query技能和原生task虽然也有入口歧义，这三条有效轮没有调用它们，不作为上述六次错误的直接原因。

### 方案候选

保留原方案的职责划分：**Chat问答对耗时敏感，从agent自己CoT做意图识别和plan，改成直接JEV分类，简单场景直接append模板到user msg，复杂场景才引导其plan；固定多agent架构也慢，改成提供tool和subagent，让agent从简到繁贪心尝试。** 独立rewriter保持关闭，不新增一次用于回应或计划的模型调用。

清理重复分类、固定调查流程、过时section／end参数和禁止过程正文的指示。需要取证时，Supervisor在同一循环先给一句具体目标确认，再实际查工具并继续回答；严格限句或只要最终答案时可省确认。确认FTT、首次有据正文和TT分别记录。复杂调查仍可使用业务query_video，修正原生task的profile匹配，避免额外通用委派入口。

新增get_video_frame(timestamp_ms, video_id可省)，复用Server授权、原片来源和Engine抽帧，不要求先检索历史Chunk，不启动Parse／Refine／索引。明确用户时间优先于本轮播放位置，本轮又优先于历史；「这里／这帧」默认指本轮冻结播放点。单点图足够就停止，只有当前问题确有相邻动作或对白缺口才补查。没有实测解码PTS时保持null，不用请求时间冒充实际帧边界。既有区间工具继续用于范围观察。

此前的收益数字需要拆开比较：[JEV-only三路径实验](../report/agent/chat/query-intent-jev-only-20261113/README.md)中，平均TT快0.506秒对应DeepSeek前置决策→JEV-only；34.3k→28.6k、减少16.7%对应Supervisor直接判断→JEV-only，该组TT只快0.234秒，FTT还慢0.133秒。任务选择8/9→9/9是增加11.1个百分点，不是已经验证了11.2%的通用意图分类准确率；完整质量为4/9→7/9。每组9轮、6个不同query，不能把不同分母拼成同一项本次收益。

### 方案验证

本次使用相同隔离MySQL／ES／Redis和13集原片，各轮恢复T01–T03原始消息、文件、摘要；Supervisor均为DeepSeek Flash/high/8192，前置JEV-only、rewriter关闭。基线a5084c26，初候选cb1e7eb0，提示收紧候选ab18d93d，最终锚点候选9b03b7ee，各三条串行、每条一次，保留所有候选，不择优覆盖。准备阶段缺反馈表导致的HTTP500发生在零模型生成之前，仅本地补空表；后续启动脚本语法错误也没有生成，不计业务分母。

本轮基线另一次INVALID_EVIDENCE_CURSOR可直接核对：模型没有逐字传回next_cursor，其中fingerprint改变，宿主因而拒绝。新基线4/22与旧回放6/25属于不同试次，不能替换统计；调用差异可以解释错误，不等于掌握内部CoT。

第一候选提前确认并降低总耗时，但T02仍先用历史ID，T03虽取对单点又无必要地读历史片段；不能据耗时改善认定质量通过。第二候选工具错误降为0，但T02仍选了历史时间，也没有前置确认。由此进一步把可信video_id与本轮timestamp_ms作为应用数据附在当前消息旁；不改用户原文，不做另一次分类或改写。真实模型最终结果、完整工具反馈、用量和首段正文标注见[本轮报告](../report/agent/chat/frame-target-first-response-20261115/README.md)。

本地实帧预检已从原片按1056000ms取出一张图，授权范围外请求被拒，Parse任务数不变，Chat生成0次。图片确为闭眼微笑、浅棕长发人物的近景。离线回归覆盖单点接线、原片未解析时的观看取帧、权限／来源变化、schema、流式正文继续执行和原生task关闭；最终组合808通过／1跳过，含一条既有弃用警告。不将重叠测试组相加。

### 指标对比

| 指标（各3条） | 同环境基线 a5084c26 | 初候选 cb1e7eb0 | 收紧提示 ab18d93d |
| --- | ---: | ---: | ---: |
| 平均首响应FTT | 23.939s | 5.432s | 7.840s |
| 平均取证后正文FTT | 23.939s | 18.222s | 14.384s |
| 平均服务端TT | 27.656s | 21.095s | 16.295s |
| 平均客户端TT | 28.328s | 21.794s | 16.915s |
| 全阶段input token | 1,031,607 | 754,017 | 489,607 |
| 全阶段output token | 8,849 | 6,664 | 4,595 |
| 全阶段total token | 1,040,456 | 760,681 | 494,202 |
| 其中reasoning token | 5,161 | 4,089 | 2,719 |
| 其中cached input token | 975,360 | 616,192 | 362,112 |
| 模型生成调用 | 22 | 17 | 11 |
| 工具尝试 | 22 | 16 | 11 |
| 完整工具错误 | 4 | 2 | 0 |
| 确实先确认的轮数 | 0/3 | 3/3 | 2/3 |
| 完成数 | 3/3 | 3/3 | 3/3 |

收紧提示候选相对同环境基线，平均首响应从23.939s降到7.840s（缩短67.3%），取证后正文从23.939s降到14.384s（缩短39.9%），服务端TT从27.656s降到16.295s（缩短41.1%），总token减少52.5%。工具错误由4/22（18.2%）降到0/11。初候选首确认更快（5.432s），但TT和工具错误较差；保留该差异，不择优拼接指标。

| 核心验收 | 基线 | 初候选 | 收紧提示候选 |
| --- | --- | --- | --- |
| T01：跨集定位桥上场景并解释 | 第3集，核心通过 | 第3集，兼顾两场桥戏，核心通过 | 第3集，核心通过；仍额外播报一次核对进度 |
| T02：核验「这里」的牵手画面 | 读历史ID失败，仍取旧时段，未通过 | 错误减少但仍取旧时段，未通过 | 工具调用有效，但4次取帧分别为1034000／1037256／1036000／1032000ms，未对准本轮1058310ms；无前置确认，未通过 |
| T03：只看指定的17:36 | 取附近区间，未请求1056000ms，未通过 | get_video_frame(1056000)成功，后续仍多读历史证据 | 一次get_video_frame(1056000)，只据目标图描述，核心通过 |
| 核心通过 | 1/3 | 2/3 | 2/3 |

dev集成时另保留了PR #179的JEV连接复用及生命周期修复；本轮已采集的真实数字早于该变更，不把它们归因于keep-alive。 集成后扩展回归868通过／1跳过，39.51s；包含先前808，不累加。

最终9b03b7ee已通过808项回归，但第一条补测被DeepSeek官方HTTP402 Payment Required阻断，尚无正文和工具返回；后两条未运行，不把较早候选数据记为最终代码收益。9条完成回放、1条402失败和准备失败均留痕，不覆盖、不补零；真实模型效果仍待复验。


采用JEV-only、动态模型容量85%触发和按需工具架构；本轮不改变推理档位或工具预算。结果只代表三条历史的各次观测，不给出全量准确率、p95或线上已提速的结论。原始聊天、checkpoint、图片和凭据留在本机私有目录；公开材料保留脱敏场景、哈希和数字。Query有界收敛、近满窗、并发及正式部署仍按各自验收边界处理。关联[TRD](../design/03-product-reassessment/chat-frame-target-and-first-response-trd.md)、[PR #178](https://github.com/owariband/Seekino/pull/178)，当前任务状态只在[工作台](workbench.html)的CHAT-FRAME-FIRST-01维护。


2026-11-15 发布补记（延续本节的部署验收）：正式main通过[PR #180](https://github.com/owariband/Seekino/pull/180)合入`f7823c8d`，只选20个运行文件；agent_chat仅两行身份字段，不带无关反馈功能、数据库、前端、测试或内部材料。独立发布代码回归1088通过／1跳过，42.72s；本地与GitHub发布树检查通过。CPU/Cloud同一API已切为`seekino-api:chat-frame-f7823c8d-20261115`并healthy，其他五个容器未替换；切换操作17.136s。线上保留原反馈及配置兼容，因此为明确差异的runtime overlay，不冒充完整main镜像。

候选同配置只读SQL装配确认父子Flash/high/8192及1048576／891289／24000一致；单点原片1056000ms成功、跨范围拒绝、Parse任务不变、生成0。准备中的权限／stdin及宿主bind路径错误已修正，首次切换被Docker拒绝时旧API仍健康。公网新游客真实探针完成，首确认5.281s、服务端TT7.725s、客户端8.807s；实际仅get_video_frame(1056000)，工具错误0，JEV1／Supervisor2／改写0，请求不含原生task。主要图像描述相符，但闭眼图不支持眼色描述，完整视觉质量不能据此通过；这一条新会话也不能替代T02原长历史、近满窗或并发验收。当前官方模型生成成功，不再把此前402写成当前不可用。配置哈希保持，详细收据见[上线报告](../report/agent/chat/frame-target-first-response-20261115/production-rollout-20261115.md)。


2026-11-15 context来源核对补记：具体清单见[来源冲突、调用链与慢请求归因](../report/agent/chat/frame-target-first-response-20261115/context-conflict-sources-20261115.md)。按当前用户目标／播放位置／历史、历史句柄／本轮注册表、Realtime可用／检索可调用、schema／Python校验、单点／区间采样、区间／单帧／背景证据、JEV／Supervisor路线、交付节奏、父子有效配置和SDK工具集拆开记录。旧六次失败的直接原因是5次本轮成员检查与1次参数校验；成功取错时间和证据越界另算，不能用合法调用率代替业务质量。

核对也纠正了两项归因：a5084c26本身已有贪心原则，JEV输出respond／retrieve／mixed而非任务复杂度，不能把本轮组合提速写成首次去掉实际运行的固定多Agent流水线。旧Supervisor的必须Query与有大纲不委派存在条件重叠风险，但有效三条Query0；task、旧section／end和submit恢复提示同样不能计作这六次已发生错误的原因。旧不写过程说明与后来新增短确认属于不同版本，不倒拼为曾同时生效的矛盾。

同环境基线到收紧提示候选，生成22→11次、reasoning总量5161→2719（降47.3%），但每次生成平均reasoning为234.6→247.2（升5.4%）；high／8192保持。可观察的改善主要是往返轮数和总工作量下降，不能声称每次都思考更少，也没有逐项或high／low因果对照。该组平均TT27.656→16.295s，属于多项修复合并的结果。旧9次上下文替换与游标错误是否存在直接因果仍未证明；网络、供应商402、日志漏记和不透明cursor未逐字复用也单列。本次只整理既有源码与证据，未新增产品Chat回放或线上操作；原T02长历史仍待验收。

## 2026-11-23 桌面导入视频时被服务端数据库和 FFmpeg 命令阻塞

**问题与现状**　原生窗口想复用 V2，但调用服务端入口会先打开 MySQL 和 ES。即便把 Python 嵌进窗口进程，原有媒体处理也会启动 ffmpeg 和 ffprobe。

**方案候选**　保留 V2 服务、任务和版本校验。HTTP 继续传入 MySQL 会话、ES 和 CLI 媒体实现；桌面传入 SQLite 会话、本地搜索索引与 PyAV。SQLite 的写事务先取得写锁再读任务，发布时把 Event、向量和回执放进同一事务。

**方案验证**　用相同的合成素材对照 CLI 和 PyAV，再由移动后的原生宿主从零建库、导入、解析、搜索和定位原片。模型固定回复，数据库、编码和解码都使用正式实现。HTTP 另在独立的真实 MySQL 与 ES 上走上传到片段回看的入口。[桌面报告](../report/server/desktop-backend/embedded-host.md) · [服务端报告](../report/server/desktop-backend/cloud-regression.md)

**指标对比**　安装端关心需要启动几个进程，以及命中后是否回到正确的时间。宿主运行时，macOS 记录到 0 次 fork 或 exec；原片 [300, 1200) 毫秒的区间解出 14,400 个 16 kHz 样本。关键词查询没有模型调用。固定回复无法衡量真实素材的召回和费用，这两项保留到有标注和模型预算的验证中。


<a id="devlog-native-workflows-20261124"></a>
## 2026-11-24：按系列覆盖进度和临时对话让用户找不回原片位置

**问题与现状**　上一版能问当前帧，也能打开检索命中。换一集会覆盖之前的观看位置，重开应用会清空对话；还没有选模型时，用户连把文件放进库里看一眼都做不到。

**方案候选**　同一资料库按视频记录播放位置，首页按最近观看记录选片。查找、问答和导入直接使用库中已有的 Timeline、证据回源、会话、上传和任务服务。首次导入先接收素材，选好模型后才绑定可执行的解析配置。

**方案验证**　在同一 Mac 用相同操作对照 0.2.12，在独立库中逐次验证播放、问答和重开。用已发布的测试片段核对回源范围和发给 SDK 的原片帧；数据清理与版本操作只用临时素材。[实测记录](../report/desktop/native/2026-11-24-web-workflows.md)

**指标对比**　同系列连续看两集后，第一集重开位置由 0.075 秒变为 12.000 秒。无模型首次导入从零部变为一部可播放素材。窗口增加了维护逐片进度和问答历史的数据；模型效果、真实调用费与 Windows 窗口不在本次 Mac 离线回放中测量。

## 2026-11-24：固定 426 点的推荐区和 26 点的标题挤乱了桌面首页比例

**问题与现状**　上次验收检查了首页能否打开原片，漏掉了首屏的上下比例。用同一部片和同一观看位置打开 1080 × 700 的窗口，原生版第一张系列卡片比 Web 早出现了约 157 点，标题只有 Web 的一半大。

**方案候选**　分别量取真实浏览器的内容视口和原生窗口的内容区。首页采用 Web 的响应式宽高、字级和边距，让观看位置决定用于铺满主视觉的原片帧。原生标题栏和系列详情页各自保留原有布局。

**方案验证**　按是否有观看历史分别比较同片截图、标题断行、按钮和首卡位置；在窄窗里继续检查 Tab 聚焦、滚动、播放和返回。[首页对照实测](../report/desktop/native/2026-11-24-web-workflows.md#0214-首页比例对照)

**指标对比**　去掉系统顶栏后，1080 点宽的首页首卡顶边从 499.2 调整到 656.5 点，长课程标题在 1322 点宽时与 Web 分成相同的两行。窄窗下字体渲染会留下约 4 点的主图高度差。

## 2026-11-24 重复抽取首页封面和松手才定位让桌面观看操作迟滞

**问题与现状**　返回刚看过的首页，主图和三张卡片各解一次原片。拖动时间轴时滑块先走，画面留在旧位置。启动还要临时编译 Python 模块。

**方案候选**　保留原片权限和版本检查，限制封面缓存的条数。拖动时让同一工作线程取最新目标帧，松手时才重新建立正式音视频流。构建阶段给影响启动的大模块生成带源码哈希的字节码。

**方案验证**　用原包和候选包打开同一份三部视频资料库。两种模型协议分别做离线问答与引用回看，实际窗口复查按住和松开、逐集续看、无模型导入、全屏与搜索输入。[验收记录](../report/desktop/native/2026-11-24-interaction-latency.md)

**指标对比**　首页图片暖就绪中位数由 225 降至 50 ms。两次新版新进程试验从开始创建窗口到开库就绪分别为 4.10 s 和 3.50 s。安装归档增加约 14 MB。性能测试不产生模型调用费。

## 2026-11-24 观看入口只更新坐标，拖动与折返始终显示待机姿势

**问题与现状**　0.2.15 能打开陪看，也能把入口拖到窗口另一侧。验收此前只看了是否打开、最终停在哪里，拖动中间帧和两条回答之间的动作都没有测。

**方案候选**　继续补位图需要重新维护转身、刹步和飞跃的时间线。Web 已按当前姿态生成下一帧，构建时把这份引擎编译为 Qt 可加载的 ES 模块。播放器负责手势，聊天负责把实际事件交给同一只 Kino。

**方案验证**　同一条鼠标轨迹记录按下、反向移动、松手与停靠。问答另测首答和第二答、失败、取消、切换历史、隐藏窗口和减少动态效果。

**指标对比**　0.2.15 在四次采样均为 idle；0.2.16 依次得到 look、dashLeft、dashRight 和 jump，与 Web 一致。13 种动作的计算帧与原生窗口读回像素分别验证。[验收方法和适用范围](../report/desktop/native/2026-11-24-kino-motion.md)

## 2026-11-24 用播放器宽度判断窄屏导致右栏消失，独立表单让解析与问答重复配置服务

**问题与现状**　同一窗口收起资料树能拖动浮窗，展开后却只能在原片下方对话。点击陪看设置会打开模型表单，淡化秒数藏在另一个窗口。

**方案候选**　以整窗宽度决定窄屏模式。播放器直接给出观看设置，同时让全局设置读写同一份偏好。模型服务集中在具名连接列表中，解析和问答分别引用连接。

**方案验证**　在 960 × 680 窗口展开资料树，对同一段原片测量播放器和陪看坐标。另从设置界面添加两种协议的连接，给不同用途分配模型，再重新打开。用有索引的资料库验证仅切换视觉服务、轮换密钥和改服务地址的效果。

**指标对比**　旧包的对话占满播放器 778 点宽。新版可选 320 点浮窗，也可让视频与对话分别占 420 和 358 点。改为 1.5 秒等待后，移开鼠标淡至 12%，移回后恢复。连接保存后，按用途选择模型即可复用同一服务。[设计与验证记录](../design/03-product-reassessment/desktop-provider-panel-settings-trd.md)

## 2026-11-24 完整聊天高度遮住原片，原生菜单缺少关闭命令

**问题与现状**　尚未连接问答模型时，陪看框分两排放工具，中间保留整块对话区域，片名又在输入区重复出现。macOS 文件菜单没有为当前窗口注册 ⌘W。

**方案候选**　用一排工具承载选集、历史、设置、停靠和关闭。首次连接时按提示的内容决定浮窗高度，已有对话保留阅读空间。把标准关闭命令接到现有关闭流程，再按焦点区分设置、帮助和主窗口。

**方案验证**　在 1080 × 700 窗口回到 Micrograd 的 0:36，在相同位置截图。用隔离的 Cocoa 窗口分发 Command-W，检查哪个窗口关闭，以及能否读回播放进度。

**指标对比**　浮窗同宽 320 点，高度由 408 点减为 181 点，遮挡面积减少 55.6%。旧版菜单没有处理该按键。新版关闭聚焦的窗口，普通剧集在 6006 ms 关闭后能读回该时间。[设计和验收](../design/03-product-reassessment/desktop-companion-window-close-trd.md)

## 2026-11-24 按模型状态缩短浮窗打乱聊天布局，快捷键验收结束后仍占用资料库

**问题与现状**　0.2.18 删除重复信息时，也把聊天和选集改成了轮换入口。首次连接模型时只剩一张短卡片。另一个较早的 ⌘K 验收脚本写出成功结果后卡在隐藏 Qt 窗口，持有临时库锁超过一小时。

**方案候选**　恢复 Web 的完整面板，让聊天和选集始终可见，在同一行放置观看设置、停靠和关闭。普通播放时用集数和时间代替重复片名。由验收脚本的上一级管理超时，即使 Qt 卡在收尾也能回收该次测试的进程。

**方案验证**　在 1080 × 700 窗口打开同一段 Micrograd，在 0:36 对照三个版本；在开启原生 Metal 渲染的打包应用上，连续打开、退出并重开同一个隔离库。另让测试子进程故意不响应正常终止信号，分别检查超时、取消及父进程提前退出。

**指标对比**　原空面板宽 320 点、高 408 点，0.2.18 压到 181 点，0.2.19 恢复到 408 点；聊天和选集重新并排可见。遗留的 Python 进程清理前物理内存为 374.5 MB。三项故障注入均确认测试进程组已消失。[设计与验收](../design/03-product-reassessment/desktop-companion-window-close-trd.md)


<a id="devlog-chat-opencli-20261203"></a>
## 2026-12-03：网页摘要与旧调用限额让 Chat 难以完成有内容依据的主题选材

**问题与现状。** 指定视频的下载解析已由 #194 接通，但主题选材只有网页摘要；模型容易把作者简介和热度直接转成内容结论。引入 OpenCLI 后，首次真实试点还在六次模型调用后失败。源码表明限制来自 Seekino 的可选业务计数，既有默认为 `limits_enabled: false`，Desktop 复用的模型示例却显式开启了它。

**方案候选。** 复用现有 ChatTools 装配命令发现、真实 help、安装包 Skill、结构化调用和长结果读取，不复制平台 API，也不新建 Desktop Agent。直接依据上游 `access: read` 不够：下载也属于 read，所以宿主同时维护已核查命令清单。中途将 Desktop 改为 24/96 的特例已撤回；最终只把示例与共享 Harness 默认对齐，原模型循环、超时、取消及 Cloud 策略保留。只有工具还不够，因真实模型曾仅凭搜索简介推荐，随后在同一 Supervisor 中补入主动读取内容与证据范围要求。

**方案验证。** 以同一个主题、模型和隔离 Desktop `askLibrary` 做有无 OpenCLI 对照。最终实际调用中 `max_model_calls` 全部为 None。Agent 自行发现命令、搜索、取四份候选字幕（三份成功），通过六次字符区间读取长结果，并推荐两段视频。Desktop 42 项、共享及 Server 装配 209 项回归通过，覆盖原下载解析和本次执行边界，两组部分重叠。历史失败及撤回方案不计为最终配置验收；Windows、安装包、画面质量和学习效果未验证。见 [TRD](../design/03-product-reassessment/chat-opencli-research-trd.md)、[报告与证据](../report/server/desktop/opencli-2026-12-03/README.md)、[工作台 CHAT-OPENCLI-01](workbench.html)。

**指标对比。** 主题选材需要比较完成时间、获取的实际证据与模型成本，不能仅以搜索返回速度判断好坏。最终普通搜索组 70.704 秒、3 次模型调用、21,317 token，DDGS 搜索失败后只给通用类别建议；OpenCLI 组 115.278 秒、11 次模型调用、175,264 token，取得实际视频链接与字幕并完成候选比较。累计 token 含重复上下文，不等于独立资料量或费用。只有一个主题，且普通搜索有服务失败，不能宣称统计稳定的质量提升或提速。

平台内容可获取、模型能自行调用和据此选材已得到真实证据，因而保留该接入。代价是 Node、浏览器扩展和登录依赖，以及更多模型阅读成本；最终回答仍未逐项表达字幕抽读范围，有些教学适配措辞偏肯定，后续质量评估继续保留这些缺口。长期收集任务与 Desktop MCP 写入没有随本次完成，不将工具接入扩大为原全流程全部交付。

<a id="devlog-chat-harness-20261204"></a>
## 2026-12-04：Desktop 绕过模型容量解析，让动态压缩和输出预算失去继承

### 问题与现状

OpenCLI 试点暴露了六次调用限制，解除次数限制后继续核对参数，发现图步数还被改写为1000000，Desktop普通HTTP分支绕过动态容量工厂，vision绑定没有启用原先配在supervisor的比例。Cloud原动态压缩没有被回退。旧观看输出2048和示例runtime4096也会覆盖所选模型预算。

### 方案候选

继续在Desktop复制动态公式会形成第二套策略。本次把HTTP客户端装配纳入已有AgentModelFactory，Desktop与Ark共用它，沿用已有缓存、主备取小与失败回退。比例默认0.85、显式null保留静态；图步数不覆盖SDK；输出只接受所选模型配置和明确运行限额。字符保护、超时和近期消息保留预算继续适用。

同日复核进一步发现两端仍重复模型装配，现将预算、父子构造、清理与业务Runtime统一到共享入口；旧个人连接也先转成Gateway绑定，再走工厂。

### 方案验证

修改前新增用例确认Desktop没有能力请求、SDK步数被覆盖。修改后同一askLibrary的父子使用1000000容量、850000触发，查询一次；输出16384和显式4096均正确。相关回归通过，3条历史配置失败在未修改#195复现，VideoToolbox沙箱失败在宿主临时库复验通过。[报告](../report/gateway/agent_model/chat-harness-parameters-20261204/README.md)保留各组边界。

同日共享装配复验226项通过，Desktop与共享入口17项通过，两组有交集；Server 36组组合新增个人连接和注册HTTP父子动态策略断言，覆盖原生默认模型切换到HTTP、空密钥本地连接及失败清理。

### 指标对比

本次以有效参数和来源作为指标，不用更大的上限推断质量提升。实际Ark父子输出从旧示例4096变为模型8192，窗口从旧runtime64000切到绑定回退128000，触发108800；这个容量未经接口确认。8次真实调用累计70420 token，但浏览器扩展未连接，5次平台调用超时，试点已中断。没有成功选材结果，不能据此声称耗时或质量改善。新增能力发现有首次查询成本，按factory缓存；未部署或修改用户配置。

<a id="devlog-desktop-collection-mcp-20261204"></a>
## 2026-12-04：固定素材范围和无分页的事件结果阻断主题采集后的同轮核验

**问题与现状。** 平台搜索、下载和解析各自已有入口，但新系列在当前 Chat 轮次的授权快照之外。即使完成解析，检索工具和持久来源卡片仍可能拒绝访问。外部 Codex 也没有连接已打开 Desktop 资料库的 MCP 入口。

**方案候选。** 复用共享 Supervisor、Gateway、ChatTools 和本地资料库。全部资料库的范围由可信宿主在检索前刷新，保存回答时写回既有系列字段；显式选中系列的范围保持约束。MCP 只做协议、loopback 鉴权和生命周期管理，与界面使用同一应用实例，不增加 Agent 或数据库服务。真实试点又发现一个 Chunk 展开多个 Event 后会超出工具字节预算，因此按既有预算分页，保留完整来源与明确的后续游标。

**方案验证。** 定向回归覆盖空库同轮导入到可回看卡片、选择范围、MCP 真实 socket、私有凭据、关闭及重开；模型和下载替身的用例与真实试点分别报告。真实 Codex 经 MCP 自主选两段 B站 Python 视频，建系列、下载导入并跟进两条 COMPLETE，随后检索及回源；原生 Qt 播放两段来源有画面且播放时钟推进。Desktop Chat 多次出现重复搜索或在解析中达到轮次时限，不能由 MCP 成功替代 Chat 验收。[报告](../report/server/desktop/collection-20261204/README.md)保留所有失败与配置差异。

**指标对比。** 需要同时看内容依据、完成事实、等待耗时和重复上下文成本。原失败 Chat 查询返回 21 个事件、17,512 字节导致整轮中断；同库同查询修复后分为 19 条／16,021 字节及 2 条／1,585 字节，21 条全部取回。真实 MCP 首次到末次工具窗口为 196.819 秒，调用 36 次登记工具；Codex 回执输入 1,422,148 token，其中缓存 1,373,312，输出 2,320。这些用量含重复上下文，不含全部解析费用。Chat 480 秒量级的失败仍保留，没有用放宽时长、提高预算或更换题目的样本宣称性能提升。

短任务的 MCP 链路得到证据，Chat 跨轮次时限的自动跟进仍缺少实现。此次不以加大模型步数或超时代替恢复设计，2026-12-04 的 #197 因此保持草稿，状态见[工作台](workbench.html)的 `DESKTOP-COLLECTION-MCP-01`。正式安装包、Windows、应用重启后的自动续采及长期稳定性尚未验收。

接回 #198 后的 low 试点确认了真实档位与状态回传，但两条 COMPLETE 后的回答仍超时；none 另选入不符合 60 秒条件的视频。显式继续可保存两张卡片，却混淆作者与全片时长，说明原始采集元信息需要随业务任务持续传递。继续试点还暴露两种检索 ID 混用：MCP 本地引用不能直接提交 Supervisor 卡片。已让 Chat 保留共享 Supervisor 的检索入口，外部 MCP 使用本地来源入口；两者继续共用业务服务与权限。修复后 45 项回归通过，不能代替原主题闭环与内容质量验收。

2026-12-05 将本次交付范围明确为 Desktop 采集工具与本地 MCP 接入，按授权推进 #197 集成到 dev。合并前 Desktop／MCP／OpenCLI／打包 49 项、共享 Supervisor／Runtime／Cloud 装配 255 项通过。已有工具可以由 Agent 自主调用，但全流程选材质量与跨时限交付仍保留为未完成项；本次接入没有让 Agent 获得模型设置、凭据管理、删除素材或任意系统命令权限。

<a id="devlog-ark-agent-reasoning-20261204"></a>
## 2026-12-04：Ark 工具调用丢弃推理档位和加密状态，让配置试点失去对照意义

**问题与现状。** #197 的主题选材多次反复搜索，尝试修改推理档位前后，请求表现没有可核对差别。沿工厂和实际 SDK 请求检查，确认 Ark Agent 没有接收 reasoning_effort，工具轮次又丢弃推理文本和加密状态。此前试点的配置值只能证明输入配置，不能证明 Chat 生效值。

**方案候选。** 在共享 Gateway 的既有请求选项中加入 Ark 档位映射，分别传递主备设置；不改 Desktop 限额或另建 Agent。多轮原样保留供应商状态，并让动态压缩计数包含实际回传数据。none 显式关闭思考，未传值的旧直接调用保留原默认。对主题采集是否有帮助仍需真实验收，不能预先归因为根因。

**方案验证。** 新测试先在旧实现捕获 thinking=None 的失败，再覆盖三条 Agent 路径、四档推理、流式分片及主备切换。相关 475 项通过。真实共享 Deep Agents 调用 add(17,25)，none 和 low 均完成两次模型请求并回答 42；low 的第二次请求带回前次 192 字符加密状态。报告只记录字段、长度和用量，不保存推理原文。[报告与脚本](../report/gateway/agent_model/ark-reasoning-20261204/README.md)

**指标对比。** 本修复以实际配置生效与状态完整性为验收指标。旧请求未发送档位；修复后 none 返回 0／0 reasoning token，low 为 28／22，均保持输出上限8192。两组请求分别为1.714／1.493秒与2.123／2.044秒，样本太少且只做加法，不作为主题选材性能结论。调用策略变化可能影响延迟与用量，是修复原配置不生效的真实代价；#197 仍需独立闭环验收。
