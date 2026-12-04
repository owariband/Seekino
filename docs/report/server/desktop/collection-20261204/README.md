# Desktop 主题采集与本地 MCP 试点

日期：2026-12-04。关联 [TRD](../../../../design/03-product-reassessment/desktop-collection-mcp-trd.md)、[PR #197](https://github.com/owariband/Seekino/pull/197) 和[工作台](../../../../dev/workbench.html)。基础 #194、#195、#196 已依序合入 dev；本次从 `31cd5af5` 开发。

本次已接通 Desktop 本地 MCP、同轮新增素材的可信检索范围和来源卡片保存。真实 Codex 经 MCP 自主完成了两条 Bilibili 视频的选材、成系列、下载、解析索引、检索和来源读取，两段来源另经原生 Qt 播放验证。Desktop Chat 的全流程尚未达到稳定验收标准：严格时长筛选出现重复搜索，较长解析超过单轮时限后不会自动续办。PR 保持草稿，不把分段完成写成整个需求关闭。

## 环境与方法

macOS 源码 Desktop，隔离 SQLite 资料库；使用本轮用户已登录的 Chrome for Testing 配置、OpenCLI 2.0.3 和扩展 1.0.27。没有连接 MySQL、Elasticsearch 或 Redis。默认试点经真实 `Application.call("askLibrary", …)`、共享 Supervisor 和 Gateway 工厂调用模型；Codex 试点通过应用进程中的真实 loopback MCP，不使用另一个 Seekino Agent。

Chat 和解析均使用 `doubao-seed-2-1-pro-260628`，试点配置选择 `reasoning_effort=none`、输出 8192。**后续请求核对发现 Ark Agent 没有发送推理档位，所以旧 Chat 不能标作实际 none 模式；解析 Responses 路径与 Chat 不同。** `chat-10` 改为 low 的对照也因此主动中断，转由独立 [#198](https://github.com/owariband/Seekino/pull/198) 修复共享参数和多轮状态。观察到上下文窗口回退值 128000、动态压缩触发 108800、保留目标 88320；这些预算是实际生效配置，不代表供应商容量测量。未调大步数、模型调用上限或总超时。旧试点错误沿用 embedding `250615`；后续改用已验证的 `doubao-embedding-vision-251215`，1024 维，只影响新隔离库。

默认输入只给主题、数量和时长，不指定视频链接：从 B站找两段适合零基础理解 Python if 条件判断的短视频，每段不超过 60 秒，组成互补系列，下载导入并跟进到解析索引完成，最后核验库内内容。`chat-05` 放宽至 180 秒，`chat-09` 改为猫咪对话短素材，两者是不同输入，不用于声称相同任务的改进幅度。

各轮使用持续修改中的 #197 工作树，没有逐轮保存启动时完整 diff，因此不构成严格 A/B 实验。所有失败都保留。汇总见 [evidence.json](evidence.json)，原始报告、SQLite、媒体和播放器截图在工作树 `outputs/collection-acceptance/<run>/`，未提交媒体、字幕全文、登录数据或凭据。

## 实测结果

| 试点 | 观察 | 结论 |
| --- | --- | --- |
| chat-01 | 480.632 秒，29 次登记工具调用，反复搜索后超时，未下载 | 未通过 |
| chat-02 | 484.640 秒，增加策略提示后仍重复搜索，未下载 | 提示本身不足以保证选材收敛 |
| chat-03 | 209.358 秒时整轮失败；此前两条视频均 COMPLETE，检索返回 21 个事件、17,512 字节，超过 16,384 字节工具限制 | 明确代码缺陷，随后修复分页 |
| chat-04 | 486.365 秒；分页修复后的新试点又重复搜索，没有下载 | 不能把检索修复归因成选材稳定 |
| chat-05 | 不同的 180 秒限制；自行重试失败下载并更换候选，480.710 秒时任务仍为 PARSING／PENDING | 现有轮次无法持续跨时限跟进 |
| chat-06–08 | 改用独立 DeepSeek HTTP 连接；均在首次模型完成前失败，无工具调用 | 地址校验拒绝解析结果；上层误归为协议不匹配，不计模型选材质量 |
| chat-09 | 猫咪短素材，480.530 秒结束，一条 COMPLETE、一条 PARSING_FAILED；Refine 超长输出耗尽重试；期间模型还尝试对运行任务 retry／pause／resume | 失败，保留解析和控制策略问题 |
| chat-10 | 配置改成 low 后发现 Chat 未发送档位，主动中断，最终任务快照未采集 | 无效配置对照，不能归因为推理档位效果 |
| mcp-01 | 客户端审批设置修正后完成两条导入；旧 embedding ID 返回 404，停在 INDEXING | 试点配置错误，未通过 |
| mcp-02 | 36 次登记工具调用，两条 COMPLETE，分别检索并读取原片来源 | Codex MCP 短任务流程通过 |

上表 Chat 耗时通常取脚本收尾，`chat-03` 列的是回答失败时刻。MCP 服务会在客户端结束后继续等待关闭，不能把脚本存活时间当作完成延迟；`mcp-02` 首次工具开始至最后工具结束为 **196.819 秒**。客户端日志文件时间跨度约 217.8 秒，只作辅助值。状态查询的有界等待计入工具窗口。

`mcp-02` 的实际选择如下，均由 Codex 搜索与取证后决定：

| 视频 | 作者 | 库内时长 | COMPLETE 任务 | 回源片段（毫秒） |
| --- | --- | --- | --- | --- |
| [python编程入门第21课_if条件判断](https://www.bilibili.com/video/BV1XT1Yz1Eos) | AI编程小课堂 | 49.4 秒 | `d4f780b8-5e54-4be3-9a55-cb1b0ece112d` | `[27200,38800)` |
| [千万别再写 else if！Python正确写法只有 elif](https://www.bilibili.com/video/BV1D8Tp6iEcy) | 月亮说他想学编程 | 56.0 秒 | `4088640a-5a50-4f87-9b5a-6bc13ef07a9f` | `[41800,51800)` |

两条任务各完成 1/1 个索引 Chunk。调用 `read_library_source` 后，由同一个原生 `VideoSurface` 打开实际返回文件：第一段播放时钟 27392→27552，第二段 41992→42162，均有画面、无播放器错误。截图显示 if 条件示例和 if/elif/else 代码，符合报告中的片段内容。此项验证原片、定位与播放，不等同于完整桌面窗口点击卡片的自动化验收。

模型用量用于说明代价：`chat-01` 累计 1,695,791 token，`chat-03` 为 809,017，`chat-05` 为 2,163,108。`mcp-02` 的 Codex 回执是输入 1,422,148（缓存 1,373,312）、输出 2,320。这里统计重复上下文，Chat 数据只覆盖被记录的 Supervisor 调用，不含全部解析成本；不同模型、输入及统计口径不可直接比较费用或性能。

## 已修复问题与定向复验

原先空库的系列范围在轮次开始冻结，新增系列即使已完成索引也不可检索；保存答案时旧范围又会让来源卡片被拒绝。现在共享 Supervisor 接受宿主范围刷新回调，Desktop 只给“全部资料库”启用，完成时保存同一可信范围。显式选择系列的访问边界继续保留。受控测试穿过真实 SQLite、导入、解析索引、共享 Supervisor、卡片保存和回源；外部模型与下载响应被替换，不能称为真实模型质量通过。

`search_library` 的 `top_k` 指 Chunk 数，一个 Chunk 可以展开多个事件。原实现错误地把返回条数等同于输出大小。现在按既有字节预算分页，`offset` 与 `next_offset` 保留完整事件集合；超长来源说明可省略，但原片位置仍保留。对 `chat-03` 的同一库和同一查询通过真实 MCP 重新读取，21 条结果分为 **19 条／16,021 字节** 和 **2 条／1,585 字节**，无重复、无遗漏，见 `evidence.json` 的 `retrieval-recheck`。

定向验证分组有交集，不合计成一个总数：

- Desktop 采集、MCP、来源范围和分页：37 passed。
- 共享 Supervisor、工具注册、运行装配和打包边界：266 passed。
- 消息保存与反馈服务：153 passed、1 skipped。
- 候选导入提示修改后共享 Supervisor：158 passed。
- 实际 socket 监听、600 权限凭据文件、重开换密钥、关闭清理已覆盖；打包导入测试阻断 MySQL／ES／Redis／Codex SDK 依赖。

GitHub 当前没有返回配置中的 CI checks；以上为本地验证，不称为 CI 全绿。

## 复现入口与边界

[acceptance.py](acceptance.py) 接收 `chat`／`mcp`、`--output`、时长及可选问题；模型凭据和 `SEEKINO_OPENCLI_COMMAND` 由宿主环境提供。每次新试点使用新目录。MCP 模式在运行目录写入 `stop` 文件后关闭，凭据只从库内私有文件读取；不要写入命令日志。

真实 Codex 使用临时进程配置注册服务，`bearer_token_env_var` 从进程环境读取，`default_tools_approval_mode="approve"` 仅用于本次已获授权的隔离验收，不修改用户全局设置。初次 `never` 与工具默认询问冲突的输出另存，未计为有效业务试点。

[playback.py](playback.py) 用 MCP 来源结果运行原生播放器验证；[recheck_retrieval.py](recheck_retrieval.py) 在已完成的试点库复查原长结果。对外接入说明见[本地 MCP](../../../../../deploy/desktop-mcp.md)。

仍需处理的产品缺口是选材收敛，以及已接受的下载／解析跨 Chat 轮次时限自动跟进。宿主启动的解析有持久状态，但 Chat 目前没有到达时限后自动唤醒并继续交付的任务机制，不能承诺“稍后自动通知”。下载状态本身仍限本次应用进程，重启自动续采未提供。Windows、正式安装包、复杂长视频系列和完整 GUI 点击流程未验收。现有源码测试与单次 MCP 成功不足以把这些边界标为完成。
