import json

import httpx
import pytest
from langchain_core.messages import HumanMessage
from pydantic import SecretStr

from gateway.model_events import observe_model_text
from gateway.personal_chat import _PersonalChatModel, PersonalModelRequestError
from gateway.personal_endpoint import PersonalModelTarget
from gateway.usage import ModelCallCancelledError, control_model_calls


def _event(delta, finish=None):
    value = {"id": "turn", "object": "chat.completion.chunk", "created": 0, "model": "chosen",
             "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return ("data: " + json.dumps(value) + "\n\n").encode()


def _model(client):
    target = PersonalModelTarget("openai_chat", "https://selected.example/v1", "chosen", SecretStr(""), True)
    return _PersonalChatModel(target, client, 200, stream=True)


def test_personal_supervisor_delivers_increment_before_stream_completion():
    deltas = []
    closed = []

    class Wire(httpx.SyncByteStream):
        def __iter__(self):
            yield _event({"role": "assistant", "content": "first "})
            assert [delta.text for delta in deltas] == ["first "]
            assert deltas[0].before_completion
            yield _event({"content": "second"})
            yield _event({}, "stop")
            yield b"data: [DONE]\n\n"

        def close(self):
            closed.append(True)

    def provider(request):
        payload = json.loads(request.content)
        assert payload["stream"] and payload["stream_options"] == {"include_usage": True}
        assert request.url.path == "/v1/chat/completions" and "authorization" not in request.headers
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, stream=Wire())

    with httpx.Client(transport=httpx.MockTransport(provider)) as client, observe_model_text(deltas.append):
        result = _model(client)._generate([HumanMessage("Describe the frame")])
    assert result.generations[0].text == "first second"
    assert closed


def test_personal_supervisor_assembles_fragmented_tools_and_supports_legacy_token_limit():
    payloads = []

    def provider(request):
        payloads.append(json.loads(request.content))
        if len(payloads) == 1:
            return httpx.Response(400, json={"error": {"message": "Unknown max_completion_tokens"}})
        chunks = [
            _event({"role": "assistant", "tool_calls": [{"index": 0, "id": "frame", "type": "function",
                    "function": {"name": "get_video_frame", "arguments": '{"timestamp_ms":'}}]}),
            _event({"tool_calls": [{"index": 0, "function": {"arguments": "500}"}}]}),
            _event({}, "tool_calls"), b"data: [DONE]\n\n",
        ]
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=b"".join(chunks))

    with httpx.Client(transport=httpx.MockTransport(provider)) as client:
        message = _model(client)._generate([HumanMessage("Look")]).generations[0].message
    assert message.tool_calls == [{"name": "get_video_frame", "args": {"timestamp_ms": 500}, "id": "frame", "type": "tool_call"}]
    assert payloads[0]["max_completion_tokens"] == payloads[1]["max_tokens"] == 200


def test_personal_stream_cancellation_closes_transport_and_preserves_cancel_error():
    closed, deltas = [], []

    class Control:
        def acquire(self, call):
            self.call = call

        def release(self, call):
            assert call is self.call

    control = Control()

    class Wire(httpx.SyncByteStream):
        def __iter__(self):
            yield _event({"role": "assistant", "content": "partial"})
            control.call.cancel()
            yield _event({"content": " late"})

        def close(self):
            closed.append(True)

    def provider(request):
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, stream=Wire())

    with httpx.Client(transport=httpx.MockTransport(provider)) as client, control_model_calls(control), observe_model_text(deltas.append):
        with pytest.raises(ModelCallCancelledError):
            _model(client)._generate([HumanMessage("Look")])
    assert [delta.text for delta in deltas] == ["partial"]
    assert closed


def test_personal_stream_rejects_incomplete_turn():
    response = httpx.Response(200, headers={"content-type": "text/event-stream"},
                             content=_event({"role": "assistant", "content": "partial"}))
    with httpx.Client(transport=httpx.MockTransport(lambda request: response)) as client:
        with pytest.raises(PersonalModelRequestError):
            _model(client)._generate([HumanMessage("Look")])


@pytest.mark.parametrize("stream", [False, True])
def test_personal_supervisor_preserves_default_json_transport_with_explicit_stream_option(monkeypatch, stream):
    from gateway.agent_model.deepagents import DeepAgentSessionStore
    from gateway.personal_models import build_personal_supervisor

    def provider(request):
        payload = json.loads(request.content)
        assert bool(payload.get("stream")) is stream
        if stream:
            return httpx.Response(200, headers={"content-type": "text/event-stream"},
                                  content=_event({"role": "assistant", "content": "ready"}) + _event({}, "stop"))
        return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": "ready"}}]})

    client = httpx.Client(transport=httpx.MockTransport(provider))
    monkeypatch.setattr("gateway.personal_models.personal_http_client", lambda *a, **kw: client)
    sessions = DeepAgentSessionStore()
    target = PersonalModelTarget("openai_chat", "https://selected.example/v1", "chosen", SecretStr(""), True)
    model = build_personal_supervisor(
        target, session_store=sessions, request_timeout_seconds=5, max_output_tokens=200,
        max_input_chars=4096, context_window_policy=None, total_timeout_enabled=True, allow_local=False,
        **({"stream": True} if stream else {}),
    )
    try:
        assert model._chat_model._generate([HumanMessage("Look")]).generations[0].text == "ready"
    finally:
        model.close()
        sessions.close()
