# 1. 问题与现状

2026-12-04，独立修复 `fix/ark-agent-reasoning`，[PR #198](https://github.com/owariband/Seekino/pull/198)，目标 dev。依赖已合并的 [共享装配修复 #196](https://github.com/owariband/Seekino/pull/196)。在 [Desktop 采集 #197](https://github.com/owariband/Seekino/pull/197) 验收中，试图按配置切换推理档位，却发现 Ark Agent 分支在工厂和请求层丢弃 `reasoning_effort`。因此不能把配置值当作实际生效档位，采集试点的 none／low 对照无效。

同一 Gateway 服务于 Desktop 和 Cloud。本次修复请求参数传递，不新建 Desktop 策略，也不修改 step、token、超时、动态压缩、权限或模型默认值。多模态 Responses 已有推理参数映射，问题集中在 Agent Chat Completions 主备调用及结构化子模型。

# 2. 影响因素、假设与评价指标

影响因素是配置经过工厂、Agent 适配器和 SDK 请求时是否完整保留，以及主备是否使用各自配置。效果指标为实际请求的 thinking／reasoning_effort 与绑定一致；测试需同时覆盖共享 Deep Agents Supervisor、结构化子模型、传统工具循环及 fallback。模型任务质量和推理档位本身的优劣另行实测，不以参数断言代替。

# 3. 改造方案与建模

在现有 Ark Agent 实现中保存并传递推理档位，复用共享 Chat 协议请求选项；none 显式关闭 thinking，非空推理档位按供应商合同传递。不传参数的兼容入口保留供应商默认，明确传入值才覆盖。主备配置分别解析，备用未指定档位时继承主模型。多轮原样回传 `reasoning_content` 和 `encrypted_content`，后者是供应商不透明状态，不是可显示文本。共享 Deep Agents 的压缩计数也包含实际回传字段；不修改压缩比例或容量。

字段合同依据[火山方舟深度思考文档](https://docs.volcengine.com/docs/ark/deep-thinking?lang=zh)：Chat API 使用 `reasoning_effort`，`thinking.type` 控制开关。配置支持的范围不扩大为供应商所有枚举；不支持的档位应遵循已有配置验证和上游错误处理。

# 4. 对照实验与结果分析

新增实际 SDK 请求断言在旧代码得到 `thinking=None`，与显式 none 应关闭思考的期望不符。修复后 31 项定向用例通过：三条 Agent 路径、四档推理、流式／非流式、主备显式覆盖与继承，以及不透明状态参与上下文估算。连同原 Agent、模型工厂和流式回归，共 475 passed。测试使用受控 HTTP 响应验证请求，不代表模型效果。

# 5. 试点验证与方案取舍

在隔离测试环境使用现有已授权模型凭据，记录请求档位和响应是否完成，不保存凭据或原始推理内容。真实模型是否更快或更会选片，需要后续同题证据；本修复不预先承诺。

实际 `doubao-seed-2-1-pro-260628` 的最小工具往返：none 的两次请求均关闭 thinking，返回 reasoning token 为 0；low 的两次请求均为 enabled／low，分别返回 28 与 22 个 reasoning token。首个工具响应包含 192 字符加密状态，后续请求确认回传；两组都正确调用加法工具并回答 42。详细耗时和用量见[报告](../../report/gateway/agent_model/ark-reasoning-20261204/README.md)，未保存推理原文。

# 6. 结果验收与闭环

共享 Ark Agent 参数传递与工具轮次状态回传已修复，受控回归和真实最小往返通过。按当前会话授权合入 dev 后回到 #197 采集验收；该成功不代表主题选材、解析或长任务问题已经解决。未修改现有显式预算、模型设置文件或数据库。旧 Ark Agent 显式配置曾被忽略，现在生效，因此请求时延、用量和回复可能变化；这是本修复的实际行为影响。
