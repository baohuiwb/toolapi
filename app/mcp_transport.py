"""MCP JSON-RPC over SSE + Streamable HTTP (no extra deps)."""
import asyncio
import json
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, Request, Response
from starlette.responses import StreamingResponse

from agent_catalog import mcp_prompt_get, mcp_prompts_list
from reference_data import mcp_resource_read, mcp_resources_list
from tool_registry import invoke_tool, mcp_tools_list

MCP_VERSION = "2024-11-05"
SERVER_NAME = "toolapi"
SERVER_VERSION = "2.0.0"

_sessions: Dict[str, asyncio.Queue] = {}


def _rpc_result(id_: Any, result: Any) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": id_, "result": result}


def _rpc_error(id_: Any, code: int, message: str) -> Dict[str, Any]:
    return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": message}}


def _text_content(data: Any) -> Dict[str, Any]:
    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=2)
    return {"content": [{"type": "text", "text": text}]}


def handle_jsonrpc(
    msg: Dict[str, Any],
    site: str,
    domain: str,
    headers: Optional[Dict[str, str]] = None,
    client_ip: str = "unknown",
    transport: str = "mcp",
) -> Dict[str, Any]:
    id_ = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "initialize":
        return _rpc_result(id_, {
            "protocolVersion": MCP_VERSION,
            "capabilities": {
                "tools": {"listChanged": False},
                "resources": {"subscribe": False, "listChanged": False},
                "prompts": {"listChanged": False},
            },
            "serverInfo": {"name": f"{SERVER_NAME}-{site}", "version": SERVER_VERSION},
        })

    if method == "notifications/initialized":
        return None

    if method == "ping":
        return _rpc_result(id_, {})

    if method == "tools/list":
        return _rpc_result(id_, {"tools": mcp_tools_list(site)})

    if method == "tools/call":
        name = params.get("name", "")
        arguments = params.get("arguments") or {}
        allowed = {t["name"] for t in mcp_tools_list(site)}
        if name not in allowed:
            return _rpc_error(id_, -32602, f"Tool not available on this host: {name}")
        from gateway import build_call_context, gate_tool_call, record_successful_call, resolve_client_ip

        ips = resolve_client_ip(headers or {}, client_ip)
        ok, err = gate_tool_call(ips["client_ip"], name)
        if not ok:
            return _rpc_result(
                id_,
                {"content": [{"type": "text", "text": err}], "isError": True},
            )
        try:
            result = invoke_tool(name, arguments)
            record_successful_call(
                name,
                build_call_context(
                    site=site,
                    tool_name=name,
                    transport=transport,
                    headers=headers,
                    direct_ip=client_ip,
                    path="/mcp tools/call",
                    argument_keys=list(arguments.keys()) if isinstance(arguments, dict) else [],
                ),
            )
            return _rpc_result(id_, _text_content(result))
        except Exception as e:
            return _rpc_result(id_, {
                "content": [{"type": "text", "text": str(e)}],
                "isError": True,
            })

    if method == "resources/list":
        return _rpc_result(id_, {"resources": mcp_resources_list()})

    if method == "resources/read":
        uri = params.get("uri", "")
        try:
            contents = mcp_resource_read(uri)
            return _rpc_result(id_, {"contents": [contents]})
        except ValueError as e:
            return _rpc_error(id_, -32602, str(e))

    if method == "prompts/list":
        return _rpc_result(id_, {"prompts": mcp_prompts_list()})

    if method == "prompts/get":
        name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            prompt = mcp_prompt_get(name, arguments)
            return _rpc_result(id_, prompt)
        except ValueError as e:
            return _rpc_error(id_, -32602, str(e))

    return _rpc_error(id_, -32601, f"Method not found: {method}")


def create_mcp_router(site: str, domain: str) -> APIRouter:
    router = APIRouter()

    @router.get("/sse")
    async def mcp_sse(request: Request):
        session_id = uuid.uuid4().hex
        queue: asyncio.Queue = asyncio.Queue()
        _sessions[session_id] = queue

        async def event_stream():
            endpoint = f"/message?sessionId={session_id}"
            yield f"event: endpoint\ndata: {endpoint}\n\n"
            try:
                while True:
                    if await request.is_disconnected():
                        break
                    try:
                        payload = await asyncio.wait_for(queue.get(), timeout=30.0)
                    except asyncio.TimeoutError:
                        yield ": keepalive\n\n"
                        continue
                    if payload is None:
                        break
                    data = json.dumps(payload, ensure_ascii=False)
                    yield f"event: message\ndata: {data}\n\n"
            finally:
                _sessions.pop(session_id, None)

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    @router.post("/message")
    async def mcp_message(request: Request, sessionId: str = ""):
        session_id = sessionId or request.query_params.get("sessionId", "")
        queue = _sessions.get(session_id)
        if not queue:
            return Response(status_code=404, content="session not found")

        body = await request.json()
        headers = {k.lower(): v for k, v in request.headers.items()}
        client_ip = request.client.host if request.client else "unknown"

        if isinstance(body, list):
            for item in body:
                resp = handle_jsonrpc(item, site, domain, headers, client_ip, "mcp-sse")
                if resp is not None:
                    await queue.put(resp)
        else:
            resp = handle_jsonrpc(body, site, domain, headers, client_ip, "mcp-sse")
            if resp is not None:
                await queue.put(resp)
        return Response(status_code=202)

    @router.post("/mcp")
    async def mcp_streamable(request: Request):
        """Streamable HTTP: single POST JSON-RPC (stateless)."""
        body = await request.json()
        headers = {k.lower(): v for k, v in request.headers.items()}
        client_ip = request.client.host if request.client else "unknown"
        if isinstance(body, list):
            out = []
            for item in body:
                resp = handle_jsonrpc(item, site, domain, headers, client_ip, "mcp-http")
                if resp is not None:
                    out.append(resp)
            return out
        resp = handle_jsonrpc(body, site, domain, headers, client_ip, "mcp-http")
        if resp is None:
            return Response(status_code=204)
        return resp

    @router.get("/mcp")
    async def mcp_info():
        return {
            "name": f"toolapi-{site}",
            "protocol": "mcp",
            "transports": ["sse", "streamable-http"],
            "sse": "/sse",
            "message": "/message",
            "streamable_http": "/mcp",
            "tools_count": len(mcp_tools_list(site)),
            "resources_count": len(mcp_resources_list()),
        }

    return router
