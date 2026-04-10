import pytest
from oci_skill.mcp.client import MCPClient

@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_connection_to_dev_server():
    """AC-10: actual connection to local dev MCP server."""
    client = MCPClient(
        server_url="https://localhost:8080/mcp",
        client_cert_path="/a0/usr/workdir/oci-mcp-service/certs/dev/client.crt",
        client_key_path="/a0/usr/workdir/oci-mcp-service/certs/dev/client.key",
        ca_cert_path="/a0/usr/workdir/oci-mcp-service/certs/dev/ca.crt",
    )
    try:
        await client.connect()
        assert (await client.health_check())["connected"] is True
        assert isinstance(await client.list_tools(), list)
    finally:
        await client.disconnect()
