"""OCI Network CLI commands.

Satisfies: SK-2-002 AC-01..AC-05
All 6 network commands (VCN, Subnet, Gateway) wrapping MCP Network tools via MCPClient.
"""
from __future__ import annotations

import asyncio
from typing import Any

import click

from oci_skill.mcp.client import MCPClient
from oci_skill.formatter.output import format_output


def call_mcp(tool: str, args: dict[str, Any]) -> Any:
    """Connect to MCP server, call tool, disconnect, return result.

    Satisfies: AC-01, AC-02, AC-03, AC-04, AC-05
    """
    async def _run() -> Any:
        c = MCPClient()
        await c.connect()
        try:
            r = await c.call_tool(tool, args)
            return r
        finally:
            await c.disconnect()
    return asyncio.run(_run())


@click.group()
def cli() -> None:
    """OCI Network management commands."""
    pass


# --- AC-01: vcn-list --compartment <id> [--name <name>] ---
@cli.command(name="vcn-list")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--name", "display_name", default=None, help="Display name filter")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")
def vcn_list_cmd(compartment_id: str, display_name: str | None, fmt: str) -> None:
    """List VCNs in a compartment. Satisfies: AC-01."""
    params: dict[str, Any] = {"compartment_id": compartment_id}  # AC-01
    if display_name:
        params["display_name"] = display_name  # AC-01
    result = call_mcp("oci_list_vcns", params)
    click.echo(format_output(result, fmt=fmt))

# --- AC-01: vcn-create --compartment <id> --cidr <cidr> --name <name> ---
@cli.command(name="vcn-create")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--cidr", required=True, help="CIDR block (e.g. 10.0.0.0/16)")
@click.option("--name", "display_name", required=True, help="VCN display name")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")
def vcn_create_cmd(compartment_id: str, cidr: str, display_name: str, fmt: str) -> None:
    """Create a new VCN. Satisfies: AC-01."""
    result = call_mcp("oci_create_vcn", {  # AC-01
        "compartment_id": compartment_id,
        "cidr_blocks": [cidr],
        "display_name": display_name,
    })
    click.echo(format_output(result, fmt=fmt))


# --- AC-02: vcn-delete --id <id> --confirm (safety gate) ---
@cli.command(name="vcn-delete")
@click.option("--id", "vcn_id", required=True, help="VCN OCID")
@click.option("--confirm", is_flag=True, help="Skip interactive confirmation")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")
def vcn_delete_cmd(vcn_id: str, confirm: bool, fmt: str) -> None:
    """Delete a VCN. Satisfies: AC-02."""
    if not confirm:
        confirmed = click.confirm(f"Delete VCN {vcn_id}? This action cannot be undone.")
        if not confirmed:
            click.echo("Deletion cancelled.")
            raise SystemExit(0)  # AC-02: abort on decline
    result = call_mcp("oci_delete_vcn", {"vcn_id": vcn_id, "confirm": True})  # AC-02
    click.echo(format_output(result, fmt=fmt))


# --- AC-01: subnet-list [--vcn <vcn_id>] ---
@cli.command(name="subnet-list")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--vcn", "vcn_id", default=None, help="VCN OCID filter")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")
def subnet_list_cmd(compartment_id: str, vcn_id: str | None, fmt: str) -> None:
    """List subnets. Optionally filter by VCN. Satisfies: AC-01."""
    params: dict[str, Any] = {"compartment_id": compartment_id}  # AC-01
    if vcn_id:
        params["vcn_id"] = vcn_id  # AC-01
    result = call_mcp("oci_list_subnets", params)
    click.echo(format_output(result, fmt=fmt))


# --- AC-01: subnet-create --vcn <vcn_id> --cidr <cidr> ---
@cli.command(name="subnet-create")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--vcn", "vcn_id", required=True, help="VCN OCID")
@click.option("--cidr", required=True, help="CIDR block")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")
def subnet_create_cmd(compartment_id: str, vcn_id: str, cidr: str, fmt: str) -> None:
    """Create a new subnet. Satisfies: AC-01."""
    result = call_mcp("oci_create_subnet", {  # AC-01
        "compartment_id": compartment_id,
        "vcn_id": vcn_id,
        "cidr_block": cidr,
    })
    click.echo(format_output(result, fmt=fmt))


# --- AC-01: gateways-list --vcn <vcn_id> ---
@cli.command(name="gateways-list")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--vcn", "vcn_id", default=None, help="VCN OCID filter")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")
def gateways_list_cmd(compartment_id: str, vcn_id: str | None, fmt: str) -> None:
    """List gateways (Internet, NAT, Service). Satisfies: AC-01."""
    params: dict[str, Any] = {"compartment_id": compartment_id}  # AC-01
    if vcn_id:
        params["vcn_id"] = vcn_id  # AC-01
    result = call_mcp("oci_list_gateways", params)
    click.echo(format_output(result, fmt=fmt))
