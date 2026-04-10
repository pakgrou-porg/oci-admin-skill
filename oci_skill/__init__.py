"""oci_skill — OCI Administrative SKILL for Agent Zero.

ADR-001: Dual-component SKILL + MCP Service architecture.
ADR-008: Python 3.11+ minimum.

This SKILL enables natural language OCI infrastructure operations
via the MCP (Model Context Protocol) service.
"""

from __future__ import annotations

__version__ = "0.1.0.dev1"  # AC-3: PEP 440 compliant sprint-1 version
__skill_name__ = "oci-admin"
__mcp_endpoint__ = "http://localhost:8080"
