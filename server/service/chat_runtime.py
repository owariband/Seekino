"""Assemble the shared Chat Agent from the application's existing video services."""
from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from agent.chat.common.state import ExecutionControl, RunInputs
from agent.chat.query_hook import QueryHook
from agent.chat.realtime_understanding import RealtimeUnderstandingRuntime
from agent.chat.supervisor import SupervisorRuntime
from agent.chat.video_search.runtime import AgentRuntime
from agent.utils.tool import AgentTool
from gateway.agent_model.contracts import StructuredToolAgentModel, SupervisorAgentModel
from gateway.config import GatewayConfig
from gateway.web_search import WebSearcher

from ..config.agent import AgentServiceConfig
from ..storage.artifact import ArtifactStore
from .video_frame_reader import VideoFrameReader

if TYPE_CHECKING:
    from ..video_services import VideoServices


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
