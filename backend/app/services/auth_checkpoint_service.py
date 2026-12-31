
import hashlib
import hmac
import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.auth_models import AuthEvent
from app.config import settings
from app.services.auth_audit_service import verify_auth_event_chain


def _get_secret() -> bytes:
    secret = settings.AUDIT_CHECKPOINT_SECRET.encode("utf-8")

    if len(secret) < 32:
        raise RuntimeError(
            "Audit checkpoint signing requires a secret "
            "of at least 32 bytes."
        )

    return secret


def _canonical_checkpoint(payload: dict) -> bytes:
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def create_audit_checkpoint(db: Session) -> dict:
    integrity = verify_auth_event_chain(db)

    if not integrity["valid"]:
        raise ValueError(
            "Cannot checkpoint an invalid authentication audit chain."
        )

    latest_event = (
        db.query(AuthEvent)
        .order_by(AuthEvent.id.desc())
        .first()
    )

    payload = {
        "version": 1,
        "event_count": integrity["checked_events"],
        "latest_event_id": latest_event.id if latest_event else None,
        "latest_event_hash": (
            latest_event.event_hash if latest_event else None
        ),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    signature = hmac.new(
        _get_secret(),
        _canonical_checkpoint(payload),
        hashlib.sha256,
    ).hexdigest()

    return {
        "checkpoint": payload,
        "signature": signature,
        "algorithm": "HMAC-SHA256",
    }


def verify_audit_checkpoint(
    db: Session,
    checkpoint: dict,
) -> dict:
    payload = checkpoint.get("checkpoint")
    signature = checkpoint.get("signature")

    if not isinstance(payload, dict) or not isinstance(signature, str):
        return {
            "valid": False,
            "reason": "Invalid checkpoint format.",
        }

    try:
        expected_signature = hmac.new(
            _get_secret(),
            _canonical_checkpoint(payload),
            hashlib.sha256,
        ).hexdigest()
    except RuntimeError:
        raise

    if not hmac.compare_digest(signature, expected_signature):
        return {
            "valid": False,
            "reason": "Checkpoint signature is invalid.",
        }

    integrity = verify_auth_event_chain(db)

    if not integrity["valid"]:
        return {
            "valid": False,
            "reason": "Current audit chain failed integrity verification.",
        }

    latest_event = (
        db.query(AuthEvent)
        .order_by(AuthEvent.id.desc())
        .first()
    )

    current_count = integrity["checked_events"]
    current_id = latest_event.id if latest_event else None
    current_hash = latest_event.event_hash if latest_event else None

    if payload.get("event_count") != current_count:
        return {
            "valid": False,
            "reason": "Audit event count differs from checkpoint.",
        }

    if payload.get("latest_event_id") != current_id:
        return {
            "valid": False,
            "reason": "Latest audit event ID differs from checkpoint.",
        }

    if payload.get("latest_event_hash") != current_hash:
        return {
            "valid": False,
            "reason": "Latest audit event hash differs from checkpoint.",
        }

    return {
        "valid": True,
        "reason": None,
    }
