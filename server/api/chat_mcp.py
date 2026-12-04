"""Expose an existing Agent tool provider through the MCP protocol."""
from contextlib import asynccontextmanager
import asyncio
from ipaddress import ip_address
import secrets
from threading import Event

from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from agent.chat.common.state import ExecutionControl
from agent.utils.tool_output import bounded_json


class _LocalCredential:
    def __init__(self, app, *, token):
        self.app, self.token = app, token

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        headers = scope["headers"]
        credentials = [value for key, value in headers if key.lower() == b"authorization"]
        try:
            local = ip_address(scope["client"][0]).is_loopback
        except (ValueError, TypeError, KeyError):
            local = False
        if (not local or any(key.lower() in {b"origin", b"forwarded"} or key.lower().startswith(b"x-forwarded-")
                             for key, _ in headers)):
            return await JSONResponse({"error": "LOCAL_CLIENT_REQUIRED"}, status_code=403)(scope, receive, send)
        if len(credentials) != 1 or not secrets.compare_digest(credentials[0], b"Bearer " + self.token.encode()):
            return await JSONResponse({"error": "INVALID_CREDENTIAL"}, status_code=401)(scope, receive, send)
        await self.app(scope, receive, send)


class _Transport:
    def __init__(self, manager):
        self.manager = manager

    async def __call__(self, scope, receive, send):
        await self.manager.handle_request(scope, receive, send)


def create_chat_mcp_app(tool_provider, *, token, maximum_result_bytes, stopping=None):
    """The host owns tools and shutdown; requests never choose user/tenant identity."""
    if not isinstance(token, str) or len(token) < 32 or not token.isascii():
        raise ValueError("MCP requires a random local credential")
    stopping = stopping or Event()

    async def list_tools(_context, _params):
        control = ExecutionControl(None, stopping)
        control.check()
        tools = tool_provider(control)
        return types.ListToolsResult(tools=[types.Tool(name=tool.name, description=tool.description,
            input_schema=tool.args_schema.model_json_schema()) for tool in tools])

    async def call_tool(_context, params):
        cancelled = Event()

        def execute():
            if stopping.is_set():
                raise RuntimeError("MCP is stopping")
            tools = {tool.name: tool for tool in tool_provider(ExecutionControl(None, cancelled))}
            tool = tools.get(params.name)
            if tool is None:
                return types.CallToolResult(content=[types.TextContent(type="text", text="UNKNOWN_TOOL")], is_error=True)
            result = tool.execute(**(params.arguments or {}))
            content = bounded_json(result.payload, maximum_result_bytes)
            return types.CallToolResult(content=[types.TextContent(type="text", text=content)], is_error=not result.success)

        task = asyncio.create_task(asyncio.to_thread(execute))
        try:
            return await asyncio.shield(task)
        except asyncio.CancelledError:
            cancelled.set()
            # Finish cooperative cancellation before the library can be closed.
            try:
                await task
            except Exception:
                pass
            raise
        except Exception:
            return types.CallToolResult(content=[types.TextContent(type="text", text="TOOL_FAILED: The operation could not complete.")], is_error=True)
        finally:
            cancelled.set()

    server = Server("seekino-desktop", on_list_tools=list_tools, on_call_tool=call_tool,
        instructions="Operate the open Seekino Desktop library. Research and compare candidate content with OpenCLI, "
        "create a series and import selected public Bilibili videos when requested. Follow real download and parse "
        "statuses to completion with bounded waits; receipts are not completion. Search indexed content and resolve "
        "source_ref to verify original files. Times are integer milliseconds. Missing evidence is not a quality judgment.")
    manager = StreamableHTTPSessionManager(server, json_response=True, stateless=True,
        max_request_body_size=65536, security_settings=TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=["127.0.0.1", "127.0.0.1:*", "localhost", "localhost:*"], allowed_origins=[]))

    @asynccontextmanager
    async def lifespan(_app):
        async with manager.run():
            yield

    app = Starlette(routes=[Route("/mcp", endpoint=_Transport(manager), methods=["GET", "POST", "DELETE"])],
                    lifespan=lifespan)
    app.add_middleware(_LocalCredential, token=token)
    return app
