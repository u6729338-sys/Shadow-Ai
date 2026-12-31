
import pytest

from app.config import settings
from app.security_config import (
    SecurityConfigurationError,
    validate_security_configuration,
)


def configure_production(monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "AUTH_SECRET_KEY", "a" * 40)
    monkeypatch.setattr(
        settings,
        "AUDIT_CHECKPOINT_SECRET",
        "b" * 40,
    )
    monkeypatch.setattr(
        settings,
        "TRUSTED_HOSTS",
        ["api.example.com"],
    )
    monkeypatch.setattr(
        settings,
        "REDIS_URL",
        "redis://localhost:6379/0",
    )
    monkeypatch.setattr(
        settings,
        "AI_BASE_URL",
        "https://openrouter.ai/api/v1",
    )
    monkeypatch.setattr(settings, "ALLOW_PAID_MODELS", False)
    monkeypatch.setattr(
        settings,
        "REQUIRE_PAID_MODEL_APPROVAL",
        True,
    )


def test_development_skips_production_validation(monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "development")
    monkeypatch.setattr(settings, "AUTH_SECRET_KEY", "")
    monkeypatch.setattr(settings, "TRUSTED_HOSTS", [])

    validate_security_configuration()


def test_valid_production_configuration_passes(monkeypatch):
    configure_production(monkeypatch)

    validate_security_configuration()


def test_missing_auth_secret_is_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "AUTH_SECRET_KEY", "")

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_short_audit_secret_is_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(
        settings,
        "AUDIT_CHECKPOINT_SECRET",
        "short",
    )

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_missing_trusted_hosts_are_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "TRUSTED_HOSTS", [])

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_wildcard_trusted_host_is_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "TRUSTED_HOSTS", ["*"])

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_missing_redis_is_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "REDIS_URL", "")

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_http_ai_provider_url_is_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(
        settings,
        "AI_BASE_URL",
        "http://provider.example/api",
    )

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_invalid_ai_provider_url_is_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "AI_BASE_URL", "not-a-valid-url")

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_paid_models_without_approval_are_rejected(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "ALLOW_PAID_MODELS", True)
    monkeypatch.setattr(
        settings,
        "REQUIRE_PAID_MODEL_APPROVAL",
        False,
    )

    with pytest.raises(SecurityConfigurationError):
        validate_security_configuration()


def test_paid_models_with_approval_are_allowed(monkeypatch):
    configure_production(monkeypatch)
    monkeypatch.setattr(settings, "ALLOW_PAID_MODELS", True)
    monkeypatch.setattr(
        settings,
        "REQUIRE_PAID_MODEL_APPROVAL",
        True,
    )

    validate_security_configuration()
