"""Replay external responses while running the native Chat/import/parse/index path."""
import json
from pathlib import Path
from threading import Event
from time import monotonic, sleep

import pytest

from tests.server.test_desktop_pipeline import _fixture_movie, _fixed_model_responses, _wait_for_completion


def _application(tmp_path):
    from server.desktop.app import Application
    root = tmp_path / "library"
    root.mkdir()
    example = Path(__file__).resolve().parents[2] / "deploy/cloud/models.example.yaml"
    (root / "models.yaml").write_bytes(example.read_bytes())
    return Application(root, {"ARK_API_KEY": "fixture", "DEEPSEEK_API_KEY": "fixture"})


def test_chat_download_parse_controls_search_and_reopen_source(tmp_path, monkeypatch):
    pytest.importorskip("sqlite_vec")
    from gateway.agent_model.deepagents import DeepAgentsSupervisorModel
    from gateway.web_search import WebSearcher, WebSearchHit
    from server.desktop import watch_conversation
    from server.service import video_download

    def reveal_failure(error):
        raise error

    monkeypatch.setattr(watch_conversation, "_provider_message", reveal_failure)

    entered, release = Event(), Event()

    def block_parse():
        entered.set()
        assert release.wait(20)

    calls = _fixed_model_responses(monkeypatch, on_chunk=block_parse)
    url = "https://www.bilibili.com/video/BV1nx411u79K"

    def download(_url, directory, check, progress, maximum_bytes):
        assert _url == url
        check()
        path = directory / "video.mp4"
        _fixture_movie(path)
        progress(1.0)
        return video_download.DownloadedVideo(path, "测试素材", 2000)

    monkeypatch.setattr(video_download, "download_bilibili", download)
    monkeypatch.setattr(WebSearcher, "search", lambda self, *args, **kwargs:
                        [WebSearchHit("公开测试视频", url, "Bilibili 单视频")])
    receipts = {}
    used = []

    def model(_self, prompt, *, tools, handle_text, user_message, **kwargs):
        available = {tool.name: tool for tool in tools}

        def invoke(tool_name, **arguments):
            used.append(tool_name)
            result = json.loads(available[tool_name].invoke(arguments))
            assert not result.get("error"), result
            return result

        if "下载" in user_message:
            assert invoke("list_series")["series"] == []
            invoke("search_web", query="site:bilibili.com/video 测试")
            series = invoke("create_series", name="Chat 自动导入")
            task = invoke("download_video", url=url, series_id=series["series_id"])
            deadline = monotonic() + 20
            while task["state"] not in {"IMPORTED", "FAILED"} and monotonic() < deadline:
                task = invoke("get_download_status", task_id=task["task_id"], wait_seconds=2)
            assert task["state"] == "IMPORTED", task
            receipts.update(task)
            assert entered.wait(10)
            status = invoke("get_parse_status", task_id=task["parse_task_id"])
            paused = invoke("control_parse", task_id=status["id"], action="pause",
                            version=status["version"], lease_version=status["leaseVersion"])
            assert paused["paused"]
            resumed = invoke("control_parse", task_id=paused["id"], action="resume",
                             version=paused["version"], lease_version=paused["leaseVersion"])
            assert not resumed["paused"]
            release.set()
            handle_text("已下载并导入，解析已恢复运行。")
        else:
            page = invoke("search_video_events", query="红旗", top_k=3,
                          channel_weights={"lexical": 1, "semantic": 0, "visual": 0})
            assert page["result_count"] == 1, page
            chunk = page["items"][0]["video_chunk_id"]
            invoke("read_retrieval_evidence", video_chunk_id=chunk)
            selected = invoke("submit_video_item", video_chunk_id=chunk, start_seconds=.3,
                              end_seconds=1.2, claim="一只手举起红旗。")
            assert selected["accepted"]
            handle_text("原视频 0.3–1.2 秒出现举起红旗的动作。")

    monkeypatch.setattr(DeepAgentsSupervisorModel, "run_agent", model)
    app = _application(tmp_path)
    try:
        first = app.call("askLibrary", {"question": "查找并下载到新系列", "seriesIDs": [], "threadID": ""})
        assert "watchFailure" not in first, first
        _wait_for_completion(app.library, receipts["parse_task_id"], calls)
        thread = first["watch"]["threadID"]
        second = app.call("askLibrary", {"question": "找到举红旗的片段", "seriesIDs": [], "threadID": thread})
        assert "watchFailure" not in second, second
        source = second["watch"]["messages"][-1]["sources"][0]
        assert (source["startMs"], source["endMs"]) == (300, 1200)
        clip = app.library.open_result(source["sourceRef"])
        assert clip.path.is_file() and clip.video_id == receipts["video_id"]
        assert len(app.library.series(receipts["series_id"]).videos) == 1
    finally:
        release.set()
        app.call("close", {})
    reopened = _application_existing(tmp_path / "library")
    try:
        assert reopened.library.open_result(source["sourceRef"]) == clip
        history = reopened.call("watchHistory", {"videoID": "@library", "threadID": thread})
        assert history["messages"][-1]["sources"] == [source]
    finally:
        reopened.call("close", {})
    assert {"search_web", "download_video", "get_download_status", "control_parse", "search_video_events",
            "read_retrieval_evidence", "submit_video_item"} <= set(used)


def _application_existing(root):
    from server.desktop.app import Application
    return Application(root, {"ARK_API_KEY": "fixture", "DEEPSEEK_API_KEY": "fixture"})


def test_download_retry_after_import_commit_keeps_one_video_and_task(tmp_path, monkeypatch):
    pytest.importorskip("sqlite_vec")
    from server.desktop.chat_tools import DesktopChatTools
    from server.service import video_download
    _fixed_model_responses(monkeypatch)
    app = _application(tmp_path)
    execution = DesktopChatTools(app)
    app._chat_execution = execution
    original = app.import_local
    attempts = []

    def committed_then_lost(*args, **kwargs):
        result = original(*args, **kwargs)
        attempts.append(result)
        if len(attempts) == 1:
            raise RuntimeError("receipt lost after commit")
        return result

    def download(url, directory, check, progress, maximum_bytes):
        path = directory / "video.mp4"
        _fixture_movie(path)
        return video_download.DownloadedVideo(path, "fixture", 2000)

    monkeypatch.setattr(app, "import_local", committed_then_lost)
    execution.downloads._download = download
    try:
        series = app.library.create_series("幂等测试")
        task = execution.downloads.start("https://www.bilibili.com/video/BV1nx411u79K", series.series_id)

        def wait():
            deadline = monotonic() + 20
            while monotonic() < deadline:
                result = execution.downloads.get(task["task_id"])
                if result["state"] in {"FAILED", "IMPORTED"}:
                    return result
                sleep(.05)
            pytest.fail("download task did not settle")

        assert wait()["state"] == "FAILED"
        execution.downloads.retry(task["task_id"])
        assert wait()["state"] == "IMPORTED"
        assert len(attempts) == 2 and attempts[0] == attempts[1]
        assert len(app.library.series(series.series_id).videos) == 1
        assert len(app.library.list_tasks()) == 1
    finally:
        app.call("close", {})
