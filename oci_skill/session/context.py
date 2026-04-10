from __future__ import annotations
from contextlib import asynccontextmanager
from ..mcp.client import MCPClient


class MCPSession:
    """Context manager for MCP client sessions. Satisfies: AC-07."""

    def __init__(self, client=None):
        self.client = client or MCPClient()
        self._connected = False

    @property
    def connected(self):
        return self._connected

    async def connect(self):
        await self.client.connect()
        self._connected = True

    async def disconnect(self):
        await self.client.disconnect()
        self._connected = False

    @asynccontextmanager
    async def session(self):
        """Auto connect/disconnect context manager. AC-07."""
        try:
            await self.connect()
            yield self
        finally:
            await self.disconnect()

    async def call_tool(self, tool_name, arguments=None):
        """Call MCP tool with lazy connect. AC-07."""
        if not self._connected:
            await self.connect()
        return await self.client.call_tool(tool_name, arguments)
