# 1. 问题与现状

需求：Chat Agent 自主查资料、下载、导入并控制监控视频解析。提出日期：2026-12-01。
分支：`feat/chat-video-ingestion`；PR：创建后回填，目标分支 `dev`。
当前执行状态统一见[工作台](../../dev/workbench.html) `CHAT-INGEST-01`。

用户希望在对话中交代“帮我查这个主题，找到视频并下载导入，解析后告诉我进度与结果”，而不必离开 Chat 手工下载、上传和检查任务。`origin/dev` 基线 `ca9b4c4b` 中，`agent/chat/supervisor.py` 只有网页搜索、视频检索与证据工具，未接入下载、素材入库和解析管理。网页搜索已有真实供应商，不能把“搜到链接”当作视频已下载或已解析。

已有基础：`server/service/upload.py` 的 create_session / upload_segment / complete 完成校验和持久化，complete 自动提交 accepted 的 V2 解析任务；`server/service/job.py` 提供状态、分页与暂停/继续；UploadService 提供失败重试与新版本重解析。`server/desktop/runtime.py` 已有受控本地文件导入，可复用其分段上传合同。当前没有 Server URL 下载入口，也没有已接入 Chat 的 Sandbox。

本次先交付正式 Server Chat 在本地部署中的闭环，复用现有网页搜索，增加公开来源读取、URL 视频导入和解析查询/控制。身份与 workspace 从 Server 绑定，不允许模型指定 tenant 或 actor。Cloud 游客与公开资料的只读合同保持；本次不开放 Cloud 远程下载，不引入任意 shell。桌面原生陪看入口是否共用 Supervisor 在实施中核对，不能用 Web 接线代替桌面验收。

# 2. 影响因素、假设与评价指标

关键假设是缺口在工具接线和外部媒体获取，而不是 V2 解析算法。先用真实 Service 与隔离数据库核对导入到任务接受、控制、完成查询，再验证真实网络/模型。

| 指标 | 基线 | 目标与口径 | 验证方法 |
| --- | --- | --- | --- |
| Chat 可执行流程 | 无导入和任务控制工具 | 搜索/读取 → 下载并导入 → 返回真实 Video/Task → 查状态/暂停/继续/重试 | Supervisor 工具调用经 Server adapter 到真实 Upload/Job Service |
| 重复调用 | 无 URL 导入合同 | 相同来源和目标重放不重复创建视频或任务；并发冲突可恢复 | 相同幂等键、重复完成与并发测试 |
| 状态真实性 | Chat 未接入 | accepted、processing、complete、failed 分别报告；读取当前持久状态 | 服务与工具返回值核对 |
| 权限与网络护栏 | HTTP 已有 workspace 校验 | 工具无法指定身份、不能越 workspace、不能访问本机/内网 URL | 负面用例，含重定向与不合法来源 |
| 中断边界 | V2 可恢复 | 下载受超时/大小/取消限制；完成入库后的任务独立于 Chat 运行 | 取消测试、重新查询任务 |
| 真实试点 | 待测 | 一个短公开视频经 Chat 导入、正式解析、查询结果 | 网络、模型、数据库和 ES 分别记录验证边界 |

耗时和模型 token 在试点记录实测值，不预设吞吐改善。下载不承诺脱离进程继续；入库后恢复沿用现有持久任务合同。

# 3. 改造方案与建模

## 职责与调用链

```mermaid
sequenceDiagram
    participant User as 用户
    participant Chat as Chat Supervisor
    participant Host as Server 业务工具
    participant Source as 公开来源
    participant Upload as UploadService
    participant Parse as V2 持久任务/Consumer
    User->>Chat: 查资料并导入视频
    Chat->>Source: search_web / read_web_page
    Chat->>Host: import_video_url(来源, 系列, 集数)
    Host->>Source: 有界下载
    Host->>Upload: create_session / segments / complete
    Upload->>Parse: 同事务接受正式任务
    Host-->>Chat: 来源、video_id、task_id
    Chat->>Host: get_parse_task / control_parse_task
    Host->>Parse: 查询/暂停/继续/失败重试
    Parse-->>Chat: 当前状态、进度与可执行动作
    Chat-->>User: 导入结果、真实进度、待完成事项
```

Agent 只持有宿主注入的工具，不导入 Server Repository。Server 工具按现有 Service 验证资源归属、保存来源关联并整理最小安全结果；下载器负责公开 URL、重定向、大小/时间上限和临时文件，不能拥有解析业务。解析提交、租约、版本、幂等、失败恢复仍在 Upload/Job/Repository。

首版工具预期包含读取网页、列出/建立系列、下载并导入视频、列出/读取任务、暂停/继续/失败重试。工具名与参数在实现中按既有合同收敛；解析配置沿用现有模型配置入口，不让 Agent 拼模型凭据。视频下载覆盖公开单视频页面（YouTube/Bilibili）及直接视频链接；平台拒绝、登录或不支持时返回实际失败，不声称已完成。

“导入”沿用上传即解析；不引入先 accepted 再 pause 的竞争窗口来模拟未启动。“停止”明确是暂停，不删除视频和历史。控制使用 task/lease 版本，冲突后重新查询，不盲目重放。下载失败不会创建完成任务；任务仍进行时可结束当前回答并说明阶段，后续轮次可重新查询，不能宣称在 Chat 退出后主动持续通知。

## 验证顺序与边界

1. 先提交本 TRD；建立 Draft PR 并回填。
2. 工具接线与下载/导入服务分工实现，保护现有 Chat、上传和控制行为。
3. 用隔离 TEST 数据和受控网络验证实际调用链、失败/越权/重复请求。
4. 核对可用隔离运行环境，用短样本验证真实供应商与解析；没有环境时明确保留缺口，不连接开发或生产库替代测试。

无正式库迁移、服务重启、部署或合并要求；本 PR 面向 dev。公开下载可能受平台、地域与网络影响，支持代码与实际平台可用分别验收。

# 4. 对照实验与结果分析

初稿实验计划：同一 fake supervisor 依序调用搜索、导入和任务工具，替换外部模型/网络，保留真实上传校验、数据库和控制服务。基线工具不存在；改造后逐项核对持久记录而非只看 mock 调用次数。另验证真实 HTTPS 短媒体下载和网页读取，单列网络可用性。

| 用例 | 基线 | 改造后实测 | 证据 |
| --- | --- | --- | --- |
| Chat 导入和任务查询 | 工具缺失 | 待测 | 实施后补充 |
| 重放/取消/越权/失败重试 | URL 入口缺失 | 待测 | 实施后补充 |
| 原有 Chat 与上传回归 | 现有测试 | 待测 | 实施后补充 |
| 真实下载与正式解析 | 待测 | 待测 | 网络/模型/DB/ES 分开报告 |

# 5. 试点验证与方案取舍

以一个短公开视频为代表样本，保存来源、运行版本、配置角色（不记录凭据）、阶段结果、耗时和错误。下载/导入成功不代替解析完成；解析完成不代替检索可用。首次试点仅限隔离环境，不批量导入课程、不迁移已有媒体。

平台不可达则保留失败记录并验证直接媒体链接；这只能证明通用链路，不能据此宣称 YouTube/Bilibili 实测成功。模型或存储依赖缺失则状态留在 VERIFYING，明确下一项验证动作。

# 6. 结果验收与闭环

初稿尚未实现、尚未测试、尚未部署。验收必须证明实际 Chat 入口注册工具、Server 正式服务接收操作以及任务可重新查询，不能仅以新增函数存在作为交付。

交付时回填：实现范围、定向回归、真实试点、未验证项、PR 链接与后续动作。当前下一步为创建 Draft PR 后补齐工具链；工作台维护执行状态，本文保留设计和证据。
