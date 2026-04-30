from __future__ import annotations

import asyncio
import base64

import httpx
import pytest

from nutanix_aos_mcp.client import NutanixApiError, NutanixClient
from nutanix_aos_mcp.config import NutanixConfig


def test_api_path_rejects_absolute_urls() -> None:
    config = NutanixConfig(host="pc.example.com", api_key="key")
    transport = httpx.MockTransport(lambda _request: httpx.Response(200))
    client = NutanixClient(config, transport=transport)

    try:
        with pytest.raises(ValueError, match="must be relative"):
            client._api_path("vmm", "https://example.com/api")
    finally:
        asyncio.run(client.close())


@pytest.mark.asyncio
async def test_list_clusters_builds_v4_path_and_query() -> None:
    requests: list[httpx.Request] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            200,
            json={"data": []},
            headers={"content-type": "application/json"},
        )

    transport = httpx.MockTransport(handler)
    config = NutanixConfig(host="pc.example.com", username="admin", password="secret")

    async with NutanixClient(config, transport=transport) as client:
        response = await client.list_clusters(
            limit=25,
            page=2,
            filter="name eq 'prod'",
            orderby="name asc",
            select="extId,name",
        )

    assert response == {"data": []}
    assert len(requests) == 1
    request = requests[0]
    assert request.url.path == "/api/clustermgmt/v4.0/config/clusters"
    assert dict(request.url.params) == {
        "_limit": "25",
        "_page": "2",
        "_filter": "name eq 'prod'",
        "_orderby": "name asc",
        "_select": "extId,name",
    }
    expected_basic = base64.b64encode(b"admin:secret").decode()
    assert request.headers["authorization"] == f"Basic {expected_basic}"


@pytest.mark.asyncio
async def test_generic_request_supports_api_key_custom_version_and_headers() -> None:
    requests: list[httpx.Request] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(
            202,
            json={"accepted": True},
            headers={"content-type": "application/json"},
        )

    transport = httpx.MockTransport(handler)
    config = NutanixConfig(host="https://pc.example.com:9440", api_key="key")

    async with NutanixClient(config, transport=transport) as client:
        response = await client.v4_request(
            namespace="/vmm/",
            path="/ahv/config/vms/vm-1",
            method="PATCH",
            body={"name": "updated"},
            api_version="v4.1",
            if_match="etag",
            request_id="request-1",
        )

    assert response == {"accepted": True}
    request = requests[0]
    assert request.method == "PATCH"
    assert request.url.path == "/api/vmm/v4.1/ahv/config/vms/vm-1"
    assert request.headers["x-ntnx-api-key"] == "key"
    assert request.headers["if-match"] == "etag"
    assert request.headers["x-request-id"] == "request-1"
    assert request.content == b'{"name":"updated"}'


@pytest.mark.asyncio
async def test_api_errors_include_response_message() -> None:
    async def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            403,
            json={"message": "permission denied"},
            headers={"content-type": "application/json"},
        )

    transport = httpx.MockTransport(handler)
    config = NutanixConfig(host="pc.example.com", api_key="key")

    async with NutanixClient(config, transport=transport) as client:
        with pytest.raises(NutanixApiError, match="permission denied") as exc_info:
            await client.get_vm("vm-1")

    assert exc_info.value.status_code == 403
    assert exc_info.value.response == {"message": "permission denied"}


@pytest.mark.asyncio
async def test_rejects_external_id_path_separator() -> None:
    config = NutanixConfig(host="pc.example.com", api_key="key")
    transport = httpx.MockTransport(lambda _request: httpx.Response(200))
    client = NutanixClient(config, transport=transport)

    try:
        with pytest.raises(ValueError, match="path separators"):
            await client.get_vm("folder/vm-1")
    finally:
        await client.close()
