# Desktop Chat 的 OpenCLI 平台资料工具

Desktop Chat 与 Cloud 继续共用 `agent/chat/supervisor.py`。Desktop 可通过本机 OpenCLI 读取 Bilibili 搜索、视频详情、字幕、官方总结和评论，帮助 Agent 根据任务自行选材。普通网页搜索仍然可用。Cloud 当前不装配这个本地服务。

## 安装与连接

本次核对版本为 OpenCLI **2.0.3**，浏览器扩展 **1.0.27**。OpenCLI 要求 Node.js >= 20.18.1；Seekino 开发环境使用 Node.js 24。平台访问复用浏览器会话，字幕等内容可能需要在该浏览器登录。

```sh
npm install -g @jackwener/opencli@2.0.3
opencli --version
opencli doctor
```

从 [OpenCLI 官方发行页](https://github.com/jackwener/OpenCLI/releases/tag/v2.0.3) 获取扩展，在 Chrome/Chromium 扩展页面开启开发者模式并加载解压后的扩展目录。打开 Bilibili，按需登录，再检查 `opencli doctor` 的 `extensionConnected` 和 `connectivity.ok`。只有 CLI 安装成功还不代表浏览器已经连通。

GUI 启动的应用不一定继承终端 PATH。默认执行 `opencli`；如找不到程序，可在启动 Desktop 的环境中配置 **JSON 参数数组**，不是 shell 命令字符串：

```sh
export SEEKINO_OPENCLI_COMMAND='["/absolute/path/to/node","/absolute/path/to/node_modules/@jackwener/opencli/dist/src/main.js"]'
```

数组使用你实际安装的绝对路径。Windows 同样可指定 `node.exe` 与 `dist/src/main.js`，不要把 npm 的 `.cmd` 文件当作 JavaScript 入口。此接入尚未完成 Windows 实机验收。

多浏览器环境可通过 `SEEKINO_OPENCLI_PROFILE` 选择 OpenCLI 已配置的 profile。安装、浏览器绑定和登录由宿主完成，Chat 不执行安装程序或任意浏览器脚本。OpenCLI 本身是受信任的本机程序；这里的参数与命令限制不是对 Node 程序的操作系统沙箱。

## 开放范围与后续扩展

宿主配置位于 [chat-tools.yaml](../config/chat-tools.yaml)：

```yaml
desktop:
  execution_backend: local
  enabled_features: [video_ingestion, parse_management, platform_research]
  required_entitlements: {}
  opencli:
    command: [opencli]
    sites:
      bilibili: [search, video, subtitle, summary, comments, hot, ranking, user-videos]
server:
  execution_backend: disabled
  enabled_features: []
  required_entitlements: {}
```

模型使用四个工具：`opencli_discover` 获取当前命令和安装包中的使用 Skill，`opencli_describe` 读取参数定义，`opencli_run` 调用，`opencli_read_result` 分段读取长结果。`discover.query` 筛选命令用途；视频关键词属于搜索命令的参数。

新增平台或命令时，先核对上游实现与输入输出，再加到 `opencli.sites` 对应清单。执行时同时检查宿主清单、当前命令的 `access: read`、参数定义，以及现有 ChatTools 的功能、服务、权限和权益要求；无需新增 Supervisor。OpenCLI 的 `download` 也标记为 `read`，但没有加入此清单，下载导入继续使用 Seekino 的任务工具。

默认每条 CLI 调用最多 45 秒、输出最多 2 MiB，最多保留 32 份长结果；可通过 `timeout_seconds`、`maximum_output_bytes`、`maximum_results` 配置。长结果仅保存在应用内存，重启或超出保留数量后需重新获取。取消 Chat 会结束当前 CLI 调用；已接收的下载任务按原任务规则运行。OpenCLI 守护进程和浏览器由其自身管理，Chat 取消不会关闭用户浏览器。

模型循环沿用共享 Deep Agents Harness，Desktop 不增加单独的 24 次或其他次数规则。共享配置默认 `agent_runtime.limits_enabled: false`，工具与模型调用不再被旧的六次业务上限截断；模型和工具的超时、取消及上下文管理仍按既有合同运行。示例配置已与该默认值对齐，Cloud 仍由既有宿主策略强制执行资源限制。已有 `models.yaml` 若显式设置 `limits_enabled: true`，其次数上限仍会生效；需要沿用 Harness 默认循环时，在原配置中改为 `false`。

## 使用与证据边界

可以直接说：

> 帮我在 B站找两段适合零基础学习 Python 条件判断的视频，选出值得先看的，告诉我为什么。

Agent 自行选择搜索词、需要核对的内容和观看顺序。仅有搜索简介时应交付待核验候选，不能说已经看过内容；官方 AI 总结与评论只能作为注明性质的间接资料。`AUTH_REQUIRED` 表示需要登录，空搜索结果、无字幕、浏览器未连接与执行失败分别保留，不能相互替代。

现有系列创建、下载、导入和解析状态工具仍在同一 Chat 中。引入 OpenCLI 本身不增加长期收集任务或 Desktop MCP 写入入口；也不代表签名安装包已内置 Node、浏览器或扩展。
