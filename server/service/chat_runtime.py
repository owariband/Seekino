"""Assemble the shared Chat Agent from the application's existing video services."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from contextlib import ExitStack
from dataclasses import replace
from typing import TYPE_CHECKING

from agent.chat.common.state import ExecutionControl, RunInputs
from agent.chat.query_hook import QueryHook
from agent.chat.realtime_understanding import RealtimeUnderstandingRuntime
from agent.chat.supervisor import SupervisorRuntime
from agent.chat.video_search.runtime import AgentRuntime
from agent.utils.tool import AgentTool
from gateway.agent_model.contracts import StructuredToolAgentModel, SupervisorAgentModel
from gateway.agent_model.context import ContextWindowPolicy
from gateway.config import GatewayConfig, ModelBinding
from gateway.web_search import WebSearcher

from ..config.agent import AgentServiceConfig
from ..storage.artifact import ArtifactStore
from .video_frame_reader import VideoFrameReader

if TYPE_CHECKING:
    from agent.chat.realtime_understanding.state import RealtimeHost
    from gateway.agent_model.deepagents import DeepAgentSessionStore
    from gateway.agent_model.factory import AgentModelFactory
    from gateway.personal_endpoint import PersonalModelTarget
    from ..video_services import VideoServices


def build_configured_chat_runtime(
    *, video: VideoServices, artifacts: ArtifactStore, gateway_config: GatewayConfig,
    binding: ModelBinding, model_factory: AgentModelFactory, agent_config: AgentServiceConfig | None = None,
    harness: str = "deepagents", request_timeout_seconds: float | None = None,
    personal_target: PersonalModelTarget | None = None, session_store: DeepAgentSessionStore | None = None,
    allow_local: bool = False, web_searcher: WebSearcher | None = None, realtime_host: RealtimeHost | None = None,
    query_hook: QueryHook | None = None, frame_extractor: Callable | None = None,
    tool_provider: Callable[[RunInputs, ExecutionControl], list[AgentTool]] | None = None,
) -> tuple[SupervisorRuntime, AgentServiceConfig]:
    """Both hosts supply services and policy; this entrypoint owns model assembly."""
    if agent_config is None:
        agent_config = AgentServiceConfig(**{
            **{name: getattr(binding, name) for name in (
                "context_window_tokens", "context_safety_margin_tokens", "auto_compact_tokens", "compact_target_tokens",
            )},
            **gateway_config.agent_runtime,
            "max_output_tokens": min(binding.max_output_tokens,
                gateway_config.agent_runtime.get("max_output_tokens", binding.max_output_tokens)),
        })
    max_chars = min(agent_config.max_prompt_chars, binding.max_input_chars or agent_config.max_prompt_chars)
    agent_config = replace(agent_config, max_prompt_chars=max_chars)
    output_tokens = min(agent_config.max_output_tokens, binding.max_output_tokens)
    timeout = min(value for value in (
        request_timeout_seconds, binding.request_timeout_seconds,
        agent_config.execution_timeout_seconds if agent_config.total_timeout_enabled else None,
    ) if value is not None)
    policy = ContextWindowPolicy(
        context_window_tokens=agent_config.context_window_tokens, output_reserve_tokens=output_tokens,
        safety_margin_tokens=agent_config.context_safety_margin_tokens,
        auto_compact_tokens=agent_config.auto_compact_tokens, compact_target_tokens=agent_config.compact_target_tokens,
    )
    with ExitStack() as resources, ExitStack() as construction:
        if personal_target is not None:
            from gateway.personal_models import build_personal_factory
            if session_store is None:
                raise ValueError("Personal Chat requires the host session store")
            binding = binding.model_copy(update={
                "model": personal_target.model_id, "reasoning_effort": "none",
                "context_window_tokens": policy.context_window_tokens,
                "max_input_chars": max_chars, "max_output_tokens": output_tokens,
                "context_safety_margin_tokens": policy.safety_margin_tokens,
                "auto_compact_tokens": policy.auto_compact_tokens, "compact_target_tokens": policy.compact_target_tokens,
            })
            model_factory = build_personal_factory(personal_target, binding=binding,
                session_store=session_store, allow_local=allow_local)
            resources.callback(model_factory.close)
            harness = "deepagents"
        options = dict(model=binding.model, reasoning_effort=binding.reasoning_effort or agent_config.supervisor_reasoning_effort,
            request_timeout_seconds=timeout, max_output_tokens=output_tokens, max_input_chars=max_chars,
            context_window_policy=policy, mcp=False)
        query_model = model_factory.build_structured(**options)
        construction.callback(getattr(query_model, "close", lambda: None))
        supervisor_model = model_factory.build_supervisor(**{**options, "mcp": harness == "codex"},
            harness=harness, total_timeout_enabled=agent_config.total_timeout_enabled)
        construction.callback(getattr(supervisor_model, "close", lambda: None))
        runtime = build_chat_runtime(
            video=video, artifacts=artifacts, gateway_config=gateway_config, agent_config=agent_config,
            query_model=query_model, supervisor_model=supervisor_model, web_searcher=web_searcher,
            realtime_runtime=RealtimeUnderstandingRuntime(host=realtime_host,
                execution_timeout_seconds=agent_config.execution_timeout_seconds, max_prompt_chars=max_chars)
                if realtime_host is not None else None,
            query_hook=query_hook, frame_extractor=frame_extractor, tool_provider=tool_provider,
        )
        construction.pop_all()
        return runtime, agent_config


def build_chat_runtime(
    *, video: VideoServices, artifacts: ArtifactStore,
    agent_config: AgentServiceConfig, gateway_config: GatewayConfig,
    query_model: StructuredToolAgentModel, supervisor_model: SupervisorAgentModel,
    web_searcher: WebSearcher | None = None,
    realtime_runtime: RealtimeUnderstandingRuntime | None = None,
    query_hook: QueryHook | None = None,
    frame_extractor: Callable | None = None,
    tool_provider: Callable[[RunInputs, ExecutionControl], list[AgentTool]] | None = None,
) -> SupervisorRuntime:
    """The returned runtime owns the models; callers clean up if construction fails."""
    event_search = video.event_retrieval.search if video.event_retrieval is not None else None
    if video.retrieval is not None:
        retrieve = video.retrieval.search
    elif event_search is not None:
        # The native index publishes Events. Its verified parent Chunks already
        # satisfy Query's retrieval contract; no second index is necessary.
        def retrieve(
            query: str, *, tenant_id: str, series_ids: Sequence[str], top_k: int = 10,
            lexical_weight: float | None = None, text_weight: float | None = None,
            vision_weight: float | None = None, episode_order: int | None = None,
        ):
            return event_search(
                query, tenant_id=tenant_id, series_ids=series_ids, top_k=top_k,
                lexical_weight=lexical_weight, text_weight=text_weight,
                vision_weight=vision_weight, episode_order=episode_order,
            ).chunk_result
    else:
        raise ValueError("Chat requires a Chunk or Event retrieval service")

    frame_reader = VideoFrameReader(
        video.persistence, artifacts, get_video=video.library.get_video,
        point_extractor=frame_extractor, range_extractor=frame_extractor,
    )
    query_runtime = AgentRuntime(
        query_model, retrieve, event_retrieve=event_search,
        video_outline=video.library.get_video_outline,
        series_overview=video.library.get_series_overview,
        outline_evidence=video.persistence.get_chunk_evidence,
        frame_reader=frame_reader, point_frame_reader=frame_reader,
        frame_max_height=agent_config.frame_max_height,
        maximum_frame_inspections=agent_config.maximum_frame_inspections,
        max_model_calls_per_turn=agent_config.max_model_calls_per_turn,
        max_tool_calls_per_turn=agent_config.max_tool_calls_per_turn,
        limits_enabled=agent_config.limits_enabled,
        max_prompt_chars=agent_config.max_prompt_chars,
        max_tool_result_bytes=agent_config.max_tool_result_bytes,
        max_read_chars_per_call=agent_config.max_read_chars_per_call,
        max_catalog_items_per_page=agent_config.max_catalog_items_per_page,
        stage_timeout_seconds=agent_config.stage_timeout_seconds,
        execution_timeout_seconds=agent_config.execution_timeout_seconds,
        total_timeout_enabled=agent_config.total_timeout_enabled,
        retrieval_channel="lexical",
    )
    return SupervisorRuntime(
        query_runtime, supervisor_model,
        web_searcher if web_searcher is not None else WebSearcher(gateway_config.web_search),
        realtime_runtime=realtime_runtime,
        max_web_results=agent_config.web_search_max_results,
        web_timeout_seconds=agent_config.web_search_timeout_seconds,
        execution_timeout_seconds=agent_config.execution_timeout_seconds,
        supervisor_timeout_seconds=agent_config.supervisor_timeout_seconds,
        total_timeout_enabled=agent_config.total_timeout_enabled,
        limits_enabled=agent_config.limits_enabled,
        max_tool_result_bytes=agent_config.max_tool_result_bytes,
        max_prompt_chars=agent_config.max_prompt_chars,
        maximum_parallel_queries=agent_config.maximum_parallel_queries,
        query_hook=query_hook,
        **({"tool_provider": tool_provider} if tool_provider is not None else {}),
    )
