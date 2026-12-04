# 模型配置

真实模型评测约定（2026-10-25）：后续生成式模型测试使用 Kimi K3.1 Pro（`k3.1-pro`），不再调用 GPT 系列，包括测试链路中的子任务、视觉理解、摘要、fallback 和额外 judge。历史 GPT benchmark 保留作只读对照；向量、ASR 和既有专用意图路由保持各自配置。开跑前核对实际生效配置及环境覆盖，运行后核对真实调用模型。该约定不自动切换正在运行的业务服务。

`config.yaml` 的版本 2 把连接信息放在 `model_sources`，把模型定义放在 `models`。业务向 Gateway 传模型引用；Gateway 解析配置、校验能力并创建适配器。`agent_runtime` 保留运行参数，`video_parser` 保留采样和降级策略。已有密钥由 YAML 引用环境变量。网页新录入的密钥以密文保存在配置中。

平台配置存储在本地 YAML，通过 `SEEKINO_MODEL_CONFIG` 选择文件，未设置时读取仓库 `config.yaml`。修改文件后重启服务以加载新配置。已有任务的正常续跑和 API `retry` 都保留任务保存的模型与解析配置快照。要切换已有视频的解析模型，须调用 `reparse` 并显式传入新的 `parseConfig`；可先通过 `GET /api/uploads/parse-config` 读取服务当前加载的默认配置。未提供 `parseConfig` 的 `reparse` 沿用最近一次任务的配置快照，仅将索引 generation 更新为当前生效版本。连接定义的变更仍需重启 Gateway 所在服务。个人聊天 API 连接另由下述用户设置管理。

本机开发配置使用 `config/local-dev-config.yaml`（2026-10-29 从 `local-kimi.yaml` 更名），由 `.env.local` 的 `SEEKINO_MODEL_CONFIG` 指向。它是完整开发环境配置，各角色可选择不同供应商；Kimi 只是其中部分角色的当前选择，不属于文件作用域。新名字不改变已选择的模型。

本机独立 OCR 当前关闭：不要在这份开发配置的 `models` 中添加 `ocr` 绑定，除非明确要重新启用。默认 Parse profile 以该绑定是否存在决定 OCR 开关；已创建任务保留自己的 `ocr_enabled` 快照，改 YAML 或普通重试不会更新旧任务，改变配置应创建新的解析版本。

## 网页模型设置

「设置 → 模型服务」从当前生效的 `SEEKINO_MODEL_CONFIG` 读取服务连接和各连接的模型。一个连接保存协议、地址和凭据，可登记多个模型。同一地址可以登记多个具名连接，使用各自的 Key。输入供应商实际的模型 ID，或点「获取模型列表」后选择要登记的模型。登记生成模型时按实际能力勾选图像输入，登记向量模型时填写维度。已有的本机原生服务显示在清单中，运行参数和权重路径由原部署管理。

「设置 → 模型用途」为聊天、画面理解、语音转写、OCR、索引向量和检索重排选择兼容的注册模型。接口不返回登录者无权读取的配置。保存依据整份文件的修订号，过期更改返回 409。还原用途会恢复基础绑定，保留注册模型。

连接位于 `model_sources`，模型及其能力位于 `models`。聊天默认沿用 `chat_default_model`，其他用途可在 `model_roles` 引用 `models` 中的名称。引用指向模型声明，每个用途单独解析。没有 `model_roles` 的旧配置保持原有行为。下面两行展示已有这些注册模型时的用途绑定。

```yaml
model_roles:
  vision: my_visual_model
  transcription: my_transcription_model
```

聊天默认值用于后续新建的会话。已有会话在聊天框切换模型只修改自身。解析和检索服务在 API 重启时装配，新的解析任务冻结当时的模型选择。更换向量模型时需要匹配索引合同，维度不匹配的绑定无法保存到正在运行的部署。切换索引或重建数据由原有索引流程完成。

读取接口只返回 `hasApiKey`。编辑时留空可保留原有凭证，也可以显式清除或替换。通过网页录入的密钥采用 AES-GCM 加密，解密密钥位于生效 YAML 同目录的 `.seekino-secrets/model-config.key`，文件权限为 0600。恢复此类配置时需同时恢复密钥文件，使用环境变量的来源继续读取自己的 `api_key_env`。

## 当前对话的回答模型

服务器根据生效配置识别可用于回答的绑定。设置页能看到缺少凭证的来源，聊天中的选择器只显示可执行项。管理员可以指定新对话默认模型，也可以在输入框里只切换当前对话。每轮发送时按该会话的引用解析配置，正在执行的请求保留开始时的目标。删除已用模型后，管理者可在聊天框重新选模。

云端 Chat 的单轮模型和工具默认各 100 次，可选上限各 100 次，默认值定义在 [Server 常量](../server/constants/agent.py)。云端全局 Agent 设置保存在独立的 `agent-runtime.yaml` 中，生产 Compose 通过 `SEEKINO_AGENT_RUNTIME_CONFIG` 指向 `/data/config/cloud/agent-runtime.yaml`。首次升级只迁移模型文件中其他已知运行参数，后续从全局 Agent 设置页修改时写入独立文件。每 IP 的请求额度仍由 `SEEKINO_AUTH_QUERY_LIMIT_GUEST` 和 `SEEKINO_AUTH_QUERY_WINDOW_SECONDS` 配置。

cloud 中的游客与普通账号使用部署默认模型。模型服务的读写、测试以及全局 Agent 参数接口需要管理员身份。公共聊天接口保留消息额度与状态，返回通用默认标记，并隐去实际模型名称。历史版本写过的个人连接仅用于其原所有者已有会话的兼容读取。

## 网页搜索配置

`web_search.provider` 与 `models.agent` / `models.supervisor` 独立。用户选择免 API key 的
DDGS 或 DeepSeek 官方 API；省略配置时兼容原来的 DDGS，不根据环境里是否存在 key 自动切换。

```yaml
# 免 API key；仍需联网。backend 可选 auto 或 DDGS 支持的搜索后端。
web_search:
  provider: ddgs
  backend: auto
```

```yaml
# 显式选择 DeepSeek API，key 的值保存在环境变量中。
web_search:
  provider: deepseek
  base_url: https://api.deepseek.com
  api_key_env: DEEPSEEK_API_KEY
```

DDGS 查询限 500 字符，DeepSeek 限 128；Agent 的工具 Schema 跟随所选服务，视频查询仍为 500。
`backend` 仅用于 DDGS，支持单个名称或逗号分隔的后端列表；不存在或被该版本禁用的后端会明确失败，
不会由库偷偷改成 auto。auto 下库自行选择/组合后端，日志记录的是所选模式，不声称精确追踪了每条结果的底层引擎。

`base_url` / `api_key_env` 仅用于 DeepSeek，前者为 HTTPS 服务根地址，适配器追加 `/v1/tools/search`。
连接配置修改后重启 API；仅选择 DeepSeek 时，本地启动器才跟踪搜索 key 的变化。
两种方式均返回摘要，失败时不自动跨供应商回退。合同和实测见
[搜索配置 TRD](design/03-product-reassessment/deepseek-web-search-trd.md)。

2026-11-02 本需求的独立测试实例显式选择 DeepSeek Search，生成模型使用 DeepSeek Flash low；
该选择不改变仓库默认行为、主工作区模型配置或已有视频任务快照。

## 模型定义与默认引用

`agent`、`vision`、`transcription`、`embedding`、`rerank` 是现有业务使用的默认引用。`models` 也接受任意命名引用，例如 `document_reader`；引用名称不决定供应商和协议。

```yaml
config_version: 2
model_sources:
  local_codex:
    adapter: codex_app_server
    provider: codex
  ark_default:
    adapter: ark
    provider: ark
    api_key_env: ARK_API_KEY
models:
  vision:
    source: local_codex
    model: gpt-6-astra
    kind: generative
    supports_vision_input: true
    request_timeout_seconds: 600
    max_output_tokens: 8192
    reasoning_effort: low
    context_window_tokens: 128000
    max_input_chars: 400000
  embedding:
    source: ark_default
    model: doubao-embedding-vision-250615
    kind: embedding
    dimensions: 1024
    video_fps: 1.0
    request_timeout_seconds: 600
  rerank:
    source: local_codex
    model: gpt-6-astra
    kind: rerank
    request_timeout_seconds: 600
    max_output_tokens: 8192
```

这是模型部分示例；完整配置仍需保留 Agent、转写及采样设置。`source` 引用连接定义，`model` 指定该连接的模型或 endpoint。`kind` 声明创建能力，支持 `generative`、`transcription`、`embedding`、`speaker_embedding`、`rerank`；省略时为普通生成，默认转写、向量和重排引用按各自能力归一。重排复用结构化生成实现，不要求供应商提供原生 `/rerank` 接口。

普通生成支持文本；接收图片的模型必须声明 `supports_vision_input: true`，且连接适配器支持图片输入。该声明由配置维护者根据模型能力设置，不会从模型名字猜测。为兼容已有版本 2 配置，保留引用 `vision`、`vision_fallback` 未声明该字段时默认允许视觉输入；任意新引用默认为文本。`fallback` 可内联另一份模型绑定，其来源、模型、超时、推理和预算分别保存。

## 模型 stream 配置

`models.<role>.stream` 是模型绑定的严格布尔配置，省略时默认 `true`，创建模型时统一传给协议适配器。它适用于已实现的 Chat Completions / Responses 生成入口，覆盖 Chat、Deep Agents、结构化工具、视觉 JSON/工具轮次和使用 Ark 生成接口的视频转写；不按模型名或 `profile: kimi` 特判。主模型和 fallback 各自配置，例如在原有绑定中添加：

```yaml
models:
  vision:
    source: kimi_coding
    model: k3.1-pro
    stream: true
    fallback:
      source: ark_default
      model: doubao-seed-2-1-pro-260628
      stream: false
```

也可以在创建时传入 `ModelBinding(source="kimi_coding", model="k3.1-pro", stream=False)`。旧 `agent_model.stream` 和 `agent_model.fallback.stream` 会保留到统一绑定。字符串 `"false"`、数字 `0/1` 和 `null` 都不接受；需要兼容不支持 SSE 的服务时明确配置 `false`，错误时不会自动切换传输方式并重发。

流式请求在 Gateway 收齐和校验后仍返回完整结果，工具参数也必须完整验证后才能执行。末尾 usage 会保留。`stream=true` 可以让响应生成期间持续接收事件，但不会减少输入 context，也不能保证首个事件之前不会超时。它不等于前端逐 token 展示；前端当前仍接收业务进度及答案快照。

新 Parse 任务在配置快照中保存 `stream`，恢复时按快照创建模型。历史快照缺少字段时使用新的默认 `true`，序列化保持原有形状以保护幂等指纹；这意味着加载本次修复的服务后，未配置该字段的旧任务也会使用流式生成。显式 `false` 在普通续跑和 retry 中保留，切换已有任务配置仍按前述 reparse 约定执行。

独立音频转写、WhisperX、向量和声纹接口不会转发生成协议的 `stream` 参数。Codex / Claude 原生适配器沿用各自事件协议，绑定显式设置 `false` 会在配置校验时报不支持，避免假装可以关闭。直接创建的 Ollama / llama.cpp 生成适配器同样默认 `stream=True`，可在构造时关闭；独立 Query Hook 改写器现在使用 `models.query_rewriter` 绑定，`stream` 随绑定配置（仓库示例关闭为 `false`）。实现与验收见 [模型 stream TRD](design/03-product-reassessment/model-streaming-trd.md)。

## Kimi Chat 的 reasoning_effort

Kimi Chat/Agent、Structured Agent 和 Deep Agents 的共享请求 profile 将 `reasoning_effort: none` 作为 `low` 的兼容别名，实际请求显式发送 `reasoning_effort: low`；显式 `low/high/max` 原样发送。此前 `none` 会省略该字段，使供应商采用默认思考档位。此映射不表示关闭思考，不修改保存的配置或历史任务快照。其他供应商及不支持该设置的通用视觉生成入口沿用原合同。

2026-11-02 已用真实 Kimi 请求确认映射；单样本耗时与 reasoning 用量见 [Chat 实测记录](report/server/chat-streaming-live-20261102.md#kimi-low-20261102)。

## 模型 temperature 配置

`models.<role>.temperature` 与内部 `ModelBinding.temperature` 共用同一配置合同：默认 `0.0`，接受 `[0, 2]` 内的有限数值，拒绝字符串、布尔值、`null`、NaN 和无穷。主模型与 fallback 独立配置；未配置的 fallback 使用自己的默认值，不继承主模型的温度。旧 `agent_model.temperature` / `agent_model.fallback.temperature` 同样保留到统一绑定。

```yaml
models:
  agent:
    source: deepseek_api
    model: deepseek-flash
    temperature: 0.2
    fallback:
      source: ark_default
      model: doubao-seed-2-0-lite-260428
      temperature: 0.8
```

业务代码也可以直接调用 `gateway.create_generative_model(ModelBinding(source="deepseek_api", model="deepseek-flash", temperature=0.2))`，或将同一绑定传给 `create_agent_factory()`。Chat、Deep Agents、结构化 Agent、视觉 JSON/工具轮次、Responses 生成和 Ark 视频转写均使用绑定中的温度。

**`profile: kimi` 固定生效为 `1.0`。** 即使原始配置写了 `0.2`，`GatewayConfig.resolve_model_binding()` 返回的有效值与最终请求仍为 `1.0`；底层 Kimi 适配器也保留这个约束。规则按 source 的 profile 判断，不按 provider 显示名猜测。依据为 `k3.1-pro` 的历史 HTTP 400：`invalid temperature: only 1 is allowed for this model`，见 [接入复验记录](dev/devlog.md)。这里按当前用户要求统一约束 Kimi profile，不推定未来型号能力。

默认 `0` 延续原有多数调用路径的固定值，没有温度对照评测证明它是业务最优值。此前省略温度的普通视觉 / Ark Responses 请求现在明确发送 `0`，Kimi 视觉明确发送 `1`；供应商仍可施加更窄的合法值限制。业务质量需要另行评测。

Parse 默认配置从已解析的模型绑定取得温度；配置 HTTP 接口接受 `vision.temperature`、`asr.temperature`、`fallback.temperature`，OCR 与直接 V2 任务模型也保留该字段。任务快照记录配置，恢复后继续传给 Gateway，Kimi 创建时仍强制 `1`。历史快照缺字段按 `0` 读取，序列化保持原有形状。新快照带有 `temperature`，回滚到旧代码前须检查任务格式兼容性。

直接构造的 Ollama / llama.cpp 生成适配器支持 `temperature`，默认 `0`；独立 Query Hook 改写器使用 `models.query_rewriter` 绑定的 `temperature`。Codex / Claude 原生协议不支持设置温度，非默认值会被明确拒绝，默认 `0` 仅是兼容占位，不会作为采样设置传给 CLI。独立音频 ASR、WhisperX、向量和声纹不会转发此生成参数。本次没有新增网页温度控件。

## Supervisor harness 与独立模型

顶层 `supervisor_harness` 选择 `deepagents` 或 `codex`，与 `models.supervisor` 一起在 Server 启动时加载。修改 harness、模型或连接配置后重启 Server；`agent_runtime` 中已有的运行预算仍按原规则用于新消息。

仓库默认配置选择 `deepagents`：Supervisor、视觉、转写和 embedding 使用 Ark API，检索 Agent 和重排使用 DeepSeek API。可选的 `kimi_coding` 和 `codex_local` 来源已经声明，未选中时无需准备对应凭据或登录。Chat hook 默认由 JEV 分类，独立改写器关闭（`query_hook.rewriter_enabled: false`），不需要 `models.query_rewriter` 或本机改写模型。若明确启用独立改写，须同时配置 `rewriter_enabled: true` 和 `models.query_rewriter`。可选的 `models.query_hook` 会让 Chat 改用合并决策并绕过 JEV；要保持 JEV-only，不能声明这个绑定。旧配置若显式开启改写仍按该值运行，升级不会覆盖已保存的配置。

Kimi 继续使用现有 OpenAI 兼容适配器和 `profile: kimi`。在同一份有效 YAML 中将 `models.supervisor.source` 改为 `kimi_coding`、`model` 改为 `k3.1-pro`，保持 `supervisor_harness: deepagents`，并设置 `KIMI_API_KEY`。其他生成式角色也可独立选择相同来源；选择 API 模型名不会自动替换转写或 embedding。

Kimi 与其他 HTTP 生成模型使用上面的通用 `stream` 配置。2026-10-30 的 Kimi 单 Chunk 真实验证保留在 [历史接入 TRD](design/03-product-reassessment/kimi-streaming-trd.md)，不代表其他供应商或整集解析已经在线验收。

需要 Codex Supervisor 时，在同一份 YAML 中替换以下字段；其他预算字段可沿用原值：

```yaml
supervisor_harness: codex
models:
  supervisor:
    source: codex_local
    model: gpt-5.6-sol
    supports_vision_input: true
    reasoning_effort: low
    max_output_tokens: 8192
    request_timeout_seconds: 600
    context_window_tokens: 128000
    context_safety_margin_tokens: 2048
    auto_compact_tokens: 90000
    compact_target_tokens: 60000
    max_input_chars: 400000
```

Chat 的 Query 子任务复用当前 Supervisor 的模型配置，包括来源、模型名、主备、思考档位及模型调用控制；会话切换 YAML 模型或个人端点时，子任务也随本轮选择切换。Query 保留自己的 prompt、工具和结构化报告，不再从 `models.agent`、`SEEKINO_AGENT_QUERY_MODEL` 或 `agent_runtime.query_reasoning_effort` 单独取 Chat 子任务的模型配置。没有独立 `models.supervisor` 的旧配置仍以 `models.agent` 及已有 Chat 环境覆盖作为整个 Chat 的兼容默认；旧字段的读取与其他显式调用方不因此删除。

独立 `models.supervisor` 不接受 `SEEKINO_AGENT_CHAT_MODEL` 或 `SEEKINO_AGENT_FALLBACK_MODEL` 覆盖。显式 `reasoning_effort` 优先，否则父子均使用 `agent_runtime.supervisor_reasoning_effort`。模型绑定的超时、输出和上下文预算与本轮应用限制共同生效；例如总执行和各阶段仍受 `execution_timeout_seconds`、`supervisor_timeout_seconds`、`stage_timeout_seconds` 约束，工具次数和结果大小仍由 Agent runtime 管理。Codex 的 `max_output_tokens` 用于预算预留，不保证协议硬截断。

使用 Deep Agents 时将 `supervisor_harness` 改为 `deepagents`，并将 `models.supervisor` 设为 OpenAI 兼容或 Ark API 模型，例如沿用 `models.agent` 中的 DeepSeek 与 Ark 回退绑定。该路径由 Deep Agents 管理模型和工具循环；Codex 路径由原生 Codex runtime 执行同一 Supervisor 业务工具。Codex harness 要求 `codex_app_server` 来源，不接受 `fallback`；Deep Agents 只接受 API 来源及单层 Ark API 回退，配置错配明确报错，不自动切换 harness。

### Chat 与工具 Agent 按模型窗口触发压缩

生成模型绑定默认采用 Deep Agents 的 0.85 比例；可在实际承担 Chat 的绑定中显式调整：

```yaml
models:
  supervisor:
    # source、model、输出预算等继续沿用已有配置
    auto_compact_ratio: 0.85
```

显式设置 `auto_compact_ratio: null` 可继续使用绝对 token 策略，冻结和重新加载绑定会保留 null。Gateway 的统一 Agent 控制入口通过同一连接的模型列表读取选中模型的 `context_window`；Deep Agents、structured Agent 和工具循环复用这条解析路径。Chat 父子共用当前模型的 binding/factory，因此同一来源／模型的能力发现复用缓存。切换模型时重新解析，新建 factory 或重载配置后刷新，不在每次模型推理前查询。自动发现覆盖 OpenAI、OpenAI vision 和注册 ChatAPI 来源，继续遵守宿主的本地地址访问策略；Ark 或未提供该字段的来源使用已解析绑定的 `context_window_tokens`。日志区分 `metadata` 与 `binding`；binding 可能含配置归一后的回退值，不代表接口确认的模型容量。请求失败／缺少能力字段会告警，不猜测容量。

触发值为 `min(floor(context_size × auto_compact_ratio), context_size - requested_output_tokens - safety_margin_tokens - 1)`。此模式中的原 binding/runtime 窗口用于缺少模型能力时的回退，不再作为固定的 64k 窗口覆盖已发现的模型容量。配置了 API fallback 时按主备各自的能力／声明取较小容量。主模型与回退的实际输出预算、安全余量、字符控制继续保留；供应商的最大输出能力不会替换本轮请求的输出上限。

最近消息保留预算沿用原共享策略，并确保小于新触发值；它不包含摘要、system prompt 和工具定义，不能直接作为完整压缩后输入。Deep Agents 的摘要与 structured Query 的本地窗口替换仍由各自运行时执行，本策略不包含后台 compact。应用字符保护 `max_prompt_chars` 与模型 `max_input_chars` 仍取较小值，可能先于 token 阈值触发；动态容量不会静默取消这项保护，也不另设 Query 专属限制。

Desktop 与 Server 都调用 `server/service/chat_runtime.py::build_configured_chat_runtime`，统一计算请求控制、构造父子模型并装配业务 Runtime。注册 HTTP 连接和旧个人连接均进入 AgentModelFactory；旧个人 target 只在 Gateway 转成临时绑定，复用相同容量解析。注册 HTTP 模型使用 API Harness，即使应用默认模型是原生 Codex 连接，也不把 HTTP 请求转给 Codex。原生 Codex／Claude 继续由原生 runtime 管上下文，不套 API 窗口。Parse 的生成调用与冻结任务快照沿用原合同。

Deep Agents 图执行步数直接继承锁定 SDK 的默认值（0.7.23 为 9999），不再由 Seekino 覆盖为 1000000。图步数不是模型调用次数。Desktop 的输出 token 取当前模型绑定值；只有明确填写 `agent_runtime.max_output_tokens` 时才再取较小值。示例 runtime 不再写入 4096，旧观看连接不再写入 2048。Cloud 明确的资源限制、请求超时、字符保护及压缩后的近期消息保留预算仍由各自配置决定，不能将本次修复理解为所有业务限制都被取消。见 [参数与动态接线修复](design/03-product-reassessment/chat-harness-parameters-trd.md)。

### Deep Agents checkpoint 持久化

Cloud Chat 使用 `langgraph-checkpoint-mysql[pymysql]==3.0.0` 和现有 `mysql+pymysql` 数据库。Server 创建共享 `PyMySQLSaver`，`conversation_id` 直接作为 `thread_id`，不需要 `pi_host`、独立 Node 进程或 Conversation↔pi-session 映射。`pi_host` 和 `supervisor_harness: pi` 已退役，旧配置会明确校验失败。

checkpoint 只保存已确认 turn：每轮先在内存执行，最终 SQL 消息提交成功后写入完整 graph state；失败、取消和关闭不删除上一份已确认状态，显式删除 Conversation 才删除 checkpoint。该机制用于下一轮恢复，不表示进程崩溃后自动续跑有副作用的工具。历史 Pi JSONL 不删除，旧 Conversation 没有 checkpoint 时仍按 SQL 展示历史冷启动，不承诺旧 tool 上下文无损迁移。

首次部署或升级需显式初始化 Schema，API 进程不会自动执行迁移。完整 Docker 启动链的 `initialize` 服务会先运行这一入口，成功后才启动 API；宿主机运行时手动执行：

```bash
python -m server.cli init-db
# 也可在环境评审后执行 docs/migrations/20261024_deepagents_checkpointer.sql
```

用户级 BYOK 的配置管理和授权注入不随 checkpoint 自动提供。MySQL checkpoint 写入、存储增长、retention、真实重启及 compact 恢复需按环境验收。

旧配置未声明 `supervisor_harness` 时默认使用 Deep Agents；未声明独立 `models.supervisor` 时保留原先的 Agent source、Chat 角色模型及其环境覆盖。已有模型子任务的配置与冻结任务快照保持原有规则。本次选择入口不包含 ACP 完整会话、网页 Agent/目录选择或本机文件任务接线。

## DS + 第三方 ASR

在现有 `model_sources` 中增加一个来源：

```yaml
  asr_default:
    adapter: openai_audio
    provider: your_speech_provider
    base_url: https://your-speech-service.example/v1
    api_key_env: ASR_API_KEY
    response_format: verbose_json
```

把 `models.transcription` 改为：

```yaml
  transcription:
    source: asr_default
    model: your-asr-model
    request_timeout_seconds: 180
```

在 `.env.local` 设置 `ASR_API_KEY`。保留 `models.agent` 中的 DeepSeek 设置即可。使用 Ark 多模态向量时仍需要 `ARK_API_KEY`。

`openai_audio` 调用 `POST /audio/transcriptions`。Engine 用 FFmpeg 把每个分析窗口转换为单声道、16 kHz WAV 后上传，临时音频在成功或失败后自动清理。`verbose_json` 支持 `segments[].start/end/text`，时间单位为秒，进入项目后乘以 1000 并舍入为整数毫秒，限制在窗口范围内；已有 `start_seconds` / `end_seconds` 字段名保留。接口仅支持 JSON 文本时，设置 `response_format: json`；这时只有整个窗口级别的时间范围，没有句级时间戳。只兼容聊天接口的服务不能作为该 ASR 来源。没有音轨或抽取失败会报错，不会伪造空转写。

## 本机 Apple GPU 测试：whisper.cpp Turbo（2026-10-31）

本机当前默认转写为 `large-v3-turbo-q5_0`＋whisper.cpp Metal，通过既有 `openai_audio` 调用。它不导入 WhisperX／faster-whisper，也不执行声学强制对齐。句段／token 时间由 whisper.cpp 产生，进入 Engine 后仍归一化为整数毫秒；不能标为声学对齐。此处是明确选择的纯转写测试合同。

```yaml
model_sources:
  whisper_cpp_local:
    adapter: openai_audio
    provider: whisper.cpp
    base_url: http://127.0.0.1:18842/v1
    api_key_env: WHISPER_API_KEY
    response_format: verbose_json
models:
  transcription:
    kind: transcription
    source: whisper_cpp_local
    model: large-v3-turbo-q5_0
    request_timeout_seconds: 1200
```

`WHISPER_API_KEY=local-whisper` 是 loopback 客户端占位值，不代表原生服务启用了认证。当前主工作区 `.env.local` 选择 `config/local-dev-config.yaml`；切换仅改变该文件的 transcription 默认绑定并增加新来源，其他模型配置保留。旧 `whisperx_local` 仍可供历史冻结任务解析，但不被新任务默认选择，不能直接 Retry 旧 large-v3 任务来获得 Turbo。

在工作树运行以下命令，路径替换为本机实际已准备的文件；`--config` 避免从错误工作树读取默认配置，`--binary`／`--model-dir` 可复用主工作区资产，无需复制权重：

```bash
uv run --no-sync python scripts/local_whisper.py \
  --config /absolute/path/to/local-dev-config.yaml \
  --binary /absolute/path/to/whisper-server \
  --model-dir /absolute/path/to/whisper-models \
  --require-metal
```

脚本根据绑定选择 `ggml-large-v3-turbo-q5_0.bin`，启用 GPU 默认路径和 flash attention，固定 processors=1、CPU threads=6、max-context=0、beam-size=5、best-of=5、无温度 fallback，语言默认 auto（可显式 `--language en`）。`--require-metal` 根据实际 backend 日志拒绝 CPU／非 Metal 回退；`--dry-run` 只检查文件并打印命令，不能作为 GPU 已使用的证据。

WhisperX 的 `batch_size` 和 `compute_type=int8` 不适用于此来源；Q5_0 由权重文件决定。`--threads` 调整 CPU 线程，不是 GPU threads；`--processors=1` 也不是 WhisperX batch_size=1。当前原生 server 以单个模型互斥执行推理请求；ASR 并发与 Kimi／Chunk 并发独立。新建 whisper.cpp 解析任务默认 `scope=video`，读取／提交视频级成果；其他第三方音频源原默认及历史显式 Chunk scope 不变。

启动、60 秒接线检查和完整 116 分 20 秒 Gateway 调用见[10-31 接线报告](report/gateway/local/whisper-metal-activation-20261031.md)。当前 whisper.cpp HTTP 成果身份按声明的来源／模型区分；本机 binary／权重摘要与解码参数保存在服务记录，不能把通用 HTTP 配置等同于已经核实远端权重。模型或服务解码参数变更须创建新解析版本。真实业务库迁移、117 Chunk 全流程和独立对齐另行验收。

## 本机可选说话人分组（2026-11-01）

可在上面的 whisper.cpp 整片转写之后追加 `models.diarization`。该能力调用 pyannote
community-1 的 PyTorch/MPS Pipeline，不调用 faster-whisper。当前可选 `whisperx`
依赖已包含所需 pyannote；实测版本为 pyannote.audio 4.0.7、torch/torchaudio 2.8.0。
先取得模型访问授权并下载完整离线目录；凭据不写入模型配置或任务快照。

```yaml
model_sources:
  pyannote_local:
    adapter: pyannote
    provider: local
    device: mps
    cpu_threads: 6
    segmentation_batch_size: 32
    embedding_batch_size: 32
models:
  diarization:
    kind: diarization
    source: pyannote_local
    model: /absolute/local/speaker-diarization-community-1
    request_timeout_seconds: 1200
```

这是追加配置，保留既有 `models.transcription`；新任务仍须启用 `asr.scope=video`。
两项 batch 控制 pyannote 的神经网络批次，与 WhisperX 的 ASR batch_size 无关。
MPS 不可用即失败，不自动落回 CPU；不强制 `num_speakers=1`。本轮单设备串行运行，
Kimi 的 Chunk 并发独立。模型目录须包含 `config.yaml`、segmentation/embedding 权重
与 PLDA 文件；首次校验权重摘要有磁盘读取成本。

Server 将原始转写和分组分别保存为 `video_parse_content.asr/diarization`；原文及时间
不被分组覆写。Preparing 恢复分别验证并复用成果，启用分组后须两者完成才放行 Chunk。
旧库先执行[成果表迁移](migrations/20261031_video_parse_content.md)；旧任务未冻结分组
时仍关闭，新解析版本可在同一 Video 内复用身份及摘要匹配的旧 ASR。

Understanding/Refine 获得整片作用域的匿名编号：不覆盖或混合主声源的 cue 保持未知，
匿名声源不等于具体人物。这条组合没有补上声学强制对齐；whisper.cpp 时间仍是原时间来源。
VAD/分组资源见[整片实测](report/gateway/local/pyannote-mps-20261101.md)，实际接口验收
单独记录，不将实验文件自动导入旧任务。

## 可选 WhisperX ASR 与对齐

需要本地低调用成本及字幕字词时间时，推荐可选的 `adapter: whisperx`。项目直接在 Gateway 进程中调用 **WhisperX 3.8.6 的转写和强制对齐**；无需启动兼容 HTTP 服务。WhisperX 内部使用 faster-whisper，用户不需要另写一套 faster-whisper 接线。原 Ark 和 `openai_audio` 仍可选择；未选本地来源时不导入 WhisperX、不加载权重。安装与本地计算仍有磁盘、内存和耗时成本，效果与速度需按自己的素材验证。

准备依赖及权重（由用户主动执行；服务不会自动下载）：

```bash
uv sync --extra whisperx
# 已使用 CAM++ 时保留两项：uv sync --extra speaker --extra whisperx
uv run --no-sync python -m nltk.downloader punkt_tab

# 以下为可选 WhisperX 部署示例；当前本机测试使用上节 Turbo＋Metal。
# ASR 必须为 CTranslate2 目录，不能填写 whisper.cpp 的 ggml-*.bin。
uv run --no-sync hf download Systran/faster-whisper-large-v3 --local-dir /opt/seekino/models/whisperx/large-v3
uv run --no-sync hf download facebook/wav2vec2-base-960h --local-dir /opt/seekino/models/whisperx/align-en
# 根据素材语言补充，仅需下载会使用的语言：
uv run --no-sync hf download jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn --local-dir /opt/seekino/models/whisperx/align-zh
uv run --no-sync hf download jonatasgrosman/wav2vec2-large-xlsr-53-japanese --local-dir /opt/seekino/models/whisperx/align-ja
```

Whisper large-v3 本身支持多语言，只下载一套；本接入采用的 wav2vec2 对齐模型有各自语言的字/音素词表，因此按英语、中文、日语分别准备。2026-10-29 本机权重已落在 `outputs/local-models/whisperx/`，固定 revision 和 SHA-256 见[部署验收](report/gateway/local/whisperx-deployment-20261029.md)。

以上 `/opt/seekino/models/whisperx` 需替换成用户可写、服务可读的稳定模型目录；`punkt_tab` 需安装到服务运行用户的 NLTK 数据路径。ASR、按语言选择的对齐模型是两套权重，下载 Whisper 权重本身不会提供强制对齐能力。VAD 使用该版本包内的 pyannote checkpoint；本接入不启用说话人 diarization，不需要 diarization 的 HF token。系统仍需项目既有的 FFmpeg。

若服务用户的默认缓存目录不可写，在 `.env.local` 中把 `NLTK_DATA` 指向已安装的 NLTK 数据目录，`TORCH_HOME` 和 `MPLCONFIGDIR` 指向服务可写目录。本机已使用上述模型目录下的 `nltk_data`、`torch-cache` 和 `matplotlib`；不需要修改第三方包或禁用 NLTK 的网络安全检查。

在当前使用的完整 YAML 中配置来源，并替换 `models.transcription`：

```yaml
model_sources:
  whisperx_local:
    adapter: whisperx
    provider: local
    device: cpu              # CUDA 环境可设 cuda；当前不支持 MPS
    compute_type: int8       # CPU: int8 / float32；CUDA 可用 float16
    batch_size: 1            # 仅 WhisperX/faster-whisper 使用；按目标硬件实测
    cpu_threads: 6
    # language: en          # 不填则自动识别，识别出的语言必须有对齐模型
    alignment_models:
      en: /opt/seekino/models/whisperx/align-en
      zh: /opt/seekino/models/whisperx/align-zh
      ja: /opt/seekino/models/whisperx/align-ja
models:
  transcription:
    kind: transcription
    source: whisperx_local
    model: /opt/seekino/models/whisperx/large-v3
    request_timeout_seconds: 600
```

该绑定不使用 API key、`fps`、推理档位或输出 Token 上限。只下载英语对齐模型时，可只保留 `en` 并设置 `language: en`；自动识别得到未配置的语言会明确失败。路径不存在、依赖缺失、对齐加载或推理失败均明确报错，不静默返回“已对齐”的转写。单段对齐无法定位的文本仍保留，字词时间为未知。

Server 按原有正式解析链路准备 16 kHz、单声道 PCM16 WAV；Gateway 输出 WhisperX 秒单位结果；Engine 转为整数毫秒并裁剪到窗口；Server 再加原视频偏移。`transcript[].start_seconds/end_seconds` 沿用项目历史名称，实际仍为毫秒；新增可选 `language` 和 `transcript[].words`，字词包含 `text/start_ms/end_ms/score`，两个时间可同时为 `null`。中文、日文的词元可能是单字。无声输入保留空转写；本接入的 `speaker_id` 为 `null`，声纹和人物身份仍走既有独立链路。

字词时间仅保留有对齐分数的声学定位，WhisperX 为未对齐词插值补出的时间不作为精确证据；句段时间可能仍是上游回退范围。完整结果随现有不可变 ASR evidence 写入 Chunk detail，无需数据库迁移。旧模型响应不增加空的 `words` 字段。字幕的行长、换行、停留时间及 SRT/WebVTT/播放器展示仍需在消费层基于这份证据实现，不由 Gateway 决定。

同一 Gateway 的同一 source/model 共享并串行使用加载后的 ASR 与各语言对齐模型；关闭单个 Chunk 句柄不卸载权重，关闭 Gateway 后释放引用。调用沿用 usage、取消与超时控制；原生推理无法强行中断，运行中的取消或超时在模型返回后拒绝结果。默认 `uv sync` 不安装本地 ML extra；之后运行其他 `uv` 命令时应保留所需 extra 或用 `--no-sync`，避免移除已安装的可选依赖。

实现与测试边界见[WhisperX 接入设计](design/03-product-reassessment/local-whisperx-asr-trd.md)。安装指引按[WhisperX 固定版本](https://github.com/m-bain/whisperX/tree/v3.8.6)和[对齐实现](https://github.com/m-bain/whisperX/blob/v3.8.6/whisperx/alignment.py)核对；不将协议测试视为真实模型质量验收。

### 整片 ASR 的配置与兼容

新建 WhisperX 解析任务默认冻结 `models.asr.scope: video`：先转写完整原片音轨，再由原 Chunk ASR 节点读取与窗口相交的完整 cues。时间已经是原片绝对毫秒，不重复加 Chunk 偏移；Understanding 的输出仍受本段可写范围约束。上传解析配置可显式选择 `asr.scope: chunk` 回退逐块转写。未指定 scope 的历史任务仍按 chunk 执行，普通重试不会改变冻结配置。

仅为观看问答新建的按需任务仍冻结 `scope: chunk`；它不启动整片协调器。完整解析恢复时，在当前租约的 ASR 与媒体都准备好之前不会领取新的 Chunk，避免排队等待提前耗尽 Chunk 的执行时限；准备错误和准备租约过期受既有 Prepare 重试预算约束。

整片模式仅支持音频 Provider，且要求开启 Understanding。缓存属于当前进程内的视频协调器执行，退出后释放；重启恢复会重新转写，但保留已提交 Chunk。整片结果没有持久 checkpoint。需为完整音轨配置足够的转写请求超时；整片 ASR 完成前尚无第一个 Chunk 理解结果。识别质量、长音频峰值内存和端到端速度仍需真实对照，本次未启动全量解析。

## 本地声音向量

声音身份特征使用独立的 `speaker_embedding` 能力。以下片段分别合入现有的
`model_sources` 与 `models`；`speaker` 是显式创建时使用的引用，不会自动让解析任务
启用声纹。路径是部署示例，使用前替换为本机稳定存储位置。

```yaml
model_sources:
  campplus_local:
    adapter: campplus
    provider: local
    checkpoint_path: /opt/seekino/models/campplus/campplus_cn_common.bin
    cpu_threads: 6
    max_audio_seconds: 30
models:
  speaker:
    kind: speaker_embedding
    source: campplus_local
    model: iic/speech_campplus_sv_zh-cn_16k-common
    request_timeout_seconds: 30
```

`campplus` 与 Ollama Adapter 并列，进程内使用 CPU／FP32；本批没有 MPS 或 CUDA
推理路径。输入为宿主准备的 16 kHz、单声道 PCM16 WAV，接口限制为 400 ms 至
`max_audio_seconds`，不自动截视频、重采样或保存音频。输出为 192 维 L2 归一化向量，
并返回 `model`、`encoder_revision`、`duration_ms` 和 `dimension`。与参考集合的
比较、人物标签和 video/task 归属留在上层；相似度不是身份概率。

部署时安装可选依赖：

```bash
uv sync --extra speaker
```

普通 `uv sync` 不安装 torch、torchaudio 或 SciPy。`speaker` 锁定实验验证过的
torch／torchaudio 2.8.0、NumPy 2.2.6、SciPy 1.15.3，PyYAML 复用主依赖。NumPy
也被现有检索依赖使用，因此共享锁文件将其从 2.5.3 调整为 2.2.6；其他既有包版本
保持不变。PyPI 的 torch 在 Linux 上会附带 CUDA 相关条件依赖，macOS 不安装这些包；
本 Adapter 始终使用 CPU。

官方 [3D-Speaker](https://github.com/modelscope/3D-Speaker/tree/065629c313eaf1a01c65c640c46d77e61e9607b4)
在固定 commit 下没有 Python 包安装元数据。将原始源码部署到项目外的稳定目录，
通过服务启动环境的 `PYTHONPATH` 提供 `speakerlab`；无需复制网络实现，也无需安装
上游完整训练依赖或 `modelscope`。以下是部署者按实际目录执行的准备命令：

```bash
SPEAKER_HOME=/opt/seekino/models/campplus
mkdir -p "$SPEAKER_HOME"
git clone https://github.com/modelscope/3D-Speaker.git "$SPEAKER_HOME/3D-Speaker"
git -C "$SPEAKER_HOME/3D-Speaker" checkout 065629c313eaf1a01c65c640c46d77e61e9607b4
curl -fL 'https://www.modelscope.cn/models/iic/speech_campplus_sv_zh-cn_16k-common/resolve/v1.0.0/campplus_cn_common.bin' -o "$SPEAKER_HOME/campplus_cn_common.bin"
export PYTHONPATH="$SPEAKER_HOME/3D-Speaker${PYTHONPATH:+:$PYTHONPATH}"
```

checkpoint 固定官方 revision `v1.0.0`，大小 28,036,335 字节，SHA-256 为
`3388cf5fd3493c9ac9c69851d8e7a8badcfb4f3dc631020c4961371646d5ada8`。
Adapter 首次加载时校验权重及实际导入的 `DTDNN.py`、`layers.py`、`processor.py`
三个官方实现文件的 SHA-256。缺失、错误权重、源码不可导入或版本不匹配会真实报错，
不会静默下载。`encoder_revision` 包含权重身份、实现指纹与 FBank／L2 预处理版本。

调用 `create_speaker_embedding_model("speaker")` 或
`create("speaker_embedding", "speaker")` 获得句柄，再用 `embed_audio(path)` 提取。
首次调用加载模型，同一句柄后续复用并串行执行；宿主复用句柄并按既有生命周期关闭。
`cpu_threads` 在首次加载时设置 PyTorch 进程级 intra-op 线程数；同进程各来源应统一
设置，同一 Gateway 配置中不同的线程设置会明确拒绝；不配置 inter-op 线程数。
超时、取消及调用预算复用现有调用控制，PyTorch
原生前向开始后只能在返回时检查取消或超时，不能承诺硬停止计算；本地调用无供应商
token 计费。VoiceprintAgent、登记事务及 Refine 准入已接通；`config.yaml` 提供
`campplus_local` 来源与 `speaker` 绑定，声纹准备仍需在解析任务配置中显式启用。
部署前须按本机位置配置权重路径，并完成上述可选依赖与官方源码准备。

## 第三方画面理解

增加一个独立的视觉来源：

```yaml
  vision_default:
    adapter: openai_vision
    provider: your_vision_provider
    base_url: https://your-vision-service.example/v1
    api_key_env: VISION_API_KEY
    response_format: json_schema
    token_parameter: max_tokens
```

然后修改模型选择：

```yaml
  vision:
    source: vision_default
    model: your-vision-model
    supports_vision_input: true
    max_output_tokens: 8192
    request_timeout_seconds: 180
```

该适配器调用带图片的 Chat Completions。Engine 自动使用有序抽帧路径，把已有 ASR 转写与画面一起交给视觉模型，不要求第三方支持视频上传。`video_parser.video_fps` 控制抽帧频率，当前默认 3 fps；Parse V2 按实际片段时长完整取帧，旧 `video_parser.max_frames_per_window` 仅为配置兼容保留，不再限制解析帧数。

如果服务不支持 `json_schema`，可以选择 `json_object`；输出仍必须通过项目结构校验。支持的 token 参数为 `max_tokens` 和 `max_completion_tokens`。不完整、被过滤或结构不合法的响应不会当作成功结果保存。

`models.vision_fallback` 可以引用支持视觉生成的来源，例如 `openai_vision`、`profile: deepseek`、Ark 或本机 Codex。`video_parser.fallback` 继续控制开关、分组和抽帧参数。它仍然只在明确的内容过滤错误时触发，不会把任意网络错误变成降级。显式 `models.vision.fallback: null` 禁用该绑定的回退。

## 能力边界

| 创建能力 | 已实现的协议与输入方式 |
| --- | --- |
| 生成、结构化重排 | `ark`、`openai`、`openai_vision`、`codex_app_server`、`claude_sdk` |
| 视觉生成 | Ark 可接收视频；`openai`、`openai_vision`、Codex 使用有序图片；还需模型声明允许视觉输入 |
| 转写 | `ark` 视频转写、`openai_audio` 专用 ASR |
| 多模态向量 | Ark 多模态向量协议；配置来源可独立选择 Ark 连接 |
| 声音向量 | `campplus` 进程内 CPU 推理；宿主提供 16 kHz 单声道 PCM16 WAV |

能力注册和供应商适配器属于 Gateway，业务不维护供应商白名单。`openai_vision` 和 `openai` 的 `standard` profile 不支持 `reasoning_effort` 的非 `none` 设置；`openai` 的 `kimi` profile 在直接 JSON、工具循环及备用模型请求中传递显式 `low/high/max`，例如 `model: k3` 配合 `reasoning_effort: low`。Kimi 的 `null/none` 保持省略请求参数，不能理解为 low 或关闭推理；实际行为由服务端默认决定。DeepSeek profile、Ark 和 Codex 保留各自实现的推理控制。`openai_audio` 不接受生成 token 限额。模型输出预算用于上下文规划；Codex app-server 不保证通过协议硬性截断到此 token 数。

`models.embedding` 保存 `dimensions`、`video_fps`、`input_mode`、可选 `query_instruction` 和 `encoder_model`。Ark 的 `ep-...` 是请求路由，不是向量模型身份，必须声明实际 `encoder_model`；使用直接模型名时，另写的 `encoder_model` 必须与其一致。旧配置的 endpoint 环境覆盖会保留原模型作为 encoder 身份。查询与索引必须使用兼容向量空间；更换实际 encoder 模型需要重新生成索引。

### 本地文本向量与视觉向量开关

`input_mode: multimodal` 是默认值，生成 Chunk 视频向量与 Event 图片向量。
设置 `input_mode: text` 后，只生成文本向量并使用词法/文本召回，索引阶段不再抽帧或
调用图片/视频编码；ASR、OCR、VLM 理解由各自配置控制，不随此开关关闭。
模式和查询指令会冻结到任务，已有任务不会因修改 YAML 自动改变。

本地直接使用 llama.cpp 时，使用以下来源与绑定（合入同一份模型配置对应节点）：

```yaml
model_sources:
  llama_embedding_local:
    adapter: llama_cpp_embedding
    provider: llama_cpp
    base_url: http://127.0.0.1:18843
models:
  embedding:
    kind: embedding
    source: llama_embedding_local
    model: seekino-qwen3-embedding-0.6b
    dimensions: 1024
    input_mode: text
    query_instruction: Given a question about a machine learning course, retrieve relevant lecture passages that answer the question.
    video_fps: 1.0
    request_timeout_seconds: 120
```

在准备好本机原生程序和 GGUF 后，从仓库根目录执行
`uv run --no-sync python scripts/run_local_embedding.py`。默认读取
`outputs/tools/llama.cpp/llama-server`（Windows 为 `llama-server.exe`）和
`outputs/local-models/qwen3-embedding-0.6b/Qwen3-Embedding-0.6B-Q8_0.gguf`；
可通过 `--binary`、`--model` 指定路径。启动器不安装依赖、不下载模型、不启动 ASR。
程序在前台运行，Ctrl-C 停止；运行期间模型保持加载，没有实现自动空闲卸载。
本次只在 Mac ARM64 验证；其他系统须准备对应原生程序和所需库，不代表已完成跨平台验收。

适配器使用 `/v1/embeddings`，base_url 填服务根地址，不加 `/v1`；启动器固定
`--embedding --pooling last`、1 个槽位和 4096 token 上下文。超长输入报错，
需要更长输入时显式增大 `--context-size`，同时核对内存。查询指令、协议和归一化
进入独立 encoder revision，不能直接混用 Ollama/Ark 已有向量。
本次已在 Ollama 端口关闭时完成真实编码，不依赖 Ollama daemon。

本地 Qwen 示例（合入现有配置的对应节点；Ollama 需先运行并下载模型）：

```yaml
model_sources:
  ollama_local:
    adapter: ollama_embedding
    provider: ollama
    base_url: http://127.0.0.1:11434
models:
  embedding:
    kind: embedding
    source: ollama_local
    model: qwen3-embedding:0.6b
    dimensions: 1024
    input_mode: text
    query_instruction: Given a question about a machine learning course, retrieve relevant lecture passages that answer the question.
    video_fps: 1.0  # 保留兼容字段；text 模式不执行视频编码
    request_timeout_seconds: 120
```

Ollama 不需要 API Key，使用原生 `/api/embed`。文档直接编码，查询增加配置的
`Instruct: ...\nQuery: ...`，指令与归一化规则进入 encoder revision；响应模型、维数、
有限非零向量均需验证，超长输入明确拒绝截断。该适配器仅支持文本；开启视觉向量需
选择支持图片和视频的编码器，不能仅把 Qwen 文本绑定的模式改成 multimodal。

本地适配器不输出模型 sparse 向量，`SEEKINO_RETRIEVAL_SPARSE_WEIGHT` 必须为 `0`
（默认值）；这不影响 BM25 词法检索。不兼容设置会在启动或上传时明确拒绝。
`init-es-index --config <配置文件>` 自动根据生效 `input_mode` 初始化 mapping；
可选 `--text-only` 只用于断言配置一致，不会覆盖配置强行切换模式。

同一物理索引固定编码与模态合同。首次从 Ark 多模态切换本地文本模型，应使用新的
`SEEKINO_ELASTICSEARCH_INDEX` 与 `SEEKINO_ELASTICSEARCH_EVENT_INDEX`，再显式生成
对应向量；不能混用旧向量或只切查询模型。上传接口会拒绝与活动索引模式、模型或查询
指令不一致的任务配置，因此这是部署/素材库级设置，并非任意单次上传的 UI 开关。
方案与实验边界见 [本地文本向量 TRD](design/03-product-reassessment/local-text-embedding-trd.md)。

来源名（如 `asr_default`）只是用户定义的标识；`adapter` 决定协议，`provider` 标识供应商。云端连接 URL 沿用原来的 HTTPS 要求，本地 Ollama 另允许 loopback HTTP；不允许 URL 中包含用户名、密码、查询参数和片段。供应商专用 WebSocket 或任务轮询 ASR 不属于 `openai_audio`。

## 旧配置兼容规则

| 原配置 | 新配置 |
| --- | --- |
| `agent_model` / `agent_chat` | `models.agent` |
| `video_parser.transcript_model` | `models.transcription` |
| `video_parser.video_model` | `models.vision` |
| `video_parser.fallback.deepseek` | `models.vision_fallback` |
| `multimodal_embedding` | `models.embedding`（`fps` 改为 `video_fps`） |

使用 `models` 时必须写 `config_version: 2`。可以逐个环节迁移，但同一环节同时提供新旧模型字段会明确报错，不静默覆盖。旧解析和向量配置仍使用隐式 `ARK_API_KEY`，不会选择第一个 Ark 连接或误用 Agent 的自定义 Ark 来源。只有 `ark_default` 等于隐式连接时复用该名称，否则归一到固定 `legacy_parse_ark_source`。旧配置未定义独立重排模型时，Gateway 将其归一为 Agent 模型；新配置应显式填写 `models.rerank`。

`GatewayConfig.resolve_model_binding(ref)` 和 `resolve_embedding_binding(ref)` 返回完整绑定，保留所有显式超时、输出、推理、上下文和回退参数。传入已冻结绑定时不会重新应用环境覆盖。`model_dump()` 的 `normalized_models` 保存归一结果，可直接加载回原配置。

现有环境覆盖集中在 Gateway resolver：转写 `SEEKINO_TRANSCRIPT_MODEL`，视觉 `SEEKINO_VIDEO_MODEL`，Agent 优先 `SEEKINO_AGENT_CHAT_MODEL` 再 `SEEKINO_DEEPSEEK_CHAT_MODEL`，旧独立 Query/Evaluator 引用保留对应 `SEEKINO_AGENT_QUERY_MODEL` / `SEEKINO_AGENT_EVALUATOR_MODEL` 解析，Agent 回退使用 `SEEKINO_AGENT_FALLBACK_MODEL`，重排使用 `SEEKINO_RERANK_MODEL`。Chat 子任务跟随本轮 Supervisor，不读取单独的 Query 模型覆盖。向量默认引用使用 `SEEKINO_VIDEO_EMBEDDING_MODEL` / `SEEKINO_VIDEO_EMBEDDING_FPS`，视觉回退开关使用 `SEEKINO_FALLBACK_ENABLED`。空白模型覆盖忽略；覆盖模型名不会切换来源和协议，任意自定义引用不继承 Agent 默认模型覆盖。

预算归一遵循以下规则：显式绑定字段优先；缺省超时为旧 Parse 的 600 秒；支持输出预算的生成协议缺省取 `agent_runtime.max_output_tokens`，再取旧 Agent 的输出预算。文本上下文、余量、输入字符数和压缩阈值继承 `agent_runtime`；若旧配置没有对应字段，使用兼容值 128000 / 2048 / 400000。声明视觉输入的绑定缺省使用 128000 token、2048 余量和 400000 字符，避免旧视觉 65536 输出预算受到文本 64000 窗口限制。

可用输入预算为上下文减去主模型及各级回退中最大的输出预算，再减安全余量。视觉绑定或没有全局压缩参数的配置，压缩触发值和目标值分别按可用输入预算的 90% 与 75% 归一。resolver 要求 `0 < compact_target_tokens < auto_compact_tokens < 可用输入预算`，不合法时明确报错。转写和向量协议不额外添加不支持的输出限额。

启动脚本按默认模型来源、独立 Supervisor 的主模型及回退、已启用的解析降级收集密钥，不要求未选中的第三方来源密钥。本机 Codex 来源没有 API key 变量要求；Ark 和 DeepSeek 连接仍分别使用它们声明的变量。密钥摘要用于检测启动配置变化，不输出密钥内容。

兼容性基线保存在 `tests/gateway/fixtures/legacy-config.yaml`；配置测试保护默认迁移、任意引用、能力校验、独立重排/向量绑定、预算完整保留及旧任务冻结规则。

### 解析执行次数（2026-10-31）

视频解析不设置整视频累计模型调用上限。`SEEKINO_MAX_MODEL_CALLS` 已停止读取，新任务配置不再生成 `execution.max_model_calls`；历史冻结快照读取时忽略该字段，不改写其 ASR 模型或已有正文。调用登记继续保留计数、幂等、租约校验与取消；各节点的 `max_retry_count`、执行期限及并发策略照常生效。Chat 的每轮设置属于另一合同。

### 解析输出预算（2026-10-30）

仓库默认配置与本机 `config/local-dev-config.yaml` 的 `models.vision`、`models.vision_fallback` 均设 `max_output_tokens: 30000`。Understanding 使用直接 JSON；Refine 仍用工具，未指定独立模型时复用 Understanding 的冻结绑定。该值是生成上限，增加它不等于加速；Chat/OCR 等角色不随之改值。配置在服务启动时加载，已有解析任务保留创建时的快照；普通重试不会把旧 8,192 改成 30,000，采用新配置应使用既有新解析版本入口。
