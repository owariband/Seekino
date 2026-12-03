"""Replay compatible-provider tool deltas through the real streaming SDKs."""
import json

from arkruntime import Ark
import httpx
from openai import OpenAI
import pytest

from gateway.streaming.chat import request_chat_completion
from gateway.usage import track_model_call


def _event(tools=None, finish=None, role=None):
    delta = {"tool_calls": tools}
    if role is not None or any(tool.get("id") for tool in tools or []):
        delta["role"] = role or "assistant"
    chunk = {"id": "completion", "object": "chat.completion.chunk", "created": 0, "model": "selected",
             "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
    return "data: " + json.dumps(chunk) + "\n\n"


@pytest.mark.parametrize("sdk", [OpenAI, Ark], ids=["openai", "ark"])
@pytest.mark.parametrize("later_type", [None, "function"])
@pytest.mark.parametrize("later_role", [None, "assistant"])
def test_stream_preserves_tool_identity_across_argument_fragments(sdk, later_type, later_role):
    # Ark sends the complete identity once and explicit nulls on later chunks.
    # OpenAI's accumulator replaces `type`, so forwarding null loses the tool.
    events = [
        _event([{"index": 0, "id": "call-search", "type": "function",
                 "function": {"name": "search_web", "arguments": ""}}]),
        _event([{"index": 0, "id": None, "type": later_type,
                 "function": {"name": None, "arguments": '{"query":'}}], role=later_role),
        _event([{"index": 0, "function": {"arguments": '"Bilibili"}'}}], role=later_role),
        _event(finish="tool_calls", role=later_role), "data: [DONE]\n\n",
    ]

    def provider(request):
        assert json.loads(request.content)["stream"] is True
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, text="".join(events))

    client = sdk(api_key="fixture", base_url="https://selected.example/v1", max_retries=0,
                 http_client=httpx.Client(transport=httpx.MockTransport(provider)))
    try:
        with track_model_call(provider="fixture", model="selected", operation="chat") as call:
            response = request_chat_completion(client.chat.completions, stream=True, usage_call=call,
                                               model="selected", messages=[], timeout=5)
        tool, = response.choices[0].message.tool_calls
        assert response.choices[0].message.role == "assistant"
        assert tool.id == "call-search" and tool.type == "function"
        assert tool.function.name == "search_web"
        assert json.loads(tool.function.arguments) == {"query": "Bilibili"}
        assert response.choices[0].finish_reason == "tool_calls"
    finally:
        client.close()


def test_stream_keeps_function_name_and_arguments_fragments_as_deltas():
    events = [
        _event([{"index": 0, "id": "frame", "type": "function",
                 "function": {"name": "get_video_", "arguments": '{"timestamp_ms":'}}]),
        _event([{"index": 0, "id": None, "type": None,
                 "function": {"name": "frame", "arguments": "500}"}}]),
        _event(finish="tool_calls"), "data: [DONE]\n\n",
    ]
    with OpenAI(api_key="fixture", base_url="https://selected.example/v1", max_retries=0,
                http_client=httpx.Client(transport=httpx.MockTransport(
                    lambda request: httpx.Response(200, headers={"content-type": "text/event-stream"},
                                                   text="".join(events))))) as client:
        with track_model_call(provider="fixture", model="selected", operation="chat") as call:
            response = request_chat_completion(client.chat.completions, stream=True, usage_call=call,
                                               model="selected", messages=[], timeout=5)
    tool, = response.choices[0].message.tool_calls
    assert tool.function.name == "get_video_frame"
    assert json.loads(tool.function.arguments) == {"timestamp_ms": 500}


@pytest.mark.parametrize("invalid_role", ["user", "system", "tool"])
def test_stream_rejects_role_changes(invalid_role):
    from gateway.agent_model.errors import ModelFailureError

    events = [_event(role="assistant"), _event(role=invalid_role), _event(finish="stop")]
    with OpenAI(api_key="fixture", base_url="https://selected.example/v1", max_retries=0,
                http_client=httpx.Client(transport=httpx.MockTransport(
                    lambda request: httpx.Response(200, headers={"content-type": "text/event-stream"},
                                                   text="".join(events))))) as client:
        with track_model_call(provider="fixture", model="selected", operation="chat") as call:
            with pytest.raises(ModelFailureError, match="invalid delta"):
                request_chat_completion(client.chat.completions, stream=True, usage_call=call,
                                        model="selected", messages=[], timeout=5)
