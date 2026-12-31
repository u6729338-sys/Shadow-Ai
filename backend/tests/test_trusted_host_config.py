
from app.config import parse_trusted_hosts


def test_development_trusted_hosts_have_safe_local_defaults():
    hosts = parse_trusted_hosts("development", None)

    assert hosts == [
        "localhost",
        "127.0.0.1",
        "testserver",
    ]


def test_test_environment_has_safe_local_defaults():
    hosts = parse_trusted_hosts("test", None)

    assert hosts == [
        "localhost",
        "127.0.0.1",
        "testserver",
    ]


def test_production_trusted_hosts_require_explicit_configuration():
    hosts = parse_trusted_hosts("production", None)

    assert hosts == []


def test_trusted_hosts_parse_multiple_values():
    hosts = parse_trusted_hosts(
        "production",
        "api.example.com, app.example.com ",
    )

    assert hosts == [
        "api.example.com",
        "app.example.com",
    ]


def test_trusted_hosts_remove_empty_values():
    hosts = parse_trusted_hosts(
        "production",
        "api.example.com,, app.example.com,",
    )

    assert hosts == [
        "api.example.com",
        "app.example.com",
    ]


def test_explicit_hosts_override_development_defaults():
    hosts = parse_trusted_hosts(
        "development",
        "shadow.local",
    )

    assert hosts == ["shadow.local"]
