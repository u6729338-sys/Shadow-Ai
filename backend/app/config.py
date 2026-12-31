
import os
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BACKEND_DIR / ".env"

load_dotenv(ENV_FILE)


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def parse_trusted_hosts(
    app_env: str,
    configured_hosts: str | None,
) -> list[str]:
    if configured_hosts is None:
        configured_hosts = (
            "localhost,127.0.0.1,testserver"
            if app_env.strip().lower() in {"development", "test"}
            else ""
        )

    return [
        host.strip()
        for host in configured_hosts.split(",")
        if host.strip()
    ]


class Settings:
    APP_NAME = os.getenv("APP_NAME", "SHADOW AI")
    APP_ENV = os.getenv("APP_ENV", "development").strip().lower()

    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./shadow.db",
    )

    AI_PROVIDER = os.getenv("AI_PROVIDER", "openrouter")

    AI_API_KEY = os.getenv(
        "OPENROUTER_API_KEY",
        os.getenv("AI_API_KEY", ""),
    ).strip()

    AI_BASE_URL = os.getenv(
        "AI_BASE_URL",
        "https://openrouter.ai/api/v1",
    ).rstrip("/")

    AI_MODEL = os.getenv(
        "AI_MODEL",
        "openrouter/free",
    )

    AI_TIMEOUT = float(os.getenv("AI_TIMEOUT", "60"))

    AUTH_SECRET_KEY = os.getenv(
        "SHADOW_AUTH_SECRET_KEY",
        "",
    ).strip()

    AUTH_ACCESS_TOKEN_EXPIRE_MINUTES = int(
        os.getenv("SHADOW_AUTH_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )

    AUTH_REFRESH_TOKEN_EXPIRE_DAYS = int(
        os.getenv("SHADOW_AUTH_REFRESH_TOKEN_EXPIRE_DAYS", "30")
    )

    OWNER_SETUP_KEY = os.getenv(
        "SHADOW_OWNER_SETUP_KEY",
        "",
    ).strip()

    REDIS_URL = os.getenv(
        "SHADOW_REDIS_URL",
        "",
    ).strip()

    AUTH_LOGIN_MAX_ATTEMPTS = int(
        os.getenv("SHADOW_AUTH_LOGIN_MAX_ATTEMPTS", "5")
    )

    AUTH_LOGIN_WINDOW_SECONDS = int(
        os.getenv("SHADOW_AUTH_LOGIN_WINDOW_SECONDS", "900")
    )

    AUTH_LOGIN_BLOCK_SECONDS = int(
        os.getenv("SHADOW_AUTH_LOGIN_BLOCK_SECONDS", "900")
    )

    ALLOW_PAID_MODELS = env_bool(
        "SHADOW_ALLOW_PAID_MODELS",
        False,
    )

    REQUIRE_PAID_MODEL_APPROVAL = env_bool(
        "SHADOW_REQUIRE_PAID_MODEL_APPROVAL",
        True,
    )

    MAX_PAID_SPENDING_USD = float(
        os.getenv("SHADOW_MAX_PAID_SPENDING_USD", "0")
    )

    MAX_REQUEST_COST_USD = float(
        os.getenv("SHADOW_MAX_REQUEST_COST_USD", "0")
    )

    AUDIT_CHECKPOINT_SECRET = os.getenv(
        "SHADOW_AUDIT_CHECKPOINT_SECRET",
        "",
    ).strip()

    CORS_ALLOWED_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "SHADOW_CORS_ALLOWED_ORIGINS",
            "",
        ).split(",")
        if origin.strip()
    ]

    TRUSTED_HOSTS = parse_trusted_hosts(
        APP_ENV,
        os.getenv("SHADOW_TRUSTED_HOSTS"),
    )


settings = Settings()
