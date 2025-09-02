from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import re
from urllib.parse import urlparse
from typing import Optional
from mcp_tools import take_screenshot, navigate_to, click_element, fill_field, read_text
from browser_manager import browser_manager, get_browser_manager

try:
    if os.getenv("DISABLE_GCLOUD_LOGGING") == "1":
        raise RuntimeError("GCloud logging disabled by env")
    from security_middleware import MCPSecurityLogger
    security_logger = MCPSecurityLogger()
except Exception:
    class _NoopLogger:
        def log_tool_execution(self, user_id, tool_name, params, result):
            pass
        def log_security_event(self, event_type, details):
            pass
    security_logger = _NoopLogger()

app = FastAPI(title="browser-use-mcp", version="0.1.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await browser_manager.start()

@app.on_event("shutdown")
async def shutdown_event():
    await browser_manager.stop()

ALLOWED_DOMAINS_REGEX = os.getenv("MCP_ALLOWED_DOMAINS", r".*")
_allowed_domains_pattern = re.compile(ALLOWED_DOMAINS_REGEX)


class ServerInfo(BaseModel):
    name: str
    version: str
    mcp: dict


@app.get("/")
async def root():
    return {"status": "ok"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/mcp/server-info", response_model=ServerInfo)
async def mcp_server_info():
    return ServerInfo(
        name="browser-use-mcp",
        version=os.getenv("SERVER_VERSION", "0.1.0"),
        mcp={
            "protocolVersion": "1.0",
            "capabilities": {
                "tools": True,
                "prompts": False,
                "resources": False,
            },
        },
    )


class ScreenshotRequest(BaseModel):
    url: str
    selector: Optional[str] = None
    full_page: bool = False


def _is_url_allowed(url: str) -> bool:
    hostname = urlparse(url).hostname or ""
    return bool(_allowed_domains_pattern.fullmatch(hostname) or _allowed_domains_pattern.match(hostname))


def _get_user_id_from_request(request: Request) -> str:
    return (
        request.headers.get("X-Goog-Authenticated-User-Email")
        or request.headers.get("X-User-Id")
        or "anonymous"
    )


@app.post("/mcp/tools/screenshot")
async def tool_screenshot(body: ScreenshotRequest, request: Request):
    try:
        if not _is_url_allowed(body.url):
            raise ValueError("URL not allowed by policy")
        result = await take_screenshot(body.url, body.selector, body.full_page)
        security_logger.log_tool_execution(
            user_id=_get_user_id_from_request(request),
            tool_name="screenshot",
            params=body.model_dump(),
            result=type("Res", (), {"success": True})(),
        )
        return {"tool": "screenshot", "ok": True, "result": result}
    except Exception as exc:
        security_logger.log_security_event("tool_error", {"tool": "screenshot", "error": str(exc)})
        raise HTTPException(status_code=400, detail=str(exc))


class NavigateRequest(BaseModel):
    url: str


@app.post("/mcp/tools/navigate")
async def tool_navigate(body: NavigateRequest, request: Request):
    try:
        if not _is_url_allowed(body.url):
            raise ValueError("URL not allowed by policy")
        result = await navigate_to(body.url)
        security_logger.log_tool_execution(
            user_id=_get_user_id_from_request(request),
            tool_name="navigate",
            params=body.model_dump(),
            result=type("Res", (), {"success": True})(),
        )
        return {"tool": "navigate", "ok": True, "result": result}
    except Exception as exc:
        security_logger.log_security_event("tool_error", {"tool": "navigate", "error": str(exc)})
        raise HTTPException(status_code=400, detail=str(exc))


class ClickRequest(BaseModel):
    url: str
    selector: str
    return_screenshot: bool = False


@app.post("/mcp/tools/click")
async def tool_click(body: ClickRequest, request: Request):
    try:
        if not _is_url_allowed(body.url):
            raise ValueError("URL not allowed by policy")
        result = await click_element(body.url, body.selector, body.return_screenshot)
        security_logger.log_tool_execution(
            user_id=_get_user_id_from_request(request),
            tool_name="click",
            params=body.model_dump(),
            result=type("Res", (), {"success": True})(),
        )
        return {"tool": "click", "ok": True, "result": result}
    except Exception as exc:
        security_logger.log_security_event("tool_error", {"tool": "click", "error": str(exc)})
        raise HTTPException(status_code=400, detail=str(exc))


class FillRequest(BaseModel):
    url: str
    selector: str
    text: str
    return_screenshot: bool = False


@app.post("/mcp/tools/fill")
async def tool_fill(body: FillRequest, request: Request):
    try:
        if not _is_url_allowed(body.url):
            raise ValueError("URL not allowed by policy")
        result = await fill_field(body.url, body.selector, body.text, body.return_screenshot)
        security_logger.log_tool_execution(
            user_id=_get_user_id_from_request(request),
            tool_name="fill",
            params=body.model_dump(),
            result=type("Res", (), {"success": True})(),
        )
        return {"tool": "fill", "ok": True, "result": result}
    except Exception as exc:
        security_logger.log_security_event("tool_error", {"tool": "fill", "error": str(exc)})
        raise HTTPException(status_code=400, detail=str(exc))


# Alias to support ADK config expecting 'form_fill'
@app.post("/mcp/tools/form_fill")
async def tool_form_fill(body: FillRequest, request: Request):
    return await tool_fill(body, request)


class ReadRequest(BaseModel):
    url: str
    selector: Optional[str] = None


@app.post("/mcp/tools/read")
async def tool_read(body: ReadRequest, request: Request):
    try:
        if not _is_url_allowed(body.url):
            raise ValueError("URL not allowed by policy")
        result = await read_text(body.url, body.selector)
        security_logger.log_tool_execution(
            user_id=_get_user_id_from_request(request),
            tool_name="read",
            params=body.model_dump(),
            result=type("Res", (), {"success": True})(),
        )
        return {"tool": "read", "ok": True, "result": result}
    except Exception as exc:
        security_logger.log_security_event("tool_error", {"tool": "read", "error": str(exc)})
        raise HTTPException(status_code=400, detail=str(exc))


# -------------------- MCP (FastMCP) server integration --------------------
try:
    from mcp.server.fastmcp.server import FastMCP
    from typing import Any, Sequence, Optional as _Optional

    # Create a FastMCP server instance
    fastmcp = FastMCP(
        name="browser-use-mcp",
        instructions="Browser automation tools via Playwright.",
        # Mount paths default:
        # streamable_http_path: '/mcp' (used by ADK streamable HTTP client)
        debug=bool(int(os.getenv("FASTMCP_DEBUG", "0"))),
        log_level=os.getenv("FASTMCP_LOG_LEVEL", "INFO"),
        transport_security=None,
    )

    # Domain allowlist reused for MCP tools
    def _ensure_allowed(url: str) -> None:
        if not _is_url_allowed(url):
            raise ValueError("URL not allowed by policy")

    @fastmcp.tool(name="navigate", description="Navigate to a URL and return final URL and title")
    async def mcp_navigate(url: str) -> dict[str, Any]:
        _ensure_allowed(url)
        return await navigate_to(url)

    @fastmcp.tool(name="screenshot", description="Capture a screenshot from a page or element selector")
    async def mcp_screenshot(url: str, selector: _Optional[str] = None, full_page: bool = False) -> dict[str, Any]:
        _ensure_allowed(url)
        return await take_screenshot(url, selector, full_page)

    @fastmcp.tool(name="click", description="Click an element located by a selector; optionally return a screenshot")
    async def mcp_click(url: str, selector: str, return_screenshot: bool = False) -> dict[str, Any]:
        _ensure_allowed(url)
        return await click_element(url, selector, return_screenshot)

    @fastmcp.tool(name="form_fill", description="Fill a field at selector with text; optionally return a screenshot")
    async def mcp_form_fill(url: str, selector: str, text: str, return_screenshot: bool = False) -> dict[str, Any]:
        _ensure_allowed(url)
        return await fill_field(url, selector, text, return_screenshot)

    @fastmcp.tool(name="read", description="Read visible text from a page or element selector")
    async def mcp_read(url: str, selector: _Optional[str] = None) -> dict[str, Any]:
        _ensure_allowed(url)
        return await read_text(url, selector)

    # Mount FastMCP's Streamable HTTP app under the FastAPI app so /mcp is served
    app.mount("/", fastmcp.streamable_http_app())
except Exception as _mcp_exc:
    # If FastMCP is unavailable locally, we keep REST endpoints working
    pass

