"""Native entrypoints keep shared Supervisor tools, committed sessions and cancellation."""
from copy import deepcopy
from threading import Event
import json

import pytest

from agent.chat.supervisor import SupervisorRuntime
from server.desktop.app import Application
from server.desktop.watch_history import LIBRARY_CHAT, watch_cancellation
from server.desktop.watch_settings import save_watch
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID as TENANT
from tests.server.test_desktop_pipeline import _fixture_movie


class Model:
    model_name = "fixture-supervisor"
    provider_name = "fixture"
    supports_vision_input = True

    def __init__(self, callback):
        self.callback = callback
        self.confirmed, self.discarded, self.deleted = [], [], []
        self.closed = 0

    def run_agent(self, prompt, **kwargs):
        self.callback(self, prompt, kwargs)

    def confirm_turn(self, *args):
        self.confirmed.append(args)

    def discard_turn(self, *args):
        self.discarded.append(args)

    def delete_thread(self, thread):
        self.deleted.append(thread)

    def close(self):
        self.closed += 1


@pytest.fixture
def native_chat(tmp_path, monkeypatch):
    from gateway import personal_models
    root = tmp_path / "library"
    root.mkdir()
    save_watch(root, {"protocol": "openai_chat", "auth": "none", "model": "vision",
                      "baseUrl": "http://localhost:7878/v1"}, {})
    models, stores, kicks = [], [], []
    callback = []

    def build_supervisor(_target, **kwargs):
        model = Model(callback[-1])
        models.append(model)
        stores.append(kwargs["session_store"])
        return model

    query = Model(lambda *_: pytest.fail("unexpected Query delegation"))
    monkeypatch.setattr(personal_models, "build_personal_supervisor", build_supervisor)
    monkeypatch.setattr(personal_models, "build_personal_structured", lambda *_args, **_kwargs: query)
    monkeypatch.setattr("gateway.agent_model.factory.discover_model_context_windows", lambda *a, **k: None)
    original_kick = SupervisorRuntime.kick

    def kick(runtime, inputs, **kwargs):
        kicks.append(deepcopy(inputs))
        return original_kick(runtime, inputs, **kwargs)

    monkeypatch.setattr(SupervisorRuntime, "kick", kick)
    application = Application(root, {})
    try:
        yield application, callback, models, stores, kicks, query
    finally:
        application.call("close", {})


@pytest.mark.parametrize("explicit_cap,expected_output", [(None, 16384), (4096, 4096)])
def test_desktop_inherits_model_budget_and_dynamic_capacity(native_chat, monkeypatch, explicit_cap, expected_output):
    from gateway import personal_models
    from gateway.config import ModelBinding, ChatAPISourceConfig
    app, callback, _models, _stores, _kicks, _query = native_chat
    captured, discovery = [], []
    config = app.profile.config
    config.agent_runtime.pop("max_output_tokens", None)
    if explicit_cap is not None:
        config.agent_runtime["max_output_tokens"] = explicit_cap
    config.model_sources["fixture"] = ChatAPISourceConfig(protocol="openai_chat", base_url="http://localhost:7878/v1")
    config.normalized_models["vision"] = ModelBinding(source="fixture", model="large-model", max_output_tokens=16384,
        context_window_tokens=128000, supports_vision_input=True)
    monkeypatch.setattr("server.desktop.watch_conversation.watch_connection", lambda *args: (config, {}))

    def discover(protocol, url, key, **options):
        discovery.append((protocol, options["allow_local"]))
        return {"large-model": 1_000_000}
    monkeypatch.setattr("gateway.agent_model.factory.discover_model_context_windows", discover)
    for name in ("build_personal_structured", "build_personal_supervisor"):
        build = getattr(personal_models, name)
        def capture(target, _build=build, **kwargs):
            captured.append(kwargs)
            return _build(target, **kwargs)
        monkeypatch.setattr(personal_models, name, capture)
    callback.append(lambda model, prompt, call: call["handle_text"]("已完成。"))
    answer = app.call("askLibrary", dict(question="查资料", seriesIDs=[], threadID=""))
    assert not answer.get("watchFailure")
    assert discovery == [("openai_chat", True)]
    assert len(captured) == 2
    for options in captured:
        assert options["max_output_tokens"] == expected_output
        policy = options["context_window_policy"]
        assert policy.context_window_tokens == 1_000_000
        assert policy.auto_compact_tokens == 850_000
        assert policy.output_reserve_tokens == expected_output


def test_library_empty_scope_and_next_turn_history_use_shared_supervisor(native_chat):
    app, callback, models, stores, kicks, query = native_chat
    states = []

    def answer(model, prompt, call):
        assert "search_web" in {tool.name for tool in call["tools"]}
        context = call["session_context"]
        states.append(deepcopy(context.states))
        context.save_state("fixture", {"turn": len(kicks)})
        pair = app.library.watch_history.repo.get_message_pair(call["thread_id"], TENANT, message_id=call["message_id"])
        assert pair.assistant_message.status == "PROCESSING"
        # Runtime confirmation must observe the durable completed record.
        original_confirm = model.confirm_turn
        def confirm(*args):
            row = app.library.watch_history.repo.get_message_pair(args[0], TENANT, message_id=args[1]).assistant_message
            assert row.status == "COMPLETED"
            original_confirm(*args)
        model.confirm_turn = confirm
        call["handle_text"]("已准备好查找资料。")

    callback.append(answer)
    first = app.call("askLibrary", dict(question="帮我查资料", seriesIDs=[], threadID=""))
    assert first["text"] == "已准备好查找资料。"
    assert kicks[0]["series_ids"] == [] and kicks[0]["extra_context"]["library_scope"] == "all"
    series = app.library.create_series("新导入的视频").series_id
    second = app.call("askLibrary", dict(question="继续", seriesIDs=[], threadID=first["watch"]["threadID"]))
    assert kicks[1]["series_ids"] == [series]
    assert [item["role"] for item in kicks[1]["history"]] == ["USER", "ASSISTANT"]
    assert states == [{}, {"fixture": {"turn": 1}}]
    assert stores[0] is stores[1]
    assert all(model.confirmed and not model.discarded and model.closed == 1 for model in models)
    assert query.closed == 2
    assert len(second["watch"]["messages"]) == 4
    app.call("watchHistory", dict(videoID=LIBRARY_CHAT, threadID=first["watch"]["threadID"], delete=True))


def test_watch_freezes_time_and_reads_same_native_frame(native_chat, tmp_path):
    app, callback, models, _stores, kicks, _query = native_chat
    source = tmp_path / "scene.mp4"
    _fixture_movie(source)
    series = app.library.create_series("测试素材").series_id
    video = app.library.import_file(source, series_id=series, episode_order=1, idempotency_key="source").video_id
    read = []

    def answer(model, prompt, call):
        assert '"timestamp_ms":1250' in call["user_message"]
        tool = next(tool for tool in call["tools"] if tool.name == "get_video_frame")
        read.append(tool.invoke({"timestamp_ms": 1250}))
        call["handle_text"]("已核验当前原片画面。")

    callback.append(answer)
    result = app.call("askWatch", dict(videoID=video, seriesID=series, positionMs=1250,
                                       question="这里是什么？", threadID=""))
    assert result["positionMs"] == 1250 and result["text"] == "已核验当前原片画面。"
    assert kicks[0]["current_video"]["positionSeconds"] == 1250
    assert kicks[0]["extra_context"]["library_scope"] == "selected"
    inspection = json.loads(read[0])
    assert inspection["images_supplied"] and inspection["frames"][0]["requested_timestamp_ms"] == 1250
    from PIL import Image
    frame = Image.open(app.library._artifacts.resolve(inspection["frames"][0]["artifact_uri"]))
    red, green, blue = frame.getpixel((20, 20))
    assert abs(red - 96) < 5 and abs(green - 10) < 5 and abs(blue - 40) < 5
    assert models[0].confirmed


@pytest.mark.parametrize("cancel", [False, True])
def test_failed_or_cancelled_turn_keeps_partial_without_confirm(native_chat, cancel):
    app, callback, models, _stores, _kicks, _query = native_chat
    cancellation = Event()

    def answer(model, prompt, call):
        call["handle_text"]("部分结果")
        if cancel:
            cancellation.set()
        else:
            raise RuntimeError("private provider detail")

    callback.append(answer)
    token = watch_cancellation.set(cancellation)
    try:
        result = app.call("askLibrary", dict(question="开始", seriesIDs=[], threadID=""))
    finally:
        watch_cancellation.reset(token)
    assert result["watchFailure"] and "private provider detail" not in result["watchFailure"]
    if cancel:
        assert result["watchFailure"] == "已停止回答。"
    final = result["watch"]["messages"][-1]
    assert final["failed"] and final["text"] == "部分结果"
    assert models[0].discarded and not models[0].confirmed


@pytest.mark.parametrize("fails", [False, True])
def test_operator_vision_fallback_is_not_a_chat_fallback_and_models_close(native_chat, tmp_path, monkeypatch, fails):
    from gateway.agent_model.factory import AgentModelFactory
    from server.desktop.chat import open_chat_runtime
    from server.desktop.model_settings import ModelProfile
    from server.service import chat_runtime
    app, _callback, _models, _stores, _kicks, _query = native_chat
    config, environ = ModelProfile.read(tmp_path / "operator").for_gateway(
        {"ARK_API_KEY": "fixture", "DEEPSEEK_API_KEY": "fixture"})
    assert config.resolve_model_binding("vision", environ=environ).fallback is not None
    query, supervisor = Model(None), Model(None)

    def build_query(factory, **kwargs):
        assert factory._binding.fallback is None and factory._binding.stream
        return query

    monkeypatch.setattr(AgentModelFactory, "build_structured", build_query)
    monkeypatch.setattr(AgentModelFactory, "build_supervisor", lambda *args, **kwargs: supervisor)
    if fails:
        def fail_build(**kwargs):
            raise ValueError("construction failed")
        monkeypatch.setattr(chat_runtime, "build_chat_runtime", fail_build)
        with pytest.raises(ValueError, match="construction failed"):
            with open_chat_runtime(app.library, (config, environ)):
                pytest.fail("construction should fail")
    else:
        with open_chat_runtime(app.library, (config, environ)) as (runtime, _limits):
            assert isinstance(runtime, SupervisorRuntime)
    assert query.closed == supervisor.closed == 1
