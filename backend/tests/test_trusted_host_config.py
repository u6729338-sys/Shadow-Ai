
from app.config import Settings


def test_development_trusted_hosts_have_safe_local_defaults(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("SHADOW_TRUSTED_HOSTS", raising=False)

    settings = Settings()

    assert "localhost" in settings.TRUSTED_HOSTS
    assert "127.0.0.1" in settings.TRUSTED_HOSTS
    assert "testserver" in settings.TRUSTED_HOSTS


def test_production_trusted_hosts_require_explicit_configuration(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("SHADOW_TRUSTED_HOSTS", raising=False)

    settings = Settings()

    assert settings.TRUSTED_HOSTS == []


def test_trusted_hosts_parse_multiple_values(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "SHADOW_TRUSTED_HOSTS",
        "api.example.com, app.example.com ",
    )

    settings = Settings()

    assert settings.TRUSTED_HOSTS == [
        "api.example.com",
        "app.example.com",
    ]


def test_trusted_hosts_remove_empty_values(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "SHADOW_TRUSTED_HOSTS",
        "api.example.com,, app.example.com,",
    )

    settings = Settings()

    assert settings.TRUSTED_HOSTS == [
        "api.example.com",
        "app.example.com",
    ]
