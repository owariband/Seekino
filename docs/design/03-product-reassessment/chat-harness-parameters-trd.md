# 1. 问题与现状

2026-12-04，分支 `fix/chat-harness-parameters`，[PR #196](https://github.com/owariband/Seekino/pull/196)。依赖 [OpenCLI PR #195](https://github.com/owariband/Seekino/pull/195) 与 [共享 Desktop Chat PR #194](https://github.com/owariband/Seekino/pull/194)，按 #194 → #195 → 本修复合入 dev；不发布或部署。

目标是 Chat 的 Harness 参数参照项目锁定的 Deep Agents 0.7.23，并让 Desktop 接入已有动态压缩。已有 [动态容量设计](chat-model-context-compaction-trd.md) 和 [父子配置继承修复](chat-model-config-inheritance-trd.md) 仍在代码中；Cloud 2026-11 的动态容量证据不应被描述成“改回静态”。

当前 Desktop 从 vision 绑定构造 Chat，没有继承 supervisor 上的动态比例；ChatAPI／OpenAI vision 来源直接构造个人模型，绕过 AgentModelFactory 的容量解析。旧观看模型还硬编码 2048 输出 token。共享 DeepAgents 适配器将上游 9999 图步数覆盖为 1000000，示例 runtime 的 4096 又可能压低选中模型的输出配置。此前撤回 Desktop 24 次调用特例仅处理了次数限制。

# 2. 影响因素、假设与评价指标

| 因素／指标 | 基线 | 目标与验证 |
| --- | --- | --- |
| 图执行步数 | 适配器覆盖 1000000 | 不传覆盖值，真实 SDK 接收其默认 9999；图步数与模型调用次数分开 |
| 动态压缩入口 | HTTP 个人模型绕过 factory，默认比例为空 | HTTP 和 Ark 复用 factory 控制；父子一致；能力查询每 factory／模型一次 |
| 模型切换与容量缺失 | Desktop 未查询容量 | 换模型重新解析；发现失败用既有声明；保留主备取小和原生 Harness 的上下文所有权 |
| 输出 token | 观看连接固定 2048；Desktop 被 runtime 默认值再截断 | 使用所选模型配置；明确配置的 runtime 限额保留；不猜测供应商最大输出能力 |
| 回归护栏 | Cloud 权限／限额、取消和持久会话已存在 | 不改变工具权限、会话事务、下载与解析合同；无需数据库服务 |

# 3. 改造方案与建模

2026-12-04 装配边界复核：前一提交仅修复 Desktop 的 Gateway 工厂旁路，两端仍各自计算模型预算和构造父子模型，Server 个人连接也保留直接构造分支。这不足以满足“共享逻辑”的要求。本 PR 已将模型预算、父子构建、失败清理与业务 Runtime 装配收敛到 `server/service/chat_runtime.py::build_configured_chat_runtime`；宿主只选择模型、供应业务服务、权限、资源限制和会话存储。注册 HTTP 与旧个人连接均通过 Gateway 工厂执行容量解析，旧个人连接只保留输入转换，不能绕过工厂。验收覆盖两端实际装配、个人连接父子容量、注册 HTTP 切换、Cloud 限额和失败资源释放。

Desktop 只选择模型和装配业务 runtime，Gateway 统一解析来源、模型预算与动态容量。扩展既有 AgentModelFactory 对注册 HTTP 模型的装配，复用个人协议客户端与既有容量解析，删除 Desktop 的特殊构造分支。模型绑定默认启用 0.85 动态比例，显式 null 继续支持旧静态策略；动态触发算法、输出预留和明确配置的保留尾部沿用已有合同。

最大图步数直接继承 SDK 默认，不抄一份 9999。最大输出 token 沿用上游“由模型配置决定”的方式，移除示例运行配置和旧观看连接的隐式覆盖；明确填写的运行限额继续生效。不把供应商最大输出能力当作每次请求额度，不新增另一套 Agent 或配置管理框架。

# 4. 对照实验与结果分析

先补失败用例：不同模型容量、HTTP 父子同策略且只发现一次、Desktop 输出预算继承与显式限制、SDK 步数无覆盖。保留修改前失败输出，再运行修改后定向测试。能力服务与生成响应使用受控替身，以便检查实际参数；不将这些断言称为真实模型质量验收。

# 5. 试点验证与方案取舍

在隔离 Desktop SQLite 环境经真实 askLibrary 入口验证参数接线，继续跑 OpenCLI／共享 Supervisor 回归。检查当前可用模型连接的实际配置与有效容量；若接口不提供能力，报告来源和回退值，不猜测。已有真实选材试点的内容质量与本次配置修复分别报告。

# 6. 结果验收与闭环

已实现并完成参数接线回归。真实 SDK 验证步数无覆盖；Desktop 父子从同一次能力发现得到 1000000／850000，输出 16384 与显式 4096 限额均符合配置。真实 Ark 运行父子均为输出 8192、窗口 128000、触发 108800；窗口来源是绑定回退，非供应商能力实测。保留近期消息目标、字符限制与超时合同，没有宣称所有应用参数都等同 SDK 默认。

相关 Gateway／配置／Bootstrap 531 项通过，另 3 项既有失败在 #195 基线复现；Harness／Desktop 71 项通过，最后 Desktop 装配调整再验 14 项通过；视频解析的 3 项沙箱失败已在宿主隔离库重跑通过。测试分组有交集。完整记录和原始失败边界见[验证报告](../../report/gateway/agent_model/chat-harness-parameters-20261204/README.md)。

真实选材复验因 OpenCLI 浏览器扩展未连接而超时，诊断后已中断，不计业务效果通过。参数修复、测试结果和未部署状态分别记录；工作台 `CHAT-HARNESS-PARAMS-01` 跟进恢复浏览器后的复验。没有迁移用户配置或重启服务。

2026-12-04 后续：#196 已合入 dev。#197 继续验收时发现 Ark Agent 的 `reasoning_effort` 没有传到请求，工具轮次还遗漏推理状态。该缺口由独立 [#198 设计与验证](ark-agent-reasoning-trd.md)处理；本文已有步数、输出和动态压缩结论不扩展为所有配置均已验证。
