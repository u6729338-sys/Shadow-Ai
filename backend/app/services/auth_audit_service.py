
import hashlib
import hmac
import json

from sqlalchemy.orm import Session

from app.auth_models import AuthEvent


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


def _canonical_payload(
    event_id: int,
    user_id: int | None,
    event_type: str,
    created_at,
    previous_hash: str,
) -> bytes:
    payload = {
        "id": event_id,
        "user_id": user_id,
        "event_type": event_type,
        "created_at": created_at.isoformat(),
        "previous_hash": previous_hash,
    }

    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def calculate_event_hash(
    event_id: int,
    user_id: int | None,
    event_type: str,
    created_at,
    previous_hash: str,
) -> str:
    payload = _canonical_payload(
        event_id,
        user_id,
        event_type,
        created_at,
        previous_hash,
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

    event = AuthEvent(
        user_id=user_id,
        event_type=event_type,
        previous_hash=previous_hash,
        event_hash="",
    )

    db.add(event)

    # Obtain the database-generated ID and timestamp.
    db.flush()

    event.event_hash = calculate_event_hash(
        event_id=event.id,
        user_id=event.user_id,
        event_type=event.event_type,
        created_at=event.created_at,
        previous_hash=previous_hash,
    )

    return event


def verify_auth_event_chain(db: Session) -> dict:
    events = (
        db.query(AuthEvent)
        .order_by(AuthEvent.id.asc())
        .all()
    )

    expected_previous_hash = GENESIS_HASH

    for event in events:
        if not hmac.compare_digest(
            event.previous_hash,
            expected_previous_hash,
        ):
            return {
                "valid": False,
                "checked_events": event.id,
                "failed_event_id": event.id,
                "reason": "Previous event hash does not match.",
            }

        expected_hash = calculate_event_hash(
            event_id=event.id,
            user_id=event.user_id,
            event_type=event.event_type,
            created_at=event.created_at,
            previous_hash=event.previous_hash,
        )

        if not hmac.compare_digest(
            event.event_hash,
            expected_hash,
        ):
            return {
                "valid": False,
                "checked_events": event.id,
                "failed_event_id": event.id,
                "reason": "Event content hash does not match.",
            }

        expected_previous_hash = event.event_hash

    return {
        "valid": True,
        "checked_events": len(events),
        "failed_event_id": None,
        "reason": None,
    }
