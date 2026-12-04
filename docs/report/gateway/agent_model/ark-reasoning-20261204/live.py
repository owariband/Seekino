"""Minimal real Gateway tool round trip; record controls, never provider reasoning."""
import json
import os
from pathlib import Path
import sys
from time import monotonic

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from langchain_core.tools import StructuredTool
from gateway.agent_model.context import ContextWindowPolicy
from gateway.ark import agent as ark
from gateway.config import load_config
from gateway.model_factory import GatewayClient

output = Path(sys.argv[1])
output.mkdir(parents=True, exist_ok=True)
config = load_config(ROOT / "deploy/cloud/models.example.yaml")
binding = config.resolve_model_binding("vision", environ=os.environ).model_copy(update={"fallback": None})
original_request = ark.request_chat_completion
records = []


def request(*args, **kwargs):
    record = {"model": kwargs["model"], "thinking": kwargs.get("extra_body", {}).get("thinking"),
              "reasoning_effort": kwargs.get("reasoning_effort"), "max_completion_tokens": kwargs.get("max_completion_tokens"),
              "assistant_state_replayed": any(m.get("encrypted_content") for m in kwargs["messages"])}
    started = monotonic()
    result = original_request(*args, **kwargs)
    message = result.choices[0].message
    record.update(elapsed_s=round(monotonic() - started, 3),
                  reasoning_chars=len(getattr(message, "reasoning_content", None) or ""),
                  encrypted_chars=len(getattr(message, "encrypted_content", None) or ""),
                  usage=result.usage.model_dump() if result.usage else None)
    records.append(record)
    (output / "requests.json").write_text(json.dumps(records, indent=2))
    return result


ark.request_chat_completion = request
tool = StructuredTool.from_function(lambda a, b: a + b, name="add", description="Add two numbers")
gateway = GatewayClient(config, environ=os.environ)
factory = gateway.create_agent_factory(binding)
answers = []
try:
    for effort in ("none", "low"):
        model = factory.build_supervisor(harness="deepagents", model=binding.model, reasoning_effort=effort,
            request_timeout_seconds=120, max_output_tokens=8192, max_input_chars=200000,
            context_window_policy=ContextWindowPolicy(128000, 8192, 2048, 108800, 88320))
        text = []
        model.run_agent("Call add exactly once, then answer the sum.", thread_id="verify-" + effort,
            message_id="turn", user_message="Calculate 17 + 25 using add.", history=[], tools=[tool],
            handle_text=text.append, max_model_calls=5)
        answers.append({"requested_effort": effort, "answer": "".join(text)})
        model.discard_turn("verify-" + effort, "turn")
finally:
    gateway.close()
(output / "answers.json").write_text(json.dumps(answers, indent=2))
print(json.dumps(answers))
