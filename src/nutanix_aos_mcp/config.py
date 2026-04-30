from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_PORT = 9440
DEFAULT_API_VERSION = "v4.0"


@dataclass(frozen=True)
class NutanixConfig:
    """Runtime configuration for Prism Central v4 API access."""

    host: str
    port: int = DEFAULT_PORT
    api_version: str = DEFAULT_API_VERSION
    username: str | None = None
    password: str | None = None
    api_key: str | None = None
    verify_ssl: bool = True
    request_timeout: float = 30.0

    @property
    def base_url(self) -> str:
        host = self.host.strip()
        if host.startswith(("http://", "https://")):
            url = host.rstrip("/")
        else:
            url = f"https://{host}:{self.port}"
        return url

    def to_safe_dict(self) -> dict[str, str | int | float | bool]:
        return {
            "base_url": self.base_url,
            "api_version": self.api_version,
            "auth_method": "api_key" if self.api_key else "basic",
            "verify_ssl": self.verify_ssl,
            "request_timeout": self.request_timeout,
        }

    @classmethod
    def from_env(cls) -> NutanixConfig:
        host = os.getenv("NUTANIX_HOST") or os.getenv("PRISM_CENTRAL_HOST")
        if not host:
            raise ValueError(
                "NUTANIX_HOST or PRISM_CENTRAL_HOST must be set to the Prism Central host."
            )

        username = os.getenv("NUTANIX_USERNAME") or os.getenv("PRISM_CENTRAL_USERNAME")
        password = os.getenv("NUTANIX_PASSWORD") or os.getenv("PRISM_CENTRAL_PASSWORD")
        api_key = os.getenv("NUTANIX_API_KEY")

        if api_key and (username or password):
            raise ValueError(
                "Set either NUTANIX_API_KEY or username/password credentials, not both."
            )
        if not api_key and not (username and password):
            raise ValueError(
                "Set NUTANIX_API_KEY, or both NUTANIX_USERNAME and NUTANIX_PASSWORD."
            )

        return cls(
            host=host,
            port=_get_int("NUTANIX_PORT", DEFAULT_PORT),
            api_version=os.getenv("NUTANIX_API_VERSION", DEFAULT_API_VERSION),
            username=username,
            password=password,
            api_key=api_key,
            verify_ssl=_get_bool("NUTANIX_VERIFY_SSL", default=True),
            request_timeout=_get_float("NUTANIX_REQUEST_TIMEOUT", 30.0),
        )


def _get_bool(name: str, *, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer.") from exc


def _get_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a number.") from exc
