"""CLI entry point for OCI Admin SKILL.

Satisfies: AC-5 (python -m oci_skill --version returns version string)
           SK-2-001 Task 2: Register compute CLI group
           SK-2-002 Task 2: Register network CLI group
ADR-008: Python 3.11+ syntax.
"""
from __future__ import annotations

import sys

import click

from . import __version__, __skill_name__
from .cli import compute  # SK-2-001 Task 2: register compute group
from .cli import network   # SK-2-002 Task 2: register network group


@click.group()
@click.version_option(version=__version__, prog_name=__skill_name__)
def cli() -> None:
    """OCI Administrative SKILL — infrastructure operations for Agent Zero."""
    pass


cli.add_command(compute.cli, name="compute")  # SK-2-001 Task 2
cli.add_command(network.cli, name="network")    # SK-2-002 Task 2


def main() -> int:
    """CLI entry point for OCI Admin SKILL.

    Usage:
        python -m oci_skill --version
        python -m oci_skill --help
        python -m oci_skill compute list --compartment <id>

    Returns:
        Exit code: 0 on success, 1 on error.
    """
    try:
        cli(standalone_mode=False)
        return 0
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1
    except Exception:
        return 1


if __name__ == "__main__":
    sys.exit(main())
