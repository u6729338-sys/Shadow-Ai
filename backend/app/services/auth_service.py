
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from app.config import settings


password_hasher = PasswordHash.recommended()

JWT_ALGORITHM = "HS256"
JWT_ISSUER = "shadow-ai"
MIN_SECRET_LENGTH = 32

# A dummy hash ensures unknown usernames still require a password check.
_DUMMY_PASSWORD_HASH = password_hasher.hash(
    "SHADOW-DUMMY-PASSWORD-NEVER-USE-FOR-LOGIN-2026"
)


class AuthenticationError(Exception):
    """Raised when authentication credentials or tokens are invalid."""


def _get_secret_key() -> str:
    secret = settings.AUTH_SECRET_KEY

    if not secret or len(secret.encode("utf-8")) < MIN_SECRET_LENGTH:
        raise RuntimeError(
            "SHADOW authentication requires a secret key "
            "of at least 32 bytes."
        )

    return secret


def hash_password(password: str) -> str:
    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    if len(password) > 128:
        raise ValueError("Password cannot exceed 128 characters.")

    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    if not isinstance(password, str) or not isinstance(password_hash, str):
        return False

    if not password or not password_hash:
        return False

    try:
        return password_hasher.verify(password, password_hash)
    except Exception:
        return False


def verify_password_or_dummy(
    password: str,
    password_hash: str | None,
) -> bool:
    if not isinstance(password, str) or not password:
        return False

    stored_hash = (
        password_hash
        if isinstance(password_hash, str) and password_hash
        else _DUMMY_PASSWORD_HASH
    )

    try:
        password_matches = password_hasher.verify(
            password,
            stored_hash,
        )
    except Exception:
        password_matches = False

    return bool(password_hash) and password_matches


def create_access_token(user_id: int) -> str:
    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("A valid user ID is required.")

    expiry_minutes = settings.AUTH_ACCESS_TOKEN_EXPIRE_MINUTES

    if not isinstance(expiry_minutes, int) or not 1 <= expiry_minutes <= 1440:
        raise RuntimeError(
            "Access token expiry must be between 1 and 1440 minutes."
        )

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=expiry_minutes)

    payload = {
        "sub": str(user_id),
        "iss": JWT_ISSUER,
        "iat": now,
        "exp": expires_at,
        "jti": str(uuid4()),
        "type": "access",
    }

    return jwt.encode(
        payload,
        _get_secret_key(),
        algorithm=JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> int:
    if not isinstance(token, str) or not token:
        raise AuthenticationError("Invalid access token.")

    try:
        payload = jwt.decode(
            token,
            _get_secret_key(),
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            options={
                "require": [
                    "sub",
                    "iss",
                    "iat",
                    "exp",
                    "jti",
                    "type",
                ],
            },
        )

        if payload.get("type") != "access":
            raise AuthenticationError("Invalid access token.")

        subject = payload.get("sub")

        if not isinstance(subject, str) or not subject.isdigit():
            raise AuthenticationError("Invalid access token.")

        user_id = int(subject)

        if user_id <= 0:
            raise AuthenticationError("Invalid access token.")

        return user_id

    except AuthenticationError:
        raise
    except jwt.InvalidTokenError as exc:
        raise AuthenticationError("Invalid or expired access token.") from exc
