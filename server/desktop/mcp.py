"""Run the local MCP transport beside the already-open native library."""
import json
import os
from pathlib import Path
import secrets
import socket
from tempfile import NamedTemporaryFile
from threading import Event, Thread
from time import monotonic

import uvicorn

from server.api.chat_mcp import create_chat_mcp_app
from server.config.agent import AgentServiceConfig
from server.constants.tenant import DEFAULT_LOCAL_TENANT_ID


class DesktopMCP:
    def __init__(self, application, port=0):
        if type(port) is not int or not 0 <= port <= 65535:
            raise ValueError("Desktop MCP port must be between 0 and 65535")
        self.token = secrets.token_urlsafe(32)
        self.path = Path(application._root) / "desktop-mcp.json"
        self.stopping = Event()
        inputs = {"tenant_id": DEFAULT_LOCAL_TENANT_ID, "series_ids": [], "extra_context": {"library_scope": "all"}}
        limits = AgentServiceConfig(**application.profile.config.agent_runtime)
        app = create_chat_mcp_app(lambda control: application.chat_tools(inputs, control, include_library_sources=True), token=self.token,
            maximum_result_bytes=limits.max_tool_result_bytes, stopping=self.stopping)
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.socket.bind(("127.0.0.1", port))
            self.port = self.socket.getsockname()[1]
            self.url = f"http://127.0.0.1:{self.port}/mcp"
            self.server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=self.port,
                log_level="warning", access_log=False, proxy_headers=False, loop="asyncio", http="h11",
                limit_concurrency=16, timeout_graceful_shutdown=60))
            self.thread = Thread(target=self.server.run, kwargs={"sockets": [self.socket]},
                                 name="SeekinoMCP", daemon=True)
            self.thread.start()
            deadline = monotonic() + 10
            while not self.server.started:
                if not self.thread.is_alive() or monotonic() >= deadline:
                    raise RuntimeError("Desktop MCP could not start")
                self.stopping.wait(.02)
            with NamedTemporaryFile(mode="w", dir=self.path.parent, prefix=".desktop-mcp-", delete=False) as stream:
                temporary = Path(stream.name)
                json.dump({"url": self.url, "bearer_token": self.token, "pid": os.getpid()}, stream)
            try:
                temporary.replace(self.path)
            finally:
                temporary.unlink(missing_ok=True)
        except BaseException:
            self.close()
            raise

    def close(self):
        self.stopping.set()
        if hasattr(self, "server"):
            self.server.should_exit = True
        if hasattr(self, "thread"):
            self.thread.join()
        self.socket.close()
        try:
            if json.loads(self.path.read_text()).get("bearer_token") == self.token:
                self.path.unlink()
        except (FileNotFoundError, ValueError):
            pass
