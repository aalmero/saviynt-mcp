# Saviynt MCP Server

A [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server for the [Saviynt Enterprise Identity Cloud (EIC)](https://saviynt.com/) REST API, built with [FastMCP 2.0](https://gofastmcp.com).

Allows LLMs to manage identities, entitlements, roles, accounts, and access requests in Saviynt.

## Quick Start

```bash
# Install
uv sync

# Set credentials
export SAVIYNT_URL=https://your-tenant.saviyntcloud.com
export SAVIYNT_USERNAME=svc_account
export SAVIYNT_PASSWORD=your_password

# Run with stdio
uv run saviynt-mcp

# Run with HTTP transport
uv run saviynt-mcp --transport streamable-http --port 8080
```

## Configuration

| Env Variable | CLI Flag | Description |
|---|---|---|
| `SAVIYNT_URL` | `--url` | Saviynt EIC instance URL (required) |
| `SAVIYNT_USERNAME` | `--username` | Service account username (required) |
| `SAVIYNT_PASSWORD` | `--password` | Service account password (required) |
| `MCP_TRANSPORT` | `--transport` | Transport: `stdio`, `sse`, `streamable-http` |
| `MCP_TOOL_PACKAGE` | — | Tool package: `full`, `read_only`, `governance`, `none` |

## Tool Packages

- **full** (default) — All 22 tools
- **read_only** — Read-only queries for users, entitlements, roles, accounts
- **governance** — Read + access request workflows (create/approve/reject)
- **none** — No tools loaded

## Available Tools

### Users
- `get_users` — Query users with filters
- `create_user` / `update_user` — Manage user lifecycle
- `get_user_accounts` — Get accounts linked to a user

### Entitlements
- `get_entitlements` — List entitlements with filters
- `get_entitlement_details` — Get specific entitlement by value
- `get_user_entitlements` — Get entitlements for a user

### Roles
- `get_roles` / `get_role_details` — Query roles
- `create_role` — Create a new role
- `add_role_member` / `remove_role_member` — Manage role membership

### Access Requests
- `create_access_request` — Request entitlement access
- `get_access_request_status` — Check request status
- `get_pending_approvals` — List pending approvals
- `approve_request` / `reject_request` — Act on requests

### Accounts
- `get_accounts` / `get_account_details` — Query accounts
- `enable_account` / `disable_account` — Manage account state
- `get_endpoints` — List configured applications/endpoints

## MCP Client Config

```json
{
  "mcpServers": {
    "saviynt": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/saviynt-mcp", "saviynt-mcp"],
      "env": {
        "SAVIYNT_URL": "https://your-tenant.saviyntcloud.com",
        "SAVIYNT_USERNAME": "svc_account",
        "SAVIYNT_PASSWORD": "your_password"
      }
    }
  }
}
```
