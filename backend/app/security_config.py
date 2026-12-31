
from app.config import settings


class SecurityConfigurationError(RuntimeError):
    """Raised when security settings are unsafe for production."""


def validate_security_configuration() -> None:
    if settings.APP_ENV not in {"production", "prod"}:
        return

    errors = []

    if len(settings.AUTH_SECRET_KEY) < 32:
        errors.append(
            "SHADOW_AUTH_SECRET_KEY must contain at least 32 characters."
        )

    if len(settings.AUDIT_CHECKPOINT_SECRET) < 32:
        errors.append(
            "SHADOW_AUDIT_CHECKPOINT_SECRET must contain at least 32 characters."
        )

    if not settings.TRUSTED_HOSTS:
        errors.append(
            "SHADOW_TRUSTED_HOSTS must contain at least one trusted hostname."
        )

    if "*" in settings.TRUSTED_HOSTS:
        errors.append(
            "Wildcard trusted hosts are not permitted in production."
        )

    if not settings.REDIS_URL:
        errors.append(
            "SHADOW_REDIS_URL is required for production rate limiting."
        )

    if errors:
        raise SecurityConfigurationError(
            "Unsafe production security configuration: "
            + " ".join(errors)
        )
