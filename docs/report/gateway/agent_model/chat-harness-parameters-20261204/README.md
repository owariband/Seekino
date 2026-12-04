# Chat Harness 参数与 Desktop 动态压缩接线 · 2026-12-04

对应[修复设计](../../../../design/03-product-reassessment/chat-harness-parameters-trd.md)，[PR #196](https://github.com/owariband/Seekino/pull/196)，依赖 #195。环境为 macOS arm64、Python 3.12、项目锁定的 Deep Agents 0.7.23。没有启动 MySQL／ES／Redis、迁移用户库或部署应用。

## 根因与改动

旧动态压缩并未被撤销。Cloud 的工厂路径和 11 月上线证据仍有效；Desktop 选用 vision 绑定，未启用 supervisor 上配置的比例，且普通 HTTP 模型直接调用个人模型构造函数，绕过了 AgentModelFactory 的容量解析。

本次让 Desktop 的 HTTP／Ark 统一进入已有工厂。生成绑定默认 0.85，显式 null 继续保留静态合同并能冻结往返。HTTP 容量发现复用已有受限请求、缓存、主备预算与失败回退；取消、会话持久化和业务工具没有另写一套。缓存范围是 factory，同一轮父子复用，重新构造或换模型会重新查询；首次查询仍可能增加等待。

| 参数 | 修改前 | 修改后及边界 |
| --- | --- | --- |
| 图步数 | Seekino 覆盖 1000000 | 不覆盖 SDK；0.7.23 实际默认 9999，不等于模型调用次数 |
| Desktop 输出 | 模型值再次被 runtime 默认值截断；旧观看设置固定 2048 | 使用所选模型值；显式 runtime 限额仍取小；示例移除 runtime 4096 |
| 动态压缩 | Desktop HTTP 不走能力发现 | 父子共用工厂；缺元数据使用绑定配置／回退容量，不宣称是接口实测容量 |
| 比例／保留尾部 | 比例需显式启用，尾部按既有策略 | 默认 0.85；尾部仍按模型／应用既有合同，本次没有把所有业务限制替换成 SDK 默认 |
| 字符／超时／Cloud 限额 | 各自配置 | 保留；字符保护仍可能先于 token 阈值触发压缩 |

## 回归证据

修改前新增用例捕获到 `recursion_limit=1000000`，Desktop 两个输出预算用例均未查询模型容量。修复后真实 SDK 执行无步数覆盖；经 `Application.call('askLibrary')` 的父子模型均取得测试接口提供的 1000000 容量、850000 触发值，查询只发生一次。输出 16384 原样传递，显式 runtime 4096 生效。

- Harness／Desktop 首组 **71 passed**；最后一次 Desktop 配置整理后直接相关 **14 passed**。两组有交集。
- Gateway、配置、Bootstrap 共 534 项中 **531 项通过**；另外 3 项既有配置失败在未修改的 #195 分支逐一复现。它们分别是 `test_default_model_migration_preserves_asr_embedding_agent_and_parse_strategy`、`test_independent_supervisor_keeps_agent_models_and_environment_overrides_separate`、`test_codex_supervisor_without_independent_binding_requires_the_agent_source_to_match`，本次未修。
- Desktop 扩展组初次 **44 passed / 3 failed**，三项失败均为沙箱不能初始化 `h264_videotoolbox`。在宿主隔离临时库重跑对应解析／导入文件 **4 passed**（含一项重复覆盖），没有改编码器实现来规避环境问题。
- 注册 HTTP 的四种协议、元数据失败后回退、切换模型刷新、主备取小、显式静态模式、Cloud 本地地址限制和取消／确认会话在相关回归范围内。

主命令使用仓库 `PYTHONPATH=.`，Gateway／Bootstrap 由根 `.venv/bin/python` 执行，Desktop 与 Deep Agents 由已有 `chat-shared-runtime/.venv/bin/python` 执行；测试文件是 `test_agent_factory`、`test_model_factory`、`test_context_window`、`test_model_config_v2`、`test_config`、`test_bootstrap`、`test_deepagents`、`test_deepagents_multimodal` 及本次 Desktop Chat／OpenCLI／模型设置相关文件。

## 真实运行与未验证项

使用 #195 的同题 `acceptance.py`，经真实 Desktop、共享 Supervisor、Ark 模型 `doubao-seed-2-1-pro-260628` 发起选材；只增加 `_controls` 结果记录。父子实际生效值相同：输出 8192、窗口 128000、触发 108800、keep 88320、字符上限 200000。窗口来自已解析绑定的回退值，Ark 本轮没有返回容量元数据。不能据此宣称该模型真实最大窗口为 128000。

共记录 8 次真实模型调用、累计 input 69531／output 889／total 70420 token；每次 `max_model_calls` 为 null。这是含重复上下文的累计量，不是费用或唯一资料量。

OpenCLI 的发现和命令描述成功，但后续 5 次平台命令超时；`opencli doctor` 确认 daemon 正常、Browser Bridge 扩展未连接，普通 DDGS 回退也失败。诊断后中断试点，退出码 130，未得到选材结果。因此真实参数接线已观察到，最终选材和近满窗压缩质量没有在此轮通过。不能把此前 #195 的成功试点替换成本轮成功。

脱敏参数、用量和失败证据见 [evidence.json](evidence.json)。原始记录只留本机 `outputs/opencli-acceptance/harness-aligned/`，未提交凭据、浏览器资料或平台全文。后续恢复既有测试浏览器扩展连接后重跑选材；本报告不证明安装包、Windows、生产部署或长期运行效果。

## 同日补修：两端共用模型装配入口

前一提交修复了 Desktop 的容量发现旁路，但 Bootstrap 与 Desktop 仍各自计算预算、构造父子模型；Server 的个人连接仍直接调用底层构造器。只共用 Supervisor 和业务工具，不能代表模型配置链路已经共用。

本次把上述操作集中到 `server/service/chat_runtime.py::build_configured_chat_runtime`。两端宿主只供应模型选择、服务、会话、权限和资源约束；注册 HTTP 与旧个人连接统一经过 Gateway 工厂。个人连接保留输入转换，实际容量发现、模型构造和安全地址策略均复用工厂。注册 HTTP 在应用默认 Codex 时仍选择 API Harness，保持原选择语义。

最新验证：`tests/server/test_chat_runtime.py`、`tests/server/test_bootstrap.py`、`tests/gateway/test_agent_factory.py` 合计 **226 passed**；Desktop 入口与 OpenCLI、共享 Runtime 共 **17 passed**，两组有交集。Server 36 组装配组合新增了旧个人连接1000000／850000、注册HTTP500000／425000的父子一致与单次发现断言；另外覆盖空密钥本地连接、模型构造失败及 Runtime 构造失败的资源释放。36 条初次失败来自旧测试的 Python 对象身份断言，现改为连接目标的字段相等，并增加上述实际策略断言；Desktop 精简环境不能收集需要 Codex SDK 的 Gateway 文件，该文件已在完整根环境通过，没有安装新依赖。

本轮没有重跑外部 B站或模型质量试点；前文浏览器断连及未部署边界保持。这里证明共享装配和兼容回归，不替代视频完整流程与近满窗效果验收。
