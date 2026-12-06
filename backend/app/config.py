
import os
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BACKEND_DIR / ".env"

load_dotenv(ENV_FILE)


class Settings:
    APP_NAME = os.getenv("APP_NAME", "SHADOW AI")
    APP_ENV = os.getenv("APP_ENV", "development")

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


settings = Settings()
