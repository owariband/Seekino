"""HTTP transport and message conversion for user-selected model endpoints."""
from __future__ import annotations

from time import monotonic
from urllib.parse import quote

import httpx
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, convert_to_openai_messages
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import PrivateAttr

from .personal_endpoint import PersonalModelTarget
from .usage import ModelCallControlError, track_model_call


class PersonalModelRequestError(RuntimeError):
    """Safe to expose; never retain upstream response bodies or credentials."""


def _result(message: AIMessage) -> ChatResult:
    return ChatResult(generations=[ChatGeneration(message=message)])


class _PersonalChatModel(BaseChatModel):
    _target: PersonalModelTarget = PrivateAttr()
    _http: httpx.Client = PrivateAttr()
    _max_output: int = PrivateAttr()
    _stream_enabled: bool = PrivateAttr(default=False)
    _stream_client: object = PrivateAttr(default=None)

    def __init__(self, target: PersonalModelTarget, http: httpx.Client, max_output: int, *, stream: bool = False):
        super().__init__()
        self._target, self._http, self._max_output = target, http, max_output
        self._stream_enabled = stream

    @property
    def _llm_type(self) -> str:
        return self._target.protocol

    def close(self) -> None:
        self._http.close()

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        # The structured Agent loop binds its tools through LangChain before
        # invoking this transport. Keep protocol conversion inside _generate.
        return self.bind(tools=list(tools), tool_choice=tool_choice, **kwargs)

    _receipt: dict = PrivateAttr(default_factory=dict)

    def capture_usage(self, tracker) -> None:
        tracker.capture_response(self._receipt)

    def _post(self, path: str, headers: dict, payload: dict, timeout: float | None) -> dict:
        if self._stream_enabled and path == "/chat/completions":
            return self._post_chat_stream(payload, timeout)
        url = self._target.base_url + path
        timeout = timeout if timeout is not None else self._http.timeout.read
        start = monotonic()
        response = self._http.post(url, headers=headers, json=payload, timeout=timeout)
        # Some compatible Chat Completions servers still require the older token limit field.
        if path == "/chat/completions" and response.status_code in {400, 422} and "max_completion_tokens" in payload:
            detail = response.text[:4000].lower()
            if "max_completion_tokens" in detail and any(word in detail for word in ("unsupported", "not supported", "unknown", "unrecognized", "extra", "unexpected")):
                remaining = None if timeout is None else timeout - (monotonic() - start)
                if remaining is None or remaining > 0:
                    legacy = {**payload}
                    legacy["max_tokens"] = legacy.pop("max_completion_tokens")
                    response = self._http.post(url, headers=headers, json=legacy, timeout=remaining)
        if not response.is_success:
            raise PersonalModelRequestError(f"模型接口返回 HTTP {response.status_code}")
        data = response.json()
        usage = data.get("usage")
        if self._target.protocol == "gemini":
            metadata = data.get("usageMetadata")
            if isinstance(metadata, dict):
                outputs = [metadata.get(k) for k in ("candidatesTokenCount", "thoughtsTokenCount")]
                usage = {"input_tokens": metadata.get("promptTokenCount"), "total_tokens": metadata.get("totalTokenCount"),
                         "output_tokens": sum(n for n in outputs if type(n) is int)}
        self._receipt = {"model": data.get("model") or self._target.model_id, "usage": usage,
                         "request_id": response.headers.get("x-request-id")}
        return data

    def _post_chat_stream(self, payload: dict, timeout: float | None) -> dict:
        from openai import APIStatusError, OpenAI, omit
        from .streaming.chat import request_chat_completion

        target = self._target
        key = target.api_key.get_secret_value()
        if self._stream_client is None:
            self._stream_client = OpenAI(
                api_key=key or "unused", base_url=target.base_url, http_client=self._http,
                max_retries=0,
            )
        options = {} if key else {"extra_headers": {"Authorization": omit}}
        timeout = timeout if timeout is not None else self._http.timeout.read
        start = monotonic()
        with track_model_call(provider=target.protocol, model=target.model_id, operation="chat.completions") as call:
            try:
                response = request_chat_completion(
                    self._stream_client.chat.completions, stream=True, usage_call=call,
                    **payload, **options, timeout=timeout,
                )
            except APIStatusError as error:
                detail = error.response.text[:4000].lower()
                if (error.status_code not in {400, 422} or "max_completion_tokens" not in payload
                        or "max_completion_tokens" not in detail
                        or not any(word in detail for word in ("unsupported", "not supported", "unknown", "unrecognized", "extra", "unexpected"))):
                    raise PersonalModelRequestError(f"模型接口返回 HTTP {error.status_code}") from None
                remaining = timeout - (monotonic() - start)
                if remaining <= 0:
                    raise PersonalModelRequestError("模型响应超时") from None
                legacy = {**payload}
                legacy["max_tokens"] = legacy.pop("max_completion_tokens")
                response = request_chat_completion(
                    self._stream_client.chat.completions, stream=True, usage_call=call,
                    **legacy, **options, timeout=remaining,
                )
            data = response.model_dump()
            self._receipt = {"model": data.get("model") or target.model_id,
                             "usage": data.get("usage"), "request_id": call.request_id}
            return data

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        target = self._target
        key = target.api_key.get_secret_value()
        tools = kwargs.get("tools") or []
        choice = kwargs.get("tool_choice") if tools else None
        if choice == "any":
            choice = "required"
        timeout = kwargs.get("timeout")
        try:
            if target.protocol == "gemini":
                from google.genai.types import GenerateContentResponse
                from langchain_google_genai._function_utils import convert_to_genai_function_declarations
                from langchain_google_genai.chat_models import _parse_chat_history, _response_to_result

                def wire(obj):
                    return obj.model_dump(mode="json", by_alias=True, exclude_none=True)
                system, history = _parse_chat_history(messages, model=target.model_id)
                payload = {"contents": [wire(item) for item in history],
                           "generationConfig": {"maxOutputTokens": self._max_output}}
                if system:
                    payload["systemInstruction"] = wire(system)
                if tools:
                    payload["tools"] = [wire(tool) for tool in convert_to_genai_function_declarations(tools)]
                if isinstance(choice, str) and choice in {"required", "auto", "none"}:
                    payload["toolConfig"] = {"functionCallingConfig": {"mode": "ANY" if choice == "required" else choice.upper()}}
                path = "/models/" + quote(target.model_id.removeprefix("models/"), safe="/") + ":generateContent"
                data = self._post(path, {"x-goog-api-key": key} if key else {}, payload, timeout)
                return _response_to_result(GenerateContentResponse.model_validate(data))

            if target.protocol == "anthropic_messages":
                from langchain_anthropic.chat_models import _format_messages, convert_to_anthropic_tool
                from langchain_core.messages.tool import tool_call

                system, history = _format_messages(messages, model=target.model_id)
                payload = {"model": target.model_id, "messages": history, "max_tokens": self._max_output}
                if system:
                    payload["system"] = system
                if tools:
                    payload["tools"] = [convert_to_anthropic_tool(tool) for tool in tools]
                if isinstance(choice, str) and choice in {"required", "auto", "none"}:
                    payload["tool_choice"] = {"type": "any" if choice == "required" else choice}
                headers = {"anthropic-version": "2023-06-01"}
                if key:
                    headers["x-api-key"] = key
                path = "/messages" if target.base_url.endswith("/v1") else "/v1/messages"
                data = self._post(path, headers, payload, timeout)
                blocks = data["content"]
                calls = [tool_call(name=b["name"], args=b["input"], id=b["id"]) for b in blocks if b.get("type") == "tool_use"]
                return _result(AIMessage(content=blocks, tool_calls=calls))

            headers = {"Authorization": f"Bearer {key}"} if key else {}
            payload = {"model": target.model_id}
            if tools:
                payload["tools"] = [convert_to_openai_tool(tool) for tool in tools]
            if choice:
                payload["tool_choice"] = choice
            if target.protocol == "openai_responses":
                from langchain_openai.chat_models.base import _construct_responses_api_payload, _construct_lc_result_from_responses_api
                from openai._models import construct_type_unchecked
                from openai.types.responses import Response

                payload.update(max_output_tokens=self._max_output, store=False)
                data = self._post("/responses", headers, _construct_responses_api_payload(messages, payload), timeout)
                return _construct_lc_result_from_responses_api(construct_type_unchecked(value=data, type_=Response), output_version="responses/v1")
            if target.protocol == "openai_chat":
                from langchain_openai.chat_models.base import _convert_dict_to_message
                from .agent_model.tool_loop import _copy_assistant_reasoning

                history = convert_to_openai_messages(messages)
                _copy_assistant_reasoning(messages, history)
                payload.update(messages=history, max_completion_tokens=self._max_output)
                data = self._post("/chat/completions", headers, payload, timeout)
                return _result(_convert_dict_to_message(data["choices"][0]["message"]))
            raise PersonalModelRequestError("未知模型接口协议")
        except (PersonalModelRequestError, ModelCallControlError):
            raise
        except (httpx.HTTPError, OSError):
            error = "无法连接模型接口"
        except Exception:
            error = "模型请求或回复与所选协议不匹配"
        raise PersonalModelRequestError(error)
