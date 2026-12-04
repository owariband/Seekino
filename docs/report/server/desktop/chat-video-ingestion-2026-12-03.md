# Desktop Chat 视频获取与解析控制验收

结论：限定于下述模型配置与公开 Bilibili 短样本，Desktop Chat 搜索、下载、导入、解析索引、检索来源卡和原生点击播放已完成验收。Cloud 新执行能力保持关闭。

日期：2026-12-03。分支：`feat/chat-video-ingestion`；[PR #194](https://github.com/owariband/Seekino/pull/194)，目标 `dev`。设计见 [TRD](../../../design/03-product-reassessment/chat-video-ingestion-trd.md)，唯一任务状态见[工作台](../../../dev/workbench.html) `CHAT-INGEST-01`。

## 实际接入

Desktop 的 `askLibrary`、`askWatch` 经 `server/desktop/watch_conversation.py` 和 `server/desktop/chat.py` 调用 `server/service/chat_runtime.py`，进入同一个 `agent/chat/supervisor.py`。Cloud bootstrap 同样使用该装配函数。Desktop 没有新增 Agent 循环或另一份业务 Prompt。

新增工具定义在 `server/service/chat_video_tools.py`。每项声明名称、参数 Schema、功能、所需服务及操作权限；`server/service/chat_tools.py` 同时负责生成模型工具和执行回调检查。模型不能通过参数修改执行服务、功能配置、身份、素材范围或权益。

| 输入来源 | Desktop | Cloud |
| --- | --- | --- |
| `config/chat-tools.yaml` | local backend，开放 video_ingestion / parse_management | disabled backend，新增功能集合为空 |
| 入口装配的服务 | 既有本地素材库服务，以及按需创建的 VideoDownloads | 不装配新增业务执行服务 |
| 可信权限 | 嵌入式应用的本地所有者操作权限 | 新增工具权限为空 |
| 收费权益 | 当前 required_entitlements 为空；未接计费 | 未开放功能；未来必须提供可信权益结果才可通过已声明权益检查 |

因此只修改 Cloud 功能开关也不会执行下载：服务和权限检查仍会拒绝。新增工具沿用相同注册入口声明服务及规则，再由宿主提供实现；无需复制或修改 Supervisor 的决策循环。

下载使用 yt-dlp 解析 Bilibili 单视频元数据，原生下载和 PyAV 合流后调用既有 Desktop 上传服务。导入沿用稳定幂等键，解析沿用现有持久任务、版本和租约。没有数据库结构变更，也没有启动 MySQL、ES 或 Redis。

## 自动化证据

环境为 macOS / Python 3.12；独立环境仅安装 Desktop、开发测试依赖及固定 PySide6 / Qt 6.10.3，检查确认未安装 MySQL、Elasticsearch、Redis、Codex 或 Claude SDK。

| 验证组 | 结果 | 覆盖范围 |
| --- | --- | --- |
| Desktop 相关集成回归 | 83 passed，35.53 秒 | 真正的 SQLite、上传、消费者、解析、索引、原片读取；模型和下载外部响应回放；Qt 流式、取消、历史与打包源码导入 |
| 下载与导入恢复最终回归 | 39 passed，1.12 秒 | 搜索本地化链接、真实 SQLite 过期与取消、重开后显式再发起，以及提交后回执丢失的幂等恢复 |
| 持久来源回源 | 1 passed，0.55 秒 | 跨相邻 Chunk 的时间范围、所有来源 publication、过期引用、伪造 block、越权和删除后的失效 |
| 共享 Supervisor / Cloud | 297 passed，23.87 秒 | 共享装配、bootstrap、原有 Agent 行为、统一工具执行检查；1 条既有 Starlette 弃用警告 |
| 流式模型适配矩阵 | 262 passed，2.61 秒 | Ark / OpenAI 空字段与重复角色分片、无效身份拒绝、个人模型 JSON/SSE 配置与取消 |
| 解析 Schema 兼容回归 | 171 passed，0.67 秒 | 三种结构化响应、非空白完整文本、语言标签、换行与原有 camera 长度约束 |
| 最后修改后的直接回归 | 59 passed，8.07 秒 | Qt 空库入库刷新及终态停止轮询、工具管理、Desktop 会话、范围控制与按字节预算分页 |

这些测试组存在覆盖交集，不把数量相加。受控全流程测试 `test_desktop_chat_ingestion.py` 的两个案例最初单独运行用时 7.48 秒，Schema 修复后再次执行 2 passed、7.75 秒：第一个从空库经同一 Supervisor 完成查找、下载、导入、暂停/恢复、解析、下一轮检索、提交片段与重开回看；第二个模拟入库已提交但回执丢失，重试后仍只有一个视频和一个解析任务。

Qt 流式测试使用真实 HTTP SSE 分片回放，经过模型适配、共享 Supervisor、原片取帧、第二轮模型调用及 Workspace，检查文本提前可见、停止、历史与确认/丢弃。它不等于真实供应商调用，后者另见下一节。

## 真实模型与 Bilibili 试点

所有试点均使用独立 SQLite 素材库，凭据仅从既有配置读入进程，没有读取或修改用户资料库。Chat 使用 `doubao-seed-2-0-lite-260428`，视频理解使用 `doubao-seed-2-1-pro-260628`，转写使用 Lite。模型、搜索、下载和解析均为真实调用；短样本还开启 Desktop 单进程审计，禁止创建子进程。

真实流程发现并修复两项供应商适配问题：Ark 后续工具参数分片带 `type/id/name=null`，以及每个分片重复 `role=assistant`。前者会覆盖 SDK 累积的工具身份，后者会拼成无效角色字符串。修复在通用流式适配层处理，末端严格消息身份及工具校验保留；真实 SDK 回放已覆盖。

保留全部失败试点，不能把它们归入通过：

| 试点 | 真实结果与边界 |
| --- | --- |
| 80.174 秒声乐视频 `BV1nx411u79K`，默认 vision 推理配置 | Chat 搜索、新建系列、下载、导入和状态查询成功，首轮 51.474 秒；解析先超过分类的 45 秒预算，自动重试后进入分段，一个分段耗尽 8,192 输出 token，其中全部为 reasoning。真实 Chat 重试同一任务、保留已完成分段，仍失败。 |
| 同一个声乐视频，另一隔离库设 `vision.reasoning_effort=none` | 首轮供应商返回非法 JSON；Chat 重试后两个 Chunk 均完成，但细化连续三次输出超限，最终 `PARSING_FAILED`。 |
| 9.199 秒 `BV1Cc411i7yS`，vision 推理关闭，示例 embedding 250615 | 解析和细化完成，旧向量模型返回 404，最终 `INDEXING_FAILED`。未更改已冻结任务或已建索引的编码合同。 |

短样本第一份使用可用向量模型的隔离库虽然达到 COMPLETE，内容质量仍未通过：原片有两只猫，解析只写成“绿”，后续 Chat 据此错误回答没有猫。原生截图暴露了这一矛盾；独立观看问答实际调用 `get_video_frame` 后能准确识别两只猫，排除了 Chat 原片读取路径的错误。另用 Lite 解析模型的试点里，Agent 主动检查原片帧后能正确回答并交付卡片，但它不能代替对持久解析内容的检查。

进一步检查发现，Chunk 与 Refine 各 17 个文本字段全部只有一个字符。两个 Schema 使用 `pattern: \S` 表示“包含非空白字符”；按全字符串匹配解释时，这个正则只允许一个字符。将其改为 `^[\s\S]*\S[\s\S]*$`，保持现有非空白语义、字段和 camera 最大长度，不放宽 JSON 解析或改数据库结构。

最终对照保留同一个 Pro 模型、同一视频与同一解析设置，只有代码中的 Schema 约束改变。新库 Chunk/Refine 各 17 个字段中，仅两个合法的短语音字段仍为单字符，5 个视觉字段明确提及猫，SCENE 写出两只猫及其左右位置。这与原生截图一致，支持严格输出语法按全字符串匹配的原因判断；未保留的旧临时模型上传媒体无法再做逐字节对照，不把推断扩展成供应商协议保证。

最终验收使用显式配置 `vision.reasoning_effort=none`、`doubao-seed-2-1-pro-260628` 与已核实可用的 `doubao-embedding-vision-251215`，1024 维。产品默认配置未修改。样本为公开视频[《猫咪对话素材》](https://www.bilibili.com/video/BV1Cc411i7yS)，实测 9,199 毫秒、212,952 字节。

| 阶段 | 最终真实证据 |
| --- | --- |
| 来源搜索 | 同一 Supervisor 调用 `search_web`，返回 5 个结果并准确命中该 BV 的 `/en/video/` 地址；该本地化路径也已纳入下载 URL 规范化。 |
| 下载与导入 | 实际调用 `create_series`、`download_video`、`get_download_status` 和 `get_parse_status`；首轮在 39.187 秒结束，准确报告解析仍在运行。 |
| 解析与索引 | 从首问开始 57.473 秒，真实任务进入 `COMPLETE / 100%`；1 Chunk、1 Refine、1 indexed Chunk。 |
| 检索与提交 | 第二轮实际查询持久解析状态、检索猫咪内容、提交来源卡；不符合合同的首项提交被拒绝，模型修正后成功。回答与持久解析均正确描述两只猫。 |
| 来源回源 | `chat.*` 引用通过现有来源校验，回到同一视频 `[0,9199)` 毫秒原片。两轮含解析等待共 83.462 秒。 |
| 原生 Qt | 重新打开资料库，恢复同一会话，真实点击来源按钮。原片正确解码，播放时钟从 85 毫秒推进至 256 毫秒；QML warnings 为空。 |

可提交的脱敏阶段、工具、任务、Schema 对照、来源和用量见[真实验收记录](chat-video-ingestion-live-2026-12-03.json)。最终解析与索引持久记录共 28 次模型调用，输入 30,580、输出 1,813、合计 32,393 tokens，其中 reasoning 620。这里不含 Chat 与查询的完整用量：这些调用未在本次持久用量表中完整记录，不能把缺失记成零，也不能称作整条链路总成本。阶段时间是单个样本，不代表平均值或分位延迟。

## 原生界面验收

最终样本在真实 Cocoa Qt 窗口中恢复会话、显示片段卡并完成点击播放，以下原始截图已人工查看。首次自动点击脚本因 QObject 子树查找未覆盖 Repeater 可视树而超时，修正验收脚本后通过；产品代码没有为定位脚本而改动。早期 Pro 误识别样本与脚本失败证据继续保存在独立 outputs 目录，最终报告没有把它们改写成通过。

![恢复历史后显示实际猫咪检索与来源卡](chat-video-ingestion-chat-2026-12-03.png)

![点击来源卡后播放同一猫咪原片与命中范围](chat-video-ingestion-playback-2026-12-03.png)

## 交付边界

- 新导入视频在下一轮全库对话中进入检索范围；当前轮工具与授权范围保持冻结。
- 80 秒声乐样本的默认推理配置超时/输出上限问题没有在 Schema 修复后重跑；不据短样本成功宣称它已解决。示例旧 embedding 250615 在本次账户不可用，最终验收显式选用 251215。
- 下载任务在本次应用运行期间可查询、取消、重试；应用重启不恢复未完成下载。已过期或取消的上传返回 `IMPORT_EXPIRED / retryable:false`，须核对素材库并重开应用后显式发起新下载；不会自动换幂等键。已经导入的视频、解析任务和会话沿用既有持久存储恢复。
- 停止 Chat 回答不会撤销已接受的下载或已经提交的导入。可通过 `list_downloads` 找回本次运行的任务，再独立取消下载。
- 当前支持公开 Bilibili 单视频及指定分 P，不支持合集、登录资源、任意 Shell、通用 Sandbox 或常驻主动通知。
- Desktop 的冻结播放位置和原生取帧已验证；本次没有接入 `RealtimeUnderstandingRuntime`，不宣称 `understand_current_video` 已提供。
- 未执行 Windows 实机、签名安装包发布、生产部署或合并。源码打包导入验证不能替代这些发布验证。
