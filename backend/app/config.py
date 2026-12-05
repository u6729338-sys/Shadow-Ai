
import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from backend/.env
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "SHADOW AI")
    APP_ENV: str = os.getenv("APP_ENV", "development")

    API_HOST: str = os.getenv("API_HOST", "127.0.0.1")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))

    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./shadow.db",
    )

    AI_PROVIDER: str = os.getenv(
        "AI_PROVIDER",
        "openai_compatible",
    )

    AI_API_KEY: str = os.getenv("AI_API_KEY", "")
    AI_BASE_URL: str = os.getenv(
        "AI_BASE_URL",
        "https://api.openai.com/v1",
    ).rstrip("/")

    AI_MODEL: str = os.getenv("AI_MODEL", "gpt-4o-mini")
    AI_TIMEOUT: int = int(os.getenv("AI_TIMEOUT", "60"))


settings = Settings()
