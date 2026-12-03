from dataclasses import replace
import json
from threading import Event
from unittest.mock import Mock

import pytest
from pydantic import BaseModel, ConfigDict

from agent.chat.common.errors import AgentModelInvocationError
from agent.chat.common.state import ExecutionControl
from server.config.chat_tools import ChatToolsConfig, load_chat_tools
from server.service.chat_tools import ChatTools, ToolContext, ToolSpec
from server.service.chat_video_tools import register_video_tools


class Arguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: str


def setup_tools(*, enabled=True, service=True, permission=True, entitlement=False):
    effect = Mock(return_value={"accepted": True})
    config = ChatToolsConfig(enabled_features={"media"} if enabled else set(),
                             required_entitlements={"media": "subscription"} if entitlement else {})
    registry = ChatTools(config, {"executor": effect} if service else {})
    spec = ToolSpec(name="extract_audio", description="Extract one clip", service="executor",
                    feature="media", permission="media.run", args_schema=Arguments,
                    handler=lambda executor, args, context: executor(args.value))
    registry.register(spec)
    context = ToolContext(tenant_id="local", permissions=frozenset({"media.run"} if permission else {}),
                          control=ExecutionControl(None), series_ids=frozenset({"series"}))
    return registry, context, effect, spec


@pytest.mark.parametrize("settings,code", [
    ({"enabled": False}, "FEATURE_DISABLED"),
    ({"service": False}, "SERVICE_UNAVAILABLE"),
    ({"permission": False}, "PERMISSION_DENIED"),
    ({"entitlement": True}, "ENTITLEMENT_REQUIRED"),
])
def test_disabled_tool_cannot_execute_even_by_direct_name(settings, code):
    registry, context, effect, _ = setup_tools(**settings)
    assert not registry.tools(context, maximum_result_bytes=1024)
    result = registry.invoke("extract_audio", {"value": "clip"}, context)
    assert result.payload["error"]["code"] == code
    effect.assert_not_called()


def test_model_callback_rechecks_same_registry_before_side_effect():
    registry, context, effect, _ = setup_tools()
    tool = registry.tools(context, maximum_result_bytes=1024)[0]
    assert json.loads(tool.invoke({"value": "clip"})) == {"accepted": True}
    effect.assert_called_once_with("clip")
    effect.reset_mock()
    registry.config = ChatToolsConfig()
    assert "FEATURE_DISABLED" in tool.invoke({"value": "clip"})
    effect.assert_not_called()


def test_arguments_cannot_supply_permissions_or_select_executor():
    registry, context, effect, _ = setup_tools()
    result = registry.invoke("extract_audio", {"value": "clip", "permissions": ["admin"], "service": "shell"}, context)
    assert result.payload["error"]["code"] == "INVALID_ARGUMENTS"
    assert registry.invoke("shell", {}, context).payload["error"]["code"] == "UNKNOWN_TOOL"
    effect.assert_not_called()


def test_new_tool_reuses_control_without_supervisor_changes():
    registry, context, effect, spec = setup_tools(entitlement=True)
    context = replace(context, entitlements=frozenset({"subscription"}))
    assert registry.invoke(spec.name, {"value": "clip"}, context).success
    effect.assert_called_once()
    with pytest.raises(ValueError, match="already registered"):
        registry.register(spec)
    with pytest.raises(ValueError, match="declare"):
        replace(spec, permission="")


def test_cancellation_stops_execution_and_scope_is_trusted():
    registry, context, effect, spec = setup_tools()
    cancellation = Event()
    cancellation.set()
    context = replace(context, control=ExecutionControl(None, cancellation))
    with pytest.raises(AgentModelInvocationError, match="cancelled"):
        registry.invoke(spec.name, {"value": "clip"}, context)
    with pytest.raises(ValueError, match="素材范围"):
        context.require_series("other-series")
    effect.assert_not_called()


def test_shipping_cloud_config_has_no_local_tools_or_execution():
    config = load_chat_tools("server")
    assert config.execution_backend == "disabled"
    executor = Mock()
    registry = ChatTools(config, {"video_library": executor, "video_downloads": executor})
    register_video_tools(registry)
    context = ToolContext(tenant_id="cloud", permissions=frozenset({"video.import", "library.read"}),
                          control=ExecutionControl(None))
    assert registry.tools(context, maximum_result_bytes=1024) == []
    response = registry.invoke("download_video", {"url": "https://www.bilibili.com/video/BV1nx411u79K", "series_id": "s"}, context)
    assert response.payload["error"]["code"] == "FEATURE_DISABLED"
    assert not executor.mock_calls


def test_missing_download_service_does_not_offer_download_status():
    registry = ChatTools(ChatToolsConfig(enabled_features={"video_ingestion"}), {"video_library": Mock()})
    register_video_tools(registry)
    context = ToolContext(tenant_id="local", permissions=frozenset({"library.read", "video.import"}),
                          control=ExecutionControl(None))
    assert {tool.name for tool in registry.tools(context, maximum_result_bytes=1024)} == {"list_series"}


def test_empty_library_supervisor_executes_registered_operation():
    from agent.chat.supervisor import SupervisorRuntime
    from tests.agent.chat.test_supervisor import FakeSupervisorModel, FakeVideoRuntime, FakeWebSearcher, _inputs
    registry, context, effect, _ = setup_tools()
    model = FakeSupervisorModel(calls=["extract_audio"], arguments=[{"value": "clip"}], answer="已提交。")
    runtime = SupervisorRuntime(FakeVideoRuntime(), model, FakeWebSearcher(),
        max_web_results=5, web_timeout_seconds=10, execution_timeout_seconds=30,
        max_tool_result_bytes=4096, max_prompt_chars=20000,
        tool_provider=lambda inputs, control: registry.tools(replace(context, control=control), maximum_result_bytes=4096))
    try:
        result = runtime.kick(_inputs(), load_video_context=lambda: [])
    finally:
        runtime.close()
    assert result.content == "已提交。"
    effect.assert_called_once_with("clip")
