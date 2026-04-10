"""Tests for CLI network commands.

Satisfies: SK-2-002 AC-01..AC-05
All tests use CliRunner.invoke and mock call_mcp directly.
"""
from unittest.mock import patch
from click.testing import CliRunner
import pytest

from oci_skill.cli.network import cli as network_cli


def invoke(args, **kwargs):
    """Helper to invoke network CLI."""
    runner = CliRunner()
    return runner.invoke(network_cli, args, **kwargs)


class TestVcnListCommand:
    """AC-01: vcn-list --compartment <id> [--name <name>]"""
    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_list_minimal(self, mock_mcp):
        mock_mcp.return_value = [{"data": []}]
        r = invoke(["vcn-list", "--compartment", "comp-id"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_list_vcns", {"compartment_id": "comp-id"})

    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_list_with_display_name(self, mock_mcp):
        mock_mcp.return_value = [{"data": []}]
        r = invoke(["vcn-list", "--compartment", "comp-id", "--name", "my-vcn"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_list_vcns", {
            "compartment_id": "comp-id", "display_name": "my-vcn",
        })

    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_list_missing_compartment(self, mock_mcp):
        r = invoke(["vcn-list"])
        assert r.exit_code != 0  # AC-01: required option missing


class TestVcnCreateCommand:
    """AC-01: vcn-create --compartment <id> --cidr <cidr> --name <name>"""
    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_create_minimal(self, mock_mcp):
        mock_mcp.return_value = {"id": "vcn-123"}
        r = invoke(["vcn-create", "--compartment", "comp-id", "--cidr", "10.0.0.0/16", "--name", "my-vcn"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_create_vcn", {
            "compartment_id": "comp-id",
            "cidr_blocks": ["10.0.0.0/16"],
            "display_name": "my-vcn",
        })

    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_create_missing_required(self, mock_mcp):
        r = invoke(["vcn-create", "--compartment", "comp-id"])
        assert r.exit_code != 0  # AC-01: missing --cidr and --name


class TestVcnDeleteCommand:
    """AC-02: vcn-delete --id <id> --confirm (safety gate)"""
    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_delete_with_confirm(self, mock_mcp):
        mock_mcp.return_value = True
        r = invoke(["vcn-delete", "--id", "vcn-123", "--confirm"])
        assert r.exit_code == 0  # AC-02
        mock_mcp.assert_called_once_with("oci_delete_vcn", {"vcn_id": "vcn-123", "confirm": True})

    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_delete_without_confirm_aborts(self, mock_mcp):
        mock_mcp.return_value = True
        r = invoke(["vcn-delete", "--id", "vcn-123"], input="n\n")
        assert r.exit_code == 0  # AC-02: exits cleanly on refusal
        mock_mcp.assert_not_called()  # AC-02: no tool call made

    @patch("oci_skill.cli.network.call_mcp")
    def test_vcn_delete_without_confirm_proceeds(self, mock_mcp):
        mock_mcp.return_value = True
        r = invoke(["vcn-delete", "--id", "vcn-123"], input="y\n")
        assert r.exit_code == 0  # AC-02
        mock_mcp.assert_called_once()


class TestSubnetListCommand:
    """AC-01: subnet-list [--vcn <vcn_id>]"""
    @patch("oci_skill.cli.network.call_mcp")
    def test_subnet_list_minimal(self, mock_mcp):
        mock_mcp.return_value = []
        r = invoke(["subnet-list", "--compartment", "comp-id"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_list_subnets", {"compartment_id": "comp-id"})

    @patch("oci_skill.cli.network.call_mcp")
    def test_subnet_list_vcn_filter(self, mock_mcp):
        mock_mcp.return_value = []
        r = invoke(["subnet-list", "--compartment", "comp-id", "--vcn", "vcn-123"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_list_subnets", {
            "compartment_id": "comp-id", "vcn_id": "vcn-123",
        })


class TestSubnetCreateCommand:
    """AC-01: subnet-create --vcn <vcn_id> --cidr <cidr>"""
    @patch("oci_skill.cli.network.call_mcp")
    def test_subnet_create_minimal(self, mock_mcp):
        mock_mcp.return_value = {"id": "sub-123"}
        r = invoke(["subnet-create", "--compartment", "comp-id", "--vcn", "vcn-123", "--cidr", "10.0.1.0/24"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_create_subnet", {
            "compartment_id": "comp-id", "vcn_id": "vcn-123", "cidr_block": "10.0.1.0/24",
        })

    @patch("oci_skill.cli.network.call_mcp")
    def test_subnet_create_missing_vcn(self, mock_mcp):
        r = invoke(["subnet-create", "--compartment", "comp-id", "--cidr", "10.0.1.0/24"])
        assert r.exit_code != 0  # AC-01: missing --vcn


class TestGatewaysListCommand:
    """AC-01: gateways-list --vcn <vcn_id>"""
    @patch("oci_skill.cli.network.call_mcp")
    def test_gateways_list_minimal(self, mock_mcp):
        mock_mcp.return_value = []
        r = invoke(["gateways-list", "--compartment", "comp-id"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_list_gateways", {"compartment_id": "comp-id"})

    @patch("oci_skill.cli.network.call_mcp")
    def test_gateways_list_vcn_filter(self, mock_mcp):
        mock_mcp.return_value = []
        r = invoke(["gateways-list", "--compartment", "comp-id", "--vcn", "vcn-123"])
        assert r.exit_code == 0  # AC-01
        mock_mcp.assert_called_once_with("oci_list_gateways", {
            "compartment_id": "comp-id", "vcn_id": "vcn-123",
        })


class TestNetworkGroupRegistration:
    """Verify Click group properly registers network commands."""
    def test_network_group_has_all_commands(self):
        expected = ["vcn-list", "vcn-create", "vcn-delete", "subnet-list", "subnet-create", "gateways-list"]
        for cmd in expected:
            assert cmd in network_cli.commands

    def test_help_shows_commands(self):
        r = invoke(["--help"])
        for cmd in ["vcn-list", "vcn-create", "vcn-delete", "subnet-list", "subnet-create", "gateways-list"]:
            assert cmd in r.output
