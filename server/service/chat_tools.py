"""Register Chat tools once and guard every model-facing callback at execution."""
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from pydantic import BaseModel, ValidationError

from agent.chat.common.state import ExecutionControl
from agent.chat.common.tool import build_agent_tool
from agent.utils.tool_result import JsonToolResult, ToolError
from agent.utils.errors import AgentToolFeedbackError
from server.config.chat_tools import ChatToolsConfig


@dataclass(frozen=True, slots=True)
class ToolContext:
    tenant_id: str
    permissions: frozenset[str]
    control: ExecutionControl
    series_ids: frozenset[str] | None = None
    entitlements: frozenset[str] = frozenset()

    def require_series(self, series_id: str) -> None:
        if self.series_ids is not None and series_id not in self.series_ids:
            raise ValueError("该系列不在本轮选定的素材范围内。")


@dataclass(frozen=True, slots=True)
class ToolSpec:
    name: str
    description: str
    service: str
    feature: str
    permission: str
    args_schema: type[BaseModel]
    handler: Callable[[Any, BaseModel, ToolContext], object]

    def __post_init__(self):
        if not all((self.name, self.description, self.service, self.feature, self.permission)):
            raise ValueError("tools must declare their service, feature and permission")


class ChatTools:
    def __init__(self, config: ChatToolsConfig, services: Mapping[str, Any]):
        self.config = config
        self.services = MappingProxyType(dict(services))
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        if spec.name in self._tools:
            raise ValueError(f"tool already registered: {spec.name}")
        self._tools[spec.name] = spec

    def _denial(self, spec: ToolSpec, context: ToolContext) -> tuple[str, str] | None:
        if spec.feature not in self.config.enabled_features:
            return "FEATURE_DISABLED", "当前部署未开放此功能。"
        if self.services.get(spec.service) is None:
            return "SERVICE_UNAVAILABLE", "当前环境没有配置此工具的执行服务。"
        if spec.permission not in context.permissions:
            return "PERMISSION_DENIED", "当前用户无权执行此操作。"
        entitlement = self.config.required_entitlements.get(spec.feature)
        if entitlement and entitlement not in context.entitlements:
            return "ENTITLEMENT_REQUIRED", "此功能需要有效的使用权益。"
        return None

    @staticmethod
    def _failure(code: str, message: str) -> JsonToolResult:
        return JsonToolResult(success=False, payload={"error": ToolError(
            code=code, message=message, retryable=False,
        ).as_dict()})

    def invoke(self, name: str, arguments: dict, context: ToolContext) -> JsonToolResult:
        context.control.check()
        spec = self._tools.get(name)
        if spec is None:
            return self._failure("UNKNOWN_TOOL", "工具未注册。")
        denial = self._denial(spec, context)
        if denial:
            return self._failure(*denial)
        try:
            parsed = spec.args_schema.model_validate(arguments)
        except ValidationError:
            return self._failure("INVALID_ARGUMENTS", "工具参数不符合声明的格式。")
        try:
            result = spec.handler(self.services[spec.service], parsed, context)
        except AgentToolFeedbackError:
            # Preserve structured retry advice (for example a readable range)
            # for build_agent_tool instead of converting it to a generic denial.
            raise
        except (ValueError, LookupError) as error:
            return self._failure("OPERATION_REJECTED", str(error))
        context.control.check()
        return result if isinstance(result, JsonToolResult) else JsonToolResult(success=True, payload=result)

    def tools(self, context: ToolContext, *, maximum_result_bytes: int):
        result = []
        for spec in self._tools.values():
            if self._denial(spec, context):
                continue

            def invoke(*, _name=spec.name, **arguments):
                return self.invoke(_name, arguments, context)

            result.append(build_agent_tool(
                name=spec.name, description=spec.description, args_schema=spec.args_schema,
                func=invoke, maximum_result_bytes=maximum_result_bytes,
            ))
        return result
