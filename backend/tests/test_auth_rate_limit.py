
import pytest
from redis.exceptions import RedisError

from app.config import settings
from app.services import auth_rate_limit as limiter


@pytest.fixture(autouse=True)
def reset_limiter(monkeypatch):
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


def test_login_allowed_before_failure_limit():
    identifier = "test-user"

    assert limiter.check_login_allowed(identifier) == 0
    assert limiter.record_login_failure(identifier) == 0
    assert limiter.check_login_allowed(identifier) == 0


def test_login_blocked_after_failure_limit():
    identifier = "test-user"

    assert limiter.record_login_failure(identifier) == 0
    assert limiter.record_login_failure(identifier) == 0

    block_seconds = limiter.record_login_failure(identifier)

    assert block_seconds == 30
    assert limiter.check_login_allowed(identifier) > 0


def test_successful_login_resets_failures():
    identifier = "test-user"

    limiter.record_login_failure(identifier)
    limiter.record_login_failure(identifier)

    limiter.reset_login_failures(identifier)

    assert limiter.check_login_allowed(identifier) == 0

    assert limiter.record_login_failure(identifier) == 0


def test_identifiers_use_separate_limits():
    limiter.record_login_failure("user-one")
    limiter.record_login_failure("user-one")
    limiter.record_login_failure("user-two")

    assert limiter.record_login_failure("user-one") == 30
    assert limiter.check_login_allowed("user-two") == 0


def test_production_requires_redis(monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "REDIS_URL", "")

    with pytest.raises(limiter.RateLimiterUnavailable):
        limiter.check_login_allowed("production-user")


def test_redis_failure_fails_closed(monkeypatch):
    class BrokenRedis:
        def ttl(self, key):
            raise RedisError("Redis unavailable")

    monkeypatch.setattr(
        settings,
        "REDIS_URL",
        "redis://example.invalid:6379/0",
    )
    monkeypatch.setattr(
        limiter,
        "_REDIS_CLIENT",
        BrokenRedis(),
    )

    with pytest.raises(limiter.RateLimiterUnavailable):
        limiter.check_login_allowed("test-user")
