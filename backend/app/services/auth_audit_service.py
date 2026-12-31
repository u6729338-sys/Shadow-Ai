
import hashlib
import hmac
import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.auth_models import AuthEvent, utc_now


ALLOWED_AUTH_EVENTS = {
    "owner_setup",
    "login_success",
    "login_failure",
    "refresh_success",
    "refresh_reuse",
    "logout",
    "logout_all",
}

GENESIS_HASH = "0" * 64


def normalize_timestamp(value: datetime) -> str:
    """
    Normalize timestamps to UTC with an explicit timezone.

    SQLite may return timezone-aware database timestamps as naive
    datetime objects. Treat naive values as UTC for consistent hashing.
    """
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)

    return value.isoformat()


def _canonical_payload(
    user_id: int | None,
    event_type: str,
    created_at: datetime,
    previous_hash: str,
) -> bytes:
    payload = {
        "user_id": user_id,
        "event_type": event_type,
        "created_at": normalize_timestamp(created_at),
        "previous_hash": previous_hash,
    }

    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def calculate_event_hash(
    user_id: int | None,
    event_type: str,
    created_at: datetime,
    previous_hash: str,
) -> str:
    payload = _canonical_payload(
        user_id=user_id,
        event_type=event_type,
        created_at=created_at,
        previous_hash=previous_hash,
    )

    return hashlib.sha256(payload).hexdigest()


def record_auth_event(
    db: Session,
    event_type: str,
    user_id: int | None = None,
) -> AuthEvent:
    if event_type not in ALLOWED_AUTH_EVENTS:
        raise ValueError("Unsupported authentication event.")

    latest_event = (
        db.query(AuthEvent)
        .order_by(AuthEvent.id.desc())
        .first()
    )

    previous_hash = (
        latest_event.event_hash
        if latest_event is not None
        else GENESIS_HASH
    )

    created_at = utc_now()

    event_hash = calculate_event_hash(
        user_id=user_id,
        event_type=event_type,
        created_at=created_at,
        previous_hash=previous_hash,
    )

    event_record = AuthEvent(
        user_id=user_id,
        event_type=event_type,
        created_at=created_at,
        previous_hash=previous_hash,
        event_hash=event_hash,
    )

    db.add(event_record)

    return event_record


def verify_auth_event_chain(db: Session) -> dict:
    events = (
        db.query(AuthEvent)
        .order_by(AuthEvent.id.asc())
        .all()
    )

    expected_previous_hash = GENESIS_HASH

    for event_record in events:
        if not hmac.compare_digest(
            event_record.previous_hash,
            expected_previous_hash,
        ):
            return {
                "valid": False,
                "checked_events": event_record.id,
                "failed_event_id": event_record.id,
                "reason": "Previous event hash does not match.",
            }

        expected_hash = calculate_event_hash(
            user_id=event_record.user_id,
            event_type=event_record.event_type,
            created_at=event_record.created_at,
            previous_hash=event_record.previous_hash,
        )

        if not hmac.compare_digest(
            event_record.event_hash,
            expected_hash,
        ):
            return {
                "valid": False,
                "checked_events": event_record.id,
                "failed_event_id": event_record.id,
                "reason": "Event content hash does not match.",
            }

        expected_previous_hash = event_record.event_hash

    return {
        "valid": True,
        "checked_events": len(events),
        "failed_event_id": None,
        "reason": None,
    }
