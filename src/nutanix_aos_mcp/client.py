from __future__ import annotations

import json
from base64 import b64encode
from collections.abc import Mapping
from typing import Any

import httpx

from .config import NutanixConfig


class NutanixApiError(RuntimeError):
    """Raised when Prism Central returns an unsuccessful API response."""

    def __init__(self, status_code: int, message: str, response: Any | None = None) -> None:
        super().__init__(f"Nutanix API returned HTTP {status_code}: {message}")
        self.status_code = status_code
        self.response = response


class NutanixClient:
    """Small async client for Nutanix Prism Central v4 APIs."""

    def __init__(
        self,
        config: NutanixConfig,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.config = config
        self._client = httpx.AsyncClient(
            base_url=config.base_url,
            timeout=config.request_timeout,
            verify=config.verify_ssl,
            follow_redirects=True,
            transport=transport,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": "nutanix-aos-mcp-server/0.1.0",
            },
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> NutanixClient:
        return self

    async def __aexit__(self, *_exc_info: object) -> None:
        await self.close()

    async def request(
        self,
        method: str,
        namespace: str,
        resource_path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: Any | None = None,
        if_match: str | None = None,
        request_id: str | None = None,
        api_version: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        headers = self._auth_headers()
        if if_match:
            headers["If-Match"] = if_match
        if request_id:
            headers["X-Request-Id"] = request_id

        response = await self._client.request(
            method.upper(),
            self._api_path(namespace, resource_path, api_version=api_version),
            params=params,
            json=json_body,
            headers=headers,
        )
        return self._parse_response(response)

    async def get(
        self,
        namespace: str,
        resource_path: str,
        *,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.request("GET", namespace, resource_path, params=params)

    async def health(self) -> dict[str, Any]:
        payload = await self.get(
            "prism",
            "config/tasks",
            params={"_limit": 1, "_page": 0},
        )
        return {
            "ok": True,
            "base_url": self.config.base_url,
            "api_version": self.config.api_version,
            "probe": payload,
        }

    async def post(
        self,
        namespace: str,
        resource_path: str,
        *,
        json_body: Any | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.request(
            "POST",
            namespace,
            resource_path,
            json_body=json_body,
            request_id=request_id,
        )

    async def put(
        self,
        namespace: str,
        resource_path: str,
        *,
        json_body: Any | None = None,
        if_match: str | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.request(
            "PUT",
            namespace,
            resource_path,
            json_body=json_body,
            if_match=if_match,
            request_id=request_id,
        )

    async def patch(
        self,
        namespace: str,
        resource_path: str,
        *,
        json_body: Any | None = None,
        if_match: str | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.request(
            "PATCH",
            namespace,
            resource_path,
            json_body=json_body,
            if_match=if_match,
            request_id=request_id,
        )

    async def delete(
        self,
        namespace: str,
        resource_path: str,
        *,
        if_match: str | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.request(
            "DELETE",
            namespace,
            resource_path,
            if_match=if_match,
            request_id=request_id,
        )

    async def list_clusters(
        self,
        *,
        limit: int = 50,
        page: int = 0,
        filter: str | None = None,
        orderby: str | None = None,
        select: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.get(
            "clustermgmt",
            "config/clusters",
            params=_list_params(limit, page, filter=filter, orderby=orderby, select=select),
        )

    async def get_cluster(self, cluster_ext_id: str) -> dict[str, Any] | list[Any] | str | None:
        return await self.get("clustermgmt", f"config/clusters/{_clean_ext_id(cluster_ext_id)}")

    async def list_vms(
        self,
        *,
        limit: int = 50,
        page: int = 0,
        filter: str | None = None,
        orderby: str | None = None,
        select: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.get(
            "vmm",
            "ahv/config/vms",
            params=_list_params(limit, page, filter=filter, orderby=orderby, select=select),
        )

    async def get_vm(self, vm_ext_id: str) -> dict[str, Any] | list[Any] | str | None:
        return await self.get("vmm", f"ahv/config/vms/{_clean_ext_id(vm_ext_id)}")

    async def list_images(
        self,
        *,
        limit: int = 50,
        page: int = 0,
        filter: str | None = None,
        orderby: str | None = None,
        select: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.get(
            "vmm",
            "content/images",
            params=_list_params(limit, page, filter=filter, orderby=orderby, select=select),
        )

    async def get_image(self, image_ext_id: str) -> dict[str, Any] | list[Any] | str | None:
        return await self.get("vmm", f"content/images/{_clean_ext_id(image_ext_id)}")

    async def list_tasks(
        self,
        *,
        limit: int = 50,
        page: int = 0,
        filter: str | None = None,
        orderby: str | None = None,
        select: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.get(
            "prism",
            "config/tasks",
            params=_list_params(limit, page, filter=filter, orderby=orderby, select=select),
        )

    async def get_task(self, task_ext_id: str) -> dict[str, Any] | list[Any] | str | None:
        return await self.get("prism", f"config/tasks/{_clean_ext_id(task_ext_id)}")

    async def v4_request(
        self,
        *,
        namespace: str,
        path: str,
        method: str = "GET",
        body: Any | None = None,
        query: Mapping[str, Any] | None = None,
        api_version: str | None = None,
        if_match: str | None = None,
        request_id: str | None = None,
    ) -> dict[str, Any] | list[Any] | str | None:
        return await self.request(
            method,
            namespace,
            path,
            params=dict(query) if query else None,
            json_body=body,
            api_version=api_version,
            if_match=if_match,
            request_id=request_id,
        )

    def _api_path(
        self,
        namespace: str,
        resource_path: str,
        *,
        api_version: str | None = None,
    ) -> str:
        namespace = _clean_segment(namespace)
        if not namespace:
            raise ValueError("namespace is required")

        version = (api_version or self.config.api_version).strip("/")
        if not version:
            raise ValueError("api_version is required")

        path = resource_path.strip()
        if not path:
            raise ValueError("resource_path is required")
        if path.startswith(("http://", "https://")):
            raise ValueError("resource_path must be relative to the Nutanix v4 namespace")

        return f"/api/{namespace}/{version}/{path.lstrip('/')}"

    def _auth_headers(self) -> dict[str, str]:
        if self.config.api_key:
            return {"X-ntnx-api-key": self.config.api_key}
        if self.config.username and self.config.password:
            raw_credentials = f"{self.config.username}:{self.config.password}".encode()
            encoded_credentials = b64encode(raw_credentials).decode("ascii")
            return {"Authorization": f"Basic {encoded_credentials}"}
        return {}

    def _parse_response(self, response: httpx.Response) -> dict[str, Any] | list[Any] | str | None:
        if response.status_code >= 400:
            payload = _safe_json(response)
            message = _extract_error_message(payload) or response.text or response.reason_phrase
            raise NutanixApiError(response.status_code, message, payload)

        if response.status_code == 204 or not response.content:
            return None

        content_type = response.headers.get("content-type", "")
        if "application/json" not in content_type.lower():
            return response.text

        try:
            return response.json()
        except json.JSONDecodeError:
            return response.text


def _clean_segment(segment: str) -> str:
    return segment.strip().strip("/")


def _clean_ext_id(ext_id: str) -> str:
    cleaned = ext_id.strip().strip("/")
    if not cleaned:
        raise ValueError("external ID is required")
    if "/" in cleaned:
        raise ValueError("external ID must not contain path separators")
    return cleaned


def _list_params(
    limit: int,
    page: int,
    *,
    filter: str | None = None,
    orderby: str | None = None,
    select: str | None = None,
) -> dict[str, Any]:
    if limit < 1 or limit > 100:
        raise ValueError("limit must be between 1 and 100")
    if page < 0:
        raise ValueError("page must be greater than or equal to 0")

    params: dict[str, Any] = {"_limit": limit, "_page": page}
    if filter:
        params["_filter"] = filter
    if orderby:
        params["_orderby"] = orderby
    if select:
        params["_select"] = select
    return params


def _safe_json(response: httpx.Response) -> Any | None:
    try:
        return response.json()
    except json.JSONDecodeError:
        return None


def _extract_error_message(payload: Any | None) -> str | None:
    if isinstance(payload, dict):
        for key in ("message", "error", "errorMessage", "detail"):
            value = payload.get(key)
            if isinstance(value, str):
                return value
        errors = payload.get("errors")
        if isinstance(errors, list) and errors:
            return "; ".join(str(error) for error in errors)
    return None
