# 通过 Codex 操作本机 Seekino

Desktop 的本地 MCP 入口与 Chat 共用平台研究、系列、下载和解析工具。外部 Agent 自行规划选材，Seekino 在当前打开的本地资料库执行；无需启动 Cloud Server 或数据库服务。Cloud MCP 维持原有开放范围。

启动 Desktop 时显式开启 MCP，例如源码环境：

```sh
python -m desktop.main --library /absolute/path/to/library --mcp-port 9622
```

安装包也接受 `--library` 和 `--mcp-port`；`0` 表示选择空闲端口。默认不监听。应用打开后，会在该库生成仅当前用户可读的 `desktop-mcp.json`，包含 `url`、`bearer_token` 与进程号。MCP 与应用使用同一资料库实例；关闭库或应用时停止监听并删除文件。重新打开会换凭据；修改模型配置也会重启入口，客户端需重新读取。

在运行 Codex 的终端，把文件中的 `bearer_token` 放进 `SEEKINO_MCP_TOKEN` 环境变量，再注册文件中实际的 URL：

```sh
codex mcp add seekino-desktop --url http://127.0.0.1:9622/mcp --bearer-token-env-var SEEKINO_MCP_TOKEN
```

此凭据允许管理当前资料库，勿提交、共享或放入网页代码。服务仅接受 loopback 连接，拒绝浏览器 Origin、代理转发头与错误 Host。它不接受客户端传 tenant、用户权限、任意 shell 或导入路径。

OpenCLI 的 Node、浏览器扩展和登录配置按[平台工具说明](desktop-opencli.md)准备。未安装或扩展离线时，平台工具会返回实际缺口；不会伪造搜索或字幕。

可以直接要求：“在 B站找两段适合入门的 Python 条件判断视频，选成一个系列，下载并完成解析，最后给我可回看的来源。”主要工具：

| 阶段 | 工具 |
| --- | --- |
| 自主搜索、了解字段与阅读内容 | `opencli_discover`、`opencli_describe`、`opencli_run`、`opencli_read_result` |
| 目标系列与下载导入 | `list_series`、`create_series`、`download_video` |
| 下载及解析跟进 | `get_download_status`、`list_downloads`、`control_download`、`list_parse_tasks`、`get_parse_status`、`control_parse` |
| 入库后核验与来源回看 | `search_library`、`read_library_source` |

Agent 可以自主选择和调用这些工具。模型与凭据设置、删除素材、任意系统命令及桌面鼠标键盘控制未通过此入口开放。工具接通也不保证选材判断正确；当前 Chat 在轮次超时后不会自动唤醒并继续交付，仍需再次发起请求。

状态查询支持最多 10 秒的有界等待。下载回执只代表接受任务；导入后再跟踪 `parse_task_id`，解析与索引完成后检索内容。`read_library_source` 回源核验当前版本，返回原片本地路径和整数毫秒区间 `[start_ms,end_ms)`，可供 Codex 在本机查看或截取。

当前下载仍支持公开 Bilibili 单视频。下载任务只在应用本次运行内保留，重启不会自动恢复未完成下载；已入库素材、解析任务和 Chat 历史由现有 SQLite 保存。取消一次 Chat 或 MCP 调用不会撤销已经接受的下载，使用状态与控制工具核对处理。

实现、模拟测试与真实验收边界见[主设计](../docs/design/03-product-reassessment/desktop-collection-mcp-trd.md)。
