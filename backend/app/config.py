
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

    # Authentication settings.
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

    # Redis connection for shared security controls.
    REDIS_URL = os.getenv(
        "SHADOW_REDIS_URL",
        "",
    ).strip()

    # Login rate-limit policy.
    AUTH_LOGIN_MAX_ATTEMPTS = int(
        os.getenv("SHADOW_AUTH_LOGIN_MAX_ATTEMPTS", "5")
    )

    AUTH_LOGIN_WINDOW_SECONDS = int(
        os.getenv("SHADOW_AUTH_LOGIN_WINDOW_SECONDS", "900")
    )

    AUTH_LOGIN_BLOCK_SECONDS = int(
        os.getenv("SHADOW_AUTH_LOGIN_BLOCK_SECONDS", "900")
    )

    # Usage and spending safeguards.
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

    # External authentication audit checkpoint signing key.
    AUDIT_CHECKPOINT_SECRET = os.getenv(
        "SHADOW_AUDIT_CHECKPOINT_SECRET",
        "",
    ).strip()

    # Cross-Origin Resource Sharing (CORS).
    CORS_ALLOWED_ORIGINS = [
        origin.strip().rstrip("/")
        for origin in os.getenv(
            "SHADOW_CORS_ALLOWED_ORIGINS",
            "",
        ).split(",")
        if origin.strip()
    ]

    # Host header protection.
    # Development defaults support local testing.
    # Production hosts must be explicitly configured.
    _default_trusted_hosts = (
        "localhost,127.0.0.1,testserver"
        if APP_ENV in {"development", "test"}
        else ""
    )

    TRUSTED_HOSTS = [
        host.strip()
        for host in os.getenv(
            "SHADOW_TRUSTED_HOSTS",
            _default_trusted_hosts,
        ).split(",")
        if host.strip()
    ]


settings = Settings()
