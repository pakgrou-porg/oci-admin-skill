"""SKILL component configuration via pydantic-settings.

Satisfies: AC-4 (Configuration skeleton)
ADR-008: Python 3.11+ syntax.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class SkillSettings(BaseSettings):
    """Runtime configuration for OCI Admin SKILL.

    All settings can be overridden via environment variables or a .env file.
    No hardcoded credentials — MCP endpoint and cert paths configured at runtime.
    """

    model_config = SettingsConfigDict(
        env_prefix="OCI_SKILL_",  # AC-4: OCI_SKILL_MCP_ENDPOINT, etc.
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # MCP Service connection (AC-4)
    mcp_endpoint: str = "http://localhost:8080"  # AC-4: default localhost
    mcp_path: str = "/mcp"  # AC-4: MCP SSE endpoint
    mcp_timeout: int = 30  # AC-08
    max_retries: int = 3  # AC-08
    retry_delay: float = 1.0  # AC-08

    # mTLS configuration (AC-4: ~/.oci-skill/certs/)
    mtls_enabled: bool = False
    mtls_cert_file: str = ""
    mtls_key_file: str = ""
    mtls_ca_file: str = ""

    # Output formatting (AC-4: table default)
    output_mode: str = "table"  # table|json|compact

    # Session management
    session_timeout: int = 3600  # 1 hour default
    compartment_id: str = ""  # Optional default compartment

    # Logging
    log_level: str = "INFO"

    @field_validator("output_mode")
    @classmethod
    def validate_output_mode(cls, v: str) -> str:
        """Ensure output mode is valid."""
        valid = {"table", "json", "compact"}
        if v not in valid:
            raise ValueError(f"output_mode must be one of {valid}, got: {v!r}")
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Ensure log level is valid."""
        valid = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = v.upper()
        if upper not in valid:
            raise ValueError(f"log_level must be one of {valid}, got: {v!r}")
        return upper

    @property
    def mtls_configured(self) -> bool:
        """Return True when all mTLS paths are set."""
        return bool(self.mtls_cert_file and self.mtls_key_file and self.mtls_ca_file)

    @property
    def default_cert_dir(self) -> Path:
        """Return default certificate directory ~/.oci-skill/certs/."""
        return Path.home() / ".oci-skill" / "certs"

    def resolve_cert_paths(self) -> None:
        """Resolve cert paths to defaults if not explicitly set."""
        if not self.mtls_cert_file and self.default_cert_dir.exists():
            self.mtls_cert_file = str(self.default_cert_dir / "client.crt")
        if not self.mtls_key_file and self.default_cert_dir.exists():
            self.mtls_key_file = str(self.default_cert_dir / "client.key")
        if not self.mtls_ca_file and self.default_cert_dir.exists():
            self.mtls_ca_file = str(self.default_cert_dir / "ca.crt")


# AC-08: Global settings singleton
settings = SkillSettings()
