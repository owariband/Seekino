"""Real topic collection. Credentials and OpenCLI command are supplied by the host."""
import argparse
from dataclasses import asdict
import json
import logging
import os
from pathlib import Path
import sys
from threading import Event
from time import monotonic

import yaml

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from server.desktop.host import enforce_single_process
enforce_single_process()
from server.desktop.app import Application
from server.service.chat_tools import ChatTools

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=["chat", "mcp"])
parser.add_argument("--output", type=Path, required=True)
parser.add_argument("--max-duration-seconds", type=int, default=60)
parser.add_argument("--chat-model", choices=["inherit", "deepseek-flash"], default="inherit")
parser.add_argument("--reasoning-effort", choices=["none", "low", "high", "max"], default="none")
parser.add_argument("--question")
parser.add_argument("--existing-library", type=Path)
parser.add_argument("--thread-id", default="")
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
library = args.existing_library or args.output / "library"
library.mkdir(exist_ok=True)
if args.existing_library:
    document = yaml.safe_load((library / "models.yaml").read_text())
else:
    document = yaml.safe_load((ROOT / "deploy/cloud/models.example.yaml").read_text())
    document["models"]["vision"]["reasoning_effort"] = args.reasoning_effort
    document["models"]["embedding"]["model"] = "doubao-embedding-vision-251215"
    (library / "models.yaml").write_text(yaml.safe_dump(document, allow_unicode=True, sort_keys=False))
keys = {name: os.environ[name] for name in ("ARK_API_KEY", "DEEPSEEK_API_KEY") if name in os.environ}
if args.chat_model != "inherit":
    from server.desktop.watch_settings import save_watch, watch_credentials
    source = document["model_sources"]["deepseek_api"]
    form = {"protocol": "openai_chat", "baseUrl": source["base_url"], "auth": "key", "model": args.chat_model}
    keys[watch_credentials(form)["credentialName"]] = keys[source["api_key_env"]]
    save_watch(library, form, keys)
question = (f"请从 B站找两段适合零基础理解 Python if 条件判断的短视频，每段不超过 {args.max_duration_seconds} 秒，"
            "组成互补的入门系列。自行挑选并下载导入到新系列「Python 条件判断入门」，"
            "跟进到解析和索引完成，最后核验库内内容，给出来源和选择依据。")
question = args.question or question
report = {"mode": args.mode, "question": question, "events": []}
report["library"] = str(library.resolve())
report["continued_thread"] = args.thread_id or None
report["models"] = document["models"]
report["chat_model"] = args.chat_model
started = monotonic()


def record(kind, **values):
    row = {"kind": kind, "elapsed_s": round(monotonic() - started, 3), **values}
    report["events"].append(row)
    serialized = json.dumps(report, ensure_ascii=False, indent=2, default=str)
    for key in keys.values():
        serialized = serialized.replace(key, "<redacted>")
    (args.output / "report.json").write_text(serialized)
    summary = json.dumps({k: v for k, v in row.items() if k not in {"result", "text"}}, ensure_ascii=False, default=str)
    for key in keys.values():
        summary = summary.replace(key, "<redacted>")
    print(summary[:1800], flush=True)


original_invoke = ChatTools.invoke


def invoke(self, name, arguments, context):
    record("tool_start", name=name, arguments=arguments)
    result = original_invoke(self, name, arguments, context)
    record("tool_end", name=name, success=result.success, result=result.payload)
    return result


ChatTools.invoke = invoke
from gateway.agent_model.deepagents import _GatewayChatModel
original_generate = _GatewayChatModel._generate


def generate(self, *params, **kwargs):
    result = original_generate(self, *params, **kwargs)
    for item in result.generations:
        record("model_usage", usage=item.message.usage_metadata,
               tools=[call["name"] for call in item.message.tool_calls])
    return result


_GatewayChatModel._generate = generate
from gateway.agent_model.factory import AgentModelFactory
original_controls = AgentModelFactory._controls


def controls(self, **kwargs):
    values = original_controls(self, **kwargs)
    record("effective_controls", model=kwargs["model"], max_output_tokens=values["max_output_tokens"],
           context=asdict(values["context_window_policy"]))
    return values


AgentModelFactory._controls = controls

from gateway.ark import agent as ark
original_request = ark.request_chat_completion


def request(*params, **kwargs):
    # Only log controls and opaque-state lengths; never record provider reasoning.
    record("ark_request", model=kwargs["model"], thinking=kwargs.get("extra_body", {}).get("thinking"),
           reasoning_effort=kwargs.get("reasoning_effort"), max_completion_tokens=kwargs.get("max_completion_tokens"),
           assistant_state_replayed=any(m.get("encrypted_content") for m in kwargs["messages"]))
    result = original_request(*params, **kwargs)
    message = result.choices[0].message
    record("ark_response", reasoning_chars=len(getattr(message, "reasoning_content", None) or ""),
           encrypted_chars=len(getattr(message, "encrypted_content", None) or ""),
           usage=result.usage.model_dump() if result.usage else None)
    return result


ark.request_chat_completion = request

from server.desktop import watch_conversation
original_provider_message = watch_conversation._provider_message


def diagnose(error):
    causes, current = [], error
    while current is not None and len(causes) < 5:
        causes.append({"type": type(current).__name__, "message": str(current)[:800]})
        current = current.__cause__
    record("failure", causes=causes)
    return original_provider_message(error)


watch_conversation._provider_message = diagnose


class Trace(logging.Handler):
    def emit(self, row):
        message = row.getMessage()
        if "agent_tool_completed" in message:
            record("tool_trace", message=message[:1800])


logger = logging.getLogger("agent.chat.common.tool")
logger.setLevel(logging.INFO)
logger.addHandler(Trace())
app = Application(library, keys, **({"mcp_port": 0} if args.mode == "mcp" else {}))
try:
    record("started", mode=args.mode)
    if args.mode == "chat":
        report["answer"] = app.call("askLibrary", {"question": question, "seriesIDs": [], "threadID": args.thread_id})
        record("turn_end", failed=bool(report["answer"].get("watchFailure")), text=report["answer"].get("text"))
    else:
        record("mcp_ready", endpoint_file=str(app._mcp.path))
        while not (args.output / "stop").exists():
            Event().wait(.5)
    report["series"] = app.call("seriesList", {})
    report["tasks"] = app.call("tasks", {})
    if args.mode == "chat":
        sources = report["answer"].get("watch", {}).get("messages", [{}])[-1].get("sources", [])
        report["sources"] = [asdict(app.library.open_result(source["sourceRef"])) for source in sources]
    record("verified", series_count=len(report["series"]), statuses=[task["status"] for task in report["tasks"]])
finally:
    app.call("close", {})
    record("closed")
