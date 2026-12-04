"""Adapt native model connections and presentation to the shared Chat runtime."""
from contextlib import ExitStack, contextmanager
from dataclasses import replace

from pydantic import SecretStr

from gateway.agent_model.context import ContextWindowPolicy
from gateway.config import ChatAPISourceConfig, OpenAIVisionSourceConfig, resolve_source_api_key
from gateway.model_factory import GatewayClient
from gateway.personal_endpoint import PersonalModelTarget
from gateway.web_search import WebSearcher
from server.config.agent import AgentServiceConfig


@contextmanager
def open_chat_runtime(library, connection, *, tool_provider=None):
    from gateway.personal_models import build_personal_structured, build_personal_supervisor
    from server.service.chat_runtime import build_chat_runtime

    config, environ = connection
    # Inherited vision settings may include a parse-only fallback without image
    # or Agent tool support. Native Chat uses the selected connection itself.
    binding = config.resolve_model_binding("vision", environ=environ).model_copy(
        update={"stream": True, "fallback": None},
    )
    limits = AgentServiceConfig(**config.agent_runtime)
    max_chars = min(limits.max_prompt_chars, binding.max_input_chars or limits.max_prompt_chars)
    limits = replace(limits, max_prompt_chars=max_chars)
    output_tokens = min(limits.max_output_tokens, binding.max_output_tokens)
    timeout = min(binding.request_timeout_seconds, limits.execution_timeout_seconds)
    policy = ContextWindowPolicy(
        context_window_tokens=limits.context_window_tokens, output_reserve_tokens=output_tokens,
        safety_margin_tokens=limits.context_safety_margin_tokens,
        auto_compact_tokens=limits.auto_compact_tokens, compact_target_tokens=limits.compact_target_tokens,
    )
    options = dict(request_timeout_seconds=timeout, max_output_tokens=output_tokens,
                   max_input_chars=max_chars, context_window_policy=policy)
    sessions = library.watch_history.supervisor_sessions
    source = config.source(binding.source)
    with ExitStack() as resources, ExitStack() as construction:
        if isinstance(source, (ChatAPISourceConfig, OpenAIVisionSourceConfig)):
            protocol = source.protocol if isinstance(source, ChatAPISourceConfig) else "openai_chat"
            target = PersonalModelTarget(protocol, source.base_url, binding.model,
                SecretStr(resolve_source_api_key(source, environ=environ) or ""), binding.supports_vision_input)
            query = build_personal_structured(target, allow_local=True, **options)
            construction.callback(query.close)
            model = build_personal_supervisor(target, session_store=sessions, allow_local=True, stream=True,
                                             total_timeout_enabled=limits.total_timeout_enabled, **options)
            construction.callback(model.close)
        else:
            gateway = GatewayClient(config, environ=environ, supervisor_sessions=sessions,
                                    allow_local_endpoints=True)
            resources.callback(gateway.close)
            factory = gateway.create_agent_factory(binding)
            reasoning = binding.reasoning_effort or limits.supervisor_reasoning_effort
            query = factory.build_structured(model=binding.model, reasoning_effort=reasoning, mcp=False, **options)
            construction.callback(query.close)
            model = factory.build_supervisor(model=binding.model, harness="deepagents", mcp=False,
                reasoning_effort=reasoning, total_timeout_enabled=limits.total_timeout_enabled, **options)
            construction.callback(model.close)
        runtime = build_chat_runtime(
            video=library._video, artifacts=library._artifacts, agent_config=limits,
            gateway_config=config, query_model=query, supervisor_model=model,
            web_searcher=WebSearcher(config.web_search, environ=environ),
            frame_extractor=_native_frames, tool_provider=tool_provider,
        )
        construction.pop_all()
        resources.callback(runtime.close)
        yield runtime, limits


def _native_frames(source, timestamps, *, output_dir, max_height, timeout_seconds):
    from .watch import _playback_frame
    frames = []
    for index, timestamp in enumerate(timestamps):
        directory = output_dir / str(index)
        directory.mkdir(parents=True, exist_ok=True)
        frames.extend(_playback_frame(source, [timestamp], output_dir=directory,
            max_height=max_height, timeout_seconds=timeout_seconds))
    return frames
