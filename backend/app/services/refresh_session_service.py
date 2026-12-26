import hashlib
import secrets

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.auth_models import RefreshSession, User


REFRESH_TOKEN_BYTES = 48
REFRESH_SESSION_DAYS = 30


class RefreshSessionError(Exception):
    """Raised when a refresh session is invalid or unavailable."""


def _utc_now():
    return datetime.now(timezone.utc)


def _hash_token(token: str) -> str:
    if not isinstance(token, str) or not token:
        raise RefreshSessionError("Invalid refresh token.")

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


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
        expires_at=_utc_now() + timedelta(
            days=REFRESH_SESSION_DAYS
        ),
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

    now = _utc_now()

    expires_at = session.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if session.revoked_at is not None or expires_at <= now:
        raise RefreshSessionError("Refresh session expired or revoked.")

    if session.user is None or not session.user.is_active:
        raise RefreshSessionError("User account is unavailable.")

    return session


def revoke_refresh_session(
    db: Session,
    raw_token: str,
) -> bool:
    try:
        session = get_valid_refresh_session(db, raw_token)
    except RefreshSessionError:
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
            RefreshSession.expires_at > now,
        )
        .all()
    )

    for session in sessions:
        session.revoked_at = now

    return len(sessions)
