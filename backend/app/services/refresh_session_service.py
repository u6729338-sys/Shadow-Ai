import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.auth_models import RefreshSession, User
from app.config import settings


REFRESH_TOKEN_BYTES = 48


class RefreshSessionError(Exception):
    """Raised when a refresh session is invalid."""


class RefreshTokenReuseDetected(RefreshSessionError):
    """Raised when an already-rotated token is reused."""


def _utc_now():
    return datetime.now(timezone.utc)


def _aware(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _hash_token(token: str) -> str:
    if not isinstance(token, str) or not token:
        raise RefreshSessionError("Invalid refresh token.")

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def _refresh_expiry():
    days = settings.AUTH_REFRESH_TOKEN_EXPIRE_DAYS

    if not isinstance(days, int) or not 1 <= days <= 365:
        raise RuntimeError(
            "Refresh-token lifetime must be between 1 and 365 days."
        )

    return _utc_now() + timedelta(days=days)


def create_refresh_session(
    db: Session,
    user: User,
) -> tuple[str, RefreshSession]:
    if user is None or not user.is_active:
        raise RefreshSessionError("Active user required.")

    raw_token = secrets.token_urlsafe(REFRESH_TOKEN_BYTES)

    session = RefreshSession(
        user_id=user.id,
        token_hash=_hash_token(raw_token),
        expires_at=_refresh_expiry(),
    )

    db.add(session)
    db.flush()

    return raw_token, session


def get_valid_refresh_session(
    db: Session,
    raw_token: str,
) -> RefreshSession:
    token_hash = _hash_token(raw_token)

    session = (
        db.query(RefreshSession)
        .filter(RefreshSession.token_hash == token_hash)
        .first()
    )

    if session is None:
        raise RefreshSessionError("Invalid refresh session.")

    if session.revoked_at is not None:
        raise RefreshSessionError("Refresh session revoked.")

    if _aware(session.expires_at) <= _utc_now():
        raise RefreshSessionError("Refresh session expired.")

    if session.user is None or not session.user.is_active:
        raise RefreshSessionError("User account unavailable.")

    return session


def rotate_refresh_session(
    db: Session,
    raw_token: str,
) -> tuple[str, RefreshSession]:
    token_hash = _hash_token(raw_token)

    session = (
        db.query(RefreshSession)
        .filter(RefreshSession.token_hash == token_hash)
        .with_for_update()
        .first()
    )

    if session is None:
        raise RefreshSessionError("Invalid refresh session.")

    if session.revoked_at is not None:
        # A previously consumed token was presented again.
        # Revoke the user's remaining sessions as a precaution.
        revoke_all_user_sessions(db, session.user_id)
        raise RefreshTokenReuseDetected(
            "Refresh token reuse detected."
        )

    if _aware(session.expires_at) <= _utc_now():
        raise RefreshSessionError("Refresh session expired.")

    if session.user is None or not session.user.is_active:
        raise RefreshSessionError("User account unavailable.")

    session.revoked_at = _utc_now()

    new_token, new_session = create_refresh_session(
        db,
        session.user,
    )

    db.flush()

    return new_token, new_session


def revoke_refresh_session(
    db: Session,
    raw_token: str,
    expected_user_id: int | None = None,
) -> bool:
    try:
        session = get_valid_refresh_session(db, raw_token)
    except RefreshSessionError:
        return False

    if (
        expected_user_id is not None
        and session.user_id != expected_user_id
    ):
        return False

    session.revoked_at = _utc_now()
    db.add(session)

    return True


def revoke_all_user_sessions(
    db: Session,
    user_id: int,
) -> int:
    now = _utc_now()

    sessions = (
        db.query(RefreshSession)
        .filter(
            RefreshSession.user_id == user_id,
            RefreshSession.revoked_at.is_(None),
        )
        .all()
    )

    count = 0

    for session in sessions:
        session.revoked_at = now
        count += 1

    return count
