"""A persisted Chat card revalidates each source before opening its exact range."""
from types import SimpleNamespace

import pytest

from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID as TENANT
from server.desktop.runtime import open_library
from server.desktop.watch_history import LIBRARY_CHAT
from server.service.mcp_evidence import StaleEvidenceError
from tests.agent.chat.test_runtime import _hit


def test_chat_range_validates_adjacent_sources_scope_and_current_publication(tmp_path):
    with open_library(tmp_path / "library", start_consumer=False) as library:
        series = library.create_series("检索素材").series_id
        left, right = [_hit(identifier, workspace=TENANT, series=series) for identifier in ("left", "right")]
        right.evidence.video_id = left.evidence.video_id
        right.evidence.sequence_no = 1
        right.evidence.start_seconds, right.evidence.end_seconds = 20, 30
        for hit in (left, right):
            hit.evidence.parse_provenance = dict(parseTaskId="task", contentVersion=1, indexGeneration=1)
        store = library.watch_history
        thread, message, _ = store.start(LIBRARY_CHAT, [series], "", "跨段片段", 0, "", "", "test")
        result = {"hits": [hit.model_dump(mode="json", by_alias=True) for hit in (left, right)]}
        blocks = [{"type": "markdown", "markdown": "相邻片段"}, {"type": "video", "videoChunkId": "left",
            "sourceVideoChunkIds": ["left", "right"], "startSeconds": 15, "endSeconds": 25}]
        store.finish(message, "相邻片段", search_result=result, render_blocks=blocks)
        [source] = store.view(LIBRARY_CHAT, thread)["messages"][-1]["sources"]
        assert source["sourceRef"].endswith(".1") and (source["startMs"], source["endMs"]) == (15, 25)
        current, requests = {hit.evidence.video_chunk_id: hit for hit in (left, right)}, []

        def hydrate(items):
            requests.extend(items)
            return [current[identifier] for identifier, _identity in items]

        persistence = SimpleNamespace(hydrate_retrieval_candidates=hydrate)
        evidence, start, end = store.resolve_clip(source["sourceRef"], persistence)
        assert evidence.video_chunk_id == "left" and (start, end) == (15, 25)
        assert [identifier for identifier, _identity in requests] == ["left", "right"]
        # A valid cached anchor cannot conceal a changed adjacent source.
        current["right"] = right.model_copy(update={"evidence": right.evidence.model_copy(update={"content_hash": "changed"})})
        with pytest.raises(StaleEvidenceError, match="来源已变化"):
            store.resolve_clip(source["sourceRef"], persistence)
        current["right"] = right
        # Plain Markdown indices and invented block indices are never playable.
        for index in (0, 8):
            with pytest.raises(ValueError, match="无效"):
                store.resolve_clip(f"chat.{thread}.{message}.{index}", persistence)
        # A persisted card cannot expand a turn's selected library scope.
        second, answer, _ = store.start(LIBRARY_CHAT, [], "", "无范围", 0, "", "", "test")
        store.finish(answer, "无范围", search_result=result, render_blocks=blocks)
        with pytest.raises(ValueError, match="素材范围"):
            store.resolve_clip(f"chat.{second}.{answer}.1", persistence)
        store.delete(LIBRARY_CHAT, thread)
        with pytest.raises(LookupError):
            store.resolve_clip(source["sourceRef"], persistence)
