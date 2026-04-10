"""FastMCP 2.0 HTTP+SSE client with mTLS support.

Satisfies: AC-01 (MCPClient class), AC-02 (mTLS SSL context),
           AC-03 (connect/disconnect), AC-04 (call_tool),
           AC-05 (list_tools), AC-06 (health_check)
ADR-002: FastMCP 2.0 client (mcp SDK 1.27+)
ADR-003: HTTP+SSE transport with mTLS
ADR-008: Python 3.11+ async/await syntax
"""
from __future__ import annotations
import ssl
from typing import Any
import httpx
from mcp import ClientSession
from mcp.client.sse import sse_client
from mcp.shared._httpx_utils import McpHttpClientFactory
from ..config.settings import SkillSettings, settings


class MCPClient:
    """FastMCP 2.0 HTTP+SSE client with mTLS support.

    Lifecycle: connect() -> call_tool()/list_tools()/health_check() -> disconnect()
    Satisfies: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06
    """

    def __init__(
        self,
        server_url: str | None = None,
        client_cert_path: str | None = None,
        client_key_path: str | None = None,
        ca_cert_path: str | None = None,
        config: SkillSettings | None = None,
    ):
        _cfg = config or settings
        # AC-01: configurable URL - explicit arg -> settings fallback
        self.server_url = server_url or (_cfg.mcp_endpoint.rstrip("/") + _cfg.mcp_path)
        self.client_cert = client_cert_path or _cfg.mtls_cert_file
        self.client_key = client_key_path or _cfg.mtls_key_file
        self.ca_cert = ca_cert_path or _cfg.mtls_ca_file
        self._timeout = float(getattr(_cfg, "mcp_timeout", 30))
        self._session: ClientSession | None = None
        self._sse_ctx = None

    def _create_ssl_context(self) -> ssl.SSLContext:
        """Create mTLS SSL context. Satisfies: AC-02."""
        # AC-02: PROTOCOL_TLS_CLIENT enforces hostname + cert verification
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED  # AC-02: require server cert
        ctx.load_cert_chain(certfile=self.client_cert, keyfile=self.client_key)  # AC-02
        ctx.load_verify_locations(cafile=self.ca_cert)  # AC-02
        return ctx

    def _make_httpx_factory(self, ssl_context: ssl.SSLContext) -> McpHttpClientFactory:
        """Return McpHttpClientFactory injecting mTLS ssl_context.

        mcp 1.27+ McpHttpClientFactory:
          Callable[(headers, timeout, auth)] -> httpx.AsyncClient
        sse_client calls: async with httpx_client_factory(headers, timeout) as client:
        httpx.AsyncClient is an async context manager (__aenter__ returns self).
        Satisfies: AC-02
        """
        def factory(
            headers: dict[str, str] | None,
            timeout: httpx.Timeout | None,
            auth: httpx.Auth | None = None,
        ) -> httpx.AsyncClient:
            return httpx.AsyncClient(  # AC-02: inject mTLS context
                headers=headers or {},
                timeout=timeout,
                verify=ssl_context,
                auth=auth,
            )
        return factory  # type: ignore[return-value]

    async def connect(self) -> None:
        """Establish connection to MCP server. Satisfies: AC-03."""
        ssl_ctx = self._create_ssl_context()
        httpx_factory = self._make_httpx_factory(ssl_ctx)
        # AC-03: create SSE transport asynccontextmanager
        self._sse_ctx = sse_client(
            url=self.server_url,
            timeout=self._timeout,
            httpx_client_factory=httpx_factory,
        )
        read_stream, write_stream = await self._sse_ctx.__aenter__()  # AC-03
        self._session = ClientSession(read_stream, write_stream)
        await self._session.__aenter__()  # AC-03
        await self._session.initialize()  # AC-03

    async def disconnect(self) -> None:
        """Close connection to MCP server. Satisfies: AC-03."""
        if self._session is not None:
            try:
                await self._session.__aexit__(None, None, None)
            finally:
                self._session = None
        if self._sse_ctx is not None:
            try:
                await self._sse_ctx.__aexit__(None, None, None)
            finally:
                self._sse_ctx = None

    async def call_tool(self, tool_name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Call a tool on the MCP server. Satisfies: AC-04."""
        if self._session is None:  # AC-04: guard
            raise RuntimeError("Not connected to MCP server. Call connect() first.")
        return await self._session.call_tool(name=tool_name, arguments=arguments or {})

    async def list_tools(self) -> list:
        """List available tools on the MCP server. Satisfies: AC-05."""
        if self._session is None:  # AC-05: guard
            raise RuntimeError("Not connected.")
        response = await self._session.list_tools()
        return response.tools if hasattr(response, "tools") else response  # AC-05

    async def health_check(self) -> dict:
        """Check server health via MCP ping. Satisfies: AC-06."""
        if self._session is None:  # AC-06: guard
            raise RuntimeError("Not connected.")
        try:
            await self._session.send_ping()
            return {"status": "healthy", "connected": True}  # AC-06
        except Exception as exc:
            return {"status": "unhealthy", "connected": False, "error": str(exc)}  # AC-06
