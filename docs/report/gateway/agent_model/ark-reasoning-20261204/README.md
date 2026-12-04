# Ark Agent 推理参数与多轮状态验证

2026-12-04，[PR #198](https://github.com/owariband/Seekino/pull/198)，[主设计](../../../../design/03-product-reassessment/ark-agent-reasoning-trd.md)。基线 dev `31cd5af5`。配置里的 `reasoning_effort` 在 Ark Agent 工厂和请求链被丢弃；改配置做 none／low 对照实际上没有改变 Chat 请求，因此 #197 的旧对照不能用于比较推理效果。

修复共享工厂、Ark 工具循环、Deep Agents 适配器和结构化子模型的请求传递。主备分别使用声明值，备用未声明时继承主模型；直接调用兼容入口且未传值时保留原供应商默认。保留已有 step、token、请求／总时限和动态压缩参数。

根据[官方深度思考合同](https://docs.volcengine.com/docs/ark/deep-thinking?lang=zh)，Chat 参数与 Responses 参数的名称不同，多轮还需保留模型返回的推理状态。本次原样回传 `reasoning_content`、`encrypted_content`，后者仅作为不透明协议字段保存及发送，不转成回答。流式组装使用现有 SDK，测试确认分片合并后的值完整。

## 请求验证

新增测试在旧代码首先失败：显式 none 的真实 SDK 请求得到 `thinking=None`。修复后：

```sh
PYTHONPATH=. python -m pytest tests/gateway/test_ark_agent_reasoning.py \
  tests/gateway/test_agent_model.py tests/gateway/test_model_factory.py \
  tests/gateway/test_model_streaming.py -q
```

结果 **475 passed**。其中 31 项新增用例覆盖 Supervisor／原工具循环／结构化子模型，none／low／high／max，流式与非流式，主备覆盖及继承，以及回传状态参与上下文估算。使用真实 Ark SDK 和受控 HTTP 响应，断言实际 JSON 请求；不依赖模型内部对象字段来声称接线通过。

## 真实最小试点

[live.py](live.py) 通过 Gateway 工厂创建共享 Deep Agents，要求模型调用一次 `add(17,25)` 再回答。模型为 `doubao-seed-2-1-pro-260628`，输出上限 8192，两组独立会话；这是最小参数试点，不是质量基准。

| 配置 | 实际请求 | 第一次／第二次请求耗时 | reasoning token | 加密状态回传 | 结果 |
| --- | --- | --- | --- | --- | --- |
| none | thinking disabled | 1.714／1.493 秒 | 0／0 | 响应未返回加密状态 | 42 |
| low | thinking enabled、reasoning_effort low | 2.123／2.044 秒 | 28／22 | 首次响应 192 字符，第二次请求确认包含 | 42 |

完整非敏感参数、用量和长度见 [requests.json](requests.json)。没有保存模型推理原文、加密状态本体或凭据。样本量仅两组，不能据此判断选材质量、一般延迟或成本；真实主题采集回到 #197 单独验收。没有发布安装包或改动用户配置。
