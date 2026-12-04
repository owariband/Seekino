"""Both native Kino protocols publish visible text before the HTTP turn finishes."""
from threading import Event
from time import monotonic, sleep
import json

import httpx
import pytest
from PySide6.QtCore import QCoreApplication

from desktop.qt_controller import Workspace
from gateway.constants import ARK_OPENAI_BASE_URL
from server.desktop.runtime import open_library
from server.desktop.watch_settings import save_watch, watch_credentials
from tests.desktop.test_workspace import MemoryCredentials
from tests.server.test_desktop_pipeline import _fixture_movie


@pytest.mark.parametrize("protocol", ["ark", "openai_chat"])
@pytest.mark.parametrize("stop", [False, True])
def test_live_answer_prefix_and_stopped_history(tmp_path, monkeypatch, protocol, stop):
    app = QCoreApplication.instance() or QCoreApplication([])
    release = Event()
    first, last = "第一段", "第二段"
    root = tmp_path / "library"
    source = tmp_path / "real.mp4"
    _fixture_movie(source)
    with open_library(root, start_consumer=False) as lib:
        series = lib.create_series("样片")
        original = lib.import_file(source, series_id=series.series_id, episode_order=1, idempotency_key="stream")
    selection = {"protocol": protocol, "baseUrl": ARK_OPENAI_BASE_URL if protocol == "ark" else "http://localhost:8999/v1",
                 "auth": "key" if protocol == "ark" else "none", "model": "test-stream"}
    keys = MemoryCredentials({slot: "test-token" for slot in watch_credentials(selection)["credentialNames"]})
    save_watch(root, selection, keys)
    monkeypatch.setattr("server.desktop.app.enforce_single_process", lambda: None)

    def event(value):
        return ("data: " + json.dumps(value, ensure_ascii=False) + "\n\n").encode()

    def packet(delta, finish=None):
        return event(dict(id="res", model="test-stream", object="chat.completion.chunk", created=0,
                          choices=[dict(index=0, delta=delta, finish_reason=finish)]))

    class Wire(httpx.SyncByteStream):
        def __iter__(self):
            yield packet({"role": "assistant", "content": first})
            assert release.wait(8)
            yield packet({"content": last})
            yield packet({}, "stop")
            yield b"data: [DONE]\n\n"

        def close(self):
            release.set()

    def send(transport, request):
        payload = json.loads(request.content)
        assert payload["stream"] is True and payload["model"] == selection["model"]
        assert request.url.path.endswith("/chat/completions")
        assert ("authorization" in request.headers) == (protocol == "ark")
        has_frame = any(part["type"] == "image_url" for message in payload["messages"]
                        if isinstance(message.get("content"), list) for part in message["content"])
        if not has_frame:
            # Shared Supervisor chooses the same point frame tool before seeing the image.
            assert '"timestamp_ms":200' in json.dumps(payload["messages"], ensure_ascii=False).replace("\\", "")
            tool = {"index": 0, "id": "frame-1", "type": "function", "function": {
                "name": "get_video_frame", "arguments": '{"timestamp_ms":200}'}}
            wire = packet({"role": "assistant", "tool_calls": [tool]}) + packet({}, "tool_calls") + b"data: [DONE]\n\n"
            return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=wire)
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, stream=Wire())

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", send)
    workspace = Workspace(root, credentials=keys)

    def wait(predicate):
        deadline = monotonic() + 7
        while not predicate():
            app.processEvents()
            assert not workspace.error, workspace.error
            assert monotonic() < deadline, (workspace.watchBusy, workspace.watchMessages, workspace.watchError)
            sleep(.004)

    phases, outcomes = [], []
    workspace.watchPhaseChanged.connect(lambda: phases.append(workspace.watchPhase))
    workspace.watchTurnFinished.connect(outcomes.append)
    try:
        workspace.start()
        wait(lambda: workspace.ready)
        workspace.openVideo(original.video_id, "真实原片")
        wait(lambda: workspace.playbackContext.get("videoID") == original.video_id)
        assert workspace.askWatch("描述画面", 200)
        wait(lambda: len(workspace.watchMessages) == 2 and workspace.watchMessages[-1]["text"] == first)
        assert workspace.watchBusy and not release.is_set()
        assert phases == ["QUEUED", "RETRIEVING", "RESPONDING"]
        if stop:
            workspace.stopWatch()
        else:
            release.set()
        wait(lambda: not workspace.watchBusy)
        last_message = workspace.watchMessages[-1]
        assert last_message["text"] == (first if stop else first + last)
        assert last_message["failed"] is stop
        assert bool(workspace.watchError) is stop
        assert phases[-1] == "" and outcomes == [stop]
    finally:
        release.set()
        workspace.shutdown()
    with open_library(root, start_consumer=False) as lib:
        assert lib.watch_history.view(original.video_id)["messages"][-1] == last_message
