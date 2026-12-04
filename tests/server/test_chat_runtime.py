from __future__ import annotations

import subprocess
import sys
from types import SimpleNamespace

import pytest

from agent.chat.supervisor import SupervisorRuntime
from gateway.config import ModelBinding, WebSearchConfig
from server.config.agent import AgentServiceConfig
from server.service.chat_runtime import build_chat_runtime, build_configured_chat_runtime


def _video(*, retrieval=None, event_retrieval=None):
    return SimpleNamespace(
        retrieval=retrieval, event_retrieval=event_retrieval,
        persistence=SimpleNamespace(get_chunk_evidence=lambda *a, **kw: None),
        library=SimpleNamespace(
            get_video=lambda *a, **kw: None,
            get_video_outline=lambda *a, **kw: None,
            get_series_overview=lambda *a, **kw: None,
        ),
    )


def _build(video, **options):
    return build_chat_runtime(
        video=video, artifacts=object(), agent_config=AgentServiceConfig(),
        gateway_config=SimpleNamespace(web_search=WebSearchConfig()),
        query_model=SimpleNamespace(model_name="query"),
        supervisor_model=SimpleNamespace(model_name="supervisor"),
        **options,
    )


def test_event_only_library_supplies_verified_chunks_with_exact_query_scope():
    calls = []
    chunks = object()

    def search(query, **options):
        calls.append((query, options))
        return SimpleNamespace(chunk_result=chunks)

    runtime = _build(_video(event_retrieval=SimpleNamespace(search=search)))
    assert isinstance(runtime, SupervisorRuntime)
    try:
        result = runtime._video_runtime._retrieve(
            "dialogue", tenant_id="local", series_ids=["series"], top_k=4,
            lexical_weight=0.5, text_weight=0.3, vision_weight=0.2, episode_order=2,
        )
        assert result is chunks
        assert calls == [("dialogue", {
            "tenant_id": "local", "series_ids": ["series"], "top_k": 4,
            "lexical_weight": 0.5, "text_weight": 0.3, "vision_weight": 0.2,
            "episode_order": 2,
        })]
        assert runtime._video_runtime._event_retrieve is search
        assert runtime._video_runtime._retrieval_channel == "lexical"
    finally:
        runtime.close()


def test_cloud_retains_chunk_retrieval_and_both_frame_paths_use_injected_extractor():
    search = lambda *a, **kw: None
    extractor = lambda *a, **kw: None
    runtime = _build(_video(retrieval=SimpleNamespace(search=search)), frame_extractor=extractor)
    try:
        query = runtime._video_runtime
        assert query._retrieve is search
        assert query._frame_reader is query._point_frame_reader
        assert query._frame_reader._range_extractor is extractor
        assert query._frame_reader._point_extractor is extractor
    finally:
        runtime.close()


def test_missing_retrieval_is_an_explicit_assembly_error():
    with pytest.raises(ValueError, match="Chunk or Event retrieval"):
        _build(_video())


@pytest.mark.parametrize("fail_supervisor", [True, False])
def test_configured_assembly_closes_created_models_on_failure(fail_supervisor):
    closed = []
    def supervisor(**options):
        if fail_supervisor:
            raise ValueError("supervisor construction failed")
        return SimpleNamespace(model_name="supervisor", close=lambda: closed.append("supervisor"))
    factory = SimpleNamespace(
        build_structured=lambda **options: SimpleNamespace(model_name="query", close=lambda: closed.append("query")),
        build_supervisor=supervisor,
    )
    with pytest.raises(ValueError, match="supervisor construction|Chunk or Event retrieval"):
        build_configured_chat_runtime(
            video=_video(), artifacts=object(), agent_config=AgentServiceConfig(),
            gateway_config=SimpleNamespace(web_search=WebSearchConfig()), model_factory=factory,
            binding=ModelBinding(source="source", model="model", request_timeout_seconds=60,
                                 max_output_tokens=2048, max_input_chars=100000),
        )
    assert closed == (["query"] if fail_supervisor else ["supervisor", "query"])


def test_shared_assembly_imports_without_cloud_drivers_or_native_model_sdks():
    script = """
import importlib.abc
import sys

blocked = ('pymysql', 'elasticsearch', 'redis', 'gateway.codex',
           'gateway.claude_code', 'claude_agent_sdk', 'codex_sdk')

class RejectOptionalImports(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if any(fullname == name or fullname.startswith(name + '.') for name in blocked):
            raise AssertionError('shared Chat imported ' + fullname)

sys.meta_path.insert(0, RejectOptionalImports())
from server.service.chat_runtime import build_chat_runtime
from gateway.agent_model.factory import AgentModelFactory
"""
    result = subprocess.run([sys.executable, "-B", "-c", script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
