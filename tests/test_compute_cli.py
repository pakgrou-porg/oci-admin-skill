"""Tests for CLI compute commands.

Satisfies: SK-2-001 AC-01..AC-07
All tests use CliRunner.invoke and mock call_mcp directly.
"""
from unittest.mock import patch
from click.testing import CliRunner
import pytest

from oci_skill.cli.compute import cli as compute_cli


def invoke(args, **kwargs):
    """Helper to invoke compute CLI."""
    runner = CliRunner()
    return runner.invoke(compute_cli, args, **kwargs)


class TestListCommand:
    """AC-01: list --compartment <id> [--state <state>]"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_list_minimal(self, mock_mcp):
        mock_mcp.return_value = {"data": []}
        r = invoke(["list", "--compartment", "comp-id"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("list_instances", {"compartment_id": "comp-id"})

    @patch("oci_skill.cli.compute.call_mcp")
    def test_list_with_state(self, mock_mcp):
        mock_mcp.return_value = {"data": []}
        r = invoke(["list", "--compartment", "comp-id", "--state", "RUNNING"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("list_instances", {
            "compartment_id": "comp-id", "lifecycle_state": "RUNNING",
        })

    @patch("oci_skill.cli.compute.call_mcp")
    def test_list_missing_compartment(self, mock_mcp):
        r = invoke(["list"])
        assert r.exit_code != 0  # AC-01: required option missing


class TestGetCommand:
    """AC-02: get --id <ocid>"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_get_instance(self, mock_mcp):
        mock_mcp.return_value = {"id": "ocid1...", "state": "RUNNING"}
        r = invoke(["get", "--id", "ocid1..."])
        assert r.exit_code == 0  # AC-02
        mock_mcp.assert_called_once_with("get_instance", {"instance_id": "ocid1..."})


class TestLaunchCommand:
    """AC-03: launch --compartment --ad --shape [--name]"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_launch_minimal(self, mock_mcp):
        mock_mcp.return_value = {"id": "new-id"}
        r = invoke(["launch", "--compartment", "comp", "--ad", "AD-1", "--shape", "VM.Standard"])
        assert r.exit_code == 0  # AC-03
        mock_mcp.assert_called_once_with("launch_instance", {
            "compartment_id": "comp",
            "availability_domain": "AD-1",
            "shape": "VM.Standard",
        })

    @patch("oci_skill.cli.compute.call_mcp")
    def test_launch_with_name(self, mock_mcp):
        mock_mcp.return_value = {"id": "new-id"}
        r = invoke(["launch", "--compartment", "comp", "--ad", "AD-1", "--shape", "VM.Standard", "--name", "my-vm"])
        assert r.exit_code == 0  # AC-03
        mock_mcp.assert_called_once_with("launch_instance", {
            "compartment_id": "comp",
            "availability_domain": "AD-1",
            "shape": "VM.Standard",
            "display_name": "my-vm",
        })

    @patch("oci_skill.cli.compute.call_mcp")
    def test_launch_missing_required(self, mock_mcp):
        r = invoke(["launch", "--compartment", "comp"])
        assert r.exit_code != 0  # AC-03: missing --ad and --shape


class TestTerminateCommand:
    """AC-04: terminate --id --confirm (safety gate)"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_terminate_with_confirm(self, mock_mcp):
        mock_mcp.return_value = {"status": "terminated"}
        r = invoke(["terminate", "--id", "ocid1...", "--confirm"])
        assert r.exit_code == 0  # AC-04
        mock_mcp.assert_called_once_with("terminate_instance", {"instance_id": "ocid1..."})

    @patch("oci_skill.cli.compute.call_mcp")
    def test_terminate_without_confirm_aborts(self, mock_mcp):
        mock_mcp.return_value = {"status": "terminated"}
        r = invoke(["terminate", "--id", "ocid1..."], input="n\n")
        assert r.exit_code == 0  # AC-04: exits cleanly on refusal
        mock_mcp.assert_not_called()  # AC-04: no tool call made

    @patch("oci_skill.cli.compute.call_mcp")
    def test_terminate_without_confirm_proceeds(self, mock_mcp):
        mock_mcp.return_value = {"status": "terminated"}
        r = invoke(["terminate", "--id", "ocid1..."], input="y\n")
        assert r.exit_code == 0  # AC-04
        mock_mcp.assert_called_once()


class TestStartCommand:
    """AC-05: start --id <ocid>"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_start_instance(self, mock_mcp):
        mock_mcp.return_value = {"status": "STARTING"}
        r = invoke(["start", "--id", "ocid1..."])
        assert r.exit_code == 0  # AC-05
        mock_mcp.assert_called_once_with("instance_action", {
            "instance_id": "ocid1...", "action": "START",
        })


class TestStopCommand:
    """AC-06: stop --id <ocid> [--hard]"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_stop_soft(self, mock_mcp):
        mock_mcp.return_value = {"status": "STOPPING"}
        r = invoke(["stop", "--id", "ocid1..."])
        assert r.exit_code == 0  # AC-06
        mock_mcp.assert_called_once_with("instance_action", {
            "instance_id": "ocid1...", "action": "STOP",
        })

    @patch("oci_skill.cli.compute.call_mcp")
    def test_stop_hard(self, mock_mcp):
        mock_mcp.return_value = {"status": "STOPPING"}
        r = invoke(["stop", "--id", "ocid1...", "--hard"])
        assert r.exit_code == 0  # AC-06
        mock_mcp.assert_called_once_with("instance_action", {
            "instance_id": "ocid1...", "action": "SOFTSTOP",
        })


class TestRebootCommand:
    """AC-07: reboot --id <ocid> [--hard]"""

    @patch("oci_skill.cli.compute.call_mcp")
    def test_reboot_soft(self, mock_mcp):
        mock_mcp.return_value = {"status": "RESETTING"}
        r = invoke(["reboot", "--id", "ocid1..."])
        assert r.exit_code == 0  # AC-07
        mock_mcp.assert_called_once_with("instance_action", {
            "instance_id": "ocid1...", "action": "RESET",
        })

    @patch("oci_skill.cli.compute.call_mcp")
    def test_reboot_hard(self, mock_mcp):
        mock_mcp.return_value = {"status": "RESETTING"}
        r = invoke(["reboot", "--id", "ocid1...", "--hard"])
        assert r.exit_code == 0  # AC-07
        mock_mcp.assert_called_once_with("instance_action", {
            "instance_id": "ocid1...", "action": "SOFTRESET",
        })


class TestCLIGroupRegistration:
    """Verify Click group properly registers compute commands."""

    def test_compute_group_has_all_commands(self):
        assert "list" in compute_cli.commands  # AC-01
        assert "get" in compute_cli.commands   # AC-02
        assert "launch" in compute_cli.commands  # AC-03
        assert "terminate" in compute_cli.commands  # AC-04
        assert "start" in compute_cli.commands  # AC-05
        assert "stop" in compute_cli.commands  # AC-06
        assert "reboot" in compute_cli.commands  # AC-07

    def test_help_shows_commands(self):
        r = invoke(["--help"])
        for cmd in ["list", "get", "launch", "terminate", "start", "stop", "reboot"]:
            assert cmd in r.output  # AC-01..AC-07
