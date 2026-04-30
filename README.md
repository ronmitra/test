# Nutanix AOS v4 MCP Server

An MCP server for Nutanix Cloud Infrastructure operations exposed through the
Prism Central v4 REST APIs.

> Compatibility note: Nutanix v4 APIs are Prism Central APIs. Nutanix documents
> GA v4 namespaces such as `clustermgmt`, `prism`, and `vmm` as requiring Prism
> Central/AOS versions that expose those namespaces. If an AOS 6.11 environment
> does not expose v4 endpoints, requests from this server will return the Prism
> Central API error. You can still use the server against any Prism Central that
> provides the configured v4 namespace/version path.

## Tools

- `get_connection_info` - return sanitized Prism Central connection settings.
- `check_prism_central_connection` - query the Prism API root.
- `list_clusters` / `get_cluster` - cluster inventory via
  `/api/clustermgmt/{version}/config/clusters`.
- `list_vms` / `get_vm` - AHV VM inventory via
  `/api/vmm/{version}/ahv/config/vms`.
- `list_images` / `get_image` - image inventory via
  `/api/vmm/{version}/content/images`.
- `list_tasks` / `get_task` - Prism task inventory via
  `/api/prism/{version}/config/tasks`.
- `nutanix_v4_request` - authenticated escape hatch for any Prism Central v4
  namespace/path.

List tools accept Nutanix v4 OData-style pagination and query arguments:
`limit`, `page`, `filter`, `orderby`, and `select`.

These map to Nutanix query parameters `_limit`, `_page`, `_filter`,
`_orderby`, and `_select`.

## Configuration

Set the Prism Central endpoint and exactly one authentication method:

```bash
export NUTANIX_HOST=prism-central.example.com
export NUTANIX_USERNAME=admin
export NUTANIX_PASSWORD='...'

# Or use a service-account API key where supported:
export NUTANIX_API_KEY='...'
```

Optional settings:

```bash
export NUTANIX_PORT=9440
export NUTANIX_API_VERSION=v4.0
export NUTANIX_VERIFY_SSL=true
export NUTANIX_REQUEST_TIMEOUT=30
```

`NUTANIX_HOST` may include a scheme and port, for example
`https://prism-central.example.com:9440`.

## Run locally

```bash
python -m pip install -e .
nutanix-aos-mcp
```

The default transport is stdio. For SSE:

```bash
nutanix-aos-mcp --transport sse
```

## Cursor MCP configuration

Example `.cursor/mcp.json` entry:

```json
{
  "mcpServers": {
    "nutanix-aos-v4": {
      "command": "nutanix-aos-mcp",
      "env": {
        "NUTANIX_HOST": "prism-central.example.com",
        "NUTANIX_USERNAME": "admin",
        "NUTANIX_PASSWORD": "replace-me",
        "NUTANIX_API_VERSION": "v4.0"
      }
    }
  }
}
```

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```
