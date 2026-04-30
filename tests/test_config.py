from __future__ import annotations

import pytest

from nutanix_aos_mcp.config import NutanixConfig


def test_config_builds_https_base_url_with_default_port() -> None:
    config = NutanixConfig(host="pc.example.com", username="admin", password="secret")

    assert config.base_url == "https://pc.example.com:9440"


def test_config_preserves_explicit_scheme() -> None:
    config = NutanixConfig(
        host="https://pc.example.com:9440/",
        username="admin",
        password="secret",
    )

    assert config.base_url == "https://pc.example.com:9440"


def test_from_env_supports_basic_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NUTANIX_HOST", "pc.example.com")
    monkeypatch.setenv("NUTANIX_USERNAME", "admin")
    monkeypatch.setenv("NUTANIX_PASSWORD", "secret")
    monkeypatch.setenv("NUTANIX_VERIFY_SSL", "false")

    config = NutanixConfig.from_env()

    assert config.username == "admin"
    assert config.password == "secret"
    assert config.verify_ssl is False
    assert config.to_safe_dict()["auth_method"] == "basic"


def test_from_env_rejects_missing_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NUTANIX_HOST", "pc.example.com")

    with pytest.raises(ValueError, match="NUTANIX_API_KEY"):
        NutanixConfig.from_env()


def test_from_env_rejects_mixed_auth_methods(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("NUTANIX_HOST", "pc.example.com")
    monkeypatch.setenv("NUTANIX_USERNAME", "admin")
    monkeypatch.setenv("NUTANIX_PASSWORD", "secret")
    monkeypatch.setenv("NUTANIX_API_KEY", "key")

    with pytest.raises(ValueError, match="either NUTANIX_API_KEY"):
        NutanixConfig.from_env()
