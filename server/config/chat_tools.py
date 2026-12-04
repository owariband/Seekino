"""Shipping entry points select execution resources before constructing Chat tools."""
from pathlib import Path
import json
import os
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator


CHAT_TOOLS_CONFIG = Path(__file__).resolve().parents[2] / "config" / "chat-tools.yaml"


class OpenCLIConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    command: tuple[str, ...] = ("opencli",)
    sites: dict[str, frozenset[str]] = Field(default_factory=dict)
    profile: str | None = None
    timeout_seconds: float = Field(default=45, gt=0, le=300)
    maximum_output_bytes: int = Field(default=2_097_152, ge=16_384, le=16_777_216)
    maximum_results: int = Field(default=32, ge=1, le=128)

    @field_validator("command")
    @classmethod
    def validate_command(cls, value):
        if not value or any(not part or "\x00" in part for part in value):
            raise ValueError("OpenCLI command must be a nonempty executable argv")
        return value


class ChatToolsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    execution_backend: Literal["disabled", "local"] = "disabled"
    enabled_features: frozenset[str] = frozenset()
    required_entitlements: dict[str, str] = Field(default_factory=dict)
    opencli: OpenCLIConfig = Field(default_factory=OpenCLIConfig)


def load_chat_tools(entry_point: Literal["desktop", "server"], path: Path = CHAT_TOOLS_CONFIG) -> ChatToolsConfig:
    with path.open(encoding="utf-8") as stream:
        document = yaml.safe_load(stream)
    if not isinstance(document, dict) or entry_point not in document:
        raise ValueError(f"missing {entry_point} Chat tool configuration")
    config = ChatToolsConfig.model_validate(document[entry_point])
    if entry_point == "desktop":
        values = config.opencli.model_dump()
        if command := os.environ.get("SEEKINO_OPENCLI_COMMAND"):
            values["command"] = json.loads(command)
        if profile := os.environ.get("SEEKINO_OPENCLI_PROFILE"):
            values["profile"] = profile
        config = config.model_copy(update={"opencli": OpenCLIConfig.model_validate(values)})
    return config
