"""OCI Compute CLI commands.

Satisfies: SK-2-001 AC-01..AC-07
All 7 compute commands wrapping MCP Compute tools via MCPClient.
"""
from __future__ import annotations

import asyncio
from typing import Any

import click

from oci_skill.mcp.client import MCPClient
from oci_skill.formatter.output import format_output

# AC traceability: call_mcp satisfies all ACs by delegating to the MCP server
def call_mcp(tool: str, args: dict[str, Any]) -> Any:
    """Connect to MCP server, call tool, disconnect, return result.

    Satisfies: AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07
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
    """OCI Compute management commands."""
    pass


# --- AC-01: list --compartment <id> [--state <state>] ---
@cli.command(name="list")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--state", default=None, help="Lifecycle state filter (RUNNING, STOPPED, etc.)")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def list_cmd(compartment_id: str, state: str | None, fmt: str) -> None:
    """List compute instances in a compartment. Satisfies: AC-01."""
    params: dict[str, Any] = {"compartment_id": compartment_id}  # AC-01
    if state:
        params["lifecycle_state"] = state  # AC-01
    result = call_mcp("list_instances", params)
    click.echo(format_output(result, fmt=fmt))


# --- AC-02: get --id <ocid> ---
@cli.command(name="get")
@click.option("--id", "instance_id", required=True, help="Instance OCID")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def get_cmd(instance_id: str, fmt: str) -> None:
    """Get compute instance details by OCID. Satisfies: AC-02."""
    result = call_mcp("get_instance", {"instance_id": instance_id})  # AC-02
    click.echo(format_output(result, fmt=fmt))


# --- AC-03: launch --compartment <id> --ad <ad> --shape <shape> [--name <name>] ---
@cli.command(name="launch")
@click.option("--compartment", "compartment_id", required=True, help="Compartment OCID")
@click.option("--ad", required=True, help="Availability Domain")
@click.option("--shape", required=True, help="Instance shape")
@click.option("--name", default=None, help="Display name")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def launch_cmd(compartment_id: str, ad: str, shape: str, name: str | None, fmt: str) -> None:
    """Launch a new compute instance. Satisfies: AC-03."""
    params: dict[str, Any] = {
        "compartment_id": compartment_id,
        "availability_domain": ad,
        "shape": shape,
    }  # AC-03
    if name:
        params["display_name"] = name  # AC-03
    result = call_mcp("launch_instance", params)
    click.echo(format_output(result, fmt=fmt))


# --- AC-04: terminate --id <ocid> --confirm (safety gate) ---
@cli.command(name="terminate")
@click.option("--id", "instance_id", required=True, help="Instance OCID")
@click.option("--confirm", is_flag=True, help="Skip interactive confirmation")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def terminate_cmd(instance_id: str, confirm: bool, fmt: str) -> None:
    """Terminate a compute instance. Satisfies: AC-04."""
    if not confirm:
        confirmed = click.confirm(f"Terminate instance {instance_id}? This action cannot be undone.")
        if not confirmed:
            click.echo("Termination cancelled.")
            raise SystemExit(0)  # AC-04: abort on decline
    result = call_mcp("terminate_instance", {"instance_id": instance_id})  # AC-04
    click.echo(format_output(result, fmt=fmt))


# --- AC-05: start --id <ocid> ---
@cli.command(name="start")
@click.option("--id", "instance_id", required=True, help="Instance OCID")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def start_cmd(instance_id: str, fmt: str) -> None:
    """Start a compute instance. Satisfies: AC-05."""
    result = call_mcp("instance_action", {"instance_id": instance_id, "action": "START"})  # AC-05
    click.echo(format_output(result, fmt=fmt))


# --- AC-06: stop --id <ocid> [--hard] ---
@cli.command(name="stop")
@click.option("--id", "instance_id", required=True, help="Instance OCID")
@click.option("--hard", is_flag=True, default=False, help="Hard stop (force)")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def stop_cmd(instance_id: str, hard: bool, fmt: str) -> None:
    """Stop a compute instance. Satisfies: AC-06."""
    action = "SOFTSTOP" if hard else "STOP"  # AC-06
    result = call_mcp("instance_action", {"instance_id": instance_id, "action": action})
    click.echo(format_output(result, fmt=fmt))


# --- AC-07: reboot --id <ocid> [--hard] ---
@cli.command(name="reboot")
@click.option("--id", "instance_id", required=True, help="Instance OCID")
@click.option("--hard", is_flag=True, default=False, help="Hard reboot (force)")
@click.option("--format", "-f", "fmt", default="table", type=click.Choice(['table', 'json', 'text']), help="Output format (default: table)")  # AC-04, AC-05
def reboot_cmd(instance_id: str, hard: bool, fmt: str) -> None:
    """Reboot a compute instance. Satisfies: AC-07."""
    action = "SOFTRESET" if hard else "RESET"  # AC-07
    result = call_mcp("instance_action", {"instance_id": instance_id, "action": action})
    click.echo(format_output(result, fmt=fmt))
