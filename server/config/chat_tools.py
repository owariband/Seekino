"""Shipping entry points select execution resources before constructing Chat tools."""
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field


CHAT_TOOLS_CONFIG = Path(__file__).resolve().parents[2] / "config" / "chat-tools.yaml"


class ChatToolsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    execution_backend: Literal["disabled", "local"] = "disabled"
    enabled_features: frozenset[str] = frozenset()
    required_entitlements: dict[str, str] = Field(default_factory=dict)


def load_chat_tools(entry_point: Literal["desktop", "server"], path: Path = CHAT_TOOLS_CONFIG) -> ChatToolsConfig:
    with path.open(encoding="utf-8") as stream:
        document = yaml.safe_load(stream)
    if not isinstance(document, dict) or entry_point not in document:
        raise ValueError(f"missing {entry_point} Chat tool configuration")
    return ChatToolsConfig.model_validate(document[entry_point])
