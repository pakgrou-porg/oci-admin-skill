---
name: oci-admin
version: 0.1.0.dev1
description: OCI Administrative SKILL — natural language infrastructure operations for Oracle Cloud Infrastructure
author: OCI Admin Team <oci-admin@example.com>
license: MIT
tags:
  - oci
  - oracle-cloud
  - infrastructure
  - mcp
  - agent-zero
  - devops
  - compliance
  - cis-benchmark
min_agent_zero_version: 0.9.0
max_agent_zero_version: 1.x
---

# OCI Administrative SKILL

**Version:** 0.6.0 (Sprint 6 Complete — Identity Domains & Enhanced IAM)  
**MCP Endpoint:** `http://localhost:8080`  
**Transport:** HTTP+SSE with mTLS (dev: optional, prod: required)  
**Tests:** 549 passing @ 82% coverage  
**MCP Tools:** 105 operational tools  
**Regions:** Multi-region support (all subscribed regions)  
**Identity Domains:** Primary and Secondary domain support

## Overview

This SKILL enables natural language operations for Oracle Cloud Infrastructure (OCI) via the Model Context Protocol (MCP). Designed for DevOps engineers, security admins, and cloud operations teams.

**Key Capabilities:**
- ✅ Multi-region resource scanning and operations
- ✅ Dependency analysis for safe resource deletion
- ✅ Compartment hierarchy management
- ✅ Security & compliance tooling (Cloud Guard, Security Zones, ZTPR)
- ✅ Cost tracking and optimization
- ✅ Observability (Prometheus metrics, structured logging, audit trails)
## Architecture

```mermaid
flowchart LR
    A[Agent Zero] --> B[oci-skill CLI]
    B --> C[MCP Client]
    C -->|HTTP+SSE mTLS| D[MCP Service]
    D --> E[OCI SDK]
    E --> F[Oracle Cloud]
```

## Configuration

### MCP Connection

```yaml
mcp:
  endpoint: http://localhost:8080
  transport: http+sse
  mtls:
    enabled: false  # Set true in production
    cert_file: ~/.oci-skill/certs/client.crt
    key_file: ~/.oci-skill/certs/client.key
    ca_file: ~/.oci-skill/certs/ca.crt
```

### Environment Variables

```bash
export OCI_SKILL_MCP_ENDPOINT=http://localhost:8080
export OCI_SKILL_MTLS_ENABLED=false
export OCI_SKILL_OUTPUT_MODE=table  # table|json|compact
export OCI_SKILL_COMPARTMENT_ID=ocid1.compartment.oc1..xxx
```

## Example Commands

### Compute Operations

```bash
# List compute instances
oci skill compute instances list --compartment <OCID>

# Get instance details
oci skill compute instance get --instance-id <OCID>

# Check instance health
oci skill compute health check --instance-id <OCID>
```

### Network Operations

```bash
# List VCNs
oci skill network vcns list --compartment <OCID>

# List subnets in VCN
oci skill network subnets list --vcn-id <OCID>

# Check security rules
oci skill network security-rules check --vcn-id <OCID>
```

### Compliance Operations

```bash
# CIS Benchmark scan
oci skill compliance cis scan --compartment <OCID>

# Get compliance report
oci skill compliance report get --scan-id <ID>

# Export compliance results
oci skill compliance export --format pdf --scan-id <ID>
```

### IAM Operations

```bash
# List policies
oci skill iam policies list --compartment <OCID>

# Check policy access
oci skill iam policy check --policy-id <OCID> --action "compute:read"

# List users in group
oci skill iam group users list --group-name "Admins"
```

## Output Modes

| Mode | Description | Use Case |
|------|-------------|----------|
| `table` | Human-readable tables | CLI interactive |
| `json` | Structured JSON output | CI/CD pipelines |
| `compact` | Minimal single-line format | Logging/monitoring |

## MCP Tools Catalog (105 Tools — Sprint 6 Complete)

### New in v0.6.0 (Sprint 6)
| Feature | Description |
|---------|-------------|
| **Identity Domains** | Full support for OCI Primary and Secondary Identity Domains |
| **Identity Domain Users** | CRUD operations for users scoped to identity domains |
| **Identity Domain Groups** | Group management with membership operations |
| **Identity Provider Integration** | SAML 2.0 and OIDC provider management with group mappings |
| **Enhanced Policy Management** | Domain-aware policies, syntax validation, policy simulation |
| **MFA & Security Settings** | MFA enrollment, security policy management per domain |
| **Multi-Region Support** | Query and operate across all subscribed regions (us-ashburn-1, uk-london-1, us-phoenix-1, etc.) |
| **Dependency Analysis** | Analyze cross-resource and cross-compartment dependencies before deletion |
| **Cost Tools** | Cost reports, budget tracking, resource optimization recommendations |
| **Monitoring Tools** | Alarm CRUD, metric queries, dashboard integration |
| **Audit Tools** | Audit log queries, event tracking, compliance reporting |
| **Enhanced Observability** | Prometheus metrics endpoint, structured JSON logging, request tracing |

### New in v0.5.0 (Sprint 5)
| Feature | Description |
|---------|-------------|
| **Multi-Region Support** | Query and operate across all subscribed regions (us-ashburn-1, uk-london-1, us-phoenix-1, etc.) |
| **Dependency Analysis** | Analyze cross-resource and cross-compartment dependencies before deletion |
| **Cost Tools** | Cost reports, budget tracking, resource optimization recommendations |
| **Monitoring Tools** | Alarm CRUD, metric queries, dashboard integration |
| **Audit Tools** | Audit log queries, event tracking, compliance reporting |
| **Enhanced Observability** | Prometheus metrics endpoint, structured JSON logging, request tracing |
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `ping` | Health check — returns `pong` + timestamp | Read |
| `oci_list_compartments` | List compartments under parent | Read |
| `oci_get_compartment` | Get compartment details | Read |
| `oci_create_compartment` | Create compartment (requires `--confirm`) | Write |
| `oci_update_compartment` | Update compartment (requires `--confirm`) | Write |
| `oci_delete_compartment` | Delete compartment (requires `--confirm`) | Write |

### Compute (7 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_instances` | List compute instances in compartment | Read |
| `oci_get_instance` | Get instance details + shape/info | Read |
| `oci_launch_instance` | Launch new instance (requires `--confirm`) | Write |
| `oci_terminate_instance` | Terminate instance (requires `--confirm`) | Write |
| `oci_start_instance` | Start stopped instance | Write |
| `oci_stop_instance` | Stop instance (soft/hard) | Write |
| `oci_reboot_instance` | Reboot instance (soft/hard) | Write |

### Network (6 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_vcns` | List VCNs in compartment | Read |
| `oci_create_vcn` | Create VCN (requires `--confirm`) | Write |
| `oci_delete_vcn` | Delete VCN (requires `--confirm`) | Write |
| `oci_list_subnets` | List subnets in VCN | Read |
| `oci_create_subnet` | Create subnet (requires `--confirm`) | Write |
| `oci_list_gateways` | List gateways (IGW, NAT, DRG, SGW) | Read |

### Storage (7 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_buckets` | List Object Storage buckets | Read |
| `oci_create_bucket` | Create bucket (requires `--confirm`) | Write |
| `oci_delete_bucket` | Delete bucket (requires `--confirm`) | Write |
| `oci_list_objects` | List objects in bucket | Read |
| `oci_list_volumes` | List Block Volumes | Read |
| `oci_create_volume` | Create volume (requires `--confirm`) | Write |
| `oci_create_volume_backup` | Create volume backup | Write |

### Database (7 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_db_systems` | List DB Systems | Read |
| `oci_get_db_system` | Get DB System details | Read |
| `oci_list_autonomous_databases` | List Autonomous DBs | Read |
| `oci_get_autonomous_database` | Get ADB details + connection strings | Read |
| `oci_create_autonomous_database` | Create ADB (requires `--confirm`) | Write |
| `oci_start_autonomous_database` | Start stopped ADB | Write |
| `oci_stop_autonomous_database` | Stop ADB (requires `--confirm`) | Write |

### OKE/Kubernetes (8 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_clusters` | List OKE clusters | Read |
| `oci_get_cluster` | Get cluster details + upgrade paths | Read |
| `oci_create_cluster` | Create OKE cluster (requires `--confirm`) | Write |
| `oci_delete_cluster` | Delete cluster (requires `--confirm`) | Write |
| `oci_list_node_pools` | List node pools | Read |
| `oci_get_node_pool_health` | Node-by-node health status | Read |
| `oci_drain_node` | Cordon + evict pod (requires `--confirm`) | Write |
| `oci_upgrade_cluster` | Upgrade K8s version (requires `--confirm`) | Write |

### Identity Domains (28 tools) — NEW v0.6.0

#### Identity Domain Discovery (5 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_identity_domains` | List all identity domains (primary + secondary) | Read |
| `oci_get_identity_domain` | Get identity domain details by OCID | Read |
| `oci_detect_primary_domain` | Detect and return primary identity domain | Read |
| `oci_list_secondary_domains` | List all secondary identity domains | Read |
| `oci_get_domain_type` | Get domain type (PRIMARY/SECONDARY) | Read |

#### Identity Domain Users (5 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_users_by_domain` | List users scoped to identity domain | Read |
| `oci_get_user` | Get user details with optional domain context | Read |
| `oci_create_user` | Create user in specific domain (requires `--confirm`) | Write |
| `oci_update_user` | Update user attributes (requires `--confirm`) | Write |
| `oci_delete_user` | Delete user (requires `--confirm`) | Write |

#### Identity Domain Groups (6 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_groups_by_domain` | List groups scoped to identity domain | Read |
| `oci_get_group` | Get group details with optional domain context | Read |
| `oci_create_group` | Create group in specific domain (requires `--confirm`) | Write |
| `oci_add_user_to_group` | Add user to group (requires `--confirm`) | Write |
| `oci_remove_user_from_group` | Remove user from group | Write |
| `oci_list_group_members` | List all members of a group | Read |

#### Identity Providers (4 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_identity_providers` | List all identity providers (SAML, OIDC) | Read |
| `oci_get_identity_provider` | Get identity provider details | Read |
| `oci_list_idp_mappings` | List IdP group mappings | Read |
| `oci_create_idp_mapping` | Map IdP group to OCI group (requires `--confirm`) | Write |

#### Enhanced IAM Policies (3 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_policies_by_domain` | List IAM policies scoped to identity domain | Read |
| `oci_validate_policy_syntax` | Validate policy syntax before creation | Read |
| `oci_policy_simulate` | Simulate policy effect without applying | Read |

#### MFA & Security Settings (5 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_get_user_mfa_status` | Check MFA enrollment status for user | Read |
| `oci_enable_user_mfa` | Enable MFA for user | Write |
| `oci_disable_user_mfa` | Disable MFA (requires `--confirm`) | Write |
| `oci_get_identity_domain_security_settings` | Get domain security policies | Read |
| `oci_update_identity_domain_security_settings` | Update domain security settings (requires `--confirm`) | Write |

---

### IAM (11 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_policies` | List IAM policies | Read |
| `oci_get_policy` | Get policy details | Read |
| `oci_create_policy` | Create policy (requires `--confirm`) | Write |
| `oci_update_policy` | Update policy (requires `--confirm`) | Write |
| `oci_delete_policy` | Delete policy (requires `--confirm`) | Write |
| `oci_list_groups` | List IAM groups | Read |
| `oci_create_group` | Create group (requires `--confirm`) | Write |
| `oci_list_users` | List IAM users | Read |
| `oci_add_user_to_group` | Add user to group (requires `--confirm`) | Write |
| `oci_remove_user_from_group` | Remove user from group | Write |
| `oci_evaluate_policy` | Evaluate if policies permit action | Read |

### Security Zones (6 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_list_security_zones` | List security zones | Read |
| `oci_get_security_zone` | Get zone details + compliance | Read |
| `oci_create_security_zone` | Create zone (requires `--confirm`) | Write |
| `oci_delete_security_zone` | Delete zone (requires `--confirm`) | Write |
| `oci_list_security_recipes` | List policy recipes | Read |
| `oci_check_security_zone_compliance` | Check zone compliance status | Read |

### Cloud Guard (3 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_get_findings` | List Cloud Guard problems | Read |
| `oci_resolve_finding` | Resolve/ignore finding (requires `--confirm`) | Write |
| `oci_list_targets` | List Cloud Guard targets | Read |

### Zero-Trust Packet Routing (5 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `oci_get_ztpr_status` | Get ZTPR enablement for VCN | Read |
| `oci_list_route_rules` | List route tables & rules | Read |
| `oci_create_route_rule` | Add route rule (requires `--confirm`) | Write |
| `oci_delete_route_rule` | Remove route rule | Write |
| `oci_analyze_ztpr_compliance` | Analyze VCN for ZTPR violations | Read |

### Vault (3 tools)
| Tool | Description | Write-Scope |
|------|-------------|-------------|
| `get_secret` | Get secret from OCI/HashiCorp Vault | Read |
| `put_secret` | Store secret (requires `--confirm`) | Write |
| `rotate_secret` | Rotate secret (requires `--confirm`) | Write |

---

## Write-Scope Enforcement

All **write operations** require:
1. Explicit `--confirm` flag OR interactive confirmation
2. OPA policy evaluation (default-deny)
3. Tamper-evident audit log entry (SHA-256 hash chain)
4. User identity attached to request (via mTLS client cert)

## Dependencies

- Python 3.11+ (ADR-008)
- Agent Zero 0.9.0+
- MCP Service 0.1.0.dev1+

## Development

```bash
# Install dependencies
pip install -e .

# Run tests
pytest tests/ -v --cov=oci_skill

# Run linting
ruff check oci_skill/
```

## Security

- mTLS required for production deployments
- Credentials stored in OCI Vault (production) or HashiCorp Vault (development)
- OPA policy enforcement for write operations
- Tamper-evident audit logging

## License

MIT License — See LICENSE file for details.

## Support

- Issues: https://github.com/oracle/oci-admin-skill/issues
- Documentation: https://github.com/oracle/oci-admin-skill#readme
