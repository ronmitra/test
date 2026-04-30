"""MCP server exposing Nutanix Cloud Infrastructure Prism Central v4 APIs."""

from __future__ import annotations

import argparse
import asyncio
from typing import Any, Literal

from mcp.server.fastmcp import FastMCP

from nutanix_aos_mcp.client import NutanixClient
from nutanix_aos_mcp.config import NutanixConfig

mcp = FastMCP(
    name="nutanix-aos-v4",
    instructions=(
        "Use this server to inspect and operate Nutanix Cloud Infrastructure "
        "AOS resources through Prism Central v4 APIs. Configure credentials with "
        "NUTANIX_HOST plus either NUTANIX_USERNAME/NUTANIX_PASSWORD or "
        "NUTANIX_API_KEY."
    ),
)


def _client() -> NutanixClient:
    return NutanixClient(NutanixConfig.from_env())


@mcp.tool()
async def get_connection_info() -> dict[str, Any]:
    """Return sanitized connection settings for the configured Prism Central endpoint."""

    settings = NutanixConfig.from_env()
    return settings.to_safe_dict()


@mcp.tool()
async def check_prism_central_connection() -> dict[str, Any]:
    """Check connectivity by querying the Prism Central v4 API root."""

    async with _client() as client:
        return await client.health()


@mcp.tool()
async def list_clusters(
    limit: int = 50,
    page: int = 1,
    filter: str | None = None,
    orderby: str | None = None,
    select: str | None = None,
) -> dict[str, Any]:
    """List Nutanix clusters via the clustermgmt v4 config API."""

    async with _client() as client:
        return await client.list_clusters(
            limit=limit,
            page=page,
            filter=filter,
            orderby=orderby,
            select=select,
        )


@mcp.tool()
async def get_cluster(cluster_ext_id: str) -> dict[str, Any]:
    """Get a single cluster by its Nutanix external ID."""

    async with _client() as client:
        return await client.get_cluster(cluster_ext_id)


@mcp.tool()
async def list_vms(
    limit: int = 50,
    page: int = 1,
    filter: str | None = None,
    orderby: str | None = None,
    select: str | None = None,
) -> dict[str, Any]:
    """List AHV virtual machines via the vmm v4 config API."""

    async with _client() as client:
        return await client.list_vms(
            limit=limit,
            page=page,
            filter=filter,
            orderby=orderby,
            select=select,
        )


@mcp.tool()
async def get_vm(vm_ext_id: str) -> dict[str, Any]:
    """Get a single AHV virtual machine by its Nutanix external ID."""

    async with _client() as client:
        return await client.get_vm(vm_ext_id)


@mcp.tool()
async def list_images(
    limit: int = 50,
    page: int = 1,
    filter: str | None = None,
    orderby: str | None = None,
    select: str | None = None,
) -> dict[str, Any]:
    """List images via the vmm v4 content API."""

    async with _client() as client:
        return await client.list_images(
            limit=limit,
            page=page,
            filter=filter,
            orderby=orderby,
            select=select,
        )


@mcp.tool()
async def get_image(image_ext_id: str) -> dict[str, Any]:
    """Get a single image by its Nutanix external ID."""

    async with _client() as client:
        return await client.get_image(image_ext_id)


@mcp.tool()
async def get_task(task_ext_id: str) -> dict[str, Any]:
    """Get a Prism Central task by its Nutanix external ID."""

    async with _client() as client:
        return await client.get_task(task_ext_id)


@mcp.tool()
async def list_tasks(
    limit: int = 50,
    page: int = 1,
    filter: str | None = None,
    orderby: str | None = None,
    select: str | None = None,
) -> dict[str, Any]:
    """List Prism Central tasks via the prism v4 config API."""

    async with _client() as client:
        return await client.list_tasks(
            limit=limit,
            page=page,
            filter=filter,
            orderby=orderby,
            select=select,
        )


@mcp.tool()
async def nutanix_v4_request(
    namespace: str,
    path: str,
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"] = "GET",
    body: dict[str, Any] | list[Any] | None = None,
    query: dict[str, Any] | None = None,
    api_version: str | None = None,
    if_match: str | None = None,
    request_id: str | None = None,
) -> dict[str, Any]:
    """Make an authenticated request to any Nutanix Prism Central v4 namespace.

    The path is relative to /api/{namespace}/{api_version}; for example,
    namespace="vmm" and path="/ahv/config/vms" calls
    /api/vmm/v4.0/ahv/config/vms by default.
    """

    async with _client() as client:
        return await client.v4_request(
            namespace=namespace,
            path=path,
            method=method,
            body=body,
            query=query,
            api_version=api_version,
            if_match=if_match,
            request_id=request_id,
        )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Nutanix AOS v4 MCP server.")
    parser.add_argument(
        "--transport",
        choices=("stdio", "sse"),
        default="stdio",
        help="MCP transport to serve. Defaults to stdio for local clients.",
    )
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    if args.transport == "stdio":
        mcp.run()
        return

    asyncio.run(mcp.run_sse_async())


if __name__ == "__main__":
    main()
