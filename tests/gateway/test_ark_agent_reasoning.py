"""Check the actual SDK payload, not just the configured reasoning value."""
import json

from arkruntime import Ark
import httpx
from langchain_core.tools import StructuredTool
from pydantic import BaseModel
import pytest

from gateway.agent_model.context import ContextWindowPolicy
from gateway.model_factory import GatewayClient
from tests.gateway.test_model_factory import _binding, _config


class Answer(BaseModel):
    answer: str


def _response(name=None, arguments=None, *, reasoning=False):
    message = {"role": "assistant", "content": None if name else "verified"}
    if name:
        message["tool_calls"] = [{"id": "call-" + name, "type": "function", "function": {
            "name": name, "arguments": json.dumps(arguments)}}]
    if reasoning:
        message.update(reasoning_content="provider reasoning summary", encrypted_content="opaque-provider-state")
    return {"id": "response", "object": "chat.completion", "created": 1, "model": "ark-test",
            "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls" if name else "stop"}]}


@pytest.mark.parametrize("route", ["deepagents", "loop", "structured"])
@pytest.mark.parametrize("effort", ["none", "low", "high", "max"])
@pytest.mark.parametrize("stream", [False, True])
def test_factory_ark_reasoning_reaches_wire_and_replays_provider_state(monkeypatch, route, effort, stream):
    requests = []

    def respond(request):
        payload = json.loads(request.content)
        requests.append(payload)
        if len(requests) == 1:
            result = _response("lookup", {"query": "evidence"}, reasoning=True)
        else:
            result = _response("Answer", {"answer": "verified"}) if route == "structured" else _response()
        if not stream:
            return httpx.Response(200, json=result)
        choice = result["choices"][0]
        message = dict(choice["message"])
        fields = {name: message.pop(name) for name in ("reasoning_content", "encrypted_content") if name in message}
        for index, call in enumerate(message.get("tool_calls", [])):
            call["index"] = index
        deltas = [message]
        for name, value in fields.items():
            deltas.extend([{name: value[:7]}, {name: value[7:]}])
        chunks = [{"id": "response", "object": "chat.completion.chunk", "created": 1, "model": "ark-test",
                   "choices": [{"index": 0, "delta": delta, "finish_reason": None}]} for delta in deltas]
        chunks.append({"id": "response", "object": "chat.completion.chunk", "created": 1, "model": "ark-test",
                       "choices": [{"index": 0, "delta": {}, "finish_reason": choice["finish_reason"]}]})
        body = "".join("data: " + json.dumps(chunk) + "\n\n" for chunk in chunks) + "data: [DONE]\n\n"
        return httpx.Response(200, text=body, headers={"Content-Type": "text/event-stream"})

    client = Ark(api_key="fixture", http_client=httpx.Client(transport=httpx.MockTransport(respond)))
    monkeypatch.setattr("gateway.ark.agent.new_ark_client", lambda **_: client)
    monkeypatch.setattr("gateway.agent_model.deepagents.new_ark_client", lambda **_: client)
    gateway = GatewayClient(_config(), environ={"API_KEY": "fixture"})
    factory = gateway.create_agent_factory(_binding("api", model="ark-test", stream=stream, auto_compact_ratio=None))
    options = dict(model="ark-test", reasoning_effort=effort, request_timeout_seconds=10,
        max_output_tokens=1024, max_input_chars=200000,
        context_window_policy=ContextWindowPolicy(32000, 1024, 1024, 24000, 12000))
    tool = StructuredTool.from_function(lambda query: "verified evidence", name="lookup", description="Read evidence")
    try:
        if route == "structured":
            model = factory.build_structured(**options)
            assert model.run_structured("verify", tools=[tool], result_type=Answer, max_model_calls=3).answer == "verified"
        elif route == "loop":
            model = factory.build_loop(**options)
            model.run_agent_loop("verify", tools=[tool], max_model_calls=3, handle_text=lambda _: None)
        else:
            model = factory.build_supervisor(harness="deepagents", **options)
            model.run_agent("verify", thread_id="reasoning", message_id="turn", user_message="verify",
                            history=[], tools=[tool], handle_text=lambda _: None, max_model_calls=3)
        assert len(requests) == 2
        for request in requests:
            assert request["thinking"] == {"type": "disabled" if effort == "none" else "enabled"}
            assert request.get("reasoning_effort") == (None if effort == "none" else effort)
            assert request["max_completion_tokens"] == 1024
        assistant = next(m for m in requests[1]["messages"] if m["role"] == "assistant")
        assert assistant["reasoning_content"] == "provider reasoning summary"
        assert assistant["encrypted_content"] == "opaque-provider-state"
    finally:
        gateway.close()
        client.close()


@pytest.mark.parametrize("route", ["deepagents", "loop", "structured"])
@pytest.mark.parametrize("fallback_effort,expected", [("none", "disabled"), (None, "enabled")])
def test_factory_ark_fallback_keeps_its_declared_reasoning(monkeypatch, route, fallback_effort, expected):
    requests = []

    def respond(request):
        payload = json.loads(request.content)
        requests.append(payload)
        if len(requests) == 1:
            return httpx.Response(500, json={"error": {"message": "retry", "type": "server_error"}})
        return httpx.Response(200, json=_response("Answer", {"answer": "verified"}) if route == "structured" else _response())

    client = Ark(api_key="fixture", max_retries=0, http_client=httpx.Client(transport=httpx.MockTransport(respond)))
    monkeypatch.setattr("gateway.ark.agent.new_ark_client", lambda **_: client)
    monkeypatch.setattr("gateway.agent_model.deepagents.new_ark_client", lambda **_: client)
    config = _config()
    config.model_sources["fallback"] = config.model_sources["api"]
    gateway = GatewayClient(config, environ={"API_KEY": "fixture"})
    factory = gateway.create_agent_factory(_binding("api", model="primary", stream=False, auto_compact_ratio=None,
        fallback=_binding("fallback", model="fallback", stream=False, reasoning_effort=fallback_effort)))
    options = dict(model="primary", reasoning_effort="high", request_timeout_seconds=10,
        max_output_tokens=1024, max_input_chars=200000,
        context_window_policy=ContextWindowPolicy(32000, 1024, 1024, 24000, 12000))
    try:
        if route == "structured":
            model = factory.build_structured(**options)
            assert model.run_structured("verify", tools=[], result_type=Answer, max_model_calls=3).answer == "verified"
        elif route == "loop":
            model = factory.build_loop(**options)
            tool = StructuredTool.from_function(lambda query: "evidence", name="lookup", description="Read evidence")
            model.run_agent_loop("verify", tools=[tool], max_model_calls=3, handle_text=lambda _: None)
        else:
            model = factory.build_supervisor(harness="deepagents", **options)
            model.run_agent("verify", thread_id="fallback", message_id="turn", user_message="verify",
                            history=[], tools=[], handle_text=lambda _: None, max_model_calls=3)
        assert [r["model"] for r in requests] == ["primary", "fallback"]
        assert requests[0]["reasoning_effort"] == "high"
        assert requests[1]["thinking"] == {"type": expected}
        assert requests[1].get("reasoning_effort") == (None if fallback_effort == "none" else "high")
    finally:
        gateway.close()
        client.close()


def test_context_counter_includes_replayed_encrypted_state():
    from langchain_core.messages import AIMessage
    from gateway.agent_model.deepagents import _count_context_tokens
    plain = AIMessage(content="tool reasoning")
    encoded = plain.model_copy(update={"additional_kwargs": {"encrypted_content": "opaque-state" * 500}})
    assert _count_context_tokens([encoded]) > _count_context_tokens([plain]) + 1000
