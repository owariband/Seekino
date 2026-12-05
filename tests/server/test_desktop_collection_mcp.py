"""Actual SQLite collection and the shared tool registry over MCP."""
import json
from pathlib import Path
from time import monotonic

import pytest
from starlette.testclient import TestClient

from server.api.chat_mcp import create_chat_mcp_app
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID
from tests.server.test_desktop_chat_ingestion import _application
from tests.server.test_desktop_pipeline import _fixture_movie, _fixed_model_responses


TOKEN = "desktop-test-credential-0123456789abcdef"


def _rpc(client, method, params=None, **kwargs):
    return client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}, **kwargs)


def _call(client, tool_name, **arguments):
    response = _rpc(client, "tools/call", {"name": tool_name, "arguments": arguments})
    assert response.status_code == 200, response.text
    result = response.json()["result"]
    assert not result.get("isError"), result
    return json.loads(result["content"][0]["text"])


@pytest.fixture
def collection(tmp_path, monkeypatch):
    pytest.importorskip("sqlite_vec")
    from server.service import video_download
    from server.desktop import watch_conversation
    def reveal(error):
        raise error
    monkeypatch.setattr(watch_conversation, "_provider_message", reveal)
    _fixed_model_responses(monkeypatch)

    def download(url, directory, check, progress, maximum_bytes):
        check()
        path = directory / "video.mp4"
        _fixture_movie(path)
        return video_download.DownloadedVideo(path, "红旗示例", 2000)

    monkeypatch.setattr(video_download, "download_bilibili", download)
    app = _application(tmp_path)
    inputs = {"tenant_id": DEFAULT_LOCAL_TENANT_ID, "series_ids": [], "extra_context": {"library_scope": "all"}}
    mcp = create_chat_mcp_app(lambda control: app.chat_tools(inputs, control, include_library_sources=True), token=TOKEN, maximum_result_bytes=16384)
    with TestClient(mcp, base_url="http://127.0.0.1:9621", client=("127.0.0.1", 9999), headers={
        "Authorization": "Bearer " + TOKEN, "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2025-06-18",
    }) as client:
        try:
            yield app, client
        finally:
            app.call("close", {})


def test_mcp_collection_import_parse_search_source(collection):
    app, client = collection
    initialized = _rpc(client, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
        "clientInfo": {"name": "codex-contract", "version": "1"}})
    assert initialized.status_code == 200
    tools = {t["name"]: t for t in _rpc(client, "tools/list").json()["result"]["tools"]}
    assert {"opencli_run", "download_video", "create_series", "get_parse_status", "read_library_source"} <= tools.keys()
    assert "tenant_id" not in tools["download_video"]["inputSchema"]["properties"]
    assert tools["download_video"]["inputSchema"] == app._chat_execution.registry._tools["download_video"].args_schema.model_json_schema()
    series = _call(client, "create_series", name="MCP 系列")
    download = _call(client, "download_video", url="https://www.bilibili.com/video/BV1nx411u79K", series_id=series["series_id"])
    deadline = monotonic() + 30
    while download["state"] not in {"IMPORTED", "FAILED"} and monotonic() < deadline:
        download = _call(client, "get_download_status", task_id=download["task_id"], wait_seconds=2)
    assert download["state"] == "IMPORTED", download
    status = _call(client, "get_parse_status", task_id=download["parse_task_id"])
    while status["status"] not in {"COMPLETE", "PARSING_FAILED", "INDEXING_FAILED"} and monotonic() < deadline:
        status = _call(client, "get_parse_status", task_id=download["parse_task_id"], wait_seconds=2)
    assert status["status"] == "COMPLETE", status
    results = _call(client, "search_library", query="红旗", keywords_only=True)
    assert len(results["hits"]) == 1, results
    source = _call(client, "read_library_source", source_ref=results["hits"][0]["source_ref"])
    assert source["series_id"] == series["series_id"] and Path(source["path"]).is_file()
    assert (source["start_ms"], source["end_ms"]) == (300, 1200)


@pytest.mark.parametrize("headers,status", [
    ({"Authorization": "Bearer wrong"}, 401),
    ({"Origin": "http://127.0.0.1:9621"}, 403),
    ({"Origin": "https://example.com"}, 403),
    ({"X-Forwarded-For": "127.0.0.1"}, 403),
    ({"Host": "evil.example:9621"}, 421),
])
def test_mcp_rejects_untrusted_connections(collection, headers, status):
    _, client = collection
    assert _rpc(client, "tools/list", headers=headers).status_code == status


def test_mcp_revalidates_arguments_and_does_not_expose_arbitrary_operations(collection):
    app, client = collection
    for name, arguments in (("download_video", {"url": "file:///etc/passwd", "series_id": "unknown"}),
                            ("create_series", {"name": "hidden", "tenant_id": "other"}),
                            ("run_shell", {"command": "pwd"})):
        result = _rpc(client, "tools/call", {"name": name, "arguments": arguments}).json()
        assert result.get("error") or result["result"].get("isError"), result
    assert app.library.list_series() == []
    response = client.post("/mcp", content="x" * 65537, headers={"Content-Type": "application/json"})
    assert response.status_code == 413


def test_chat_empty_library_collects_and_cites_in_one_turn(collection, monkeypatch):
    app, _ = collection
    from gateway.agent_model.deepagents import DeepAgentsSupervisorModel

    def model(_self, prompt, *, tools, handle_text, **kwargs):
        available = {tool.name: tool for tool in tools}
        assert {"search_library", "read_library_source"}.isdisjoint(available)
        assert {"retrieve", "submit_video_item", "download_video"} <= available.keys()

        def invoke(tool_name, **arguments):
            result = json.loads(available[tool_name].invoke(arguments))
            assert not result.get("error"), result
            return result

        series = invoke("create_series", name="同轮新增")
        download = invoke("download_video", url="https://www.bilibili.com/video/BV1nx411u79K", series_id=series["series_id"])
        deadline = monotonic() + 30
        while download["state"] not in {"IMPORTED", "FAILED"} and monotonic() < deadline:
            download = invoke("get_download_status", task_id=download["task_id"], wait_seconds=2)
        assert download["state"] == "IMPORTED", download
        status = invoke("get_parse_status", task_id=download["parse_task_id"])
        while status["status"] not in {"COMPLETE", "PARSING_FAILED", "INDEXING_FAILED"} and monotonic() < deadline:
            status = invoke("get_parse_status", task_id=download["parse_task_id"], wait_seconds=2)
        assert status["status"] == "COMPLETE", status
        found = invoke("search_video_events", query="红旗", top_k=3,
                       channel_weights={"lexical": 1, "semantic": 0, "visual": 0})
        chunk = found["items"][0]["video_chunk_id"]
        invoke("read_retrieval_evidence", video_chunk_id=chunk)
        invoke("submit_video_item", video_chunk_id=chunk, start_seconds=.3, end_seconds=1.2, claim="举起红旗")
        handle_text("已完成采集和解析，原片中的举旗片段已核验。")

    monkeypatch.setattr(DeepAgentsSupervisorModel, "run_agent", model)
    result = app.call("askLibrary", {"question": "采集一组素材并完成解析", "seriesIDs": [], "threadID": ""})
    assert "watchFailure" not in result, result
    sources = result["watch"]["messages"][-1]["sources"]
    assert sources, result
    assert app.library.open_result(sources[0]["sourceRef"]).start_ms == 300


def test_mcp_listener_lifetime_and_private_connection_file(collection):
    import httpx
    import stat
    app, _ = collection
    app._mcp_port = 0
    app._start_mcp()
    listener = app._mcp
    credentials = json.loads(listener.path.read_text())
    assert credentials["url"] == listener.url
    assert stat.S_IMODE(listener.path.stat().st_mode) == 0o600
    with httpx.Client(trust_env=False) as client:
        assert client.post(listener.url, json={}).status_code == 401
        listed = client.post(listener.url, headers={"Authorization": "Bearer " + credentials["bearer_token"],
            "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-06-18"},
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        assert listed.status_code == 200, listed.text
        assert any(tool["name"] == "download_video" for tool in listed.json()["result"]["tools"])
        app._stop_mcp()
        assert not listener.path.exists() and not listener.thread.is_alive()
        with pytest.raises(httpx.ConnectError):
            client.post(listener.url, json={})
    app._start_mcp()
    assert app._mcp.token != credentials["bearer_token"]


def test_external_source_tools_keep_selected_series_scope(collection):
    from server.service.chat_tools import ToolContext
    from agent.chat.common.state import ExecutionControl
    app, _ = collection
    selected, other = [app.library.create_series(name) for name in ("选定", "其他")]
    app.chat_tools({"tenant_id": DEFAULT_LOCAL_TENANT_ID, "series_ids": [selected.series_id]}, ExecutionControl(None))
    context = ToolContext(DEFAULT_LOCAL_TENANT_ID, frozenset({"library.read"}), ExecutionControl(None),
                          series_ids=frozenset({selected.series_id}))
    denied = app._chat_execution.registry.invoke("search_library", {"query": "test", "series_ids": [other.series_id]}, context)
    assert not denied.success and "素材范围" in denied.payload["error"]["message"]
    disabled = app._chat_execution.registry.invoke("create_series", {"name": "blocked"}, context)
    assert not disabled.success and disabled.payload["error"]["code"] == "PERMISSION_DENIED"


def test_library_search_pages_long_event_results_and_source_description(collection, monkeypatch):
    from server.desktop.runtime import SearchResults, SearchHit, PlaybackRange
    app, client = collection
    series = app.library.create_series("长结果")
    rows = tuple(SearchHit(str(i), "video", 0, 1000, "说明文" * 1400) for i in range(5))
    monkeypatch.setattr(app.library, "search", lambda *a, **k: SearchResults(rows, False))
    offset, seen = 0, []
    while offset is not None:
        page = _call(client, "search_library", query="说明", top_k=1, offset=offset)
        assert page["total_hits"] == 5
        assert len(json.dumps(page, ensure_ascii=False).encode()) < 16384
        seen.extend(row["source_ref"] for row in page["hits"])
        offset = page["next_offset"]
    assert seen == [str(i) for i in range(5)]
    monkeypatch.setattr(app.library, "open_result", lambda ref: PlaybackRange(
        app._root / "source.mp4", 0, 1000, 1000, "video", series.series_id, "原片说明" * 10000))
    source = _call(client, "read_library_source", source_ref="fixture")
    assert source["description_omitted"] and source["path"]
    assert (source["start_ms"], source["end_ms"]) == (0, 1000)
