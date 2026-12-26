
import pytest

from app.config import settings
from app import auth_routes
from app.services import auth_rate_limit as limiter


@pytest.fixture(autouse=True)
def reset_rate_limiter(monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "test")
    monkeypatch.setattr(settings, "REDIS_URL", "")
    monkeypatch.setattr(settings, "AUTH_LOGIN_MAX_ATTEMPTS", 3)
    monkeypatch.setattr(settings, "AUTH_LOGIN_WINDOW_SECONDS", 60)
    monkeypatch.setattr(settings, "AUTH_LOGIN_BLOCK_SECONDS", 30)
    monkeypatch.setattr(limiter, "_REDIS_CLIENT", None)

    with limiter._MEMORY_LOCK:
        limiter._MEMORY_FAILURES.clear()
        limiter._MEMORY_BLOCKS.clear()

    yield

    with limiter._MEMORY_LOCK:
        limiter._MEMORY_FAILURES.clear()
        limiter._MEMORY_BLOCKS.clear()


def test_login_endpoint_blocks_repeated_failed_attempts(client):
    payload = {
        "username": "unknown-shadow-user",
        "password": "incorrect-password",
    }

    for _ in range(3):
        response = client.post(
            "/api/v1/auth/login",
            json=payload,
        )
        assert response.status_code == 401

    blocked_response = client.post(
        "/api/v1/auth/login",
        json=payload,
    )

    assert blocked_response.status_code == 429
    assert blocked_response.json()["detail"] == (
        "Too many login attempts. Try again later."
    )
    assert int(blocked_response.headers["Retry-After"]) > 0


def test_login_returns_503_when_rate_limiter_is_unavailable(
    client,
    monkeypatch,
):
    def unavailable(identifier):
        raise limiter.RateLimiterUnavailable(
            "Test storage failure."
        )

    monkeypatch.setattr(
        auth_routes,
        "check_login_allowed",
        unavailable,
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "shadow-user",
            "password": "incorrect-password",
        },
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Login protection is temporarily unavailable."
    )
