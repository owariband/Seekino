"""Reopen a completed acceptance library and verify bounded results over real MCP."""
import argparse
import json
import os
from pathlib import Path
import sys

import httpx

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from server.desktop.host import enforce_single_process
enforce_single_process()
from server.desktop.app import Application

parser = argparse.ArgumentParser()
parser.add_argument("run", type=Path)
args = parser.parse_args()
keys = {name: os.environ[name] for name in ("ARK_API_KEY", "DEEPSEEK_API_KEY") if name in os.environ}
app = Application(args.run / "library", keys, mcp_port=0)
pages, seen = [], []
try:
    with httpx.Client(trust_env=False, timeout=60, headers={
        "Authorization": "Bearer " + app._mcp.token,
        "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-06-18",
    }) as client:
        offset = 0
        while offset is not None:
            response = client.post(app._mcp.url, json={"jsonrpc": "2.0", "id": 1,
                "method": "tools/call", "params": {"name": "search_library", "arguments": {
                    "query": "if 条件判断 岔路口 真假 冒号", "top_k": 5, "offset": offset}}})
            response.raise_for_status()
            result = response.json()["result"]
            assert not result.get("isError"), result
            content = result["content"][0]["text"]
            data = json.loads(content)
            assert len(content.encode()) <= 16384
            pages.append({"offset": offset, "bytes": len(content.encode()), "hits": len(data["hits"]),
                          "total_hits": data["total_hits"], "next_offset": data["next_offset"]})
            seen.extend(hit["source_ref"] for hit in data["hits"])
            offset = data["next_offset"]
        assert len(seen) == len(set(seen)) == pages[0]["total_hits"]
finally:
    app.call("close", {})
(args.run / "retrieval-recheck.json").write_text(json.dumps(pages, indent=2))
print(json.dumps(pages))
