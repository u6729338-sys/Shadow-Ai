
import hashlib
import threading
import time

import redis
from redis.exceptions import RedisError

from app.config import settings


class RateLimiterUnavailable(RuntimeError):
    pass


_MEMORY_LOCK = threading.Lock()
_MEMORY_FAILURES = {}
_MEMORY_BLOCKS = {}
_REDIS_CLIENT = None


def _key(identifier: str) -> str:
    digest = hashlib.sha256(identifier.encode("utf-8")).hexdigest()
    return f"shadow:auth:login:{digest}"


def _redis_client():
    global _REDIS_CLIENT

    if not settings.REDIS_URL:
        return None

    if _REDIS_CLIENT is None:
        _REDIS_CLIENT = redis.Redis.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
            health_check_interval=30,
        )

    return _REDIS_CLIENT


def _memory_allowed(key: str) -> int:
    now = time.monotonic()

    with _MEMORY_LOCK:
        blocked_until = _MEMORY_BLOCKS.get(key, 0)

        if blocked_until > now:
            return int(blocked_until - now + 0.999)

        _MEMORY_BLOCKS.pop(key, None)

        failure_data = _MEMORY_FAILURES.get(key)

        if failure_data and failure_data[1] <= now:
            _MEMORY_FAILURES.pop(key, None)

    return 0


def check_login_allowed(identifier: str) -> int:
    key = _key(identifier)

    try:
        client = _redis_client()

        if client is None:
            if settings.APP_ENV not in {"development", "test"}:
                raise RateLimiterUnavailable(
                    "Redis must be configured outside development."
                )
            return _memory_allowed(key)

        remaining = client.ttl(f"{key}:blocked")

        if remaining == -2:
            return 0

        if remaining == -1:
            raise RateLimiterUnavailable(
                "Login block key has no expiration."
            )

        return max(int(remaining), 0)

    except RedisError as exc:
        raise RateLimiterUnavailable(
            "Login protection storage is unavailable."
        ) from exc


def record_login_failure(identifier: str) -> int:
    key = _key(identifier)
    window = settings.AUTH_LOGIN_WINDOW_SECONDS
    max_attempts = settings.AUTH_LOGIN_MAX_ATTEMPTS
    block_seconds = settings.AUTH_LOGIN_BLOCK_SECONDS

    if window < 1 or max_attempts < 1 or block_seconds < 1:
        raise RateLimiterUnavailable(
            "Login rate-limit settings must all be positive."
        )

    try:
        client = _redis_client()

        if client is None:
            if settings.APP_ENV not in {"development", "test"}:
                raise RateLimiterUnavailable(
                    "Redis must be configured outside development."
                )

            now = time.monotonic()

            with _MEMORY_LOCK:
                blocked_until = _MEMORY_BLOCKS.get(key, 0)

                if blocked_until > now:
                    return int(blocked_until - now + 0.999)

                count, expires_at = _MEMORY_FAILURES.get(
                    key, (0, 0)
                )

                if expires_at <= now:
                    count = 0
                    expires_at = now + window

                count += 1
                _MEMORY_FAILURES[key] = (count, expires_at)

                if count >= max_attempts:
                    _MEMORY_BLOCKS[key] = now + block_seconds
                    return block_seconds

                return 0

        script = """
        local count = redis.call('INCR', KEYS[1])
        if count == 1 then
            redis.call('EXPIRE', KEYS[1], ARGV[1])
        end
        if count >= tonumber(ARGV[2]) then
            redis.call('SET', KEYS[2], '1', 'EX', ARGV[3])
            return tonumber(ARGV[3])
        end
        return 0
        """

        result = client.eval(
            script,
            2,
            f"{key}:failures",
            f"{key}:blocked",
            window,
            max_attempts,
            block_seconds,
        )

        return max(int(result), 0)

    except RedisError as exc:
        raise RateLimiterUnavailable(
            "Login protection storage is unavailable."
        ) from exc


def reset_login_failures(identifier: str) -> None:
    key = _key(identifier)

    try:
        client = _redis_client()

        if client is None:
            if settings.APP_ENV not in {"development", "test"}:
                raise RateLimiterUnavailable(
                    "Redis must be configured outside development."
                )

            with _MEMORY_LOCK:
                _MEMORY_FAILURES.pop(key, None)
                _MEMORY_BLOCKS.pop(key, None)
            return

        client.delete(
            f"{key}:failures",
            f"{key}:blocked",
        )

    except RedisError as exc:
        raise RateLimiterUnavailable(
            "Login protection storage is unavailable."
        ) from exc
