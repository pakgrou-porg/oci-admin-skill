import ssl
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock, patch
import pytest
from oci_skill.config.settings import SkillSettings
from oci_skill.mcp.client import MCPClient
from oci_skill.session.context import MCPSession


def _ms():
    m = AsyncMock()
    m.__aenter__ = AsyncMock(return_value=m)
    m.__aexit__ = AsyncMock(return_value=False)
    m.initialize = AsyncMock()
    m.call_tool = AsyncMock()
    m.list_tools = AsyncMock()
    m.ping = AsyncMock()
    return m

def _fake_sse(r, w):
    @asynccontextmanager
    async def _f(*a, **k): yield (r, w)
    return _f

def _cfg(**kw):
    d = dict(mcp_endpoint="https://t.example.com", mcp_path="/mcp",
             mtls_cert_file="/f/c.crt", mtls_key_file="/f/c.key",
             mtls_ca_file="/f/ca.crt", mtls_enabled=True)
    d.update(kw)
    return SkillSettings(**d)

def _c(**kw): return MCPClient(config=_cfg(**kw))


class TestMCPClient:

    def test_explicit_args_override(self):
        c = MCPClient(server_url="https://x:9/mcp", client_cert_path="/a",
                      client_key_path="/b", ca_cert_path="/ca")
        assert c.server_url == "https://x:9/mcp"  # AC-01
        assert c.client_cert == "/a"               # AC-01

    def test_url_from_endpoint_and_path(self):
        c = MCPClient(config=_cfg(mcp_endpoint="https://s:8080", mcp_path="/mcp"))
        assert c.server_url == "https://s:8080/mcp"  # AC-01

    def test_cert_paths_from_settings(self):
        c = MCPClient(config=_cfg(mtls_cert_file="/s/c", mtls_key_file="/s/k", mtls_ca_file="/s/ca"))
        assert c.client_cert == "/s/c" and c.client_key == "/s/k" and c.ca_cert == "/s/ca"  # AC-01

    def test_initial_session_none(self):
        c = _c()
        assert c._session is None and c._sse_ctx is None  # AC-01

    def test_trailing_slash_stripped(self):
        c = MCPClient(config=_cfg(mcp_endpoint="https://h/", mcp_path="/mcp"))
        assert c.server_url == "https://h/mcp"  # AC-01

    def test_ssl_context_type(self):
        c = _c()
        with patch.object(ssl.SSLContext, "load_cert_chain"),              patch.object(ssl.SSLContext, "load_verify_locations"):
            assert isinstance(c._create_ssl_context(), ssl.SSLContext)  # AC-02

    def test_ssl_cert_required(self):
        c = _c()
        with patch.object(ssl.SSLContext, "load_cert_chain"),              patch.object(ssl.SSLContext, "load_verify_locations"):
            assert c._create_ssl_context().verify_mode == ssl.CERT_REQUIRED  # AC-02

    def test_ssl_check_hostname(self):
        c = _c()
        with patch.object(ssl.SSLContext, "load_cert_chain"),              patch.object(ssl.SSLContext, "load_verify_locations"):
            assert c._create_ssl_context().check_hostname is True  # AC-02

    def test_ssl_cert_chain_called(self):
        c = MCPClient(client_cert_path="/t/c", client_key_path="/t/k",
                      ca_cert_path="/t/ca", server_url="https://x/mcp")
        with patch.object(ssl.SSLContext, "load_cert_chain") as m,              patch.object(ssl.SSLContext, "load_verify_locations"):
            c._create_ssl_context()
        m.assert_called_once_with(certfile="/t/c", keyfile="/t/k")  # AC-02

    def test_ssl_ca_loaded(self):
        c = MCPClient(client_cert_path="/t/c", client_key_path="/t/k",
                      ca_cert_path="/t/ca", server_url="https://x/mcp")
        with patch.object(ssl.SSLContext, "load_cert_chain"),              patch.object(ssl.SSLContext, "load_verify_locations") as m:
            c._create_ssl_context()
        m.assert_called_once_with(cafile="/t/ca")  # AC-02

    def test_httpx_factory_returns_async_client(self):
        import httpx
        c = _c()
        result = c._make_httpx_factory(MagicMock(spec=ssl.SSLContext))(None, None)
        assert isinstance(result, httpx.AsyncClient) and hasattr(result, "__aenter__")  # AC-02

    async def test_connect_sets_session(self):
        c = _c()
        ms = _ms()
        with patch("oci_skill.mcp.client.sse_client", _fake_sse(AsyncMock(), AsyncMock())),              patch("oci_skill.mcp.client.ClientSession", return_value=ms),              patch.object(c, "_create_ssl_context", return_value=MagicMock()):
            await c.connect()
        assert c._session is ms and ms.initialize.call_count == 1  # AC-03

    async def test_connect_url_passed_to_sse(self):
        c = MCPClient(config=_cfg(mcp_endpoint="https://srv", mcp_path="/mcp"))
        ms, cap = _ms(), {}
        @asynccontextmanager
        async def _cap(url, **k): cap["url"] = url; yield (AsyncMock(), AsyncMock())
        with patch("oci_skill.mcp.client.sse_client", _cap),              patch("oci_skill.mcp.client.ClientSession", return_value=ms),              patch.object(c, "_create_ssl_context", return_value=MagicMock()):
            await c.connect()
        assert cap["url"] == "https://srv/mcp"  # AC-03

    async def test_disconnect_clears_state(self):
        c = _c()
        ms = _ms()
        with patch("oci_skill.mcp.client.sse_client", _fake_sse(AsyncMock(), AsyncMock())),              patch("oci_skill.mcp.client.ClientSession", return_value=ms),              patch.object(c, "_create_ssl_context", return_value=MagicMock()):
            await c.connect()
            await c.disconnect()
        assert c._session is None and c._sse_ctx is None  # AC-03

    async def test_disconnect_safe_when_not_connected(self):
        await _c().disconnect()  # AC-03: must not raise

    async def test_call_tool_delegates(self):
        c = _c()
        ms = _ms()
        ms.call_tool.return_value = {"r": "ok"}  # AC-04
        c._session = ms
        result = await c.call_tool("list_instances", {"comp": "c1"})
        ms.call_tool.assert_called_once_with(name="list_instances", arguments={"comp": "c1"})  # AC-04
        assert result == {"r": "ok"}  # AC-04

    async def test_call_tool_default_empty_args(self):
        c = _c()
        ms = _ms()
        ms.call_tool.return_value = {}
        c._session = ms
        await c.call_tool("ping")
        ms.call_tool.assert_called_once_with(name="ping", arguments={})  # AC-04

    async def test_call_tool_raises_not_connected(self):
        with pytest.raises(RuntimeError, match="Not connected"):  # AC-04
            await _c().call_tool("t")

    async def test_list_tools_unwraps_tools_attr(self):
        c = _c()
        ms = _ms()
        resp = MagicMock()
        resp.tools = ["a", "b"]
        ms.list_tools.return_value = resp  # AC-05
        c._session = ms
        assert await c.list_tools() == ["a", "b"]  # AC-05

    async def test_list_tools_raw_fallback(self):
        c = _c()
        ms = _ms()
        ms.list_tools.return_value = ["raw"]  # AC-05
        c._session = ms
        assert await c.list_tools() == ["raw"]  # AC-05

    async def test_list_tools_raises_not_connected(self):
        with pytest.raises(RuntimeError, match="Not connected"):  # AC-05
            await _c().list_tools()

    async def test_health_check_healthy(self):
        c = _c()
        ms = _ms()
        ms.ping.return_value = None
        c._session = ms
        assert await c.health_check() == {"status": "healthy", "connected": True}  # AC-06

    async def test_health_check_unhealthy(self):
        c = _c()
        ms = _ms()
        ms.send_ping.side_effect = ConnectionError("refused")  # AC-06
        c._session = ms
        r = await c.health_check()
        assert r["status"] == "unhealthy" and r["connected"] is False and "refused" in r["error"]  # AC-06

    async def test_health_check_raises_not_connected(self):
        with pytest.raises(RuntimeError, match="Not connected"):  # AC-06
            await _c().health_check()


class TestMCPSession:

    def test_connected_false_initially(self):
        assert MCPSession(client=MagicMock()).connected is False  # AC-07

    def test_connected_reflects_flag(self):
        s = MCPSession(client=MagicMock())
        s._connected = True
        assert s.connected is True  # AC-07

    def test_default_creates_mcpclient(self):
        assert isinstance(MCPSession().client, MCPClient)  # AC-07

    def test_injected_client_stored(self):
        mc = MagicMock()
        assert MCPSession(client=mc).client is mc  # AC-07

    async def test_connect_delegates(self):
        mc = MagicMock(); mc.connect = AsyncMock()
        s = MCPSession(client=mc)
        await s.connect()
        mc.connect.assert_called_once()  # AC-07
        assert s.connected is True       # AC-07

    async def test_disconnect_delegates(self):
        mc = MagicMock(); mc.disconnect = AsyncMock()
        s = MCPSession(client=mc)
        s._connected = True
        await s.disconnect()
        mc.disconnect.assert_called_once()  # AC-07
        assert s.connected is False          # AC-07

    async def test_session_cm_lifecycle(self):
        mc = MagicMock(); mc.connect = AsyncMock(); mc.disconnect = AsyncMock()
        s = MCPSession(client=mc)
        async with s.session() as ctx:
            assert ctx is s and s.connected is True  # AC-07
        assert s.connected is False  # AC-07
        mc.connect.assert_called_once(); mc.disconnect.assert_called_once()  # AC-07

    async def test_session_cm_disconnects_on_error(self):
        mc = MagicMock(); mc.connect = AsyncMock(); mc.disconnect = AsyncMock()
        s = MCPSession(client=mc)
        with pytest.raises(ValueError):
            async with s.session(): raise ValueError("boom")
        mc.disconnect.assert_called_once()  # AC-07

    async def test_call_tool_lazy_connect(self):
        mc = MagicMock(); mc.connect = AsyncMock(); mc.call_tool = AsyncMock(return_value="r")
        s = MCPSession(client=mc)
        assert await s.call_tool("t", {"k": 1}) == "r"  # AC-07
        mc.connect.assert_called_once()  # AC-07

    async def test_call_tool_no_reconnect(self):
        mc = MagicMock(); mc.connect = AsyncMock(); mc.call_tool = AsyncMock(return_value="ok")
        s = MCPSession(client=mc)
        s._connected = True
        await s.call_tool("t")
        mc.connect.assert_not_called()  # AC-07


class TestSkillSettings:

    def test_default_mcp_endpoint(self):
        assert SkillSettings().mcp_endpoint == "http://localhost:8080"  # AC-08

    def test_default_mcp_path(self):
        assert SkillSettings().mcp_path == "/mcp"  # AC-08

    def test_default_mcp_timeout(self):
        assert SkillSettings().mcp_timeout == 30  # AC-08

    def test_env_override(self, monkeypatch):
        monkeypatch.setenv("OCI_SKILL_MCP_ENDPOINT", "https://override.example.com")
        assert SkillSettings().mcp_endpoint == "https://override.example.com"  # AC-08

    def test_default_output_mode(self):
        assert SkillSettings().output_mode == "table"  # AC-08
