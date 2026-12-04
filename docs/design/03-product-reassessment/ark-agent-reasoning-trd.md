# 1. 问题与现状

2026-12-04，独立修复 `fix/ark-agent-reasoning`，目标 dev，PR 创建后回填。依赖已合并的 [共享装配修复 #196](https://github.com/owariband/Seekino/pull/196)。在 [Desktop 采集 #197](https://github.com/owariband/Seekino/pull/197) 验收中，试图按配置切换推理档位，却发现 Ark Agent 分支在工厂和请求层丢弃 `reasoning_effort`。因此不能把配置值当作实际生效档位，采集试点的 none／low 对照无效。

同一 Gateway 服务于 Desktop 和 Cloud。本次修复请求参数传递，不新建 Desktop 策略，也不修改 step、token、超时、动态压缩、权限或模型默认值。多模态 Responses 已有推理参数映射，问题集中在 Agent Chat Completions 主备调用及结构化子模型。

# 2. 影响因素、假设与评价指标

影响因素是配置经过工厂、Agent 适配器和 SDK 请求时是否完整保留，以及主备是否使用各自配置。效果指标为实际请求的 thinking／reasoning_effort 与绑定一致；测试需同时覆盖共享 Deep Agents Supervisor、结构化子模型、传统工具循环及 fallback。模型任务质量和推理档位本身的优劣另行实测，不以参数断言代替。

# 3. 改造方案与建模

在现有 Ark Agent 实现中保存并传递推理档位，复用共享请求映射；none 显式关闭 thinking，非空推理档位按供应商合同传递。不传参数的兼容入口保留供应商默认，明确传入值才覆盖。主备配置分别解析，不在模型切换时悄悄回到默认。保留多轮推理字段，避免模型工具调用上下文被截断。

字段合同依据[火山方舟深度思考文档](https://docs.volcengine.com/docs/ark/deep-thinking?lang=zh)：Chat API 使用 `reasoning_effort`，`thinking.type` 控制开关。配置支持的范围不扩大为供应商所有枚举；不支持的档位应遵循已有配置验证和上游错误处理。

# 4. 对照实验与结果分析

先以假 SDK 响应记录实际请求，让 none／low、主备和父子断言在旧代码失败，再修改并运行相关 Gateway 回归。真实最小工具调用只验证 SDK 接受参数；真实选材回到 #197 另验。初稿，结果待补。

# 5. 试点验证与方案取舍

在隔离测试环境使用现有已授权模型凭据，记录请求档位和响应是否完成，不保存凭据或原始推理内容。真实模型是否更快或更会选片，需要后续同题证据；本修复不预先承诺。

# 6. 结果验收与闭环

初稿，尚未实施。完成标准是共享所有 Ark Agent 路径的实际参数一致、相关回归通过，并明确兼容边界。通过后按当前会话授权合入 dev，再回到 Desktop 采集验收。当前状态在工作台维护；无数据库迁移或部署。
